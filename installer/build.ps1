# 產生 dist\LocalGenPhoto-Setup.exe
# 需要：Inno Setup 6 (winget install JRSoftware.InnoSetup) 和 uv
$ErrorActionPreference = 'Stop'
$iscc = Get-ChildItem "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe", "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe", "$env:ProgramFiles\Inno Setup 6\ISCC.exe" -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $iscc) { throw '找不到 Inno Setup 6' }
$uv = (Get-Command uv).Source
& $iscc.FullName "/DUvPath=$uv" (Join-Path $PSScriptRoot 'LocalGenPhoto.iss')
if ($LASTEXITCODE -ne 0) { throw '打包失敗' }
