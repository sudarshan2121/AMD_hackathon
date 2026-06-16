from __future__ import annotations

import re

from schemas.state import TaskAnalysis


TRANSLATION_HINTS = {
    "translate",
    "translation",
    "convert to hindi",
    "convert to english",
    "french",
    "spanish",
    "german",
    "tamil",
    "telugu",
    "marathi",
    "hindi",
}

SUMMARY_HINTS = {
    "summarize",
    "summary",
    "brief",
    "shorten",
    "key points",
    "abstract",
    "tl;dr",
}

IMAGE_HINTS = {
    "image",
    "photo",
    "picture",
    "diagram",
    "screenshot",
    "chart",
    "visual",
    "caption",
}


def analyze_task(user_request: str, has_image: bool = False) -> TaskAnalysis:
    """Classify supported tasks with deterministic rules for demo reliability."""
    text = user_request.lower().strip()

    if has_image or any(hint in text for hint in IMAGE_HINTS):
        return TaskAnalysis(task_type="image_analysis")

    if any(hint in text for hint in TRANSLATION_HINTS):
        return TaskAnalysis(task_type="translation")

    if any(hint in text for hint in SUMMARY_HINTS):
        return TaskAnalysis(task_type="summarization")

    # Long prose defaults to summarization, the safest supported fallback.
    word_count = len(re.findall(r"\w+", text))
    if word_count > 40:
        return TaskAnalysis(task_type="summarization")

    return TaskAnalysis(task_type="translation")
