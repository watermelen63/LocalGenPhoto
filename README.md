# LocalGenPhoto

<img src="LocalGenPhoto_icon/icon_128.png" alt="LocalGenPhoto 圖示" width="96">

在自己電腦上執行的 AI 生圖程式。輸入中文提示詞，程式會用本機的語言模型翻成英文，再用本機的顯示卡生成圖片。提示詞和圖片都不會上傳到雲端（第一次安裝元件時需要網路）。

## 功能

- 中文提示詞，自動翻譯成英文
- 風格：寫實攝影、插畫、動漫、3D、水彩、像素藝術
- 比例 1:1 / 3:4 / 4:3 / 16:9，解析度（長邊）512 / 768 / 1024，一次 1～4 張
- 可上傳一張參考圖片（10 MB 以內），讓角色外觀跟著參考圖
- 圖庫：搜尋、放大檢視、下載、刪除、全部刪除
- 在圖片上按右鍵可放大、下載、刪除

## 系統需求

| 項目 | 需求 |
|---|---|
| 作業系統 | Windows 64 位元 |
| 顯示卡 | NVIDIA，建議 8 GB 顯示記憶體以上 |
| 記憶體 | 建議 16 GB 以上 |
| 磁碟空間 | 約 30 GB |
| 網路 | 第一次安裝元件時需要（下載約 25 GB） |

開發與測試環境為 Windows 11、RTX 5060 Laptop（8 GB）、約 16 GB 記憶體。

## 安裝

1. 下載 [LocalGenPhoto-Setup.exe](https://github.com/watermelen63/LocalGenPhoto/releases/latest/download/LocalGenPhoto-Setup.exe)（其他版本見 [Releases](https://github.com/watermelen63/LocalGenPhoto/releases)；自行打包見[下方](#打包安裝檔)）。
2. 執行安裝檔，不需要系統管理員權限。
3. 第一次開啟時會跳出下載視窗，依序安裝：
   - Python 與套件
   - [Ollama](https://ollama.com/) 與翻譯模型 `qwen3.5:4b`（沒有安裝 Ollama 會詢問是否代為安裝）
   - 生圖模型 [FLUX.2 klein 4B](https://huggingface.co/black-forest-labs/FLUX.2-klein-4B)（不需要帳號或金鑰）
4. 完成後從開始功能表或桌面圖示開啟。

下載中斷的話，重新開啟程式會從中斷處繼續。

安裝檔沒有數位簽章，Windows 可能顯示「Windows 已保護您的電腦」，按「其他資訊 → 仍要執行」即可。

## 使用方式

1. 在左側輸入提示詞，選擇風格、比例、解析度與張數。
2. 需要的話上傳參考圖片。
3. 按「生成圖片」。第一張要先載入模型，會明顯比較慢。

生成期間設定欄位會鎖住，仍可瀏覽圖庫；多張圖片會在全部完成後一起顯示。

使用提示：

- 有放參考圖片時，即使提示詞沒有提到角色，角色也可能出現在畫面中；不需要時請先移除。
- 沒有參考圖片時，模型通常認不出特定角色的名字。
- 程式內封鎖了一般右鍵選單，貼上文字請用 <kbd>Ctrl</kbd>+<kbd>V</kbd>。
- 刪除圖片是永久刪除，無法復原。

## 資料存放位置

| 內容 | 位置 |
|---|---|
| 生成的圖片 | `%LOCALAPPDATA%\LocalGenPhoto\photo` |
| 上傳的參考圖片 | `%LOCALAPPDATA%\LocalGenPhoto\uploads` |
| 紀錄（SQLite） | `%LOCALAPPDATA%\LocalGenPhoto\localgenphoto.db` |
| 記錄檔（除錯用） | `%LOCALAPPDATA%\LocalGenPhoto\logs` |
| 生圖模型 | Hugging Face 快取（預設 `%USERPROFILE%\.cache\huggingface`） |

解除安裝會移除程式、Python 與套件；圖片、紀錄、下載的模型和 Ollama 會保留。

## 開發

需要先安裝 [uv](https://docs.astral.sh/uv/) 和 [Ollama](https://ollama.com/)。

```powershell
git clone https://github.com/watermelen63/LocalGenPhoto.git
cd LocalGenPhoto
uv sync
ollama pull qwen3.5:4b
uv run LocalGenPhoto
```

也可以在 `uv sync` 之後直接雙擊 `LocalGenPhoto.bat`。生圖模型會在第一次生圖時自動下載。

### 架構

```
介面 (UI/LocalGenPhoto_UI.html，顯示在 PySide6 視窗中)
 ├─► image_api.py  :8002  翻譯、生圖流程、圖片管理
 │      ├─► Ollama :11434      提示詞翻譯
 │      └─► server.py :8000    呼叫模型生圖
 └─► server.py     :8000  儲存創作紀錄
```

啟動程式會自動開啟這些服務，關閉視窗時結束它啟動的後端（Ollama 保持執行）。

### 專案結構

```
Background/           後端
  server.py           生圖引擎（diffusers）與創作紀錄 API
  image_api.py        生圖與圖片 API
  llm_api.py          提示詞整理與翻譯（Ollama）
  database.py         SQLite 存取
  paths.py            使用者資料位置
UI/                   前端介面（單一 HTML 檔）
src/LocalGenPhoto/    桌面啟動程式
installer/            Windows 安裝檔的打包腳本
LocalGenPhoto_icon/   程式圖示
docs/API_CONTRACT.md  API 規格
schemas/              API 的 JSON Schema
```

### 主要 API

`image_api.py`（`http://127.0.0.1:8002`）

| 方法與路徑 | 用途 |
|---|---|
| `POST /api/v1/image-generation` | 生圖 |
| `POST /api/v1/assets` | 上傳參考圖片（body 直接放圖片內容） |
| `GET /api/v1/images` | 列出圖片紀錄 |
| `GET /api/v1/images/{image_id}` | 取得圖片 |
| `DELETE /api/v1/images/{image_id}` | 刪除圖片與紀錄 |

`server.py`（`http://127.0.0.1:8000`）

| 方法與路徑 | 用途 |
|---|---|
| `POST /generate` | 直接呼叫模型生圖 |
| `GET /progress` | 目前生圖進度 |
| `GET /models` | 可用模型 |
| `POST /unload` | 卸載模型、釋放顯示記憶體 |
| `GET` / `PUT /sessions` | 讀寫創作紀錄 |
| `GET /history` | 生圖歷史 |

完整格式見 [docs/API_CONTRACT.md](docs/API_CONTRACT.md)；上傳與刪除圖片的 API 尚未寫入該文件。

### 可用環境變數

| 變數 | 用途 |
|---|---|
| `LOCALGENPHOTO_DATA_DIR` | 改變使用者資料位置（測試時很方便） |
| `LOCALGENPHOTO_DB` | 指定資料庫檔案 |
| `HF_HOME` | 改變模型下載位置 |

## 打包安裝檔

需要 [Inno Setup 6](https://jrsoftware.org/isinfo.php)（`winget install JRSoftware.InnoSetup`）和 uv。

```powershell
powershell -ExecutionPolicy Bypass -File installer\build.ps1
```

產出在 `dist\LocalGenPhoto-Setup.exe`。安裝檔只包含程式本身，不包含模型、套件、金鑰或個人資料。

發布前注意：安裝流程尚未在全新的電腦上完整驗證。
