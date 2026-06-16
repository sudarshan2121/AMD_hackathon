# EcoPilot AI - Real AMD MI300 + vLLM Setup

Use this guide when you want EcoPilot AI to call a real local model server instead of only using local fallback execution.

## What This Enables

With vLLM running, EcoPilot AI can use the real model for:

- Translation
- Summarization

The app still uses the same Streamlit dashboard and agentic routing flow.

## Important Note About Image Understanding

Qwen3-8B is a text model unless your environment provides a vision-capable Qwen variant. Real semantic image understanding requires a vision-language model such as a Qwen-VL / Qwen2.5-VL style model.

If the hackathon rule strictly requires one model only and that model is Qwen3-8B, keep image understanding as the local metadata/pixel analysis fallback.

## Folder Location

Your AMD environment project path:

```bash
shared/EcoPilotAI
```

Go to the folder:

```bash
cd shared/EcoPilotAI
```

## Terminal 1 - Start vLLM Server

Run this in the AMD GPU environment:

```bash
vllm serve Qwen/Qwen3-8B \
  --host 0.0.0.0 \
  --port 8000 \
  --served-model-name Qwen3-8B
```

If the model is already downloaded locally, replace `Qwen/Qwen3-8B` with the local model path.

Example:

```bash
vllm serve /shared/models/Qwen3-8B \
  --host 0.0.0.0 \
  --port 8000 \
  --served-model-name Qwen3-8B
```

Keep this terminal running.

## Terminal 2 - Configure EcoPilot AI

Open a second terminal:

```bash
cd shared/EcoPilotAI
```

Create and activate environment:

```bash
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

Set vLLM connection variables:

```bash
export ECOPILOT_VLLM_BASE_URL="http://localhost:8000/v1"
export ECOPILOT_MODEL="Qwen3-8B"
export ECOPILOT_API_KEY="EMPTY"
```

Run Streamlit:

```bash
streamlit run app.py
```

## Jupyter Proxy URL

If you are using Jupyter, Streamlit may need to be opened through the proxy URL:

```text
https://<your-jupyter-host>/proxy/8501/
```

If port `8501` is busy:

```bash
streamlit run app.py --server.port 8502
```

Then open:

```text
https://<your-jupyter-host>/proxy/8502/
```

## Verify vLLM Is Working

Before running Streamlit, test the vLLM endpoint:

```bash
python - <<'PY'
from openai import OpenAI

client = OpenAI(base_url="http://localhost:8000/v1", api_key="EMPTY")
response = client.chat.completions.create(
    model="Qwen3-8B",
    messages=[
        {"role": "user", "content": "Summarize: Green AI reduces energy, cost, and carbon emissions."}
    ],
    max_tokens=100,
    temperature=0.2,
)
print(response.choices[0].message.content)
PY
```

If this prints a model response, EcoPilot AI can use the real model.

## What Judges Will See

In the Streamlit app, the `Task Output` section will show:

```text
Execution engine: vLLM OpenAI-compatible endpoint
```

That confirms the app is using the real vLLM server.

If vLLM is not reachable, the app automatically falls back to local execution so the demo does not crash.

## Quick Command Summary

Terminal 1:

```bash
vllm serve Qwen/Qwen3-8B --host 0.0.0.0 --port 8000 --served-model-name Qwen3-8B
```

Terminal 2:

```bash
cd shared/EcoPilotAI
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
export ECOPILOT_VLLM_BASE_URL="http://localhost:8000/v1"
export ECOPILOT_MODEL="Qwen3-8B"
export ECOPILOT_API_KEY="EMPTY"
streamlit run app.py
```

