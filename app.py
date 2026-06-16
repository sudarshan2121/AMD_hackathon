from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from PIL import ImageStat
from PIL import Image

from pipeline import run_ecopilot
from utils.energy_calculator import BASELINE_RESOURCE, load_benchmarks
from utils.metrics import add_selection_column, sample_inputs


st.set_page_config(
    page_title="EcoPilot AI",
    page_icon="E",
    layout="wide",
)


PROJECT_ROOT = Path(__file__).resolve().parent


def render_header() -> None:
    st.title("EcoPilot AI")
    st.caption("An Agentic Green AI Runtime for Sustainable Heterogeneous Computing")


def render_sidebar() -> tuple[str, object | None]:
    samples = sample_inputs()
    st.sidebar.header("Demo Controls")
    selected_sample = st.sidebar.selectbox("Sample input", list(samples.keys()))
    use_sample = st.sidebar.button("Load sample")

    default_text = samples[selected_sample] if use_sample else samples["Summarization"]
    request = st.sidebar.text_area("User request", value=default_text, height=180)
    uploaded_image = st.sidebar.file_uploader(
        "Optional image for image understanding",
        type=["png", "jpg", "jpeg", "webp"],
    )
    return request, uploaded_image


def metric_card(label: str, value: str, help_text: str) -> None:
    st.metric(label=label, value=value, help=help_text)


def render_decision_summary(result: dict) -> None:
    metrics = result["metrics"]
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        metric_card("Task Type", result["task_type"].replace("_", " ").title(), "Detected supported workload")
    with col2:
        metric_card("Complexity", result["complexity"].title(), "Estimated workload complexity")
    with col3:
        metric_card("Resource", result["resource"], "Selected simulated route")
    with col4:
        metric_card("Latency", f"{metrics['selected_latency']:.1f}s", "Estimated selected route latency")


def render_task_output(result: dict) -> None:
    st.subheader("Task Output")
    st.caption(f"Execution engine: {result.get('execution_engine', 'Unknown')}")
    st.info(result.get("task_output", "No output generated."))


def render_savings(metrics: dict) -> None:
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Energy Saved", f"{metrics['energy_saved_pct']:.1f}%")
    with col2:
        st.metric("Carbon Saved", f"{metrics['carbon_saved_pct']:.1f}%")
    with col3:
        st.metric("Cost Saved", f"{metrics['cost_saved_pct']:.1f}%")


def render_charts(benchmarks: pd.DataFrame, selected_resource: str) -> None:
    selected_df = add_selection_column(benchmarks, selected_resource)
    selected_df["route"] = selected_df["resource"].where(~selected_df["selected"], selected_df["resource"] + " (selected)")

    left, right = st.columns(2)
    with left:
        energy_chart = px.bar(
            selected_df,
            x="resource",
            y=["energy", "cost", "carbon_units"],
            barmode="group",
            title="Energy, Cost, and Carbon Comparison",
            labels={"value": "Units", "variable": "Metric", "resource": "Resource"},
        )
        st.plotly_chart(energy_chart, use_container_width=True)

    with right:
        latency_chart = px.line(
            selected_df,
            x="resource",
            y="latency_seconds",
            markers=True,
            title="Latency Comparison",
            labels={"latency_seconds": "Latency (seconds)", "resource": "Resource"},
        )
        st.plotly_chart(latency_chart, use_container_width=True)

    pie_col1, pie_col2 = st.columns(2)
    with pie_col1:
        selected_row = selected_df[selected_df["resource"] == selected_resource].iloc[0]
        pie = px.pie(
            names=["Selected Energy", "Energy Avoided"],
            values=[selected_row["energy"], max(0, 100 - selected_row["energy"])],
            title="Energy Footprint vs MI300 Baseline",
        )
        st.plotly_chart(pie, use_container_width=True)

    with pie_col2:
        cost_pie = px.pie(
            names=["Selected Cost", "Cost Avoided"],
            values=[selected_row["cost"], max(0, 10 - selected_row["cost"])],
            title="Cost Footprint vs MI300 Baseline",
        )
        st.plotly_chart(cost_pie, use_container_width=True)


def render_pipeline() -> None:
    st.subheader("Agentic Pipeline")
    cols = st.columns(7)
    steps = [
        "Task Analyzer",
        "Complexity Estimator",
        "Resource Planner",
        "Energy Calculator",
        "Task Executor",
        "Explainability Agent",
        "Dashboard",
    ]
    for col, step in zip(cols, steps):
        col.info(step)


def _dominant_colors(image: Image.Image) -> list[str]:
    thumbnail = image.copy()
    thumbnail.thumbnail((80, 80))
    colors = thumbnail.getcolors(maxcolors=80 * 80)
    if not colors:
        return []

    top_colors = sorted(colors, reverse=True)[:3]
    return [f"#{r:02x}{g:02x}{b:02x}" for _, (r, g, b) in top_colors]


def main() -> None:
    render_header()
    request, uploaded_image = render_sidebar()

    image_width = None
    image_height = None
    image_mode = None
    image_format = None
    image_brightness = None
    image_dominant_colors = None
    if uploaded_image:
        image = Image.open(uploaded_image)
        image_width, image_height = image.size
        image_mode = image.mode
        image_format = image.format
        image_rgb = image.convert("RGB")
        image_brightness = ImageStat.Stat(image_rgb.convert("L")).mean[0]
        image_dominant_colors = _dominant_colors(image_rgb)
        st.image(image, caption=uploaded_image.name, use_container_width=True)
        st.caption(f"Image metadata used for routing: {image_width} x {image_height}px")

    if not request.strip():
        st.warning("Enter a supported translation, summarization, or image understanding request.")
        return

    result = run_ecopilot(
        request=request,
        image_name=uploaded_image.name if uploaded_image else None,
        image_width=image_width,
        image_height=image_height,
        image_mode=image_mode,
        image_format=image_format,
        image_brightness=image_brightness,
        image_dominant_colors=image_dominant_colors,
    )
    benchmarks = load_benchmarks()

    render_decision_summary(result)
    render_task_output(result)
    st.divider()
    render_savings(result["metrics"])

    st.subheader("Resource Decision")
    st.success(result["reason"])
    st.write(result["explanation"])

    st.subheader("Benchmark Table")
    st.dataframe(
        benchmarks.assign(selected=benchmarks["resource"].eq(result["resource"])),
        use_container_width=True,
        hide_index=True,
    )

    render_charts(benchmarks, result["resource"])

    st.subheader("Optimization Baseline")
    st.write(f"Savings are calculated against the simulated high-end baseline: **{BASELINE_RESOURCE}**.")
    render_pipeline()


if __name__ == "__main__":
    main()
