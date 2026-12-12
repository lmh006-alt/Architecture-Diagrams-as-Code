#!/usr/bin/env bash

set -euo pipefail

# Move to project root
cd "$(dirname "$0")/.."

echo "========================================"
echo "Architecture Diagrams as Code - Setup"
echo "========================================"

# 1. Check Python
echo "[1/6] Checking Python..."

python3 --version

python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 12) else "Python 3.12 or newer is required")'

# 2. Check Graphviz
echo "[2/6] Checking Graphviz..."

if command -v dot >/dev/null 2>&1; then
    dot -V
else
    echo "Installing Graphviz..."
    sudo dnf install -y graphviz
fi

# 3. Create virtual environment
echo "[3/6] Creating virtual environment..."

if [ ! -d ".venv" ]; then
    python3 -m venv .venv
fi

source .venv/bin/activate

# 4. Install dependencies
echo "[4/6] Installing dependencies..."

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# 5. Install project
echo "[5/6] Installing project package..."

python -m pip install -e .

# 6. Verify installation
echo "[6/6] Verifying installation..."

python -c "import boto3, yaml, diagrams, graphviz, aws_diagram; print('Python packages: OK')"

dot -V

mkdir -p output

echo "========================================"
echo "Setup completed successfully!"
echo "========================================"