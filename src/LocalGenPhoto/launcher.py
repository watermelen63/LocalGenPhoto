"""
LocalGenPhoto 啟動程式

開一個視窗，自動啟動需要的服務：
    1. Ollama（翻譯用；已在執行就沿用）
    2. Background/server.py     :8000  生圖引擎
    3. Background/image_api.py  :8002  翻譯與生圖 API
關閉視窗時，只結束本程式啟動的後端。
"""

import ctypes
import html
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from PySide6.QtCore import QStandardPaths, QTimer, QUrl
from PySide6.QtGui import QIcon
from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineProfile, QWebEngineSettings
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QApplication, QFileDialog

ROOT = Path(__file__).resolve().parents[2]
BACKGROUND = ROOT / "Background"
UI_FILE = ROOT / "UI" / "LocalGenPhoto_UI.html"
ICON_FILE = ROOT / "LocalGenPhoto_icon" / "icon.ico"  # 內含 16~256 各種尺寸
STARTUP_TIMEOUT = 180  # 秒；第一次載入套件可能很慢

sys.path.insert(0, str(BACKGROUND))
from paths import prepare_data_dir  # noqa: E402

OLLAMA_CHECK = "http://127.0.0.1:11434/api/tags"
BACKENDS = [
    # (模組, 埠號, 用來確認啟動完成的網址)
    ("server", 8000, "http://127.0.0.1:8000/models"),
    ("image_api", 8002, "http://127.0.0.1:8002/api/v1/images"),
]
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
_opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def is_up(url: str) -> bool:
    try:
        with _opener.open(url, timeout=1) as response:
            return response.status == 200
    except OSError:
        return False


def start_process(command: list[str], log_path: Path, cwd: Path) -> subprocess.Popen:
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUNBUFFERED": "1"}
    with log_path.open("w", encoding="utf-8") as log:
        return subprocess.Popen(command, cwd=cwd, env=env, stdout=log,
                                stderr=subprocess.STDOUT, creationflags=NO_WINDOW)


def stop_process(process: subprocess.Popen) -> None:
    if process.poll() is not None:
        return
    if os.name == "nt":
        # venv 的 python.exe 會再開子行程，要整棵一起結束
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(process.pid)],
                       capture_output=True, creationflags=NO_WINDOW)
    else:
        process.terminate()


def save_download(download, parent) -> None:
    """視窗沒有瀏覽器的下載列，改成跳出「另存新檔」讓使用者選位置。"""
    folder = QStandardPaths.writableLocation(
        QStandardPaths.StandardLocation.DownloadLocation)
    path, _ = QFileDialog.getSaveFileName(
        parent, "下載圖片", str(Path(folder) / download.downloadFileName()),
        "PNG 圖片 (*.png)")
    if not path:
        download.cancel()
        return
    target = Path(path)
    download.setDownloadDirectory(str(target.parent))
    download.setDownloadFileName(target.name)
    download.accept()


def refresh_icon(view) -> None:
    """重送視窗圖示。啟動時電腦忙，Windows 可能抓不到圖示而一直顯示通用圖示。"""
    view.setWindowIcon(QIcon())
    view.setWindowIcon(QIcon(str(ICON_FILE)))


