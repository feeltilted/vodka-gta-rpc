; VODKA GTA RPC – Inno Setup 6 Installer Script (RU + EN)
; Installs without Admin rights into %LocalAppData%\Programs\VODKA GTA RPC (like Telegram / Discord)
; Supports silent OTA auto-updates via GitHub Releases.

#define MyAppName "VODKA GTA RPC"
#define MyAppVersion "3.1.3"
#define MyAppPublisher "feeltilted"
#define MyAppURL "https://github.com/feeltilted/vodka-gta-rpc"
#define MyAppExeName "VODKA_GTA_RPC.exe"

[Setup]
AppId={{8F6E2A41-9D3C-4B7E-A512-91C0B7A4E300}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
DefaultDirName={localappdata}\Programs\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=release
OutputBaseFilename=VODKA_GTA_RPC_Setup_v{#MyAppVersion}
SetupIconFile=icon.ico
UninstallDisplayName={#MyAppName}
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
ShowLanguageDialog=yes
CloseApplications=yes
RestartApplications=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
russian.TaskDesktop=Создать ярлык на рабочем столе
english.TaskDesktop=Create a desktop shortcut
russian.TaskAutostart=Запускать вместе с Windows
english.TaskAutostart=Start automatically with Windows
russian.TaskPresentMon=Установить счётчик FPS и 1% Low (Intel PresentMon)
english.TaskPresentMon=Install FPS & 1% Low counter (Intel PresentMon)
russian.LaunchAfter=Запустить {#MyAppName}
english.LaunchAfter=Launch {#MyAppName}
russian.DownloadingPM=Загрузка официального Intel PresentMon...
english.DownloadingPM=Downloading official Intel PresentMon...

[Tasks]
Name: "desktopicon"; Description: "{cm:TaskDesktop}"; GroupDescription: "{cm:AdditionalIcons}"
Name: "autostart"; Description: "{cm:TaskAutostart}"; Flags: unchecked
Name: "presentmon"; Description: "{cm:TaskPresentMon}"; Flags: unchecked

[Files]
Source: "dist\VODKA_GTA_RPC\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "VodkaGTA6RPC"; ValueData: """{app}\{#MyAppExeName}"""; Flags: uninsdeletevalue; Tasks: autostart

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchAfter}"; Flags: nowait postinstall skipifsilent
Filename: "{app}\{#MyAppExeName}"; Flags: nowait skipifnotsilent

[Code]
var
  DownloadPage: TDownloadWizardPage;

procedure InitializeWizard;
begin
  DownloadPage := CreateDownloadPage(SetupMessage(msgWizardPreparing), CustomMessage('DownloadingPM'), nil);
end;

function NextButtonClick(CurPageID: Integer): Boolean;
begin
  Result := True;
  if (CurPageID = wpReady) and WizardIsTaskSelected('presentmon') then
  begin
    DownloadPage.Clear;
    DownloadPage.Add('https://github.com/GameTechDev/PresentMon/releases/download/v2.6.0/PresentMon-2.6.0-x64.exe', 'PresentMon.exe', '');
    DownloadPage.Show;
    try
      try
        DownloadPage.Download;
      except
        { If offline or GitHub unavailable, app can still download PresentMon later }
      end;
    finally
      DownloadPage.Hide;
    end;
  end;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  DataDir, CfgPath, LangCode, FpsFlag, JsonText, SrcPM: String;
begin
  if CurStep = ssPostInstall then
  begin
    DataDir := ExpandConstant('{userappdata}\VODKA GTA RPC');
    ForceDirectories(DataDir);

    if WizardIsTaskSelected('presentmon') then
    begin
      SrcPM := ExpandConstant('{tmp}\PresentMon.exe');
      if FileExists(SrcPM) then
        FileCopy(SrcPM, DataDir + '\PresentMon.exe', False);
    end;

    CfgPath := DataDir + '\config.json';
    if not FileExists(CfgPath) then
    begin
      if ActiveLanguage = 'english' then
        LangCode := 'en'
      else
        LangCode := 'ru';

      if WizardIsTaskSelected('presentmon') then
        FpsFlag := 'true'
      else
        FpsFlag := 'false';

      JsonText := '{' + #13#10 +
        '  "lang": "' + LangCode + '",' + #13#10 +
        '  "fps_monitor_enabled": ' + FpsFlag + #13#10 +
        '}' + #13#10;
      SaveStringToFile(CfgPath, JsonText, False);
    end;
  end;
end;
