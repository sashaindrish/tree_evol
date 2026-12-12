#!/bin/bash
# Quick run script for Linux/macOS

echo ""
echo "========================================"
echo "Tree Evolution Simulation"
echo "========================================"
echo ""

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found!"
    echo "Running setup_env.sh first..."
    bash setup_env.sh
fi

# Activate venv
source venv/bin/activate

# Run the application
echo "Starting simulation..."
echo ""
python src/main.py

echo ""
