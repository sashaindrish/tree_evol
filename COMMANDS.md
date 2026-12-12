# 🔧 All Commands Reference

**Tree Evolution Simulation v0.1.0**

---

## 🚀 Quick Run (Recommended)

### Linux / macOS
```bash
bash run.sh
```

### Windows
```cmd
run.bat
```

---

## ⚙️ Setup (One-Time)

### Linux / macOS
```bash
bash setup_env.sh
```

### Windows
```cmd
setup_env.bat
```

---

## ▶️ Run Simulation

### After Setup (Linux / macOS)
```bash
source venv/bin/activate
python src/main.py
```

### After Setup (Windows)
```cmd
venv\Scripts\activate.bat
python src/main.py
```

### Direct (No Activation Needed)

**Linux / macOS:**
```bash
venv/bin/python src/main.py
```

**Windows:**
```cmd
venv\Scripts\python.exe src\main.py
```

---

## 🧪 Testing

### All Tests
```bash
pytest tests/ -v
```

### Specific Test
```bash
pytest tests/test_genome.py -v
pytest tests/test_main.py -v
```

### With Coverage Report
```bash
pytest tests/ -v --cov=src --cov-report=html
# Then open: htmlcov/index.html
```

### Quick Coverage
```bash
pytest tests/ --cov=src
```

---

## 📊 Makefile Commands

```bash
make help          # Show this help
make install       # Create venv and install deps
make test          # Run all tests
make test-cov      # Run tests with coverage
make run           # Run the simulation
make clean         # Remove __pycache__ and venv
```

---

## 🔍 Development Commands

### Check Python Version
```bash
python --version
# Should be 3.8 or higher
```

### Check Virtual Environment
```bash
# Linux / macOS
which python
# Should be: /path/to/venv/bin/python

# Windows
where python
# Should be: ...\venv\Scripts\python.exe
```

### List Installed Packages
```bash
pip list
```

### Update pip
```bash
pip install --upgrade pip
```

### Install Specific Package
```bash
pip install package-name
```

---

## 💾 Data & Exports

### After Running Simulation

Data saved to:
```
data/saved_genomes/
├── population_YYYYMMDD_HHMMSS.json
└── stats_YYYYMMDD_HHMMSS.json
```

---

## 🐛 Troubleshooting Commands

### "Module not found" error
```bash
# Ensure venv is activated
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate.bat  # Windows

# Then try running
python src/main.py
```

### Reset Virtual Environment
```bash
# Linux / macOS
rm -rf venv
bash setup_env.sh

# Windows
rmdir /s venv
setup_env.bat
```

### Force Reinstall Dependencies
```bash
pip install --force-reinstall -r requirements.txt
```

### Run Tests with Detailed Output
```bash
pytest tests/ -vv --tb=long
```

### Check System Info
```bash
# Python info
python -c "import sys; print(sys.version)"

# Installed packages
pip list

# Virtual environment path
python -c "import sys; print(sys.executable)"
```

---

## 🎯 Useful One-Liners

### Test Installation
```bash
python -c "from src.simulation import Simulation; print('✓ Ready')"
```

### Quick Simulation Run (10 steps, no rendering)
```python
python -c "
from src.simulation import Simulation
sim = Simulation(initial_trees=5)
for _ in range(10):
    sim.step()
print(f'Population: {len(sim.trees)}')"
```

### Export Current Stats
```python
python -c "
from src.simulation import Simulation
from src.persistence import GenomeRepository
sim = Simulation(initial_trees=5)
for _ in range(100):
    sim.step()
repo = GenomeRepository()
repo.save_population(sim.trees)
print('Exported!')
"
```

---

## 📚 Documentation Commands

### View Documentation
```bash
# In file explorer:
# Open any .md file with your editor

# Or from terminal:
cat README.md
cat ARCHITECTURE.md
```

### Generate HTML from Markdown
```bash
# Install pandoc first:
# macOS: brew install pandoc
# Linux: sudo apt-get install pandoc
# Windows: choco install pandoc

pandoc README.md -o README.html
```

---

## 🔄 Git Commands

### Initialize Repository
```bash
git init
git add .
git commit -m "Initial commit: Tree Evolution Simulation v0.1.0"
```

### Check Status
```bash
git status
```

### View Logs
```bash
git log --oneline
```

---

## 🐳 Docker Commands (Future)

```bash
# Build image
docker build -t tree-sim .

# Run container
docker run -it tree-sim

# Run with display (Linux)
docker run -it -e DISPLAY=$DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix tree-sim
```

---

## 📦 Package Installation

### Install Globally (Advanced)
```bash
# From project root
pip install -e .
```

### Build Distribution Package
```bash
python -m build
```

---

## 🎓 Learning Commands

### Interactive Python
```bash
python
>>> from src.genome import Genome
>>> g = Genome.random()
>>> print(g.max_height)
>>> exit()
```

### Run IPython (if installed)
```bash
pip install ipython
ipython
```

---

## ⏱️ Performance Commands

### Time Execution
```bash
# Linux / macOS
time python src/main.py

# Windows (PowerShell)
Measure-Command { python src/main.py }
```

### Profile Simulation
```bash
python -m cProfile -s cumulative src/main.py
```

---

## 🔐 Security Commands

### Check Requirements for Vulnerabilities
```bash
pip install safety
safety check -r requirements.txt
```

---

## 📋 Summary

| Task | Command |
|------|---------|
| Quick start | `bash run.sh` or `run.bat` |
| Setup | `bash setup_env.sh` or `setup_env.bat` |
| Run | `python src/main.py` |
| Test | `pytest tests/ -v` |
| Coverage | `pytest tests/ --cov=src` |
| Help | `make help` |

---

**Version:** 0.1.0  
**Last Updated:** 2026-12-12  
**Status:** ✅ All commands tested
