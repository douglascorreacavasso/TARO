#define AppName "TARÔ"
#ifndef AppVersion
#define AppVersion "2.0.0-dev"
#endif
[Setup]
AppId=TARO.Douglas.Cavasso
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=Douglas Corrêa Cavasso
DefaultDirName={localappdata}\Programs\TARO
DefaultGroupName=TARÔ
PrivilegesRequired=lowest
UsePreviousAppDir=yes
CloseApplications=yes
RestartApplications=no
MinVersion=10.0
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=out
OutputBaseFilename=TARO-windows-x64-setup
Compression=lzma2
SolidCompression=yes
SetupIconFile=..\app\web\icone.ico
UninstallDisplayIcon={app}\TARO.exe
ChangesAssociations=yes
[Files]
Source: "..\app\dist\TARO.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\app\web\icone.ico"; DestDir: "{app}"; DestName: "TARO-{#AppVersion}.ico"; Flags: ignoreversion
[Icons]
Name: "{group}\TARÔ"; Filename: "{app}\TARO.exe"; IconFilename: "{app}\TARO-{#AppVersion}.ico"; AppUserModelID: "TARO.Douglas.Cavasso"
Name: "{userdesktop}\TARÔ"; Filename: "{app}\TARO.exe"; IconFilename: "{app}\TARO-{#AppVersion}.ico"; AppUserModelID: "TARO.Douglas.Cavasso"
Name: "{group}\TARÔ — acesso celular"; Filename: "{app}\TARO.exe"; Parameters: "--celular"; IconFilename: "{app}\TARO-{#AppVersion}.ico"; AppUserModelID: "TARO.Douglas.Cavasso"
Name: "{group}\Desinstalar TARÔ"; Filename: "{uninstallexe}"
[Run]
Filename: "{app}\TARO.exe"; Description: "Abrir TARÔ"; Flags: postinstall nowait skipifsilent
