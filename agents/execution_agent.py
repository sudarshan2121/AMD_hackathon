from __future__ import annotations

import os
import re
from collections import Counter

from openai import OpenAI

from schemas.state import TaskExecution, TaskType


HINDI_WORDS = {
    "renewable": "navikaraney",
    "energy": "urja",
    "makes": "banati hai",
    "ai": "AI",
    "infrastructure": "infrastructure",
    "more": "adhik",
    "sustainable": "sustainable",
    "green": "green",
    "computing": "computing",
    "carbon": "carbon",
    "cost": "lagat",
    "reduce": "kam karna",
    "saves": "bachata hai",
}


def execute_task(
    task_type: TaskType,
    request: str,
    image_name: str | None = None,
    image_width: int | None = None,
    image_height: int | None = None,
    image_mode: str | None = None,
    image_format: str | None = None,
    image_brightness: float | None = None,
    image_dominant_colors: list[str] | None = None,
) -> TaskExecution:
    """Generate the actual user-facing task output."""
    llm_result = _try_vllm(task_type, request)
    if llm_result:
        return TaskExecution(output=llm_result, engine="vLLM OpenAI-compatible endpoint")

    if task_type == "summarization":
        return TaskExecution(output=_summarize(request), engine="Local extractive summarizer")

    if task_type == "translation":
        return TaskExecution(output=_translate(request), engine="Local lightweight translation fallback")

    return TaskExecution(
        output=_analyze_image(
            image_name=image_name,
            image_width=image_width,
            image_height=image_height,
            image_mode=image_mode,
            image_format=image_format,
            image_brightness=image_brightness,
            image_dominant_colors=image_dominant_colors,
        ),
        engine="Local image metadata and pixel analyzer",
    )


def _try_vllm(task_type: TaskType, request: str) -> str | None:
    base_url = os.getenv("ECOPILOT_VLLM_BASE_URL")
    model = os.getenv("ECOPILOT_MODEL", "Qwen3-8B")
    api_key = os.getenv("ECOPILOT_API_KEY", "EMPTY")

    if not base_url or task_type == "image_analysis":
        return None

    system_prompt = (
        "You are EcoPilot AI. Complete only the requested translation or summarization task. "
        "Return the final answer without extra commentary."
    )

    try:
        client = OpenAI(base_url=base_url, api_key=api_key)
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": request},
            ],
            temperature=0.2,
            max_tokens=350,
        )
        return response.choices[0].message.content.strip()
    except Exception:
        return None


def _summarize(request: str) -> str:
    text = _strip_instruction(request)
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    sentences = [sentence.strip() for sentence in sentences if len(sentence.strip()) > 20]

    if not sentences:
        return text[:280] + ("..." if len(text) > 280 else "")

    words = [word.lower() for word in re.findall(r"[A-Za-z]{4,}", text)]
    common = Counter(words)

    scored = []
    for index, sentence in enumerate(sentences):
        score = sum(common[word.lower()] for word in re.findall(r"[A-Za-z]{4,}", sentence))
        score += max(0, 3 - index)
        scored.append((score, index, sentence))

    top_count = 2 if len(sentences) <= 5 else 3
    selected = sorted(sorted(scored, reverse=True)[:top_count], key=lambda item: item[1])
    return " ".join(sentence for _, _, sentence in selected)


def _translate(request: str) -> str:
    text = _strip_instruction(request)
    words = re.findall(r"\w+|[^\w\s]", text)
    translated = []

    for word in words:
        lower = word.lower()
        translated.append(HINDI_WORDS.get(lower, word))

    return (
        "Local fallback translation preview: "
        + " ".join(translated).replace(" ,", ",").replace(" .", ".").replace(" :", ":")
    )


def _analyze_image(
    image_name: str | None,
    image_width: int | None,
    image_height: int | None,
    image_mode: str | None,
    image_format: str | None,
    image_brightness: float | None,
    image_dominant_colors: list[str] | None,
) -> str:
    if not image_name:
        return "No image was uploaded. Upload an image to run local image analysis."

    megapixels = 0.0
    if image_width and image_height:
        megapixels = image_width * image_height / 1_000_000

    brightness_label = "balanced"
    if image_brightness is not None:
        if image_brightness < 85:
            brightness_label = "dark"
        elif image_brightness > 170:
            brightness_label = "bright"

    colors = ", ".join(image_dominant_colors or [])
    return (
        f"Image analysis for {image_name}: format={image_format}, mode={image_mode}, "
        f"resolution={image_width}x{image_height}px ({megapixels:.2f} MP), "
        f"overall brightness={brightness_label}"
        + (f", dominant colors={colors}." if colors else ".")
        + " This local analyzer uses image metadata and pixel statistics; connect a vision-language model for semantic object-level understanding."
    )


def _strip_instruction(request: str) -> str:
    cleaned = re.sub(r"^(summarize|translate|convert|briefly summarize)\b[^:]*:\s*", "", request.strip(), flags=re.I)
    return cleaned.strip() or request.strip()
