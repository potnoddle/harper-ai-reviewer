<#
.SYNOPSIS
    Setup and Verification Script for Harper Reviewer on Windows.
.DESCRIPTION
    Checks for python, winget, cargo, and Harper binaries (harper-ls, harper-cli).
    Offers automated installation options.
#>

[CmdletBinding()]
param(
    [switch]$InstallWinget,
    [switch]$InstallCargo
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Harper AI Reviewer - Environment Check" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# 1. Check Python
$python = Get-Command python -ErrorAction SilentlyContinue
if ($python) {
    $pyVer = python --version
    Write-Host "[OK] Python: $pyVer" -ForegroundColor Green
} else {
    Write-Host "[FAIL] Python not found on PATH." -ForegroundColor Red
}

# 2. Check Harper binaries
$harperCli = Get-Command harper-cli -ErrorAction SilentlyContinue
$harperLs = Get-Command harper-ls -ErrorAction SilentlyContinue

if ($harperCli) {
    Write-Host "[OK] harper-cli found at $($harperCli.Source)" -ForegroundColor Green
} else {
    Write-Host "[WARN] harper-cli is not yet installed on PATH." -ForegroundColor Yellow
}

if ($harperLs) {
    Write-Host "[OK] harper-ls found at $($harperLs.Source)" -ForegroundColor Green
} else {
    Write-Host "[WARN] harper-ls is not yet installed on PATH." -ForegroundColor Yellow
}

# 3. Installation logic
if (-not $harperLs -and ($InstallWinget -or $PSCmdlet.ShouldContinue("Would you like to install harper-ls using winget?", "Install Harper Language Server"))) {
    Write-Host "Attempting installation via winget: winget install Automattic.harper-ls..." -ForegroundColor Cyan
    winget install Automattic.harper-ls --accept-source-agreements --accept-package-agreements
}

# 4. Run Doctor
Write-Host "`nRunning Python runner diagnostic check:" -ForegroundColor Cyan
python (Join-Path $PSScriptRoot "harper_skill.py") --doctor
