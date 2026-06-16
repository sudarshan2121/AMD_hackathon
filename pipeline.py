from __future__ import annotations

from langgraph.graph import END, StateGraph

from agents.complexity_agent import estimate_complexity
from agents.explain_agent import explain_decision
from agents.execution_agent import execute_task
from agents.planner_agent import plan_resource
from agents.task_agent import analyze_task
from schemas.state import EcoPilotState
from utils.energy_calculator import calculate_metrics


def task_node(state: EcoPilotState) -> EcoPilotState:
    analysis = analyze_task(state["request"], has_image=bool(state.get("image_name")))
    state["task_type"] = analysis.task_type
    return state


def complexity_node(state: EcoPilotState) -> EcoPilotState:
    analysis = estimate_complexity(
        state["request"],
        state["task_type"],
        has_image=bool(state.get("image_name")),
        image_width=state.get("image_width"),
        image_height=state.get("image_height"),
    )
    state["complexity"] = analysis.complexity
    return state


def planner_node(state: EcoPilotState) -> EcoPilotState:
    plan = plan_resource(state["task_type"], state["complexity"])
    state["resource"] = plan.resource
    state["reason"] = plan.reason
    return state


def energy_node(state: EcoPilotState) -> EcoPilotState:
    metrics = calculate_metrics(state["resource"])
    state["metrics"] = metrics.model_dump()
    return state


def execution_node(state: EcoPilotState) -> EcoPilotState:
    execution = execute_task(
        task_type=state["task_type"],
        request=state["request"],
        image_name=state.get("image_name"),
        image_width=state.get("image_width"),
        image_height=state.get("image_height"),
        image_mode=state.get("image_mode"),
        image_format=state.get("image_format"),
        image_brightness=state.get("image_brightness"),
        image_dominant_colors=state.get("image_dominant_colors"),
    )
    state["task_output"] = execution.output
    state["execution_engine"] = execution.engine
    return state


def explain_node(state: EcoPilotState) -> EcoPilotState:
    metrics = state["metrics"]
    state["explanation"] = explain_decision(
        task_type=state["task_type"],
        complexity=state["complexity"],
        resource=state["resource"],
        energy_saved_pct=metrics["energy_saved_pct"],
        carbon_saved_pct=metrics["carbon_saved_pct"],
        cost_saved_pct=metrics["cost_saved_pct"],
    )
    return state


def build_graph():
    graph = StateGraph(EcoPilotState)
    graph.add_node("task_analyzer", task_node)
    graph.add_node("complexity_estimator", complexity_node)
    graph.add_node("resource_planner", planner_node)
    graph.add_node("energy_calculator", energy_node)
    graph.add_node("task_executor", execution_node)
    graph.add_node("explainability_agent", explain_node)

    graph.set_entry_point("task_analyzer")
    graph.add_edge("task_analyzer", "complexity_estimator")
    graph.add_edge("complexity_estimator", "resource_planner")
    graph.add_edge("resource_planner", "energy_calculator")
    graph.add_edge("energy_calculator", "task_executor")
    graph.add_edge("task_executor", "explainability_agent")
    graph.add_edge("explainability_agent", END)
    return graph.compile()


def run_ecopilot(
    request: str,
    image_name: str | None = None,
    image_width: int | None = None,
    image_height: int | None = None,
    image_mode: str | None = None,
    image_format: str | None = None,
    image_brightness: float | None = None,
    image_dominant_colors: list[str] | None = None,
) -> EcoPilotState:
    app = build_graph()
    return app.invoke(
        {
            "request": request,
            "image_name": image_name,
            "image_width": image_width,
            "image_height": image_height,
            "image_mode": image_mode,
            "image_format": image_format,
            "image_brightness": image_brightness,
            "image_dominant_colors": image_dominant_colors,
        }
    )
