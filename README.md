# Tree Evolution Simulation

2D cellular tree evolution simulation featuring:
- **Procedural growth**: Trees grow vertically with branching logic
- **Genetic system**: 5–7 genome parameters (height, width, energy cost, yield, temperature preference, brittleness, root size)
- **Natural selection**: Light competition, energy management, mutation-driven evolution
- **Real-time visualization**: 128×128 cell grid, 30–60 FPS
- **Statistics & analysis**: Population tracking, genetic diversity, genome export

## System Requirements

- **Linux Debian 11+** (primary target)
- **Python 3.8+**
- **Display** 1024×768 or larger (window size adapts automatically)

## Installation

### Linux (Debian/Ubuntu)

```bash
# Install system dependencies
sudo apt-get update
sudo apt-get install python3 python3-venv python3-dev libsdl2-dev

# Clone and setup
git clone <repo-url>
cd tree-evolution-sim
bash setup_env.sh
source venv/bin/activate
```

### Windows

```cmd
# Install Python 3.8+ from python.org
# (Recommended: Python 3.10+ for best numpy/pygame-ce compatibility)

git clone <repo-url>
cd tree-evolution-sim
setup_env.bat
venv\Scripts\activate.bat
```

**Note:** If you encounter numpy build errors, ensure you have:
- Python 3.10+ (or install Visual C++ Build Tools)
- Or use pre-built wheels: `pip install --only-binary :all: -r requirements.txt`

### macOS

```bash
# Install Homebrew if not installed, then:
brew install python3 sdl2

git clone <repo-url>
cd tree-evolution-sim
bash setup_env.sh
source venv/bin/activate
```

## Usage

```bash
# Activate virtual environment
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate.bat  # Windows

# Run simulation
python src/main.py

# Run tests
pytest tests/ -v

# Run tests with coverage
pytest tests/ --cov=src
```

## Controls

All controls are buttons in the right panel; keys are shortcuts.

- **Space**: Play/Pause
- **+ / -** or **1–8**: simulation speed (x0.25 … x32 steps per frame)
- **Mut. birth / Mut. growth +/-**: mutation rates at runtime
- **G**: toggle population / species graphs
- **S**: Stop — pause, save genomes + stats to `data/saved_genomes/`, show graphs
- **R**: Reset, **Q / Esc**: Quit
- **Rain +/-**: precipitation (0% drought … 300%)
- **Soil brush L/S/C/R/M** (loam, sand, clay, rock, mixed): hold the mouse on the soil to paint; **F** fills the whole soil

## Model

- Genes: trunk height, branch chance (none below 0.1), branch angle (sideways → diagonal → vertical), branch length, leaf type (broad leaves / needles), root mass, root depth, root width, seed size, cell cost, yield, brittleness.
- Soil: nutrients are richest near the surface, water collects deeper; hardness (loam 0.1, sand 0, clay 0.5, rock 0.85) blocks root growth.
- Life starts from the simplest plant: no trunk, no branches (`--start random` gives complex ones).
- Light falls from the top; the tallest plant shades the ones below. Roots take water (rain × soil retention) and nutrients (soil fertility).
- Broad leaves give more energy but need water; needles are frugal → in dry conditions needles and short plants win, on wet loam broad-leaved tall plants win.
- Seeds (white pixels) fall from leaves; light seeds fly far, heavy ones carry more energy.
- Leaf color shows health: green → yellow (lack of resources) → brown (dead, disappears after 30 steps).

## Screenshots

Legend: sky on top, soil below (brown loam, yellow sand, reddish clay, grey rock).
Dark brown = wood, green / blue-green = broad leaves / needles, **black = roots**,
**white pixels = falling seeds**, yellow → brown leaves = starving → dead plant.
All scenes start from 6 primitive plants (seed 2); regenerate with
`python tools/make_screenshots.py`.

### 1. Start (step 40, mixed soil)
![Start](docs/screenshots/01_start.png)
Only the simplest plants: a one-cell stub with a few leaves and a short root,
no trunk, no branches (height gene 1.1). First seeds are already flying.

### 2. Wet loam, rain 150% (step 3000)
![Wet loam](docs/screenshots/02_wet_loam.png)
Plenty of water and nutrients: broad leaves win (needles only 6%), and the
competition for light pushes plants upward — height gene grew from 1 to 7.4.

### 3. Drought on sand, rain 30% (step 3000)
![Drought sand](docs/screenshots/03_drought_sand.png)
Water is scarce: broad leaves can't pay their water cost, so needles take over
(100%). Plants stay short (height gene 3.5); some leaves are yellowish.

### 4. Mixed patchy soil, rain 100% (step 3000)
![Mixed soil](docs/screenshots/04_mixed_soil.png)
Different patches favour different strategies: needles and broad leaves coexist
(49% needles), average height gene 4.65 — between the wet and dry cases.

### 5. Graphs (Stop / G)
![Graphs](docs/screenshots/05_graphs.png)
Population, species count, height gene, needle share, real root depth and root
cells per plant over time (wet loam run).

## Configuration

Command-line options (`python src/main.py --help`):

```bash
python src/main.py --width 128 --height 128 --trees 6 \
    --mut-birth 0.1 --mut-growth 0.01 --cell 4 \
    --soil mixed --rain 1.0 --start primitive
```

- `--mut-birth`: per-gene mutation chance at reproduction (default 10%)
- `--mut-growth`: per-step mutation chance during growth (default 1%)
- `--cell`: pixels per cell; by default chosen to fit the screen
- `--frames N`: exit after N frames (used by the launch test)

## Project Structure

```
tree-evolution-sim/
├── src/
│   ├── simulation.py      # Core simulation loop
│   ├── energy.py          # Light & nutrient system
│   ├── genome.py          # Genetic parameters
│   ├── tree.py            # Tree object
│   ├── render.py          # Pygame visualization
│   ├── stats.py           # Population statistics
│   ├── persistence.py     # Genome save/load
│   └── main.py            # Entry point
├── tests/
│   ├── test_simulation.py
│   ├── test_energy.py
│   ├── test_genome.py
│   └── test_stats.py
├── data/
│   └── saved_genomes/     # Exported populations
├── requirements.txt
├── pyproject.toml
├── setup_env.sh
├── setup_env.bat
└── README.md
```

## Development

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_simulation.py -v

# Check coverage
pytest tests/ --cov=src --cov-report=html
```

## License

MIT License — see LICENSE file for details

## Troubleshooting

**"pygame module not found"**
```bash
pip install -r requirements.txt
```

**"Display not found" (Linux headless)**
```bash
export SDL_VIDEODRIVER=dummy
python src/main.py
```

**Low FPS on Linux**
- Ensure GPU drivers are installed: `sudo apt-get install mesa-utils`
- Run: `glxgears` to test OpenGL

## Future Features

- [ ] Serialization of tree growth patterns
- [ ] Evolutionary pressure parameters (temperature, rainfall)
- [ ] 3D visualization mode
- [ ] Neural network-based tree AI
- [ ] Web-based playback viewer
