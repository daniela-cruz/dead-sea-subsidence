
<#
.SYNOPSIS
    Build the Dead Sea Subsidence Windows application.

.DESCRIPTION
    Packages the scientific GUI using PyInstaller.
    Supports both standalone and directory-based builds.

    Rasterio and Pyogrio are explicitly collected because
    their compiled extensions and GIS resources may not
    be detected automatically.

.EXAMPLE
    .\build_windows.ps1

.EXAMPLE
    .\build_windows.ps1 -Mode onedir

.EXAMPLE
    .\build_windows.ps1 -Console
#>

param(
    [ValidateSet("onefile", "onedir")]
    [string]$Mode = "onefile",

    [switch]$Console
)

$ErrorActionPreference = "Stop"

# Always build from the project root, regardless of
# the directory from which the script was launched.
Push-Location $PSScriptRoot

try {

    $python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

    if (-not (Test-Path $python)) {
        throw "Virtual environment not found. Create .venv first."
    }

    if ($Mode -eq "onefile") {
        $appName = "DeadSeaSubsidence_Standalone"
    }
    else {
        $appName = "DeadSeaSubsidence"
    }

    if ($Console) {
        $windowMode = "--console"
    }
    else {
        $windowMode = "--windowed"
    }

    Write-Host "Checking dependencies..."

    & $python -m pip check

    if ($LASTEXITCODE -ne 0) {
        throw "Dependency check failed."
    }

    Write-Host "Running unit tests..."

    & $python -m unittest discover -s tests -v

    if ($LASTEXITCODE -ne 0) {
        throw "Unit tests failed."
    }

    Write-Host "Building $appName..."

    $buildArgs = @(
        "--clean"
        "--noconfirm"
        "--$Mode"
        $windowMode
        "--name"
        $appName
        "--collect-all"
        "rasterio"
        "--collect-all"
        "pyogrio"
        "--add-data"
        "data/timeseries.csv:data"
        "main.py"
    )

    & $python -m PyInstaller @buildArgs

    if ($LASTEXITCODE -ne 0) {
        throw "PyInstaller build failed."
    }

    if ($Mode -eq "onefile") {
        $exePath = Join-Path "dist" "$appName.exe"
    }
    else {
        $exePath = Join-Path "dist" "$appName\$appName.exe"
    }

    if (-not (Test-Path $exePath)) {
        throw "Expected executable was not found."
    }

    Write-Host ""
    Write-Host "Build completed successfully." -ForegroundColor Green
    Write-Host "Executable: $exePath"

}
finally {

    Pop-Location

}
