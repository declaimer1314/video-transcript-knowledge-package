---
name: video-transcript-knowledge-package
description: Use this skill whenever the user asks to transcribe a local or online video, identify a video's source, fetch YouTube/Bilibili/platform subtitles, calibrate a transcript, translate subtitles, create Chinese subtitles, or turn a video into a knowledge-base-ready package. This skill is especially important for video transcription, subtitles, SRT files, YouTube captions, transcript review, Chinese translation, bilingual transcript packages, content summaries, knowledge-base notes, or final transcript packages. Prefer this workflow even if the user only says "transcribe this video" because the user's standard requires source/subtitle discovery first, a required calibration stage, and Chinese translation outputs when the source is not already Chinese.
---

# Video Transcript Knowledge Package

This skill turns a video into a reliable, knowledge-base-ready package. The user's preference is clear: do not treat raw machine transcription as the final deliverable. First try to find the original source and existing subtitles, then transcribe locally only when needed, then calibrate the transcript, and finally produce both transcript artifacts and a content summary.

## Workspace Assumptions

Do not assume a machine-specific path. Resolve the workspace in this order:

```text
1. $env:VIDEO_TRANSCRIPT_WORKSPACE
2. $env:VIDEOC_HOME
3. ./video-transcript-workspace under the current working directory
```

If the user has a local environment script, load it before running workflow commands. Common examples:

```powershell
. "$env:VIDEO_TRANSCRIPT_WORKSPACE\config\env.ps1"
. "$env:VIDEOC_HOME\config\env.ps1"
```

If the environment is missing or broken, run the environment check script bundled with this skill:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\check_env.ps1
```

Read `references/workflow.md` for the full workflow and file naming standard when you need more detail.

## Core Principle

Final completion requires the final package, not only raw subtitles.

Required final deliverables:

```text
final/transcript_final.md
final/transcript_final.srt
final/transcript_final_zh.md
final/transcript_final_zh.srt
final/summary.md
final/key_terms.md
metadata.json
```

Use raw files only as intermediate evidence:

```text
subtitles/raw.srt
subtitles/transcript_timestamped.txt
subtitles/transcript_plain.txt
review/transcript_review.md
```

## Standard Workflow

1. Resolve the transcript workspace and create a per-video job directory under `jobs`.
2. Probe video metadata with `ffprobe`.
3. Extract representative frames and scene-change frames.
4. OCR the frames for titles, channel names, watermarks, speaker names, and on-screen text.
5. Transcribe only the first 60-90 seconds to get search phrases.
6. Search for the original source when possible.
7. If a YouTube or similar source is found, fetch official or auto-generated subtitles with `yt-dlp`.
8. If no usable source subtitle exists, run local transcription with `ffmpeg` Whisper or `faster-whisper`.
9. Normalize subtitles into draft `.srt`, timestamped text, and plain text.
10. Calibrate the transcript. This is mandatory.
11. Generate the final English transcript/subtitle, Chinese translation transcript/subtitle, key terms, metadata, and summary.

## Source/Subtitles First

Always prefer existing source subtitles over local full-video transcription when they are available.

Use `yt-dlp` for YouTube:

```powershell
yt-dlp --skip-download --write-subs --write-auto-subs --sub-langs "en.*,zh.*,zh-Hans.*,zh-CN.*" --convert-subs srt "URL"
```

If the machine has a global `yt-dlp` config, use it. Otherwise pass explicit options in the command. Common config locations include:

```text
Windows: %APPDATA%\yt-dlp\config.txt
macOS/Linux: ~/.config/yt-dlp/config
```

Subtitle preference:

1. Human-uploaded source subtitles
2. Platform auto subtitles
3. Other source/platform transcripts
4. Local Whisper transcription

## Local Transcription Fallback

Use local transcription only when source subtitles are unavailable, incomplete, or clearly worse.

Default local model location, if using ffmpeg's whisper filter:

```text
$WORKSPACE\models\ggml-small.en.bin
```

Use `ffmpeg` Whisper for quick reliable runs. Use `faster-whisper` for higher quality or future automation when appropriate.

For audio extraction, normalize to:

```text
16kHz / mono / wav / pcm_s16le
```

## Mandatory Calibration

Calibration is not optional. Do not present `raw.srt`, `transcript_plain.txt`, or any unreviewed Whisper output as final.

During calibration:

- Correct proper nouns, product names, technical terms, and speaker names.
- Fix obvious mistranscriptions while preserving the speaker's meaning.
- Fix repeated fragments and broken sentence boundaries.
- Mark uncertain segments in `review/transcript_review.md` when audio/source evidence is ambiguous.
- Use source subtitles, OCR results, video title/description, search results, and audio re-listening as evidence.

Common terms to watch for in AI/programming videos:

```text
Andrej Karpathy
OpenAI
Tesla Autopilot
Claude Code
Cursor
ChatGPT
LLM
agentic
vibe coding
context window
```

## Chinese Translation Requirement

When the source language is not Chinese, produce Chinese translation outputs as part of the final package:

```text
final/transcript_final_zh.srt
final/transcript_final_zh.md
```

Preserve the timing from the calibrated source subtitle whenever possible. Prefer platform-provided Chinese subtitles when they exist and are usable. If no source Chinese subtitle exists, translate from `final/transcript_final.srt` after English calibration.

Translation quality matters. Machine translation is acceptable as a draft, but it must receive a terminology and sanity-check pass before being called final:

- Preserve technical terms when appropriate: `CS230`, `LLM`, `RAG`, `MCP`, `OpenAI`, model names, product names, and course names.
- Use consistent Chinese terms: `大语言模型`, `提示工程`, `少样本`, `零样本`, `检索增强生成`, `智能体工作流`, `多智能体系统`, `评估`, `上下文窗口`.
- Spot-check the opening, several middle sections, the ending, and any lines that are unusually long or repetitive.
- Search for obvious translation failures such as repeated words, ASCII `?`, mojibake, or hallucinated phrases. Fix them in both `.srt` and `.md`.
- If using local translation models, treat the result as machine translation plus light calibration, not as a publication-grade human translation unless a human review pass is explicitly completed.

## Summary Requirement

After transcript calibration, produce `final/summary.md`. The summary is part of the final product because the user wants the result to be understandable and knowledge-base-ready.

Use this structure:

```markdown
# Video Summary: [Title]

## One-Sentence Summary

## Core Themes

## Detailed Notes

### [00:00:00] Section title

## Key Points

## Important Quotes

## Key Terms

## Reusable Knowledge

## Follow-Up Questions

## Knowledge Base Tags
```

Generate the summary from the calibrated transcript, not from raw ASR output.

## Final Response

When done, report the final package paths concisely. Mention whether subtitles came from a source platform or local transcription, whether English calibration was completed, and whether Chinese translation outputs were generated and sanity-checked. If calibration or translation review could not be completed, say so plainly and do not call the job finished.
