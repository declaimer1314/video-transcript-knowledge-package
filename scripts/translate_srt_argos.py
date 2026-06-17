import argparse
import re
from pathlib import Path

import argostranslate.translate


def parse_srt(text: str):
    blocks = re.split(r"\r?\n\r?\n", text.strip())
    for block in blocks:
        lines = [line.rstrip() for line in re.split(r"\r?\n", block) if line.strip()]
        if len(lines) < 3:
            continue
        timing = lines[1]
        subtitle = " ".join(lines[2:]).strip()
        start, end = [part.strip() for part in timing.split("-->")]
        yield start, end, subtitle


def to_seconds(ts: str) -> float:
    hms, ms = ts.split(",")
    h, m, s = hms.split(":")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


def group_segments(segments, max_chars=220, max_seconds=9.0):
    groups = []
    current = []
    current_chars = 0
    for start, end, text in segments:
        if not current:
            current = [{"start": start, "end": end, "text": text}]
            current_chars = len(text)
            continue

        proposed_duration = to_seconds(end) - to_seconds(current[0]["start"])
        previous_text = current[-1]["text"].strip()
        should_close = (
            previous_text.endswith((".", "?", "!"))
            or current_chars + len(text) > max_chars
            or proposed_duration > max_seconds
        )
        if should_close:
            groups.append(current)
            current = [{"start": start, "end": end, "text": text}]
            current_chars = len(text)
        else:
            current.append({"start": start, "end": end, "text": text})
            current_chars += len(text) + 1
    if current:
        groups.append(current)
    return groups


def load_terms(path: str | None):
    terms = {
        "LLM": "LLM",
        "LLMs": "LLM",
        "RAG": "RAG",
        "RAGs": "RAG",
        "MCP": "MCP",
        "GPT": "GPT",
        "OpenAI": "OpenAI",
    }
    if not path:
        return terms
    term_path = Path(path)
    if not term_path.exists():
        raise FileNotFoundError(f"Term file not found: {term_path}")
    for line in term_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" in line:
            src, dst = line.split("=", 1)
            terms[src.strip()] = dst.strip()
        else:
            terms[line] = line
    return terms


def protect_terms(text: str, terms: dict[str, str]) -> str:
    for src, dst in sorted(terms.items(), key=lambda item: len(item[0]), reverse=True):
        text = re.sub(rf"\b{re.escape(src)}\b", dst, text)
    return text


def polish_zh(text: str) -> str:
    replacements = {
        "大型语言模型": "大语言模型",
        "深层学习": "深度学习",
        "深层神经网络": "深度神经网络",
        "代理工作流": "智能体工作流",
        "代理式工作流": "智能体式工作流",
        "代理系统": "智能体系统",
        "多代理": "多智能体",
        "零镜头": "零样本",
        "少镜头": "少样本",
        "一次性": "单样本",
        "检索增强一代": "检索增强生成",
        "检索 - 增强一代": "检索增强生成",
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"(?<=[\u4e00-\u9fff])[.]", "。", text)
    text = re.sub(r"(?<=[\u4e00-\u9fff]),", "，", text)
    text = re.sub(r",(?=[\u4e00-\u9fff])", "，", text)
    return text.replace(" 。", "。").replace(" ，", "，")


def fix_ascii_questions(text: str) -> str:
    question_words = (
        "如何",
        "什么",
        "为什么",
        "吗",
        "是不是",
        "是否",
        "能否",
        "有没有",
        "怎么",
        "谁",
        "哪里",
        "哪",
        "多少",
        "几",
    )
    while "?" in text:
        pos = text.find("?")
        before = text[:pos]
        after = text[pos + 1 :]
        if after.strip():
            replacement = "，"
        else:
            replacement = "？" if any(word in before for word in question_words) else "。"
        text = before + replacement + after
    return text


def wrap_zh(text: str, width: int = 22):
    if len(text) <= width:
        return text
    parts = []
    current = ""
    for char in text:
        current += char
        if len(current) >= width and char in "，。？！；：、 ":
            parts.append(current.strip())
            current = ""
    if current:
        parts.append(current.strip())
    return "\n".join(parts)


def main():
    parser = argparse.ArgumentParser(description="Translate calibrated SRT subtitles to Simplified Chinese with Argos Translate.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--srt-output", required=True)
    parser.add_argument("--md-output", required=True)
    parser.add_argument("--title", default="Translated Transcript")
    parser.add_argument("--source", default="")
    parser.add_argument("--terms", help="Optional UTF-8 term file. Use one term per line, or source=target.")
    args = parser.parse_args()

    terms = load_terms(args.terms)
    source = Path(args.input).read_text(encoding="utf-8-sig")
    groups = group_segments(list(parse_srt(source)))

    translated_blocks = []
    md_lines = [
        f"# {args.title}",
        "",
    ]
    if args.source:
        md_lines.extend([f"Source: {args.source}", ""])
    md_lines.extend(
        [
            "Language: Chinese translation from calibrated source subtitles",
            "Subtitle timing: preserved from source SRT",
            "",
            "## Chinese Transcript",
            "",
        ]
    )

    for output_index, group in enumerate(groups, start=1):
        start = group[0]["start"]
        end = group[-1]["end"]
        subtitle = " ".join(item["text"] for item in group)
        prepared = protect_terms(subtitle, terms)
        translated = argostranslate.translate.translate(prepared, "en", "zh")
        translated = fix_ascii_questions(polish_zh(translated))
        translated_blocks.append(f"{output_index}\n{start} --> {end}\n{wrap_zh(translated)}")
        md_lines.append(f"[{start.split(',')[0]}] {translated}")
        if output_index % 50 == 0:
            print(f"translated {output_index}/{len(groups)}")

    Path(args.srt_output).write_text("\n\n".join(translated_blocks) + "\n", encoding="utf-8")
    Path(args.md_output).write_text("\n".join(md_lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
