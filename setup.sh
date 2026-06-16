#!/usr/bin/env bash
set -e

python -m pip install --upgrade pip
pip install -r requirements.txt

echo "Setup complete."
echo "Run: streamlit run app.py"
