#!/bin/bash
set -e
cd "$(dirname "$0")"
source .venv/bin/activate
PORT=${APP_PORT:-8501}
streamlit run app.py --server.port "$PORT" --server.headless true
