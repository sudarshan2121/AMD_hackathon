# EcoPilot AI - AMD GPU Run Instructions

This document explains how to run EcoPilot AI on the AMD hackathon environment when the project is placed inside the shared folder:

```text
shared/EcoPilotAI/
```

## 1. Open Terminal

Open a terminal in the AMD environment or Jupyter terminal.

## 2. Go to the Project Folder

```bash
cd shared/EcoPilotAI
```

If your terminal starts from a different location, use:

```bash
cd ~/shared/EcoPilotAI
```

## 3. Check Python

```bash
python --version
```

Python 3.10 or newer is recommended.

## 4. Create a Virtual Environment

```bash
python -m venv .venv
```

## 5. Activate the Virtual Environment

```bash
source .venv/bin/activate
```

After activation, the terminal should show `(.venv)` before the prompt.

## 6. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

## 7. Run Streamlit

```bash
streamlit run app.py
```

Streamlit will print a local URL, usually:

```text
http://localhost:8501
```

Open that URL in the browser provided by the AMD/Jupyter environment.

## 8. If Running From Jupyter

If the environment provides a forwarded URL, use the URL shown by Streamlit in the terminal or the Jupyter proxy URL.

Common format:

```text
https://<your-jupyter-host>/proxy/8501/
```

If port `8501` is already busy, run:

```bash
streamlit run app.py --server.port 8502
```

Then open:

```text
https://<your-jupyter-host>/proxy/8502/
```

## 9. Demo Steps

Use the left sidebar in the Streamlit app.

1. Select `Translation`, then click `Load sample`.
2. Confirm the selected route is usually `CPU + Phi4`.
3. Select `Summarization`, then click `Load sample`.
4. Confirm the dashboard shows task type, complexity, resource, energy savings, carbon savings, cost savings, and charts.
5. Select `Image Understanding`.
6. Upload any `.png`, `.jpg`, `.jpeg`, or `.webp` image.
7. Confirm the selected route changes based on image complexity.

## 10. Expected Output

The app displays:

- Task Type
- Complexity
- Resource Selected
- Reason
- Energy Saved %
- Carbon Saved %
- Cost Saved %
- Latency Comparison
- Benchmark Table
- Bar Charts
- Pie Charts
- Agentic Pipeline

## 11. Important Note About GPU Usage

EcoPilot AI is designed as a hackathon MVP with simulated resource decisions.

The app does not require the GPU to be available in order to run. This is intentional so the demo remains reliable even if the AMD GPU window is limited.

The simulated routes are:

```text
CPU + Phi4
GPU + Qwen3-8B
MI300 + 70B
```

The preferred real deployment strategy is:

```text
AMD Instinct MI300 + vLLM + Qwen3-8B
```

## 12. Quick Command Summary

```bash
cd shared/EcoPilotAI
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

## 13. Troubleshooting

If dependencies are missing:

```bash
pip install -r requirements.txt
```

If Streamlit port is busy:

```bash
streamlit run app.py --server.port 8502
```

If the app does not open directly, use the Jupyter proxy URL:

```text
https://<your-jupyter-host>/proxy/8501/
```

or:

```text
https://<your-jupyter-host>/proxy/8502/
```
