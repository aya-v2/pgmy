; Inno Setup Script for PGMY (PostgreSQL to MySQL Converter)
; Download Inno Setup from: https://jrsoftware.org/isinfo.php

#define MyAppName "PGMY"
#define MyAppFullName "PGMY - PostgreSQL to MySQL Converter"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "PGMY Team"
#define MyAppURL "https://github.com/aya-v2/pgmy"
#define MyAppExeName "pgmy.exe"

[Setup]
AppId={{E8F5D1A2-4B3C-4E7F-9A0B-1C2D3E4F5A6B}
AppName={#MyAppFullName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
DefaultDirName={autopf}\{#MyAppName}
DisableProgramGroupPage=yes
DisableWelcomePage=no
LicenseFile=LICENSE
PrivilegesRequired=lowest
OutputDir=dist_installer
OutputBaseFilename=PGMY_Setup_v1.0.0
SetupIconFile=img\icon.ico
WizardImageFile=img\setup.png
WizardSmallImageFile=img\icon.png
WizardImageStretch=yes
Compression=lzma
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "img\icon.ico"; DestDir: "{app}\img"; Flags: ignoreversion
Source: "img\icon.png"; DestDir: "{app}\img"; Flags: ignoreversion
Source: "img\icon.svg"; DestDir: "{app}\img"; Flags: ignoreversion
Source: "img\setup.png"; DestDir: "{app}\img"; Flags: ignoreversion
Source: "README.md"; DestDir: "{app}"; Flags: isreadme

[Icons]
Name: "{autoprograms}\{#MyAppFullName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\img\icon.ico"
Name: "{autodesktop}\{#MyAppFullName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\img\icon.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppFullName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent
