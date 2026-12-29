<# :
@echo off
rem Cai dat moi thu con thieu de lam phim tren may moi. Double-click, hoac:
rem   setup.bat -check              chi kiem tra, khong cai gi
rem   setup.bat -yes                cai luon, khong hoi
rem   setup.bat -workspace E:\Phim  noi luu phim (mac dinh D:\RobloxStories)
set "SETUP_FILE=%~f0"
powershell -NoProfile -ExecutionPolicy Bypass -Command "& ([ScriptBlock]::Create((Get-Content -Raw -Encoding UTF8 -LiteralPath $env:SETUP_FILE))) %*"
set "CODE=%errorlevel%"
echo %* | find /i "-check" >nul || echo %* | find /i "-yes" >nul || pause
exit /b %CODE%
#>
param([switch]$check, [switch]$yes, [string]$workspace = "")

[Console]::OutputEncoding = [Text.Encoding]::UTF8
$env:PYTHONUTF8 = "1"
$skill = Split-Path -Parent $env:SETUP_FILE
$CTC = "sherpa-onnx-nemo-ctc-en-citrinet-512"
$CTC_URL = "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/$CTC.tar.bz2"
$SYS_PKGS = "numpy", "scipy", "pillow", "onnxruntime", "espeakng-loader", "opencv-python", "soundfile"

function Update-Path {      # programs installed a moment ago are not in this window's PATH yet
    $p = @($env:Path, [Environment]::GetEnvironmentVariable("Path", "Machine"), [Environment]::GetEnvironmentVariable("Path", "User"),
        "$env:LOCALAPPDATA\Microsoft\WinGet\Links", "$env:USERPROFILE\.local\bin", "$env:LOCALAPPDATA\Programs\Python\Launcher") -join ";"
    $env:Path = (($p -split ";") | Where-Object { $_ } | Select-Object -Unique) -join ";"
}
function Test-Cmd($name) { [bool](Get-Command $name -ErrorAction SilentlyContinue) }
function Test-Py { if (-not (Test-Cmd "py")) { return $false }; py -3.12 -c "pass" 2>$null; $LASTEXITCODE -eq 0 }
function Test-SysPkgs { if (-not (Test-Py)) { return $false }; py -3.12 -c "import numpy, scipy, PIL, onnxruntime, espeakng_loader, cv2, soundfile" 2>$null; $LASTEXITCODE -eq 0 }
function Test-Blender {
    [bool](Get-ChildItem "$env:ProgramFiles\Blender Foundation\Blender*\blender.exe" -ErrorAction SilentlyContinue |
        Where-Object { $_.Directory.Name -match "(\d+)\.\d+" -and [int]$Matches[1] -ge 5 })
}
function Test-Vc { (Get-ItemProperty "HKLM:\SOFTWARE\Microsoft\VisualStudio\14.0\VC\Runtimes\x64" -ErrorAction SilentlyContinue).Installed -eq 1 }

