#define AppName      "X20HDR"
#ifndef AppVersion
  #define AppVersion "1.0"
#endif
#define AppPublisher "X20HDR"
#define AppExeName   "X20HDR.exe"
#ifndef SourceDir
  #define SourceDir "..\bin\Publish"
#endif

[Setup]
LicenseFile=..\third-party\Windows-SDK-10.0.26100.57\SDK-LICENSE.rtf
AppId={{98DD2842-E8A3-40D2-83C8-015020D0C389}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
AppVerName={#AppName} {#AppVersion}
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
OutputDir=Output
OutputBaseFilename=X20HDR-Setup-{#AppVersion}
SetupIconFile=..\Assets\X20HDR.ico
WizardSmallImageFile=..\X20HDR.png
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
UninstallDisplayIcon={app}\{#AppExeName}
MinVersion=10.0.26100
CloseApplications=yes
RestartApplications=no
AppMutex=X20HDR_SingleInstance

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop shortcut"; GroupDescription: "Additional icons:"; Flags: unchecked

[Files]


Source: "{#SourceDir}\*";           DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs


[Icons]
Name: "{group}\{#AppName}";           Filename: "{app}\{#AppExeName}"
Name: "{group}\Uninstall {#AppName}"; Filename: "{uninstallexe}"
Name: "{commondesktop}\{#AppName}";   Filename: "{app}\{#AppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExeName}"; Description: "Launch {#AppName}"; \
  Flags: nowait postinstall skipifsilent runasoriginaluser

[Code]

// WinAPI — detect running instance via the app's named mutex.
function OpenMutex(dwDesiredAccess: DWORD; bInheritHandle: BOOL;
  lpName: String): THandle;
  external 'OpenMutexW@kernel32.dll stdcall';
function CloseHandle(hObject: THandle): BOOL;
  external 'CloseHandle@kernel32.dll stdcall';

function IsAppRunning(): Boolean;
var
  Handle: THandle;
begin
  // SYNCHRONIZE = $00100000; just checks existence, does not wait.
  Handle := OpenMutex($00100000, False, 'X20HDR_SingleInstance');
  Result := Handle <> 0;
  if Result then CloseHandle(Handle);
end;

// Called before the uninstall wizard starts.
// Warns the user if X20HDR is running and offers to close it automatically.
function InitializeUninstall(): Boolean;
var
  ResultCode: Integer;
begin
  Result := True;
  if not IsAppRunning() then Exit;

  case MsgBox(
    'X20HDR is currently running.' + #13#10#13#10 +
    'Click Yes to close it automatically and continue uninstalling.' + #13#10 +
    'Click No to abort — you can close X20HDR manually first.',
    mbConfirmation, MB_YESNO) of
    IDYES:
      begin
        Exec(ExpandConstant('{sys}\taskkill.exe'), '/F /IM {#AppExeName}', '',
             SW_HIDE, ewWaitUntilTerminated, ResultCode);
        Sleep(1000);
      end;
    IDNO:
      Result := False;
  end;
end;

// After uninstall: remove autostart and toast-notification AUMID registry entries.
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  ResultCode: Integer;
begin
  if CurUninstallStep = usPostUninstall then
  begin
    Exec(ExpandConstant('{sys}\schtasks.exe'),
      '/Delete /TN "X20HDR" /F', '', SW_HIDE,
      ewWaitUntilTerminated, ResultCode);
    RegDeleteValue(HKEY_CURRENT_USER,
      'SOFTWARE\Microsoft\Windows\CurrentVersion\Run', 'X20HDR');
    RegDeleteKeyIncludingSubkeys(HKEY_CURRENT_USER,
      'SOFTWARE\Classes\AppUserModelId\X20HDR.App');
  end;
end;
