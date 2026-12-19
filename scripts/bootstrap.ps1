param(
    [Parameter(Mandatory=$false)]
    [string]$BundlePath = ""
)

$ErrorActionPreference = "Stop"
Write-Host "=== Graphify Brain — Windows 11 Fresh-Laptop Bootstrap ===" -ForegroundColor Cyan

if ($BundlePath -ne "") {
    Write-Host "Importing SHA-256 verified brain bundle: $BundlePath"
    $env:PYTHONPATH = "src"
    python -m graphify_brain import --bundle $BundlePath --target .
}

Write-Host "Running standalone verification gate..."
python scripts/verify.py
Write-Host "Done! See SKILLS_CATALOG.md for optional graphifyy and skills.sh installs." -ForegroundColor Green
