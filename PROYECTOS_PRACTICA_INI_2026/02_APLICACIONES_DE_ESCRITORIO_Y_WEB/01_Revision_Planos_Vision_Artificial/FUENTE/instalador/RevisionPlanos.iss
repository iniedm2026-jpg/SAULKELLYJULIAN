; Instalador de Revisión de Planos por Visión Artificial (Inno Setup 6)
#define AppNombre "Revisión de Planos"
#define AppVersion "2.7.5"
#define AppEditor "Autoridad del Canal de Panamá"
#define AppExe "RevisionPlanos.exe"

[Setup]
AppId={{D463091D-8CDF-4A79-9D27-C497A989C31A}
AppName={#AppNombre}
AppVersion={#AppVersion}
AppVerName={#AppNombre} {#AppVersion}
AppPublisher={#AppEditor}
DefaultDirName={autopf}\Revision de Planos
DefaultGroupName={#AppNombre}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir=..\salida
OutputBaseFilename=RevisionPlanos_Setup_{#AppVersion}
SetupIconFile=..\rvp\recursos\rvp.ico
UninstallDisplayIcon={app}\{#AppExe}
UninstallDisplayName={#AppNombre}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
VersionInfoVersion={#AppVersion}
VersionInfoCompany={#AppEditor}
VersionInfoDescription=Instalador de {#AppNombre}

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "escritorio"; Description: "Crear un acceso directo en el escritorio"; GroupDescription: "Accesos directos:"

[Files]
Source: "..\dist\RevisionPlanos\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\pruebas\muestras\*"; DestDir: "{app}\Ejemplos"; Flags: ignoreversion
Source: "..\docs\Manual_de_usuario.pdf"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\rvp\idw\inventorloader\LICENSE"; DestDir: "{app}\Licencias"; DestName: "InventorLoader_GPL-2.0.txt"; Flags: ignoreversion

[Icons]
Name: "{group}\{#AppNombre}"; Filename: "{app}\{#AppExe}"
Name: "{group}\Manual de usuario"; Filename: "{app}\Manual_de_usuario.pdf"
Name: "{group}\Planos de ejemplo"; Filename: "{app}\Ejemplos"
Name: "{group}\Desinstalar {#AppNombre}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#AppNombre}"; Filename: "{app}\{#AppExe}"; Tasks: escritorio

[Run]
Filename: "{app}\{#AppExe}"; Description: "Abrir {#AppNombre}"; Flags: nowait postinstall skipifsilent
