; LocalGenPhoto 安裝檔（Inno Setup 6）。請用 build.ps1 編譯，不要直接開這個檔。
; 安裝檔只放程式本身；Python 套件與模型在第一次開啟時由 setup.ps1 下載。

#define AppName "LocalGenPhoto"
#define AppVersion "0.1.1"
#ifndef UvPath
  #error 請用 build.ps1 編譯（需要指定 UvPath）
#endif

[Setup]
AppId={{7C1B6E2A-9D4F-4E0B-B3A5-2F8C61D0A94E}
AppName={#AppName}
AppVersion={#AppVersion}
; 裝在使用者資料夾：不需要系統管理員權限，之後才能在裡面建立 .venv
DefaultDirName={localappdata}\Programs\{#AppName}
PrivilegesRequired=lowest
; Inno Setup 6.7 預設開啟的 RedirectionGuard 會傳給安裝完成後啟動的下載腳本，
; 讓 uv 無法使用自己建立的資料夾連結（os error 448）。本安裝檔不提權，關閉即可。
RedirectionGuard=no
DisableProgramGroupPage=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
SetupIconFile=..\LocalGenPhoto_icon\icon.ico
UninstallDisplayIcon={app}\LocalGenPhoto_icon\icon.ico
OutputDir=..\dist
OutputBaseFilename=LocalGenPhoto-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "cht"; MessagesFile: "ChineseTraditional.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

; 只列出需要的檔案：.env（金鑰）、data\（個人紀錄）、.venv 都不會被打包
[Files]
Source: "..\Background\*.py"; DestDir: "{app}\Background"; Flags: ignoreversion
Source: "..\UI\*.html"; DestDir: "{app}\UI"; Flags: ignoreversion
Source: "..\src\LocalGenPhoto\*.py"; DestDir: "{app}\src\LocalGenPhoto"; Flags: ignoreversion
Source: "..\LocalGenPhoto_icon\icon.ico"; DestDir: "{app}\LocalGenPhoto_icon"; Flags: ignoreversion
Source: "..\pyproject.toml"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\uv.lock"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\.python-version"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "setup.ps1"; DestDir: "{app}\setup"; Flags: ignoreversion
Source: "download_model.py"; DestDir: "{app}\setup"; Flags: ignoreversion
Source: "LocalGenPhoto.cmd"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#UvPath}"; DestDir: "{app}\tools"; DestName: "uv.exe"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\LocalGenPhoto.cmd"; WorkingDir: "{app}"; IconFilename: "{app}\LocalGenPhoto_icon\icon.ico"; AppUserModelID: "{#AppName}"; Flags: runminimized
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\LocalGenPhoto.cmd"; WorkingDir: "{app}"; IconFilename: "{app}\LocalGenPhoto_icon\icon.ico"; AppUserModelID: "{#AppName}"; Flags: runminimized; Tasks: desktopicon

[Run]
Filename: "{app}\LocalGenPhoto.cmd"; WorkingDir: "{app}"; Description: "立即啟動（第一次會下載約 25 GB 元件）"; Flags: postinstall nowait shellexec skipifsilent runminimized

; 更新版本時重新檢查一次套件
[InstallDelete]
Type: files; Name: "{app}\.setup-done"

; 解除安裝時清掉安裝後才產生的東西（生成的圖片和下載的模型會保留）
[UninstallDelete]
Type: filesandordirs; Name: "{app}\.venv"
Type: filesandordirs; Name: "{app}\python"
Type: filesandordirs; Name: "{app}\Background\__pycache__"
Type: filesandordirs; Name: "{app}\src"
Type: files; Name: "{app}\.setup-done"
Type: dirifempty; Name: "{app}"
