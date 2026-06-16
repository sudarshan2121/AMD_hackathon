from __future__ import annotations

from schemas.state import Complexity, ResourcePlan, TaskType


def plan_resource(task_type: TaskType, complexity: Complexity) -> ResourcePlan:
    """Choose a simulated resource that balances quality with sustainability."""
    if task_type == "image_analysis" and complexity == "low":
        return ResourcePlan(
            resource="GPU + Qwen3-8B",
            reason="The image request is lightweight, so Qwen3-8B on GPU gives enough visual reasoning capability without using the largest MI300 route.",
        )

    if task_type == "translation" and complexity == "low":
        return ResourcePlan(
            resource="CPU + Phi4",
            reason="The request is simple text translation, so a compact CPU route is sufficient and avoids unnecessary GPU energy.",
        )

    if task_type == "summarization" and complexity in {"low", "medium"}:
        return ResourcePlan(
            resource="CPU + Phi4",
            reason="The text workload can be handled by a smaller model with acceptable latency and the lowest cost.",
        )

    if task_type == "image_analysis" and complexity == "high":
        return ResourcePlan(
            resource="MI300 + 70B",
            reason="The image task appears complex, so the simulated MI300 route prioritizes accuracy and multimodal reasoning speed.",
        )

    if complexity == "high":
        return ResourcePlan(
            resource="GPU + Qwen3-8B",
            reason="The task is high complexity, but Qwen3-8B on GPU is enough for strong quality without jumping to the largest route.",
        )

    return ResourcePlan(
        resource="GPU + Qwen3-8B",
        reason="The task benefits from GPU acceleration, while Qwen3-8B keeps energy and cost below the MI300 large-model route.",
    )
