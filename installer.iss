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
; Older builds also copied tkinterdnd2's Python sources into _internal as
; data; the hardened build bundles them inside the PYZ only. Clean them up.
Type: files; Name: "{app}\_internal\tkinterdnd2\*.py"
Type: files; Name: "{app}\_internal\tkinterdnd2\*.pyc"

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
Source: "assets\icons\elf.ico"; DestDir: "{app}\icons"; Flags: ignoreversion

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
Name: "icon_iso"; Description: "ISO - all .iso files (Windows still mounts them)"; GroupDescription: "File icons (optional):"
; .elf is also claimed by PayloadSync when installed. Our fallback handler
; and icon are registered in [Code] only while PayloadSync is not in charge.
Name: "icon_elf"; Description: "ELF - PS5 payload (.elf)"; GroupDescription: "File icons (optional):"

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
const
  ElfProgId = 'Loopayeh.PKGViewer.elf';
  PayloadSyncProgId = 'Loopayeh.PayloadSync.elf';
  ElfExtKey = 'Software\Classes\.elf';
  ElfProgIdKey = 'Software\Classes\Loopayeh.PKGViewer.elf';
  ElfBackupKey = 'Software\Loopayeh\PKGViewer\ElfBackup';
  PayloadSyncBackupKey = 'Software\Loopayeh\PayloadSync\ElfBackup';

var
  KeepIsoIcon: Boolean;
  KeepElfIcon: Boolean;

procedure SHChangeNotify(wEventID: Integer; uFlags: Cardinal; dwItem1, dwItem2: Cardinal);
  external 'SHChangeNotify@shell32.dll stdcall';

function ValueIsOurs(const Value, IconPath: String): Boolean;
begin
  Result := CompareText(Copy(Value, 1, Length(IconPath)), IconPath) = 0;
end;

function ElfIconPath: String;
begin
  Result := ExpandConstant('{app}\icons\elf.ico');
end;

function PayloadSyncIconPath: String;
begin
  Result := ExpandConstant('{localappdata}\Loopayeh\PayloadSync\icons\elf.ico');
end;

function ElfCommand: String;
begin
  Result := '"' + ExpandConstant('{app}\PKGViewer.exe') + '" --elf-prompt "%1"';
end;

function IconValuePath(const Value: String): String;
var
  S: String;
  P: Integer;
begin
  S := Trim(Value);
  if (Length(S) > 0) and (S[1] = '"') then
  begin
    S := Copy(S, 2, Length(S) - 1);
    P := Pos('"', S);
    if P > 0 then
      S := Copy(S, 1, P - 1);
  end
  else
  begin
    P := Pos(',', S);
    if P > 0 then
      S := Copy(S, 1, P - 1);
    S := Trim(S);
  end;
  Result := Trim(S);
end;

function ValuePointsTo(const Value, Path: String): Boolean;
begin
  Result := CompareText(IconValuePath(Value), Path) = 0;
end;

function IsPayloadSyncIcon(const Value: String): Boolean;
var
  P, Suffix: String;
begin
  P := IconValuePath(Value);
  if P = '' then
  begin
    Result := False;
    exit;
  end;
  if CompareText(P, PayloadSyncIconPath) = 0 then
  begin
    Result := True;
    exit;
  end;
  Suffix := '\loopayeh\payloadsync\icons\elf.ico';
  Result := (Length(P) >= Length(Suffix)) and
            (CompareText(Copy(P, Length(P) - Length(Suffix) + 1,
                              Length(Suffix)), Suffix) = 0);
end;

function PayloadSyncOwnsElf: Boolean;
var
  V: String;
begin
  Result := False;
  if RegQueryStringValue(HKCU, ElfExtKey, '', V) and
     (CompareText(Trim(V), PayloadSyncProgId) = 0) then
  begin
    Result := True;
    exit;
  end;
  if RegQueryStringValue(HKCU, ElfExtKey + '\DefaultIcon', '', V) and
     IsPayloadSyncIcon(V) then
    Result := True;
end;

