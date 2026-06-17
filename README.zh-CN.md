# Video Transcript Knowledge Package

中文 | [English](README.md)

一个可复用的 Codex / Claude 风格 skill，用来把本地或在线视频处理成“可校准、可回看、可入库”的视频知识包。

它适合处理长视频、技术课程、访谈、公开课、讲座和播客视频。核心思路是：**优先寻找原始来源和现成字幕，找不到再本地转录；转录后必须校准；最终同时输出英文稿、中文字幕、纪要、术语表和元数据。**

## 最终产物

每个视频任务最终应包含：

```text
metadata.json
final/transcript_final.md
final/transcript_final.srt
final/transcript_final_zh.md
final/transcript_final_zh.srt
final/summary.md
final/key_terms.md
```

中间过程文件通常放在：

```text
frames/
audio/
source/
subtitles/
review/
```

## 工作流

1. 读取视频元数据。
2. 抽取关键帧。
3. 对关键帧做 OCR，寻找标题、频道、讲者、水印等线索。
4. 只转录前 60-90 秒，用来生成搜索关键词。
5. 搜索原始来源。
6. 优先使用平台字幕，例如 YouTube / Bilibili 字幕。
7. 如果没有可用源字幕，再使用本地 Whisper / faster-whisper 转录。
8. 统一整理为 SRT 和可读文本。
9. 校准转录稿。
10. 对非中文视频生成中文翻译稿和中文字幕。
11. 生成纪要、术语表和元数据，方便存入知识库。

## 推荐依赖

核心依赖：

```text
ffmpeg / ffprobe
yt-dlp
Python 3.11+
```

建议安装：

```text
Tesseract OCR
ImageMagick
opencv-python
scenedetect
rapidocr-onnxruntime
faster-whisper
argostranslate
```

Windows 上可以用 `winget` 安装系统工具：

```powershell
winget install Gyan.FFmpeg
winget install yt-dlp.yt-dlp
winget install UB-Mannheim.TesseractOCR
winget install ImageMagick.ImageMagick
```

安装 Python 包：

```powershell
python -m venv .venv-transcribe
.\.venv-transcribe\Scripts\python.exe -m pip install -r requirements.txt
```

## 工作区设置

建议为所有视频任务建立一个固定工作区：

```text
video-transcript-workspace/
  config/
  jobs/
  models/
  scripts/
  sources/
  tessdata/
```

复制示例配置：

```powershell
Copy-Item .\examples\env.example.ps1 D:\video-transcript-workspace\config\env.ps1
```

然后按你的机器路径修改 `config/env.ps1`。

skill 会按以下顺序寻找工作区：

```text
1. VIDEO_TRANSCRIPT_WORKSPACE
2. VIDEOC_HOME
3. 当前目录下的 ./video-transcript-workspace
```

PowerShell 示例：

```powershell
$env:VIDEO_TRANSCRIPT_WORKSPACE = "D:\video-transcript-workspace"
. "$env:VIDEO_TRANSCRIPT_WORKSPACE\config\env.ps1"
```

## 安装为 Skill

把本目录复制到你的本地 skills 目录。

示例：

```powershell
Copy-Item -Recurse .\video-transcript-knowledge-package "$HOME\.agents\skills\video-transcript-knowledge-package"
```

之后你可以对 Codex / Claude 说：

```text
帮我转录这个视频，并做成知识包。
```

或：

```text
用 video-transcript-knowledge-package 流程处理这个文件。
```

## 辅助脚本

### 环境检查

`scripts/check_env.ps1`

检查常用工具是否可用，以及工作区结构是否存在。

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\check_env.ps1
```

### 本地中文字幕翻译

`scripts/translate_srt_argos.py`

使用本地 Argos Translate，把已经校准过的英文 SRT 翻译成简体中文 SRT 和 Markdown。

```powershell
python .\scripts\translate_srt_argos.py `
  --input .\final\transcript_final.srt `
  --srt-output .\final\transcript_final_zh.srt `
  --md-output .\final\transcript_final_zh.md `
  --title "中文转录稿：视频标题" `
  --source "https://example.com/original-video" `
  --terms .\examples\terms.example.txt
```

注意：这个脚本生成的是机器翻译底稿。正式使用前仍需要做抽样检查，尤其要检查重复词、乱码、ASCII `?`、术语错误和异常长字幕。

## 质量标准

原始 ASR 不是最终稿。

只有满足以下条件时，一个任务才算完成：

- 已尝试寻找原始来源和现成字幕。
- 已校准转录稿。
- 非中文视频已生成中文翻译稿和中文字幕。
- 中文字幕已做基本质量检查。
- 已生成 `summary.md`、`key_terms.md` 和 `metadata.json`。

## 开源协议

MIT。见 [LICENSE](LICENSE)。
