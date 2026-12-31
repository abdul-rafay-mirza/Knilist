; Build with: ISCC /DAppVersion=0.1.8 /DSourceDir=... /DOutputName=... knilist.iss
; Relative paths are resolved from the folder this script is in (windows/).

[Setup]
; Never change AppId, or upgrades will install as a separate app.
AppId={{7B3E2A94-5C1D-4F6A-9E28-D04B7A1C8F35}
AppName=Knilist
AppVersion={#AppVersion}
AppPublisher=Abdul Rafay Mirza
DefaultDirName={autopf}\Knilist
DefaultGroupName=Knilist
DisableDirPage=no
DisableProgramGroupPage=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\build-win\dist
OutputBaseFilename={#OutputName}
UninstallDisplayIcon={app}\Knilist.exe
SetupIconFile=knilist.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[InstallDelete]
; Clear old libraries when upgrading
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Knilist"; Filename: "{app}\Knilist.exe"
Name: "{autodesktop}\Knilist"; Filename: "{app}\Knilist.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\Knilist.exe"; Description: "{cm:LaunchProgram,Knilist}"; Flags: nowait postinstall skipifsilent