Update-Path
if (-not $workspace) {
    $pointer = "$env:USERPROFILE\.roblox-story-kit.json"
    if (Test-Path $pointer) { $workspace = (Get-Content -Raw -Encoding UTF8 $pointer | ConvertFrom-Json).workspace }
    if (-not $workspace) { $workspace = if (Test-Path "D:\") { "D:\RobloxStories" } else { "$env:USERPROFILE\RobloxStories" } }
}
$kitPy = "$workspace\.venv\Scripts\python.exe"
function Test-Kit {
    if (-not ((Test-Path $kitPy) -and (Test-Path "$workspace\tools\blend.py") -and (Test-Path "$workspace\models\kokoro-v1.0.onnx") -and
            (Test-Path "$workspace\models\voices-v1.0.bin"))) { return $false }
    & $kitPy -c "import numpy, PIL, faster_whisper, yt_dlp, kokoro_onnx, sherpa_onnx, soundfile" 2>$null
    $LASTEXITCODE -eq 0
}

# name, is it there, winget id ($null = installed by a step of its own)
$items = @(
    @{ name = "Git"; ok = { Test-Cmd "git" }; id = "Git.Git" },
    @{ name = "Visual C++ Runtime"; ok = { Test-Vc }; id = "Microsoft.VCRedist.2015+.x64" },
    @{ name = "Python 3.12"; ok = { Test-Py }; id = "Python.Python.3.12" },
    @{ name = "Blender 5.x"; ok = { Test-Blender }; id = "BlenderFoundation.Blender" },
    @{ name = "FFmpeg"; ok = { (Test-Cmd "ffmpeg") -and (Test-Cmd "ffprobe") }; id = "Gyan.FFmpeg" },
    @{ name = "Claude Code"; ok = { Test-Cmd "claude" }; id = "Anthropic.ClaudeCode" },
    @{ name = "Thư viện Python ($($SYS_PKGS -join ', '))"; ok = { Test-SysPkgs }; id = $null },
    @{ name = "Story kit + giọng Kokoro trong $workspace (~350 MB)"; ok = { Test-Kit }; id = $null },
    @{ name = "Model khớp phụ đề CTC (~165 MB)"; ok = { Test-Path "$workspace\models\ctc\$CTC\model.onnx" }; id = $null }
)

Write-Host "`nKiểm tra máy (nơi lưu phim: $workspace)`n"
$missing = @()
foreach ($i in $items) {
    if (& $i.ok) { Write-Host "  [có]    $($i.name)" -ForegroundColor Green }
    else { Write-Host "  [thiếu] $($i.name)" -ForegroundColor Yellow; $missing += $i }
}

if (-not $missing) { Write-Host "`nĐủ cả. Mở start-dashboard.bat để làm phim." -ForegroundColor Green; exit 0 }
if ($check) { Write-Host "`nThiếu $($missing.Count) mục. Chạy setup.bat (không có -check) để cài."; exit 1 }
if (($missing | Where-Object { $_.id }) -and -not (Test-Cmd "winget")) {
    Write-Host "`nMáy không có winget. Cài 'App Installer' từ Microsoft Store rồi chạy lại." -ForegroundColor Red; exit 1
}
if (-not $yes) {
    $answer = Read-Host "`nSẽ tải và cài $($missing.Count) mục trên từ Internet (vài GB). Tiếp tục? (y/n)"
    if ($answer -ne "y") { exit 1 }
}

foreach ($i in $missing | Where-Object { $_.id }) {
    Write-Host "`n--- Cài $($i.name)" -ForegroundColor Cyan
    winget install -e --id $i.id --accept-package-agreements --accept-source-agreements
    Update-Path
}

if (-not (Test-Py)) { Write-Host "`nChưa gọi được Python 3.12. Đóng cửa sổ này và chạy setup.bat lần nữa." -ForegroundColor Red; exit 1 }

if (-not (Test-SysPkgs)) {
    Write-Host "`n--- Cài thư viện Python" -ForegroundColor Cyan
    py -3.12 -m pip install --disable-pip-version-check $SYS_PKGS
}

if (-not (Test-Kit)) {
    Write-Host "`n--- Cài story kit vào $workspace" -ForegroundColor Cyan
    py -3.12 "$skill\roblox-story-kit\setup.py" "$workspace" --no-music
    if (Test-Path $kitPy) { & $kitPy -m pip install --disable-pip-version-check sherpa-onnx soundfile }
}

$ctcDir = "$workspace\models\ctc"
if (-not (Test-Path "$ctcDir\$CTC\model.onnx")) {
    Write-Host "`n--- Tải model khớp phụ đề" -ForegroundColor Cyan
    New-Item -ItemType Directory -Force $ctcDir | Out-Null
    $zip = "$ctcDir\$CTC.tar.bz2"
    try {
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        $ProgressPreference = "SilentlyContinue"      # the progress bar makes PowerShell 5.1 downloads crawl
        Invoke-WebRequest -UseBasicParsing $CTC_URL -OutFile $zip
        & "$env:SystemRoot\System32\tar.exe" -xjf $zip -C $ctcDir
        if ($LASTEXITCODE -eq 0) { Remove-Item $zip }
    } catch { Write-Host "Tải lỗi: $_" -ForegroundColor Red }
}

Write-Host "`nKiểm tra lại`n"
$left = @($items | Where-Object { -not (& $_.ok) })
foreach ($i in $items) {
    if ($left -contains $i) { Write-Host "  [thiếu] $($i.name)" -ForegroundColor Red }
    else { Write-Host "  [có]    $($i.name)" -ForegroundColor Green }
}
if ($left) { Write-Host "`nCòn thiếu $($left.Count) mục. Xem lỗi phía trên rồi chạy lại setup.bat (phần đã có không cài lại)."; exit 1 }

Write-Host @"

XONG. Còn 3 việc làm tay:
  1. Gõ 'claude' trong một cửa sổ mới và đăng nhập (một lần).
  2. Muốn phim mới không trùng phim đã làm: chép thư mục channel\ từ máy cũ sang $workspace\
  3. Mở start-dashboard.bat.
Quy trình cổ điển 3:4 chưa được cài: nó cần giọng Chatterbox của dự án shorts-studio-v8 và dàn nhân vật (scripts\cast.py).
"@
exit 0
