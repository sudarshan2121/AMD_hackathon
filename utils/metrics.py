from __future__ import annotations

import pandas as pd


def add_selection_column(benchmarks: pd.DataFrame, selected_resource: str) -> pd.DataFrame:
    output = benchmarks.copy()
    output["selected"] = output["resource"].eq(selected_resource)
    return output


def sample_inputs() -> dict[str, str]:
    return {
        "Translation": "Translate this sentence to Hindi: Renewable energy makes AI infrastructure more sustainable.",
        "Summarization": (
            "Summarize the following: Enterprises often route every AI workload to GPUs, even when smaller CPU-hosted "
            "models can complete simple translation or summarization tasks. This increases energy, cost, and carbon "
            "emissions without meaningful quality improvements."
        ),
        "Image Understanding": "Analyze the uploaded image and describe the sustainability-related objects or patterns.",
    }
