from __future__ import annotations

from pathlib import Path

import pandas as pd

from schemas.state import MetricResult, ResourceName


PROJECT_ROOT = Path(__file__).resolve().parents[1]
BENCHMARK_PATH = PROJECT_ROOT / "data" / "benchmark_table.csv"
BASELINE_RESOURCE: ResourceName = "MI300 + 70B"


def load_benchmarks() -> pd.DataFrame:
    return pd.read_csv(BENCHMARK_PATH)


def calculate_metrics(selected_resource: ResourceName) -> MetricResult:
    benchmarks = load_benchmarks().set_index("resource")
    selected = benchmarks.loc[selected_resource]
    baseline = benchmarks.loc[BASELINE_RESOURCE]

    def saved_pct(column: str) -> float:
        return max(0.0, (baseline[column] - selected[column]) / baseline[column] * 100)

    return MetricResult(
        selected_resource=selected_resource,
        baseline_resource=BASELINE_RESOURCE,
        energy_saved_pct=saved_pct("energy"),
        carbon_saved_pct=saved_pct("carbon_units"),
        cost_saved_pct=saved_pct("cost"),
        selected_energy=float(selected["energy"]),
        selected_carbon=float(selected["carbon_units"]),
        selected_cost=float(selected["cost"]),
        selected_latency=float(selected["latency_seconds"]),
    )
