# EcoPilot AI

**An Agentic Green AI Runtime for Sustainable Heterogeneous Computing**

EcoPilot AI is a hackathon-ready Streamlit MVP for the TCS x AMD Hackathon track: Agentic AI + Sustainability. It simulates an agentic runtime that decides whether an AI workload should run on a CPU route, GPU route, or MI300 large-model route.

The app now also produces a real task output:

- Translation: local fallback translation preview, or vLLM output if configured
- Summarization: local extractive summary, or vLLM output if configured
- Image Understanding: local image metadata and pixel-statistics analysis

The project supports only:

- Translation
- Summarization
- Image Understanding

## Quick Start

```bash
pip install -r requirements.txt
streamlit run app.py
```

Or:

```bash
bash setup.sh
streamlit run app.py
```

## Project Structure

```text
EcoPilotAI/
  app.py
  pipeline.py
  requirements.txt
  setup.sh
  README.md
  agents/
    task_agent.py
    complexity_agent.py
    planner_agent.py
    explain_agent.py
  schemas/
    state.py
  utils/
    energy_calculator.py
    metrics.py
  prompts/
    task_prompt.txt
    planner_prompt.txt
    explain_prompt.txt
  data/
    benchmark_table.csv
  outputs/
  diagrams/
    architecture.mmd
```

## Architecture

```mermaid
flowchart TD
    A[User Request] --> B[Task Analyzer Agent]
    B --> C[Complexity Estimator Agent]
    C --> D[Resource Planner Agent]
    D --> E[Energy Calculator]
    E --> F[Task Execution Agent]
    F --> G[Explainability Agent]
    G --> H[Streamlit Dashboard]
```

## Simulated Resource Benchmarks

| Resource | Energy | Cost | Latency |
|---|---:|---:|---:|
| CPU + Phi4 | 10 | 1 | 2.0 sec |
| GPU + Qwen3-8B | 40 | 5 | 1.0 sec |
| MI300 + 70B | 100 | 10 | 0.7 sec |

Savings are calculated against the MI300 + 70B baseline.

## Sample Inputs

Translation:

```text
Translate this sentence to Hindi: Renewable energy makes AI infrastructure more sustainable.
```

Summarization:

```text
Summarize the following: Enterprises often route every AI workload to GPUs, even when smaller CPU-hosted models can complete simple translation or summarization tasks. This increases energy, cost, and carbon emissions without meaningful quality improvements.
```

Image Understanding:

```text
Analyze the uploaded image and describe the sustainability-related objects or patterns.
```

## Sample Outputs

Translation sample:

```json
{
  "task_type": "translation",
  "complexity": "low",
  "resource": "CPU + Phi4",
  "energy_saved_pct": 90.0,
  "carbon_saved_pct": 90.0,
  "cost_saved_pct": 90.0
}
```

Image understanding sample:

```json
{
  "task_type": "image_analysis",
  "complexity": "medium",
  "resource": "GPU + Qwen3-8B",
  "energy_saved_pct": 60.0,
  "carbon_saved_pct": 60.0,
  "cost_saved_pct": 50.0
}
```

## AMD Hackathon Notes

The MVP is designed to run reliably in the preferred AMD environment:

- Default ROCm + vLLM environment
- AMD Instinct MI300
- Qwen3-8B as the single primary model strategy

For demo reliability, the submitted Streamlit application uses deterministic local routing logic and simulated benchmarks. It also generates visible task outputs locally, so judges can test the complete flow even if the GPU window is unavailable.

## Optional vLLM Configuration

If a vLLM OpenAI-compatible server is running, EcoPilot AI can use it for translation and summarization.

Example:

```bash
export ECOPILOT_VLLM_BASE_URL="http://localhost:8000/v1"
export ECOPILOT_MODEL="Qwen3-8B"
export ECOPILOT_API_KEY="EMPTY"
streamlit run app.py
```

On Windows PowerShell:

```powershell
$env:ECOPILOT_VLLM_BASE_URL="http://localhost:8000/v1"
$env:ECOPILOT_MODEL="Qwen3-8B"
$env:ECOPILOT_API_KEY="EMPTY"
streamlit run app.py
```

If these variables are not set, the app automatically uses local fallback execution.

For AMD MI300 real-model setup, see `AMD_VLLM_REAL_MODEL_SETUP.md`.

## Testing Instructions

Run the syntax check:

```bash
python -m compileall .
```

Run the app:

```bash
streamlit run app.py
```

Then test:

1. Load the Translation sample.
2. Load the Summarization sample.
3. Upload any `.png`, `.jpg`, `.jpeg`, or `.webp` image and use the Image Understanding sample.
4. Confirm the dashboard shows task type, complexity, selected resource, savings metrics, benchmark table, bar chart, line chart, and pie charts.
5. Confirm the `Task Output` section shows a generated translation, summary, or image analysis.
