#define MyAppName "CCMS — Coaching Center"
#define MyAppVersion "5.0.0"
#define MyAppPublisher "Satu Kumar Bala"
#define MyAppExeName "CCMS.exe"

[Setup]
AppId={{7B29A2CB-1D36-4A65-9C1E-8A7E4C8A9D31}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={localappdata}\Programs\CCMS
DefaultGroupName={#MyAppName}
OutputDir=installer_output
OutputBaseFilename=CCMS_Setup
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=lowest
UninstallDisplayIcon={app}\ccms_logo.ico
SetupLogging=yes
CloseApplications=yes
RestartApplications=no

[Tasks]
Name: "desktopicon"; Description: "ডেস্কটপে শর্টকাট তৈরি করুন"; GroupDescription: "অতিরিক্ত অপশন:"; Flags: unchecked

[Files]
Source: "dist\CCMS\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "assets\ccms_logo.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "অ্যাপ চালু করুন"; Flags: postinstall nowait skipifsilent
