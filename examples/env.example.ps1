$env:VIDEO_TRANSCRIPT_WORKSPACE = "D:\video-transcript-workspace"
$env:TESSDATA_PREFIX = "$env:VIDEO_TRANSCRIPT_WORKSPACE\tessdata"

# Optional: prepend your local virtual environment and tool paths.
$venvScripts = Join-Path $env:VIDEO_TRANSCRIPT_WORKSPACE ".venv-transcribe\Scripts"
if (Test-Path -LiteralPath $venvScripts) {
  $env:Path = "$venvScripts;$env:Path"
}

# Optional examples. Edit for your machine if needed.
# $env:Path = "C:\Program Files\Tesseract-OCR;$env:Path"
# $env:Path = "C:\Program Files\ImageMagick-7.1.2-Q16-HDRI;$env:Path"

