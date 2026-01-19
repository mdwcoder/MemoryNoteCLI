$ErrorActionPreference = "Stop"

$AppDir = "$HOME\.memorynote"
$RepoDir = "$AppDir\memorynotecli"
$VenvDir = "$AppDir\venv"
$BinDir = "$HOME\AppData\Local\Microsoft\WindowsApps" # Or user defined

Write-Host "Installing MemoryNoteCLI..."

# 1. Create Directories
if (!(Test-Path -Path $AppDir)) { New-Item -ItemType Directory -Path $AppDir | Out-Null }

# 2. Clone/Update
if (Test-Path -Path $RepoDir) {
    Write-Host "Updating repo..."
    Set-Location $RepoDir
    git pull
} else {
    Write-Host "Copying repo..."
    Copy-Item -Path "." -Destination $RepoDir -Recurse
}

# 3. Venv
if (!(Test-Path -Path $VenvDir)) {
    Write-Host "Creating venv..."
    python -m venv $VenvDir
}

# 4. Install
Write-Host "Installing deps..."
& "$VenvDir\Scripts\pip" install --upgrade pip
& "$VenvDir\Scripts\pip" install -e $RepoDir

# 5. Shim / Alias
# Powershell function in profile is best, but Shim in PATH works.
# Let's create a shim bat/ps1 if we can find a PATH dir.
# Simplified: Output instruction to add alias.

Write-Host "Installation done."
Write-Host "To use, add this function to your PowerShell profile:"
Write-Host 'function mmcli { & "'$VenvDir'\Scripts\mmcli" @args }'
