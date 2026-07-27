[CmdletBinding(PositionalBinding = $false)]
param(
    [string]$WorkspaceRoot = $env:NCS_WORKSPACE_ROOT,
    [string]$PythonPath = $env:NCS_PYTHON,
    [string]$ToolchainBin = $env:NCS_TOOLCHAIN_BIN,
    [string]$MingwBin = $env:NCS_MINGW_BIN,
    [switch]$CheckEnv,
    [Parameter(Position = 0, ValueFromRemainingArguments = $true)]
    [string[]]$WestArgs
)

$ErrorActionPreference = 'Stop'

$requiredPaths = [ordered]@{
    WorkspaceRoot = $WorkspaceRoot
    PythonPath = $PythonPath
    ToolchainBin = $ToolchainBin
    MingwBin = $MingwBin
}

foreach ($entry in $requiredPaths.GetEnumerator()) {
    if ([string]::IsNullOrWhiteSpace($entry.Value)) {
        throw "Missing $($entry.Key). Pass the parameter explicitly or set the corresponding NCS_* environment variable."
    }
    if (-not (Test-Path -LiteralPath $entry.Value)) {
        throw "$($entry.Key) does not exist: $($entry.Value)"
    }
}

$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONLEGACYWINDOWSSTDIO = '0'
$env:GIT_CONFIG_COUNT = '1'
$env:GIT_CONFIG_KEY_0 = 'safe.directory'
$env:GIT_CONFIG_VALUE_0 = '*'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new()
$OutputEncoding = [System.Text.UTF8Encoding]::new()

$ncsPath = "$ToolchainBin;$MingwBin;$env:Path"
$env:Path = $ncsPath
$env:PATH = $ncsPath
[Environment]::SetEnvironmentVariable('Path', $ncsPath, 'Process')
[Environment]::SetEnvironmentVariable('PATH', $ncsPath, 'Process')
$env:CMAKE = Join-Path -Path $ToolchainBin -ChildPath 'cmake.exe'

if ($CheckEnv) {
    & $PythonPath -X utf8 "$PSScriptRoot\ncs_west_utf8.py" `
        --workspace-root $WorkspaceRoot `
        --toolchain-bin $ToolchainBin `
        --mingw-bin $MingwBin `
        --check-env
    exit $LASTEXITCODE
}

if (-not $WestArgs -or $WestArgs.Count -eq 0) {
    throw 'Missing west arguments. Example: powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\tools\ncs_west_utf8.ps1 --version'
}

& $PythonPath -X utf8 "$PSScriptRoot\ncs_west_utf8.py" `
    --workspace-root $WorkspaceRoot `
    --toolchain-bin $ToolchainBin `
    --mingw-bin $MingwBin `
    @WestArgs
exit $LASTEXITCODE
