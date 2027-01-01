; PKG Viewer installer — per-user, file icons, no admin needed.
#define AppVer "1.20.6-pre2"

[Setup]
AppName=PKG Viewer
AppVersion={#AppVer}
AppPublisher=Loopayeh
DefaultDirName={autopf}\PKG Viewer
DefaultGroupName=PKG Viewer
OutputDir=.
OutputBaseFilename=PKGViewer-Setup-{#AppVer}
PrivilegesRequired=lowest
Compression=lzma2/max
SolidCompression=yes
UninstallDisplayName=PKG Viewer
UninstallDisplayIcon={app}\PKGViewer.exe
SetupIconFile=assets\logo.ico
WizardStyle=modern
; Remember the icon choices when Setup is run again (upgrade/repair).
UsePreviousTasks=yes
; Sign the Setup exe and its uninstaller, otherwise Smart App Control blocks the
; installer before the (signed) app is ever copied - and the in-app updater,
; which downloads this Setup, fails silently on those machines.
; Configure a sign tool in Inno Setup (Tools > Configure Sign Tools) named
; "signtool" pointing at signtool.exe with your cert args, then uncomment.
; SignTool=signtool $f
; SignedUninstaller=yes
; SignedUninstallerDir=dist

[InstallDelete]
; Older builds shipped the PS4 worker as a loose orbis_full.py data file.
; Remove any leftovers from previous installs (onedir _internal + legacy root).
Type: files; Name: "{app}\orbis_full.py"
Type: files; Name: "{app}\_internal\orbis_full.py"

[Files]
; onedir layout: no 37 MB self-extract on every launch, so the app opens
; in well under a second on a warm start (the portable single exe stays).
Source: "dist\PKGViewer\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "assets\icons\pkg.ico"; DestDir: "{app}\icons"; Flags: ignoreversion
Source: "assets\icons\exfat.ico"; DestDir: "{app}\icons"; Flags: ignoreversion
Source: "assets\icons\ffpfsc.ico"; DestDir: "{app}\icons"; Flags: ignoreversion
Source: "assets\icons\ffpkg.ico"; DestDir: "{app}\icons"; Flags: ignoreversion
Source: "assets\icons\nsp.ico"; DestDir: "{app}\icons"; Flags: ignoreversion
Source: "assets\icons\xci.ico"; DestDir: "{app}\icons"; Flags: ignoreversion
Source: "assets\icons\iso.ico"; DestDir: "{app}\icons"; Flags: ignoreversion

[Icons]
Name: "{group}\PKG Viewer"; Filename: "{app}\PKGViewer.exe"
Name: "{autodesktop}\PKG Viewer"; Filename: "{app}\PKGViewer.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop icon"; GroupDescription: "Shortcuts:"; Flags: unchecked
; File icons are cosmetic and optional. The tasks gate only the DefaultIcon
; values below; associations and Open With entries always stay registered.
Name: "icon_pkg"; Description: "PKG - PlayStation package (.pkg)"; GroupDescription: "File icons (optional):"
Name: "icon_exfat"; Description: "exFAT - PS5 game image (.exfat)"; GroupDescription: "File icons (optional):"
Name: "icon_ffpfsc"; Description: "FFPFSC - PS5 compressed image (.ffpfsc)"; GroupDescription: "File icons (optional):"
Name: "icon_ffpkg"; Description: "FFPKG - PS5 game image (.ffpkg)"; GroupDescription: "File icons (optional):"
Name: "icon_nsp"; Description: "NSP - Switch package (.nsp)"; GroupDescription: "File icons (optional):"
Name: "icon_xci"; Description: "XCI - Switch game image (.xci)"; GroupDescription: "File icons (optional):"
Name: "icon_iso"; Description: "ISO - all .iso files (Windows still mounts them)"; GroupDescription: "File icons (optional):"; Flags: unchecked

[Registry]
; show in Settings -> Default apps (per-user, no admin)
Root: HKCU; Subkey: "Software\Loopayeh\PKGViewer\Capabilities"; ValueType: string; ValueName: "ApplicationName"; ValueData: "PKG Viewer"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Loopayeh\PKGViewer\Capabilities"; ValueType: string; ValueName: "ApplicationDescription"; ValueData: "View PS2/PS3/PS4/PS5/Switch package contents"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Loopayeh\PKGViewer\Capabilities\FileAssociations"; ValueType: string; ValueName: ".pkg"; ValueData: "Loopayeh.PKGViewer.pkg"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Loopayeh\PKGViewer\Capabilities\FileAssociations"; ValueType: string; ValueName: ".exfat"; ValueData: "Loopayeh.PKGViewer.exfat"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Loopayeh\PKGViewer\Capabilities\FileAssociations"; ValueType: string; ValueName: ".ffpfsc"; ValueData: "Loopayeh.PKGViewer.ffpfsc"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Loopayeh\PKGViewer\Capabilities\FileAssociations"; ValueType: string; ValueName: ".ffpkg"; ValueData: "Loopayeh.PKGViewer.ffpkg"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Loopayeh\PKGViewer\Capabilities\FileAssociations"; ValueType: string; ValueName: ".nsp"; ValueData: "Loopayeh.PKGViewer.nsp"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Loopayeh\PKGViewer\Capabilities\FileAssociations"; ValueType: string; ValueName: ".xci"; ValueData: "Loopayeh.PKGViewer.xci"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Loopayeh\PKGViewer\Capabilities\FileAssociations"; ValueType: string; ValueName: ".iso"; ValueData: "Loopayeh.PKGViewer.iso"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\RegisteredApplications"; ValueType: string; ValueName: "PKG Viewer"; ValueData: "Software\Loopayeh\PKGViewer\Capabilities"; Flags: uninsdeletevalue
; show in Open With menu
Root: HKCU; Subkey: "Software\Classes\.pkg\OpenWithProgids"; ValueType: string; ValueName: "Loopayeh.PKGViewer.pkg"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\.exfat\OpenWithProgids"; ValueType: string; ValueName: "Loopayeh.PKGViewer.exfat"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\.ffpfsc\OpenWithProgids"; ValueType: string; ValueName: "Loopayeh.PKGViewer.ffpfsc"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\.ffpkg\OpenWithProgids"; ValueType: string; ValueName: "Loopayeh.PKGViewer.ffpkg"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\.nsp\OpenWithProgids"; ValueType: string; ValueName: "Loopayeh.PKGViewer.nsp"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\.xci\OpenWithProgids"; ValueType: string; ValueName: "Loopayeh.PKGViewer.xci"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\.iso\OpenWithProgids"; ValueType: string; ValueName: "Loopayeh.PKGViewer.iso"; ValueData: ""; Flags: uninsdeletevalue
; .pkg
Root: HKCU; Subkey: "Software\Classes\.pkg"; ValueType: string; ValueName: ""; ValueData: "Loopayeh.PKGViewer.pkg"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.pkg"; ValueType: string; ValueName: ""; ValueData: "PKG Package"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.pkg\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\icons\pkg.ico,0"; Tasks: icon_pkg
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.pkg\DefaultIcon"; ValueType: none; ValueName: ""; Flags: deletevalue; Tasks: not icon_pkg
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.pkg\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\PKGViewer.exe"" ""%1"""
; .exfat
Root: HKCU; Subkey: "Software\Classes\.exfat"; ValueType: string; ValueName: ""; ValueData: "Loopayeh.PKGViewer.exfat"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.exfat"; ValueType: string; ValueName: ""; ValueData: "exFAT Image"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.exfat\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\icons\exfat.ico,0"; Tasks: icon_exfat
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.exfat\DefaultIcon"; ValueType: none; ValueName: ""; Flags: deletevalue; Tasks: not icon_exfat
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.exfat\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\PKGViewer.exe"" ""%1"""
; .ffpfsc
Root: HKCU; Subkey: "Software\Classes\.ffpfsc"; ValueType: string; ValueName: ""; ValueData: "Loopayeh.PKGViewer.ffpfsc"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.ffpfsc"; ValueType: string; ValueName: ""; ValueData: "FFPFSC Image"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.ffpfsc\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\icons\ffpfsc.ico,0"; Tasks: icon_ffpfsc
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.ffpfsc\DefaultIcon"; ValueType: none; ValueName: ""; Flags: deletevalue; Tasks: not icon_ffpfsc
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.ffpfsc\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\PKGViewer.exe"" ""%1"""
; .ffpkg
Root: HKCU; Subkey: "Software\Classes\.ffpkg"; ValueType: string; ValueName: ""; ValueData: "Loopayeh.PKGViewer.ffpkg"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.ffpkg"; ValueType: string; ValueName: ""; ValueData: "FFPKG Image"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.ffpkg\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\icons\ffpkg.ico,0"; Tasks: icon_ffpkg
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.ffpkg\DefaultIcon"; ValueType: none; ValueName: ""; Flags: deletevalue; Tasks: not icon_ffpkg
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.ffpkg\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\PKGViewer.exe"" ""%1"""
; .nsp
Root: HKCU; Subkey: "Software\Classes\.nsp"; ValueType: string; ValueName: ""; ValueData: "Loopayeh.PKGViewer.nsp"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.nsp"; ValueType: string; ValueName: ""; ValueData: "Switch NSP Package"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.nsp\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\icons\nsp.ico,0"; Tasks: icon_nsp
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.nsp\DefaultIcon"; ValueType: none; ValueName: ""; Flags: deletevalue; Tasks: not icon_nsp
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.nsp\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\PKGViewer.exe"" ""%1"""
; .xci
Root: HKCU; Subkey: "Software\Classes\.xci"; ValueType: string; ValueName: ""; ValueData: "Loopayeh.PKGViewer.xci"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.xci"; ValueType: string; ValueName: ""; ValueData: "Switch XCI Image"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.xci\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\icons\xci.ico,0"; Tasks: icon_xci
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.xci\DefaultIcon"; ValueType: none; ValueName: ""; Flags: deletevalue; Tasks: not icon_xci
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.xci\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\PKGViewer.exe"" ""%1"""
; .iso
; Windows treats .iso as a protected/system type: changing the ProgID
; is ignored, but an extension-level DefaultIcon is honoured. Keep the
; Windows mount handler and only give ISO files the PKG Viewer icon.
; The extension-level value is deliberately NOT uninsdeletevalue: another
; app may have replaced it, and the uninstaller must not delete their icon.
; [Code] below removes it only while it still points at our iso.ico.
Root: HKCU; Subkey: "Software\Classes\.iso\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\icons\iso.ico,0"; Tasks: icon_iso
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.iso"; ValueType: string; ValueName: ""; ValueData: "ISO Disc Image"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.iso\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\icons\iso.ico,0"; Tasks: icon_iso
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.iso\DefaultIcon"; ValueType: none; ValueName: ""; Flags: deletevalue; Tasks: not icon_iso
Root: HKCU; Subkey: "Software\Classes\Loopayeh.PKGViewer.iso\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\PKGViewer.exe"" ""%1"""

[Code]
var
  KeepIsoIcon: Boolean;

procedure SHChangeNotify(wEventID: Integer; uFlags: Cardinal; dwItem1, dwItem2: Cardinal);
  external 'SHChangeNotify@shell32.dll stdcall';

function ValueIsOurs(const Value, IconPath: String): Boolean;
begin
  Result := CompareText(Copy(Value, 1, Length(IconPath)), IconPath) = 0;
end;

procedure RemoveIsoIconIfOurs;
var
  Value: String;
begin
  // .iso\DefaultIcon is shared with other apps, so only delete it while it
  // still points at our own icon. Never wipe another app's ISO icon.
  if RegQueryStringValue(HKCU, 'Software\Classes\.iso\DefaultIcon', '',
                         Value) then
    if ValueIsOurs(Value, ExpandConstant('{app}\icons\iso.ico')) then
      RegDeleteKeyIncludingSubkeys(HKCU, 'Software\Classes\.iso\DefaultIcon');
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usUninstall then
    RemoveIsoIconIfOurs;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  ResultCode: Integer;
begin
  if CurStep = ssInstall then
  begin
    KeepIsoIcon := WizardIsTaskSelected('icon_iso');
    // auto-close running app so files are not locked (silent, no prompt)
    try
      Exec('taskkill.exe', '/F /IM PKGViewer.exe', '', SW_HIDE,
           ewWaitUntilTerminated, ResultCode);
    except
    end;
  end;
  if CurStep = ssPostInstall then
  begin
    // an existing ISO icon is removed on upgrade only when the user turned
    // the ISO icon off in this run
    if not KeepIsoIcon then
      RemoveIsoIconIfOurs;
    // refresh explorer icon cache so new icons show immediately
    try
      SHChangeNotify($08000000, 0, 0, 0);
    except
    end;
  end;
end;

[UninstallDelete]
Type: filesandordirs; Name: "{app}\icons"

[Run]
Filename: "{app}\PKGViewer.exe"; Parameters: "--first-install"; Description: "Launch PKG Viewer"; Flags: nowait postinstall skipifsilent
