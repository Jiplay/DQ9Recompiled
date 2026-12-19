; Windows installer for Starflight (Inno Setup 6). The release workflow
; builds it after `build.py --package`, from the files that put in pkg/:
;
;   iscc /DAppVersion=0.1.0 /DNumVersion=0.1.0 /DSourceDir=<repo>\pkg
;        /O<out dir> /F<name> scripts\windows-installer.iss
;
; Per user, no admin rights: the self-updater has to replace the files it
; installs, and the game writes logs\ next to the exe. Saves live in
; Documents\DQ9Extended (the project's name before Starflight), which the uninstaller leaves alone.

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif
#ifndef NumVersion
  #define NumVersion "0.0.0"
#endif
#ifndef SourceDir
  #define SourceDir "..\pkg"
#endif

[Setup]
; Never change AppId: Windows matches upgrades and the uninstaller by it.
AppId={{78F5781C-9FEA-45D3-A897-B4064E781B95}
AppName=Starflight
AppVersion={#AppVersion}
AppVerName=Starflight {#AppVersion}
VersionInfoVersion={#NumVersion}
AppPublisher=Jiplay
AppPublisherURL=https://github.com/Jiplay/Starflight
AppSupportURL=https://github.com/Jiplay/Starflight/issues
DefaultDirName={userpf}\DQ9Extended
DefaultGroupName=Starflight
; Not the group of an install from before the new name.
UsePreviousGroup=no
DisableProgramGroupPage=yes
DisableReadyPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
UninstallDisplayIcon={app}\DQ9Extended.exe
UninstallDisplayName=Starflight
WizardStyle=modern
Compression=lzma2/max
SolidCompression=yes
; The game must not run while its files are replaced.
CloseApplications=yes

[Languages]
Name: "fr"; MessagesFile: "compiler:Languages\French.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "{#SourceDir}\DQ9Extended.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#SourceDir}\recomplauncher.json"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#SourceDir}\JOUER.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#SourceDir}\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#SourceDir}\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#SourceDir}\LICENSE-GPL"; DestDir: "{app}"; Flags: ignoreversion

; The shortcuts under the old name (v0.1.x).
[InstallDelete]
Type: files; Name: "{userprograms}\DQ9 Extended\*.lnk"
Type: dirifempty; Name: "{userprograms}\DQ9 Extended"
Type: files; Name: "{userdesktop}\DQ9 Extended.lnk"

; A .nds dropped on a shortcut reaches the game as its argument, as on the exe.
[Icons]
Name: "{group}\Starflight"; Filename: "{app}\DQ9Extended.exe"
Name: "{group}\{cm:UninstallProgram,Starflight}"; Filename: "{uninstallexe}"
Name: "{userdesktop}\Starflight"; Filename: "{app}\DQ9Extended.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\DQ9Extended.exe"; Description: "{cm:LaunchProgram,Starflight}"; Flags: nowait postinstall skipifsilent

; Only what the game writes next to the exe. Never {app} as a whole: with a
; portable.txt there, the saves are in {app} too.
[UninstallDelete]
Type: filesandordirs; Name: "{app}\logs"
