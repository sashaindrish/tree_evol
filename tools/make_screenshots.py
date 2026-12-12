"""Generate README screenshots headlessly: python tools/make_screenshots.py"""

import os
import random
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pygame  # noqa: E402

from src.main import TreeEvolutionApp, SPEEDS  # noqa: E402

OUT = ROOT / "docs" / "screenshots"
TMP = ROOT / "data" / "screenshot_runs"

# name, soil, rain, steps, show graphs
SCENES = [
    ("01_start", "mixed", 1.0, 40, False),
    ("02_wet_loam", "loam", 1.5, 3000, False),
    ("03_drought_sand", "sand", 0.3, 3000, False),
    ("04_mixed_soil", "mixed", 1.0, 3000, False),
    ("05_graphs", "loam", 1.5, 3000, True),
]


def shoot(name, soil, rain, steps, graphs, seed=2):
    random.seed(seed)
    np.random.seed(seed)
    app = TreeEvolutionApp(cell_size=4, soil=soil, rain=rain, initial_trees=6,
                           save_dir=str(TMP))
    app.speed_index = SPEEDS.index(32 if steps > 100 else 1)
    while app.simulation.step_count < steps:
        app.frame()
    app.show_graphs = graphs
    app.paused = True
    app.frame()
    OUT.mkdir(parents=True, exist_ok=True)
    pygame.image.save(app.renderer.screen, str(OUT / f"{name}.png"))
    st = app.simulation.get_population_stats()
    print(name, {k: round(st[k], 2) for k in ("population", "gene_height",
                                             "needle_share", "root_depth")})
    app.renderer.close()


if __name__ == "__main__":
    for scene in SCENES:
        shoot(*scene)
