param(
    [Parameter(Mandatory, Position=0)]
    [ValidateSet('start', 'stop', 'status')]
    [string] $Action,
    [string] $Image,
    [string] $State
)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$folder = Join-Path $root 'work\emulator\ppsspp-1.17.1'
$exe = Join-Path $folder 'PPSSPPWindows64.exe'
$processes = @(Get-Process PPSSPPWindows64 -ErrorAction SilentlyContinue | Where-Object Path -eq $exe)

if ($Action -eq 'status') {
    $processes | Select-Object Id, Path
    return
}
if ($Action -eq 'stop') {
    foreach ($process in $processes) {
        Stop-Process -Id $process.Id
        if (!$process.WaitForExit(5000)) { throw 'Timed out stopping project PPSSPP' }
    }
    return
}
if ($processes.Count) { throw 'Project PPSSPP is already running' }
if (!(Test-Path -LiteralPath $exe)) { throw "Place PPSSPP in $folder" }
if (Test-Path -LiteralPath (Join-Path $folder 'installed.txt')) {
    throw 'Use the portable ZIP distribution in the project emulator folder'
}
$port = 49317
if ($env:WP7_DEBUG_PORT) { $port = [int] $env:WP7_DEBUG_PORT }
if ($port -lt 1024 -or $port -gt 65535) { throw 'WP7_DEBUG_PORT must be between 1024 and 65535' }
if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {
    throw "Debugger port $port is already in use"
}
$profile = Join-Path $folder 'memstick\PSP\SYSTEM'
$settings = Join-Path $profile 'ppsspp.ini'
New-Item -Path $profile -ItemType Directory -Force | Out-Null
# The selected program uses this profile exclusively. Apply settings on every boot.
@"
[General]
FirstRun = False
RemoteISOPort = $port
RemoteShareOnStartup = False
RemoteDebuggerOnStartup = True
RemoteDebuggerLocal = True
[Sound]
Enable = False
GameVolume = 0
GlobalVolume = 0
UIVolume = 0
[Graphics]
GraphicsBackend = DIRECT3D11
ReplaceTextures = False
"@ | Set-Content -LiteralPath $settings
if (!$Image) { $Image = Join-Path $root 'Winning Post 7 2013 (Japan) (v1.02).iso' }
$game = (Resolve-Path -LiteralPath $Image).Path
$logs = Join-Path $root ('work\emulator\boot-{0}.log' -f (Get-Date -Format 'yyyyMMdd-HHmmss-fff'))
$arguments = @('"' + "--log=$logs" + '"')
if ($State) {
    $stateFile = (Resolve-Path -LiteralPath $State).Path
    $arguments += '"' + "--state=$stateFile" + '"'
}
$arguments += '"' + $game + '"'
Start-Process -FilePath $exe -WorkingDirectory $folder -ArgumentList $arguments -WindowStyle Hidden -PassThru |
    Select-Object Id, Path
