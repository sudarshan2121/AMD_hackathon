from __future__ import annotations

from typing import Literal, Optional, TypedDict

from pydantic import BaseModel, Field


TaskType = Literal["translation", "summarization", "image_analysis"]
Complexity = Literal["low", "medium", "high"]
ResourceName = Literal["CPU + Phi4", "GPU + Qwen3-8B", "MI300 + 70B"]


class TaskAnalysis(BaseModel):
    task_type: TaskType = Field(description="Supported task category")


class ComplexityAnalysis(BaseModel):
    complexity: Complexity = Field(description="Estimated workload complexity")


class ResourcePlan(BaseModel):
    resource: ResourceName
    reason: str


class TaskExecution(BaseModel):
    output: str
    engine: str


class MetricResult(BaseModel):
    selected_resource: ResourceName
    baseline_resource: ResourceName
    energy_saved_pct: float
    carbon_saved_pct: float
    cost_saved_pct: float
    selected_energy: float
    selected_carbon: float
    selected_cost: float
    selected_latency: float


class EcoPilotState(TypedDict, total=False):
    request: str
    image_name: Optional[str]
    image_width: Optional[int]
    image_height: Optional[int]
    image_mode: Optional[str]
    image_format: Optional[str]
    image_brightness: Optional[float]
    image_dominant_colors: Optional[list[str]]
    task_type: TaskType
    complexity: Complexity
    resource: ResourceName
    reason: str
    task_output: str
    execution_engine: str
    explanation: str
    metrics: dict
