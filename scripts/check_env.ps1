$ErrorActionPreference = "Continue"

$workspace = $env:VIDEO_TRANSCRIPT_WORKSPACE
if (-not $workspace) {
  $workspace = $env:VIDEOC_HOME
}
if (-not $workspace) {
  $cwd = (Get-Location).Path
  if ((Test-Path -LiteralPath (Join-Path $cwd "config")) -or (Test-Path -LiteralPath (Join-Path $cwd "jobs"))) {
    $workspace = $cwd
  } else {
    $workspace = Join-Path $cwd "video-transcript-workspace"
  }
}

$envScript = Join-Path $workspace "config\env.ps1"

if (Test-Path -LiteralPath $envScript) {
  . $envScript
} else {
  Write-Output "Missing environment script: $envScript"
}

Write-Output "== Commands =="
$commands = @("ffmpeg", "ffprobe", "yt-dlp", "tesseract", "magick", "scenedetect", "python")
foreach ($cmd in $commands) {
  $found = Get-Command $cmd -ErrorAction SilentlyContinue
  if ($found) {
    Write-Output ("OK   {0} -> {1}" -f $cmd, $found.Source)
  } else {
    Write-Output ("MISS {0}" -f $cmd)
  }
}

Write-Output ""
Write-Output "== OCR Languages =="
try {
  tesseract --list-langs
} catch {
  Write-Output "Could not list Tesseract languages."
}

Write-Output ""
Write-Output "== Python Packages =="
try {
  python -c "import cv2; from rapidocr_onnxruntime import RapidOCR; from faster_whisper import WhisperModel; import yt_dlp; print('OK python packages', cv2.__version__)"
} catch {
  Write-Output "Python package check failed."
}

Write-Output ""
Write-Output "== Workspace =="
$paths = @("config", "jobs", "models", "scripts", "sources", "tessdata")
foreach ($path in $paths) {
  $full = Join-Path $workspace $path
  if (Test-Path -LiteralPath $full) {
    Write-Output ("OK   {0}" -f $full)
  } else {
    Write-Output ("MISS {0}" -f $full)
  }
}