procedure WriteElfProgId;
var
  IconVal: String;
begin
  IconVal := ElfIconPath + ',0';
  RegWriteStringValue(HKCU, ElfProgIdKey, '',
                      'PS5 ELF Payload (PayloadSync)');
  RegWriteStringValue(HKCU, ElfProgIdKey + '\DefaultIcon', '', IconVal);
  RegWriteStringValue(HKCU, ElfProgIdKey + '\shell\open\command', '',
                      ElfCommand);
end;

procedure BackupElfAssocOnce;
var
  OldExt, OldIcon, Had: String;
begin
  // Remember the previous .elf handler/icon once; upgrades and reinstalls
  // keep the first backup untouched (this is PKG Viewer's own backup key).
  if RegQueryStringValue(HKCU, ElfBackupKey, 'ExtDefaultHad', Had) then
    exit;
  if RegQueryStringValue(HKCU, ElfExtKey, '', OldExt) and (OldExt <> '') and
     (CompareText(Trim(OldExt), ElfProgId) <> 0) and
     (CompareText(Trim(OldExt), PayloadSyncProgId) <> 0) then
  begin
    RegWriteStringValue(HKCU, ElfBackupKey, 'ExtDefaultHad', '1');
    RegWriteStringValue(HKCU, ElfBackupKey, 'ExtDefault', OldExt);
  end
  else
    RegWriteStringValue(HKCU, ElfBackupKey, 'ExtDefaultHad', '0');
  if RegQueryStringValue(HKCU, ElfExtKey + '\DefaultIcon', '', OldIcon) and
     (OldIcon <> '') and
     (not ValuePointsTo(OldIcon, ElfIconPath)) and
     (not IsPayloadSyncIcon(OldIcon)) then
  begin
    RegWriteStringValue(HKCU, ElfBackupKey, 'IconHad', '1');
    RegWriteStringValue(HKCU, ElfBackupKey, 'IconValue', OldIcon);
  end
  else
    RegWriteStringValue(HKCU, ElfBackupKey, 'IconHad', '0');
end;

procedure ApplyElfIconValue;
var
  CurIcon: String;
begin
  if KeepElfIcon then
    RegWriteStringValue(HKCU, ElfExtKey + '\DefaultIcon', '',
                        ElfIconPath + ',0')
  else
  begin
    // ELF icon task off: remove only an extension-level icon that is ours;
    // never wipe another app's icon. The ProgID icon still applies.
    if RegQueryStringValue(HKCU, ElfExtKey + '\DefaultIcon', '', CurIcon) and
       ValuePointsTo(CurIcon, ElfIconPath) then
      RegDeleteValue(HKCU, ElfExtKey + '\DefaultIcon', '');
  end;
end;

procedure ApplyElfIntegration;
var
  CurExt, Had: String;
  Ours: Boolean;
begin
  // PayloadSync is installed and owns .elf: never touch .elf, its DefaultIcon
  // or any PayloadSync key. It stays in charge of .elf files.
  if PayloadSyncOwnsElf then
    exit;
  Ours := RegQueryStringValue(HKCU, ElfExtKey, '', CurExt) and
          (CompareText(Trim(CurExt), ElfProgId) = 0);
  if Ours then
  begin
    // Already our fallback handler: refresh our ProgID/icon values and keep
    // the original backup untouched (create an empty one for first installs).
    if not RegQueryStringValue(HKCU, ElfBackupKey, 'ExtDefaultHad', Had) then
      BackupElfAssocOnce;
    WriteElfProgId;
    RegWriteStringValue(HKCU, ElfExtKey + '\OpenWithProgids', ElfProgId, '');
    ApplyElfIconValue;
    exit;
  end;
  // No handler or a foreign handler: back up the previous state once, then
  // register our ProgID as the fallback .elf handler.
  BackupElfAssocOnce;
  WriteElfProgId;
  RegWriteStringValue(HKCU, ElfExtKey, '', ElfProgId);
  RegWriteStringValue(HKCU, ElfExtKey + '\OpenWithProgids', ElfProgId, '');
  ApplyElfIconValue;
