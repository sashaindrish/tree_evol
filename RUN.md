# ▶️ How to Run Tree Evolution Simulation

**Quick Version:** See [00_START_HERE.md](00_START_HERE.md) (2 minutes)

---

## 🚀 Linux Debian / macOS

### Method 1: Quick Run (Recommended)
```bash
bash run.sh
```
This script automatically sets up the environment if needed and runs the simulation.

### Method 2: Manual Setup
```bash
# Step 1: Setup virtual environment
bash setup_env.sh

# Step 2: Activate it
source venv/bin/activate

# Step 3: Run the simulation
python src/main.py
```

---

## 🪟 Windows

### Method 1: Quick Run (Recommended)
```cmd
run.bat
```
This script automatically sets up the environment if needed and runs the simulation.

### Method 2: Manual Setup
```cmd
REM Step 1: Setup virtual environment
setup_env.bat

REM Step 2: Activate it
venv\Scripts\activate.bat

REM Step 3: Run the simulation
python src/main.py
```

### Method 3: Direct Execution (Without Activation)
```cmd
venv\Scripts\python.exe src\main.py
```

---

## 🎮 After Startup

The simulation window opens automatically.

**Controls:**
- `SPACE` - Play / Pause
- `S` - Stop & Export (saves genomes and stats)
- `Q` - Quit

---

## 🧪 Run Tests

### All Tests
```bash
pytest tests/ -v
```

### Specific Test
```bash
pytest tests/test_genome.py -v
```

### With Coverage Report
```bash
pytest tests/ -v --cov=src --cov-report=html
# Opens: htmlcov/index.html
```

---

## ⚙️ Using Makefile

```bash
# See all commands
make help

# Install
make install

# Run
make run

# Test
make test

# Test with coverage
make test-cov

# Clean
make clean
```

---

## 📊 Headless Mode (No Graphics)

Run simulation without opening window:
```bash
export SDL_VIDEODRIVER=dummy
python src/main.py
```

Or test headless in Python:
```python
from src.simulation import Simulation
from src.stats import PopulationStats

sim = Simulation(initial_trees=5)
stats = PopulationStats()

for step in range(1000):
    sim.step()
    sim_stats = sim.get_population_stats()
    sim_stats["step"] = step
    stats.record(sim_stats)

print(f"Final population: {sim.get_population_stats()['population']}")
```

---

## 🐛 Troubleshooting

### "Module not found"
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### "No display" (Linux headless)
```bash
export SDL_VIDEODRIVER=dummy
python src/main.py
```

### Low FPS
Install GPU drivers:
```bash
# Linux
sudo apt-get install mesa-utils nvidia-driver-*

# Then test
glxgears
```

### venv not activating (Windows)
```cmd
# Try PowerShell instead of CMD
powershell
.\venv\Scripts\Activate.ps1
```

---

## 📁 Where to Find Data

After running and pressing `S` (Stop & Export):

```
data/saved_genomes/
├── population_20261212_163000.json  ← Genome data
└── stats_20261212_163000.json       ← Statistics
```

---

## 🔧 Customize Simulation

Edit `src/main.py`:

```python
app = TreeEvolutionApp(
    grid_height=128,                    # Grid size
    grid_width=128,
    target_fps=60,                      # Frame rate
    reproduction_mutation_rate=0.1,     # 10% mutations
    growth_mutation_rate=0.01,          # 1% mutations
    initial_trees=5,                    # Starting trees
)
```

---

## 📚 Documentation

| Document | Purpose |
|----------|---------|
| [00_START_HERE.md](00_START_HERE.md) | 2-min quick start |
| [README.md](README.md) | Full guide |
| [QUICKSTART_DEBIAN.md](QUICKSTART_DEBIAN.md) | Linux setup |
| [ARCHITECTURE.md](ARCHITECTURE.md) | System design |
| [INDEX.md](INDEX.md) | File index |

---

## ✅ Verification

After installation, run:

```bash
# Should show "SUCCESS"
python -c "from src.simulation import Simulation; print('✓ Ready to run')"

# Should open simulation window (or run headless)
python src/main.py
```

---

## 📞 Still Having Issues?

1. Check [README.md#troubleshooting](README.md#troubleshooting)
2. Run tests: `pytest tests/ -v`
3. Check console output for errors
4. Verify Python version: `python --version` (need 3.8+)

---

**Version:** 0.1.0  
**Status:** ✅ Ready to run  
**Last Updated:** 2026-12-12
