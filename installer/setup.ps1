# LocalGenPhoto 第一次使用的準備工作：Python 套件、Ollama、翻譯模型、生圖模型
# 中途失敗可以直接再執行一次，已下載的部分會沿用。
param([switch]$NoPrompt)  # 測試用：不詢問、不停住、結束後不啟動

$ErrorActionPreference = 'Stop'
$app = Split-Path -Parent $PSScriptRoot
$marker = Join-Path $app '.setup-done'
$translateModel = 'qwen3.5:4b'  # 要和 Background/llm_api.py 的 MODEL_NAME 一致

$Host.UI.RawUI.WindowTitle = 'LocalGenPhoto 安裝元件'
try { [Console]::OutputEncoding = [Text.Encoding]::UTF8 } catch {}

function Write-Step($text) { Write-Host "`n=== $text ===" -ForegroundColor Cyan }

function Confirm-Step($question) {
    if ($NoPrompt) { return $true }
    return (Read-Host "$question (Y/N)") -match '^[Yy]'
}

function Assert-Success($what) {
    if ($LASTEXITCODE -ne 0) { throw "$what 失敗 (代碼 $LASTEXITCODE)" }
}

function Find-Ollama {
    $command = Get-Command ollama -ErrorAction SilentlyContinue
    if ($command) { return $command.Source }
    # 剛安裝完時 PATH 還沒更新，直接找預設位置
    $default = Join-Path $env:LOCALAPPDATA 'Programs\Ollama\ollama.exe'
    if (Test-Path $default) { return $default }
    return $null
}

function Test-OllamaRunning {
    try {
        Invoke-WebRequest 'http://127.0.0.1:11434/api/tags' -UseBasicParsing -TimeoutSec 2 | Out-Null
        return $true
    } catch { return $false }
}

try {
    Write-Host 'LocalGenPhoto 第一次使用需要下載元件，共約 25 GB。'
    Write-Host '請保持網路連線，視網速可能需要 30 分鐘到數小時。'

    Write-Step '檢查電腦'
    $gpu = Get-CimInstance Win32_VideoController | Where-Object Name -match 'NVIDIA'
    if ($gpu) {
        Write-Host "顯示卡：$($gpu[0].Name)"
    } else {
        Write-Host '找不到 NVIDIA 顯示卡。本程式需要 NVIDIA 顯示卡 (建議 8 GB 顯示記憶體以上) 才能生圖。' -ForegroundColor Yellow
        if (-not (Confirm-Step '仍要繼續安裝嗎？')) { throw '已取消安裝' }
    }
    $drive = (Get-Item $app).PSDrive
    $free = [math]::Round($drive.Free / 1GB, 1)
    Write-Host "磁碟 $($drive.Name): 剩餘 $free GB"
    if ($free -lt 30) {
        Write-Host '剩餘空間少於 30 GB，下載可能失敗。' -ForegroundColor Yellow
        if (-not (Confirm-Step '仍要繼續嗎？')) { throw '已取消安裝' }
    }
    if (-not (Confirm-Step '開始下載嗎？')) { throw '已取消安裝' }

    Write-Step '1/3 安裝 Python 與套件 (約 5 GB)'
    $env:UV_PYTHON_PREFERENCE = 'only-managed'
    $env:UV_PYTHON_INSTALL_DIR = Join-Path $app 'python'
    & (Join-Path $app 'tools\uv.exe') sync --frozen --no-dev --project $app
    Assert-Success '安裝套件'

    Write-Step "2/3 準備翻譯功能 (Ollama + $translateModel，約 3 GB)"
    $ollama = Find-Ollama
    if (-not $ollama) {
        Write-Host '尚未安裝 Ollama (用來把中文提示詞翻成英文)。'
        if ((Get-Command winget -ErrorAction SilentlyContinue) -and (Confirm-Step '要現在自動安裝 Ollama 嗎？')) {
            winget install --id Ollama.Ollama -e --accept-package-agreements --accept-source-agreements
            $ollama = Find-Ollama
        }
        if (-not $ollama) {
            if (-not $NoPrompt) { Start-Process 'https://ollama.com/download' }
            throw '請先安裝 Ollama，裝好後重新開啟 LocalGenPhoto'
        }
    }
    if (-not (Test-OllamaRunning)) {
        Start-Process $ollama -ArgumentList 'serve' -WindowStyle Hidden
        for ($i = 0; $i -lt 60 -and -not (Test-OllamaRunning); $i++) { Start-Sleep -Seconds 1 }
        if (-not (Test-OllamaRunning)) { throw 'Ollama 沒有啟動成功' }
    }
    & $ollama pull $translateModel
    Assert-Success '下載翻譯模型'

    Write-Step '3/3 下載生圖模型 FLUX.2 klein 4B (約 16 GB)'
    & (Join-Path $app '.venv\Scripts\python.exe') (Join-Path $PSScriptRoot 'download_model.py')
    Assert-Success '下載生圖模型'

    Set-Content -Path $marker -Value (Get-Date -Format s) -Encoding ascii
    Write-Host "`n安裝完成。" -ForegroundColor Green

    if (-not $NoPrompt) {
        Read-Host '按 Enter 啟動 LocalGenPhoto' | Out-Null
        Start-Process (Join-Path $app '.venv\Scripts\pythonw.exe') -ArgumentList '-m', 'LocalGenPhoto' -WorkingDirectory $app
    }
    exit 0
} catch {
    Write-Host "`n$($_.Exception.Message)" -ForegroundColor Red
    Write-Host '下次開啟 LocalGenPhoto 會從中斷的地方繼續。'
    if (-not $NoPrompt) { Read-Host '按 Enter 關閉' | Out-Null }
    exit 1
}
