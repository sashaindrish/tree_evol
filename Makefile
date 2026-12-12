.PHONY: help install test test-cov run clean

help:
	@echo "Tree Evolution Simulation - Available commands:"
	@echo ""
	@echo "Quick start:"
	@echo "  bash run.sh               - Run simulation (Linux/macOS)"
	@echo "  run.bat                   - Run simulation (Windows)"
	@echo ""
	@echo "Development:"
	@echo "  make install      - Create venv and install dependencies"
	@echo "  make test         - Run test suite"
	@echo "  make test-cov     - Run tests with coverage report"
	@echo "  make run          - Run the simulation"
	@echo "  make clean        - Remove __pycache__ and venv"

install:
	python -m venv venv
	venv\Scripts\pip install -r requirements.txt

test:
	venv\Scripts\python -m pytest tests/ -v

test-cov:
	venv\Scripts\python -m pytest tests/ -v --cov=src --cov-report=html

run:
	venv\Scripts\python src/main.py

clean:
	rmdir /s /q __pycache__ 2>nul || true
	rmdir /s /q .pytest_cache 2>nul || true
	rmdir /s /q .coverage 2>nul || true
	rmdir /s /q htmlcov 2>nul || true
	rmdir /s /q venv 2>nul || true
