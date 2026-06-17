# Video Transcript Knowledge Package Workflow

## Directory Layout

Resolve the workspace in this order:

```text
1. $env:VIDEO_TRANSCRIPT_WORKSPACE
2. $env:VIDEOC_HOME
3. ./video-transcript-workspace under the current working directory
```

Use this structure for each video:

```text
$WORKSPACE/jobs/[job-name]/
  metadata.json
  frames/
  audio/
  source/
    ocr_results.txt
    intro_transcript.txt
    source_candidates.md
  subtitles/
    raw.srt
    source_subtitles/
    transcript_timestamped.txt
    transcript_plain.txt
  review/
    transcript_review.md
  final/
    transcript_final.md
    transcript_final.srt
    transcript_final_zh.md
    transcript_final_zh.srt
    summary.md
    key_terms.md
```

## Metadata

Record at least:

```json
{
  "source_video_path": "",
  "job_name": "",
  "duration": "",
  "resolution": "",
  "audio_language": "",
  "source_url": null,
  "subtitle_source": null,
  "local_transcription_model": null,
  "calibration_status": "not_started",
  "translation_status": "not_started",
  "translation_language": "zh-Hans",
  "translation_method": null,
  "final_package_status": "not_started"
}
```

## Key Commands

Load environment when the user has one:

```powershell
. "$env:VIDEO_TRANSCRIPT_WORKSPACE\config\env.ps1"
```

Probe:

```powershell
ffprobe -hide_banner -i "VIDEO_PATH"
```

Extract a single frame:

```powershell
ffmpeg -hide_banner -y -ss 00:00:05 -i "VIDEO_PATH" -frames:v 1 -update 1 "frames\frame_0005.jpg"
```

Extract audio:

```powershell
ffmpeg -hide_banner -y -i "VIDEO_PATH" -vn -ac 1 -ar 16000 -c:a pcm_s16le "audio\audio_16k.wav"
```

Fetch YouTube subtitles:

```powershell
yt-dlp --skip-download --write-subs --write-auto-subs --sub-langs "en.*,zh.*,zh-Hans.*,zh-CN.*" --convert-subs srt "URL"
```

Local ffmpeg Whisper:

```powershell
ffmpeg -hide_banner -y -i "audio\audio_16k.wav" -af "whisper=model='PATH/TO/models/ggml-small.en.bin':language=en:queue=30:format=srt:destination='subtitles/raw.srt'" -f null -
```

## Completion Criteria

The job is complete only when these files exist and are based on calibrated content:

```text
metadata.json
final/transcript_final.md
final/transcript_final.srt
final/transcript_final_zh.md
final/transcript_final_zh.srt
final/summary.md
final/key_terms.md
```

For non-Chinese source videos, also verify that the Chinese subtitle was sanity-checked for repeated tokens, mojibake, ASCII question marks, and obvious terminology errors.
