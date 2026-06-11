$ErrorActionPreference = "Stop"

$CurrentDir = $PSScriptRoot
$AppDir = Join-Path $env:APPDATA "memorynotecli"
$RepoDir = Join-Path $AppDir "memorynotecli"
$VenvDir = Join-Path $AppDir "venv"
$BinDir = Join-Path $env:LOCALAPPDATA "CoreUtils\bin"
$Launcher = Join-Path $BinDir "mmcli.cmd"

Write-Host "Installing MemoryNoteCLI..."
New-Item -ItemType Directory -Force -Path $AppDir | Out-Null
if (Test-Path $RepoDir) { Remove-Item -Recurse -Force $RepoDir }
Copy-Item -Recurse -Force $CurrentDir $RepoDir

if (-not (Test-Path (Join-Path $VenvDir "Scripts\python.exe"))) {
    python -m venv $VenvDir
}

$VenvPython = Join-Path $VenvDir "Scripts\python.exe"
& $VenvPython -m pip install --upgrade pip
& $VenvPython -m pip install -e $RepoDir

New-Item -ItemType Directory -Force -Path $BinDir | Out-Null
@"
@echo off
"$(Join-Path $VenvDir "Scripts\mmcli.exe")" %*
"@ | Set-Content -Path $Launcher -Encoding ASCII

Write-Host "Installation complete."
Write-Host "Launcher installed at $Launcher"