end;

procedure ClearPayloadSyncBackupRef;
var
  Had, Old: String;
begin
  // If PayloadSync backed up our ProgID as the handler that existed before
  // it, clear that reference now that we remove our ProgID, so its future
  // uninstall will not restore a dangling ProgID. Touch nothing else.
  if RegQueryStringValue(HKCU, PayloadSyncBackupKey, 'ExtDefaultHad', Had) and
     (Trim(Had) = '1') then
    if RegQueryStringValue(HKCU, PayloadSyncBackupKey, 'ExtDefault', Old) and
       (CompareText(Trim(Old), ElfProgId) = 0) then
    begin
      RegWriteStringValue(HKCU, PayloadSyncBackupKey, 'ExtDefaultHad', '0');
      RegDeleteValue(HKCU, PayloadSyncBackupKey, 'ExtDefault');
    end;
end;

procedure RemoveElfIntegration;
var
  CurExt, CurIcon, CurVal, Had: String;
begin
  // Only restore .elf while it still points at our own ProgID. If PayloadSync
  // (or another app) took over, leave .elf and its DefaultIcon untouched.
  if RegQueryStringValue(HKCU, ElfExtKey, '', CurExt) and
     (CompareText(Trim(CurExt), ElfProgId) = 0) then
  begin
    if RegQueryStringValue(HKCU, ElfBackupKey, 'ExtDefaultHad', Had) and
       (Trim(Had) = '1') then
    begin
      if RegQueryStringValue(HKCU, ElfBackupKey, 'ExtDefault', CurVal) and
         (CurVal <> '') then
        RegWriteStringValue(HKCU, ElfExtKey, '', CurVal)
      else
        RegDeleteValue(HKCU, ElfExtKey, '');
    end
    else
      RegDeleteValue(HKCU, ElfExtKey, '');
    // .elf\DefaultIcon is shared: restore the backed-up value (or remove our
    // value) only while it is ours or was removed by our own icon-off task.
    if (not RegQueryStringValue(HKCU, ElfExtKey + '\DefaultIcon', '', CurIcon))
       or ValuePointsTo(CurIcon, ElfIconPath) then
    begin
      if RegQueryStringValue(HKCU, ElfBackupKey, 'IconHad', Had) and
         (Trim(Had) = '1') then
      begin
        if RegQueryStringValue(HKCU, ElfBackupKey, 'IconValue', CurVal) and
           (CurVal <> '') then
          RegWriteStringValue(HKCU, ElfExtKey + '\DefaultIcon', '', CurVal)
        else
          RegDeleteValue(HKCU, ElfExtKey + '\DefaultIcon', '');
      end
      else
        RegDeleteValue(HKCU, ElfExtKey + '\DefaultIcon', '');
      RegDeleteKeyIfEmpty(HKCU, ElfExtKey + '\DefaultIcon');
    end;
  end;
  // Always remove only our own entries; PayloadSync's keys/values stay.
  RegDeleteValue(HKCU, ElfExtKey + '\OpenWithProgids', ElfProgId);
  RegDeleteKeyIfEmpty(HKCU, ElfExtKey + '\OpenWithProgids');
  RegDeleteKeyIfEmpty(HKCU, ElfExtKey);
  RegDeleteKeyIncludingSubkeys(HKCU, ElfProgIdKey);
  RegDeleteKeyIncludingSubkeys(HKCU, ElfBackupKey);
  ClearPayloadSyncBackupRef;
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
  begin
    RemoveIsoIconIfOurs;
    try
      RemoveElfIntegration;
    except
    end;
  end;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  ResultCode: Integer;
begin
  if CurStep = ssInstall then
  begin
    KeepIsoIcon := WizardIsTaskSelected('icon_iso');
    KeepElfIcon := WizardIsTaskSelected('icon_elf');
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
    // .elf fallback handler/icon: skipped entirely while PayloadSync owns .elf
    try
      ApplyElfIntegration;
    except
    end;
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