class Launcher:
    def __init__(self, view: QWebEngineView, log_dir: Path):
        self.view = view
        self.log_dir = log_dir
        self.processes: dict[str, subprocess.Popen] = {}
        self.warning = ""
        self.started = time.monotonic()
        self.timer = QTimer(view)
        self.timer.timeout.connect(self.check)

    def start(self) -> None:
        self.show_message("正在啟動服務，請稍候…")
        self.start_ollama()
        # pythonw.exe 沒有輸出，後端一律用 python.exe
        python = Path(sys.executable).with_name("python.exe" if os.name == "nt" else "python")
        for module, port, url in BACKENDS:
            if is_up(url):
                continue  # 已經有人開著，直接沿用
            command = [str(python), "-m", "uvicorn", f"{module}:app",
                       "--host", "127.0.0.1", "--port", str(port)]
            self.processes[module] = start_process(
                command, self.log_dir / f"{module}.log", BACKGROUND)
        self.timer.start(500)

    def start_ollama(self) -> None:
        if is_up(OLLAMA_CHECK):
            return
        ollama = shutil.which("ollama")
        # 剛安裝完 Ollama 時 PATH 可能還沒更新，再找預設安裝位置
        default = Path(os.getenv("LOCALAPPDATA", "")) / "Programs" / "Ollama" / "ollama.exe"
        if ollama is None and default.is_file():
            ollama = str(default)
        if ollama is None:
            self.warning = "找不到 Ollama，提示詞無法翻譯。請安裝 Ollama 後重新啟動。"
            return
        # Ollama 是共用服務，關閉本程式時不結束它
        start_process([ollama, "serve"], self.log_dir / "ollama.log", ROOT)

    def check(self) -> None:
        for module, process in self.processes.items():
            if process.poll() is not None:
                return self.fail(f"{module} 啟動失敗。")
        if all(is_up(url) for _, _, url in BACKENDS):
            self.timer.stop()
            if self.warning:
                self.show_message(self.warning + "（10 秒後仍會開啟介面）")
                QTimer.singleShot(10_000, self.show_ui)
            else:
                self.show_ui()
        elif time.monotonic() - self.started > STARTUP_TIMEOUT:
            self.fail("服務啟動逾時。")

    def show_ui(self) -> None:
        self.view.load(QUrl.fromLocalFile(str(UI_FILE)))

    def fail(self, reason: str) -> None:
        self.timer.stop()
        self.show_message(f"{reason}<br>詳細訊息請看：{html.escape(str(self.log_dir))}")

    def show_message(self, message: str) -> None:
        self.view.setHtml(
            "<meta charset='utf-8'><body style='font-family:sans-serif;display:grid;"
            "place-items:center;height:90vh;background:#faf6f0;color:#5c3319;"
            f"text-align:center'><h3>{message}</h3></body>")

    def stop(self) -> None:
        self.timer.stop()
        for process in self.processes.values():
            stop_process(process)


def main() -> int:
    data_dir = prepare_data_dir()
    log_dir = data_dir / "logs"
    log_dir.mkdir(exist_ok=True)

    if os.name == "nt":
        # 沒有指定的話，工作列會顯示 pythonw.exe 的圖示
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("LocalGenPhoto")

    app = QApplication(sys.argv)
    app.setApplicationName("LocalGenPhoto")
    app.setWindowIcon(QIcon(str(ICON_FILE)))  # 之後開的對話框也沿用

    # 具名的 profile 才會保存 localStorage
    profile = QWebEngineProfile("LocalGenPhoto", app)
    profile.setPersistentStoragePath(str(data_dir / "webview"))
    profile.setCachePath(str(data_dir / "webview" / "cache"))

    view = QWebEngineView()
    profile.downloadRequested.connect(lambda download: save_download(download, view))
    page = QWebEnginePage(profile, view)
    view.setPage(page)
    # 介面是本機 HTML 檔，需允許它呼叫 127.0.0.1 的後端
    page.settings().setAttribute(
        QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
    view.setWindowTitle("LocalGenPhoto")
    # 每次頁面載入完（等待畫面、主介面）都重送一次，稍後再補一次
    view.loadFinished.connect(lambda _ok: (
        refresh_icon(view),
        QTimer.singleShot(3000, view, lambda: refresh_icon(view))))
    view.resize(1400, 900)

    launcher = Launcher(view, log_dir)
    app.aboutToQuit.connect(launcher.stop)
    view.show()
    QTimer.singleShot(0, launcher.start)
    try:
        return app.exec()
    finally:
        launcher.stop()
        # page 必須比 profile 先釋放
        view.setPage(None)
        page.deleteLater()
