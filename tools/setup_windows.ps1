# تجهيز جهاز ويندوز للمشروع (مرة واحدة):
#   powershell -ExecutionPolicy Bypass -File tools\setup_windows.ps1
# يثبّت Python و ffmpeg و git (إن لم تكن موجودة) ومكتبات بايثون اللازمة للمونتاج والموشن.
$ErrorActionPreference = 'Continue'

function Have($cmd) { return [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }

if (-not (Have 'python')) { winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements }
if (-not (Have 'ffmpeg')) { winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements }
if (-not (Have 'git'))    { winget install -e --id Git.Git --accept-source-agreements --accept-package-agreements }

# تحديث PATH في هذه النافذة بعد التثبيت
$env:Path = [System.Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [System.Environment]::GetEnvironmentVariable('Path', 'User')

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
# متصفح Playwright (مطلوب فقط لإعادة تصيير الموشن أو البطاقات؛ المونتاج لا يحتاجه)
python -m playwright install chromium

Write-Host ''
Write-Host 'تم. إن لم يتعرف PowerShell على python أو ffmpeg فأغلق النافذة وافتح واحدة جديدة.' -ForegroundColor Green
python --version
ffmpeg -version | Select-Object -First 1
