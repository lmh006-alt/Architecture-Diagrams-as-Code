#!/usr/bin/env bash

set -euo pipefail

# Move to project root
cd "$(dirname "$0")/.."

echo "========================================"
echo "Architecture Diagrams as Code - Run"
echo "========================================"

# 1. Check virtual environment
if [ ! -f ".venv/bin/activate" ]; then
    echo "Virtual environment not found."
    echo "Please run: bash scripts/setup.sh"
    exit 1
fi

# 2. Activate virtual environment
source .venv/bin/activate

# 3. Check Graphviz
if ! command -v dot >/dev/null 2>&1; then
    echo "Graphviz is not installed."
    echo "Please run: bash scripts/setup.sh"
    exit 1
fi

# 4. Check configuration
if [ ! -f "config/settings.yaml" ]; then
    echo "Configuration file not found."
    exit 1
fi

# 5. Run application
python main.py

echo "========================================"
echo "Execution completed successfully!"
echo "========================================"