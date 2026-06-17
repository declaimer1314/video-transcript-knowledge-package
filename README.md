# Video Transcript Knowledge Package

[中文说明](README.zh-CN.md) | English

A portable Codex/Claude-style skill for turning videos into calibrated, knowledge-base-ready transcript packages.

The workflow is designed for long-form technical videos, lectures, interviews, courses, and talks. It prioritizes existing source subtitles before local transcription, requires transcript calibration, and produces both English and Chinese final artifacts.

## What This Skill Produces

For each video job, the final package should include:

```text
metadata.json
final/transcript_final.md
final/transcript_final.srt
final/transcript_final_zh.md
final/transcript_final_zh.srt
final/summary.md
final/key_terms.md
```

Intermediate evidence is kept under:

```text
frames/
audio/
source/
subtitles/
review/
```

## Workflow

1. Probe video metadata.
2. Extract representative frames.
3. OCR frames for title, channel, speaker, and watermark clues.
4. Transcribe only the first 60-90 seconds to create search phrases.
5. Search for the original source.
6. Prefer platform subtitles, especially YouTube/Bilibili captions.
7. Fall back to local transcription only when source subtitles are unavailable or unusable.
8. Normalize subtitles into SRT and readable text.
9. Calibrate the transcript.
10. Generate Chinese subtitles/transcript for non-Chinese videos.
11. Create summary, key terms, and metadata for knowledge-base storage.

## Recommended Dependencies

Core:

```text
ffmpeg / ffprobe
yt-dlp
Python 3.11+
```

Optional but recommended:

```text
Tesseract OCR
ImageMagick
opencv-python
scenedetect
rapidocr-onnxruntime
faster-whisper
argostranslate
```

On Windows, install system tools with `winget`:

```powershell
winget install Gyan.FFmpeg
winget install yt-dlp.yt-dlp
winget install UB-Mannheim.TesseractOCR
winget install ImageMagick.ImageMagick
```

Install Python packages:

```powershell
python -m venv .venv-transcribe
.\.venv-transcribe\Scripts\python.exe -m pip install -r requirements.txt
```

## Workspace Setup

Create a workspace anywhere you like:

```text
video-transcript-workspace/
  config/
  jobs/
  models/
  scripts/
  sources/
  tessdata/
```

Copy `examples/env.example.ps1` to your workspace as `config/env.ps1`, then edit paths for your machine.

The skill resolves the workspace in this order:

```text
1. VIDEO_TRANSCRIPT_WORKSPACE
2. VIDEOC_HOME
3. ./video-transcript-workspace under the current directory
```

PowerShell example:

```powershell
$env:VIDEO_TRANSCRIPT_WORKSPACE = "D:\video-transcript-workspace"
. "$env:VIDEO_TRANSCRIPT_WORKSPACE\config\env.ps1"
```

## Install As A Skill

Copy this folder into your local skills directory.

Example:

```powershell
Copy-Item -Recurse .\video-transcript-knowledge-package "$HOME\.agents\skills\video-transcript-knowledge-package"
```

Then ask your coding agent:

```text
Transcribe this video and make it a knowledge package.
```

or:

```text
Use the video transcript knowledge package workflow for this file.
```

## Helper Scripts

`scripts/check_env.ps1`

Checks whether common tools are available and whether the workspace layout exists.

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\check_env.ps1
```

`scripts/translate_srt_argos.py`

Translates a calibrated English SRT into simplified Chinese SRT/Markdown using local Argos Translate. This is a draft translation helper. The skill still requires a sanity-check pass for repeated tokens, mojibake, ASCII `?`, and terminology errors.

```powershell
python .\scripts\translate_srt_argos.py `
  --input .\final\transcript_final.srt `
  --srt-output .\final\transcript_final_zh.srt `
  --md-output .\final\transcript_final_zh.md `
  --title "Chinese Transcript: Video Title" `
  --source "https://example.com/original-video" `
  --terms .\examples\terms.example.txt
```

## Quality Standard

Raw ASR is not final.

A job is only complete when:

- source/subtitle discovery was attempted,
- the transcript was calibrated,
- Chinese translation outputs were generated for non-Chinese videos,
- translation outputs were sanity-checked,
- `summary.md`, `key_terms.md`, and `metadata.json` were written.

## License

MIT. See `LICENSE`.
