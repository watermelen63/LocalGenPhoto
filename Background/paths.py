"""
使用者資料的存放位置。

預設：%LOCALAPPDATA%\\LocalGenPhoto（安裝目錄通常不能寫入）
可用環境變數 LOCALGENPHOTO_DATA_DIR 指定其他位置。

第一次使用時，會把舊的專案 data/ 資料夾裡的資料庫與圖片複製過來（原檔保留）。
"""

import os
import shutil
import sqlite3
import uuid
from pathlib import Path

LEGACY_DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _default_data_dir() -> Path:
    base = os.getenv("LOCALAPPDATA") or str(Path.home() / ".local" / "share")
    return Path(base) / "LocalGenPhoto"


DATA_DIR = Path(os.getenv("LOCALGENPHOTO_DATA_DIR") or _default_data_dir())
_MARKER = DATA_DIR / ".migrated"


def _copy_if_missing(source: Path, target: Path) -> None:
    if target.exists():
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_name(f"{target.name}.{uuid.uuid4().hex}.tmp")
    shutil.copy2(source, temp)
    os.replace(temp, target)


def _copy_database(source: Path, target: Path) -> None:
    """用 SQLite 的備份功能複製，才會包含還在 -wal 檔裡的資料。"""
    if target.exists():
        return
    temp = target.with_name(f"{target.name}.{uuid.uuid4().hex}.tmp")
    src, dst = sqlite3.connect(source), sqlite3.connect(temp)
    try:
        src.backup(dst)
    finally:
        src.close()
        dst.close()
    try:
        os.rename(temp, target)  # Windows 上目標已存在會失敗，不會蓋掉
    except OSError:
        temp.unlink(missing_ok=True)


def prepare_data_dir() -> Path:
    """建立資料夾，並搬移一次舊資料。兩個後端行程同時呼叫也安全。"""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if _MARKER.exists() or DATA_DIR.resolve() == LEGACY_DATA_DIR.resolve():
        return DATA_DIR

    database = LEGACY_DATA_DIR / "localgenphoto.db"
    if database.is_file():
        _copy_database(database, DATA_DIR / "localgenphoto.db")
    for folder in ("photo", "uploads"):
        for source in (LEGACY_DATA_DIR / folder).glob("*.png"):
            _copy_if_missing(source, DATA_DIR / folder / source.name)

    _MARKER.touch()
    return DATA_DIR
