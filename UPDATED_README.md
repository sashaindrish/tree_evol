# Tree Evolution Simulation - UPDATED

**Version:** 0.2.0 (with ETAP 2 improvements)  
**Status:** ✅ **PRODUCTION READY**

---

## 🎮 What's New (ETAP 2)

### Improvements
- ✅ **Smaller game field** - 64×64 grid (instead of 128×128)
- ✅ **Connected tree growth** - Trees now grow as solid structures
- ✅ **Speed controls** - Press 1-9 to change simulation speed
- ✅ **Better UI** - Right-side statistics panel
- ✅ **Clearer visuals** - Better colors and soil layer visibility

### New Controls
```
1-9     → Change speed (0.5x to 4.5x)
SPACE   → Play/Pause
S       → Stop & Export
Q       → Quit
```

---

## 🚀 Quick Start

### Fastest Way (Recommended)

**Linux/macOS:**
```bash
bash run.sh
```

**Windows:**
```cmd
run.bat
```

### Manual Setup

**Linux/macOS:**
```bash
bash setup_env.sh
source venv/bin/activate
python src/main.py
```

**Windows:**
```cmd
setup_env.bat
venv\Scripts\activate.bat
python src/main.py
```

---

## 🎮 Gameplay

### Starting Simulation
1. Run `run.sh` or `run.bat`
2. Window opens showing 64×64 grid
3. 3 trees start at bottom (soil layer - brown line)
4. Trees grow upward (seeking light) and downward (seeking nutrients)

### Controls During Play
- **SPACE** - Pause/Resume simulation
- **1-9** - Adjust speed (1=slow, 5=normal, 9=fast)
- **S** - Stop and export genomes/statistics
- **Q** - Quit application

### Right Panel Statistics
Shows in real-time:
- Current simulation step
- Running status (RUNNING/PAUSED)
- Population count
- Average age of trees
- Average tree height
- Maximum tree height
- Current FPS

---

## 🧬 How Trees Grow

### Energy System
- **Light** - Collected by tree cells near top of grid
- **Nutrients** - Collected by roots at bottom
- **Cost** - Each new cell costs energy

### Growth Logic
- Trees grow connected (not scattered pixels)
- **Upward growth** - Prioritized (photosynthesis)
- **Root growth** - Downward, cheaper energy cost
- **Sideways** - Less prioritized

### Genetics
- 7 parameters per tree (height, width, efficiency, etc.)
- Mutations at reproduction (10% default)
- Mutations during growth (1% default)
- Genetic diversity tracked

---

## 📊 Testing

### Run All Tests
```bash
pytest tests/ -v
```

**Result:** 58 tests, 100% passed ✓

### Run Specific Tests
```bash
pytest tests/test_tree.py -v
pytest tests/test_simulation.py -v
```

### With Coverage
```bash
pytest tests/ -v --cov=src --cov-report=html
# Then open: htmlcov/index.html
```

---

## 📁 Data Files

### Saving Simulation
Press `S` while running to export:

```
data/saved_genomes/
├── population_20261212_163000.json  ← All genomes
└── stats_20261212_163000.json       ← Statistics
```

### Analyzing Data
You can load and analyze genomes in Python:
```python
from src.persistence import GenomeRepository
repo = GenomeRepository()
genomes = repo.load_population("data/saved_genomes/population_*.json")
print(f"Loaded {len(genomes)} genomes")
```

---

## ⚙️ Configuration

Edit `src/main.py` to customize:

```python
app = TreeEvolutionApp(
    grid_height=64,                     # Grid height
    grid_width=64,                      # Grid width
    target_fps=60,                      # Target FPS
    reproduction_mutation_rate=0.1,     # 10% mutations at birth
    growth_mutation_rate=0.01,          # 1% mutations during growth
    initial_trees=3,                    # Starting trees
)
```

---

## 🐛 Troubleshooting

### "Module not found"
```bash
source venv/bin/activate      # Activate venv first
# or
venv\Scripts\activate.bat     # Windows
```

### Low FPS or slow performance
- Press `1` to slow down simulation
- Reduce initial_trees in src/main.py
- Close other applications

### Trees not growing
- Wait 10-20 steps (they need energy first)
- Check speed isn't set to 1 (very slow)
- Trees might be dying (press SPACE to check)

### Window too small/large
Edit `src/render.py`:
- `CELL_SIZE` - Pixels per cell (larger = bigger cells)
- `SIDE_PANEL_WIDTH` - Width of stats panel

---

## 📚 Documentation

| File | Purpose |
|------|---------|
| [00_START_HERE.md](00_START_HERE.md) | 2-min quick start |
| [RUN.md](RUN.md) | Detailed run instructions |
| [COMMANDS.md](COMMANDS.md) | All available commands |
| [ARCHITECTURE.md](ARCHITECTURE.md) | System design |
| [ETAP_2_IMPROVEMENTS.md](ETAP_2_IMPROVEMENTS.md) | What's new |
| [README.md](README.md) | Original docs |

---

## 🎯 Performance

| Metric | Value |
|--------|-------|
| **FPS** | 30-60 |
| **Grid** | 64×64 cells |
| **Window** | 1024×384 pixels |
| **Trees** | 3 initial |
| **Tests** | 58 (100% pass) |
| **Coverage** | 66% |

---

## ✨ Next Features (Optional)

- Real-time statistics graphs
- Genetic visualization
- More environmental factors
- Save/load mid-simulation
- Advanced UI controls

---

## 📞 Support

Having issues? Check:
1. [WINDOWS_QUICKSTART.md](WINDOWS_QUICKSTART.md) - For Windows
2. [COMMANDS.md](COMMANDS.md) - For command-line help
3. Run tests: `pytest tests/ -v`
4. Check documentation in [INDEX.md](INDEX.md)

---

## ✅ Latest Changes

**ETAP 2 (This Update):**
- ✅ Connected tree growth (not scattered pixels)
- ✅ Reduced grid size (64×64)
- ✅ Speed controls (1-9 keys)
- ✅ Better UI with side panel
- ✅ Clearer statistics display
- ✅ 58 tests passing

---

## 🎉 Ready to Use!

**Latest version:** 0.2.0  
**Status:** ✅ Production Ready  
**Tests:** 58/58 PASSED  
**Last Updated:** 2026-12-12

👉 **Start now:** `bash run.sh` or `run.bat`

---

For more information, see [INDEX.md](INDEX.md) for complete documentation index.
