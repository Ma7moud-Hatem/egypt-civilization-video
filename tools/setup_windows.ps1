# Windows one-time setup for egypt-civilization-video:
#   powershell -ExecutionPolicy Bypass -File tools\setup_windows.ps1
# Installs Python 3.12, ffmpeg, git (if missing) and required Python packages.
$ErrorActionPreference = 'Continue'

function Have($cmd) {
    $c = Get-Command $cmd -ErrorAction SilentlyContinue
    if (-not $c) { return $false }
    if ($cmd -eq 'python' -and $c.Source -like '*\WindowsApps\python.exe') { return $false }
    return $true
}

if (-not (Have 'python')) {
    Write-Host 'Installing Python 3.12...' -ForegroundColor Cyan
    winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements
}
if (-not (Have 'ffmpeg')) {
    Write-Host 'Installing ffmpeg...' -ForegroundColor Cyan
    winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements
}
if (-not (Have 'git')) {
    Write-Host 'Installing Git...' -ForegroundColor Cyan
    winget install -e --id Git.Git --accept-source-agreements --accept-package-agreements
}

# Refresh PATH in the current session after winget installs
$env:Path = [System.Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [System.Environment]::GetEnvironmentVariable('Path', 'User')

# Resolve python executable (avoid WindowsApps stub if real Python was just installed)
$py = 'python'
$pyCmd = Get-Command python -ErrorAction SilentlyContinue
if (-not $pyCmd -or $pyCmd.Source -like '*\WindowsApps\python.exe') {
    $candidates = @(
        "$env:LocalAppData\Programs\Python\Python312\python.exe",
        "$env:ProgramFiles\Python312\python.exe"
    )
    foreach ($p in $candidates) {
        if (Test-Path $p) { $py = $p; break }
    }
}

& $py -m pip install --upgrade pip
& $py -m pip install -r requirements.txt
# Playwright browser (only needed to re-render motion graphics or cards; master.py does not need it)
& $py -m playwright install chromium

Write-Host ''
Write-Host 'Done! If PowerShell does not recognize python or ffmpeg, close this window and open a new one.' -ForegroundColor Green
& $py --version
if (Have 'ffmpeg') { ffmpeg -version | Select-Object -First 1 } else { Write-Host 'ffmpeg installed - restart PowerShell to use it.' -ForegroundColor Yellow }
