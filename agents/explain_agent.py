from __future__ import annotations

from schemas.state import Complexity, ResourceName, TaskType


def explain_decision(
    task_type: TaskType,
    complexity: Complexity,
    resource: ResourceName,
    energy_saved_pct: float,
    carbon_saved_pct: float,
    cost_saved_pct: float,
) -> str:
    """Create a concise human-readable explanation for dashboard display."""
    if resource == "CPU + Phi4":
        return (
            f"EcoPilot selected CPU + Phi4 because this {task_type.replace('_', ' ')} task is {complexity} complexity. "
            f"The smaller simulated route preserves acceptable quality while saving {energy_saved_pct:.1f}% energy, "
            f"{carbon_saved_pct:.1f}% carbon, and {cost_saved_pct:.1f}% cost versus the MI300 large-model baseline."
        )

    if resource == "GPU + Qwen3-8B":
        return (
            f"EcoPilot selected GPU + Qwen3-8B because this {complexity} complexity {task_type.replace('_', ' ')} "
            f"benefits from acceleration, but does not require the most expensive MI300 large-model route. "
            f"It saves {energy_saved_pct:.1f}% energy, {carbon_saved_pct:.1f}% carbon, and {cost_saved_pct:.1f}% cost versus baseline."
        )

    return (
        f"EcoPilot selected MI300 + 70B because this {task_type.replace('_', ' ')} task is {complexity} complexity "
        "and needs the highest simulated capability. Sustainability savings are lower because quality and latency are prioritized."
    )
