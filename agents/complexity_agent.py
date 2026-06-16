from __future__ import annotations

import re

from schemas.state import ComplexityAnalysis, TaskType


def estimate_complexity(
    user_request: str,
    task_type: TaskType,
    has_image: bool = False,
    image_width: int | None = None,
    image_height: int | None = None,
) -> ComplexityAnalysis:
    """Estimate workload complexity from task type, length, and visual input."""
    words = re.findall(r"\w+", user_request)
    word_count = len(words)

    if task_type == "image_analysis":
        megapixels = 0.0
        if image_width and image_height:
            megapixels = (image_width * image_height) / 1_000_000

        if megapixels >= 2.0 or word_count > 35:
            return ComplexityAnalysis(complexity="high")
        if megapixels < 0.4 and word_count <= 12:
            return ComplexityAnalysis(complexity="low")
        return ComplexityAnalysis(complexity="medium")

    if task_type == "summarization":
        if word_count > 220:
            return ComplexityAnalysis(complexity="high")
        if word_count > 70:
            return ComplexityAnalysis(complexity="medium")
        return ComplexityAnalysis(complexity="low")

    if word_count > 100:
        return ComplexityAnalysis(complexity="medium")

    return ComplexityAnalysis(complexity="low")
