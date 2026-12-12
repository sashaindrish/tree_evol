#!/bin/bash
# Setup virtual environment for Linux/Debian

set -e

echo "Creating virtual environment..."
python3 -m venv venv

echo "Activating virtual environment..."
source venv/bin/activate

echo "Upgrading pip..."
pip install --upgrade pip setuptools wheel

echo "Installing dependencies..."
pip install -r requirements.txt

echo "✓ Virtual environment ready. Run: source venv/bin/activate"
