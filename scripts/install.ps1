$ErrorActionPreference = "Stop"

$AppDir = "$HOME\.memorynote"
$RepoDir = "$AppDir\memorynotecli"
$VenvDir = "$AppDir\venv"
$CurrentDir = Get-Location

Write-Host "---------------------------------------------" -ForegroundColor Cyan
Write-Host "🚀 Installing MemoryNoteCLI..." -ForegroundColor Cyan
Write-Host "---------------------------------------------"

# 1. Setup Application Directory
Write-Host "[1/4] Setting up directory at $AppDir..."
if (!(Test-Path -Path $AppDir)) { New-Item -ItemType Directory -Path $AppDir | Out-Null }

# 2. Update/Clone Repository
Write-Host "[2/4] Copying files..."
if (Test-Path -Path $RepoDir) {
    Remove-Item -Path $RepoDir -Recurse -Force
}
Copy-Item -Path $CurrentDir -Destination $RepoDir -Recurse

# 3. Virtual Environment & Dependencies
Write-Host "[3/4] Installing Python environment..."
if (!(Test-Path -Path $VenvDir)) {
    python -m venv $VenvDir
}
& "$VenvDir\Scripts\pip" install --upgrade pip | Out-Null
& "$VenvDir\Scripts\pip" install -e $RepoDir | Out-Null

# 4. Profile Integration
Write-Host "[4/4] Configuring PowerShell profile..."

$ProfilePath = $PROFILE
if (!(Test-Path $ProfilePath)) {
    New-Item -Type File -Path $ProfilePath -Force | Out-Null
}

$FunctionDef = "function mmcli { & `"$VenvDir\Scripts\mmcli`" @args }"
$CommentStart = "# >>> MemoryNoteCLI >>>"
$CommentEnd = "# <<< MemoryNoteCLI <<<"
$Block = "`n$CommentStart`n$FunctionDef`n$CommentEnd`n"

$Content = Get-Content -Path $ProfilePath -Raw -ErrorAction SilentlyContinue
if ($Content -match "MemoryNoteCLI") {
    Write-Host "   Configuration already exists in profile. Skipping." -ForegroundColor Yellow
} else {
    Add-Content -Path $ProfilePath -Value $Block
    Write-Host "   ✅ Added function to $ProfilePath" -ForegroundColor Green
}

Write-Host "---------------------------------------------" -ForegroundColor Cyan
Write-Host "🎉 Installation Complete!" -ForegroundColor Cyan
Write-Host "   Restart your PowerShell session to use 'mmcli'."
Write-Host "---------------------------------------------"
