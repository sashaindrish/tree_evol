"""Main application entry point.

Ties together simulation, rendering, and statistics.
Run: python src/main.py [--width 128 --height 128 --mut-birth 0.1 --mut-growth 0.01]
"""

import argparse
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
VENV_PYTHONS = (PROJECT_ROOT / "venv" / "Scripts" / "python.exe",
                PROJECT_ROOT / "venv" / "bin" / "python")


def ensure_dependencies() -> None:
    """Re-launch with the project venv if numpy/pygame are not importable.

    Makes `python src/main.py` work even when the venv is not activated
    (e.g. `activate.bat` run from PowerShell has no effect).
    """
    try:
        import numpy  # noqa: F401
        import pygame  # noqa: F401
        return
    except ImportError as exc:
        missing = exc.name
    in_project_venv = Path(sys.prefix).resolve() == (PROJECT_ROOT / "venv").resolve()
    for venv_python in VENV_PYTHONS:
        if venv_python.exists() and not in_project_venv:
            sys.exit(subprocess.call([str(venv_python), str(Path(__file__).resolve()),
                                      *sys.argv[1:]]))
    setup = "setup_env.bat" if sys.platform == "win32" else "bash setup_env.sh"
    sys.exit(f"Missing module '{missing}'. Run {setup} first, then start again.")


if __name__ == "__main__":
    ensure_dependencies()

sys.path.insert(0, str(PROJECT_ROOT))

from src.simulation import Simulation  # noqa: E402
from src.render import SimulationRenderer  # noqa: E402
from src.stats import PopulationStats  # noqa: E402
from src.persistence import GenomeRepository  # noqa: E402
from src.world import SOIL_NAMES  # noqa: E402

HISTORY_KEYS = ("population", "species", "gene_height", "needle_share")

SPEEDS = [0.25, 0.5, 1, 2, 4, 8, 16, 32]
RECORD_EVERY = 5  # steps between stats snapshots


class TreeEvolutionApp:
    """Main application controller."""

    def __init__(self,
                 grid_height: int = 128,
                 grid_width: int = 128,
                 target_fps: int = 60,
                 reproduction_mutation_rate: float = 0.1,
                 growth_mutation_rate: float = 0.01,
                 initial_trees: int = 6,
                 cell_size: int = None,
                 save_dir: str = "data/saved_genomes",
                 soil: str = "mixed",
                 rain: float = 1.0,
                 start: str = "primitive"):
        self.simulation = Simulation(
            grid_height=grid_height,
            grid_width=grid_width,
            reproduction_mutation_rate=reproduction_mutation_rate,
            growth_mutation_rate=growth_mutation_rate,
            initial_trees=initial_trees,
            soil=soil, rain=rain, start=start,
        )
        self.brush = SOIL_NAMES.index(soil)
        self.renderer = SimulationRenderer(grid_height, grid_width, target_fps,
                                           cell_size=cell_size,
                                           ground_y=self.simulation.world.ground_y)
        self.stats = PopulationStats()
        self.repository = GenomeRepository(save_dir)

        self.paused = False
        self.stopped = False
        self.show_graphs = False
        self.running = True
        self.speed_index = SPEEDS.index(1)
        self.message = ""
        self._step_budget = 0.0

    @property
    def speed(self) -> float:
        return SPEEDS[self.speed_index]

    # ---- actions -----------------------------------------------------
    def apply_action(self, action: str) -> None:
        """Apply one UI action (from a button or key)."""
        sim = self.simulation
        if action == "quit":
            self.running = False
        elif action == "pause":
            self.paused = not self.paused
            self.stopped = False
        elif action == "graphs":
            self.show_graphs = not self.show_graphs
        elif action == "stop":
            self.stop()
        elif action == "reset":
            sim.reset()
            self.stats.clear()
            self.stopped = self.paused = self.show_graphs = False
            self.message = "Reset"
        elif action == "speed_up":
            self.speed_index = min(len(SPEEDS) - 1, self.speed_index + 1)
        elif action == "speed_down":
            self.speed_index = max(0, self.speed_index - 1)
        elif action.startswith("speed_set_"):
            self.speed_index = min(len(SPEEDS) - 1, int(action.rsplit("_", 1)[1]))
        elif action == "mut_birth_up":
            sim.reproduction_mutation_rate = min(1.0, round(sim.reproduction_mutation_rate + 0.01, 3))
        elif action == "mut_birth_down":
            sim.reproduction_mutation_rate = max(0.0, round(sim.reproduction_mutation_rate - 0.01, 3))
        elif action == "mut_growth_up":
            sim.growth_mutation_rate = min(0.05, round(sim.growth_mutation_rate + 0.001, 4))
        elif action == "mut_growth_down":
            sim.growth_mutation_rate = max(0.0, round(sim.growth_mutation_rate - 0.001, 4))
        elif action == "rain_up":
            sim.set_rain(round(sim.rain + 0.1, 2))
        elif action == "rain_down":
            sim.set_rain(round(sim.rain - 0.1, 2))
        elif action.startswith("brush_"):
            self.brush = int(action[6:])
            self.message = f"Brush: {SOIL_NAMES[self.brush]}"
        elif action == "fill_soil":
            sim.world.fill_soil(self.brush)
            self.message = f"Soil: {SOIL_NAMES[self.brush]}"
        elif action.startswith("paint_") and not self.show_graphs:
            _, x, y = action.split("_")
            sim.world.paint_soil(int(x), int(y), self.brush)

    def stop(self) -> None:
        """Pause, save genomes + stats, and show the graphs."""
        self.paused = self.stopped = self.show_graphs = True
        try:
            path = self._stop_and_export()
            self.message = f"Saved {Path(path).name}"
        except OSError as exc:
            self.message = f"Save failed: {exc}"

    # ---- loop --------------------------------------------------------
    def update(self) -> None:
        """Advance the simulation according to the current speed."""
        if self.paused:
            return
        self._step_budget += self.speed
        while self._step_budget >= 1.0:
            self._step_budget -= 1.0
            self.simulation.step()
            if self.simulation.step_count % RECORD_EVERY == 0:
                self._record()

    def _record(self) -> None:
        snap = self.simulation.get_population_stats()
        snap["step"] = self.simulation.step_count
        if self.simulation.step_count % (RECORD_EVERY * 10) == 0:
            snap["diversity"] = self.simulation.get_genetic_diversity()
        self.stats.record(snap)

    def frame(self) -> None:
        """One frame: input -> update -> draw."""
        for action in self.renderer.handle_events():
            self.apply_action(action)
        self.update()
        sim = self.simulation
        history = ({k: self.stats.get_time_series(k) for k in HISTORY_KEYS}
                   if self.show_graphs else {})
        self.renderer.render(
            sim.world, sim.get_tree_colors(), sim.get_seed_positions(),
            sim.get_population_stats(),
            {
                "paused": self.paused, "stopped": self.stopped,
                "show_graphs": self.show_graphs, "speed": self.speed,
                "mut_birth": sim.reproduction_mutation_rate,
                "mut_growth": sim.growth_mutation_rate,
                "rain": sim.rain, "brush": self.brush,
                "step": sim.step_count, "message": self.message,
                "history": history,
            },
        )

    def run(self, max_frames: int = 0) -> None:
        """Main loop. max_frames > 0 exits after that many frames (smoke tests)."""
        frames = 0
        try:
            while self.running:
                self.frame()
                frames += 1
                if max_frames and frames >= max_frames:
                    break
        except KeyboardInterrupt:
            print("\nInterrupted by user")
        finally:
            self._cleanup()

    def _stop_and_export(self) -> str:
        """Save population genomes and statistics; returns genome file path."""
        sim = self.simulation
        genome_file = self.repository.save_population(sim.trees, {
            "steps": sim.step_count,
            "final_population": len(sim.trees),
            "births": sim.births,
            "deaths": sim.deaths,
            "reproduction_mutation_rate": sim.reproduction_mutation_rate,
            "growth_mutation_rate": sim.growth_mutation_rate,
            "rain": sim.rain,
            "soil_share": {n: float((sim.world.soil[sim.world.ground_y:] == i).mean())
                           for i, n in enumerate(SOIL_NAMES[:-1])},
        })
        stats_file = self.repository.export_stats(self.stats.history, format="json")
        print(f"Step {sim.step_count}, population {len(sim.trees)}")
        print(f"Genomes saved: {genome_file}")
        print(f"Statistics saved: {stats_file}")
        return genome_file

    def _cleanup(self) -> None:
        self.renderer.close()


def parse_args(argv=None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Tree evolution simulation")
    p.add_argument("--width", type=int, default=128, help="grid width (cells)")
    p.add_argument("--height", type=int, default=128, help="grid height (cells)")
    p.add_argument("--trees", type=int, default=6, help="initial trees")
    p.add_argument("--mut-birth", type=float, default=0.1, help="mutation rate at birth (0.1 = 10%%)")
    p.add_argument("--mut-growth", type=float, default=0.01, help="mutation rate during growth")
    p.add_argument("--cell", type=int, default=None, help="pixels per cell (auto if omitted)")
    p.add_argument("--soil", choices=SOIL_NAMES, default="mixed", help="initial soil")
    p.add_argument("--rain", type=float, default=1.0, help="precipitation (0..3, 1 = normal)")
    p.add_argument("--start", choices=("primitive", "random"), default="primitive",
                   help="primitive = simplest plants, random = complex genomes")
    p.add_argument("--fps", type=int, default=60)
    p.add_argument("--frames", type=int, default=0, help="exit after N frames (testing)")
    return p.parse_args(argv)


def main(argv=None) -> None:
    args = parse_args(argv)
    app = TreeEvolutionApp(
        grid_height=args.height, grid_width=args.width, target_fps=args.fps,
        reproduction_mutation_rate=args.mut_birth, growth_mutation_rate=args.mut_growth,
        initial_trees=args.trees, cell_size=args.cell,
        soil=args.soil, rain=args.rain, start=args.start,
    )
    app.run(max_frames=args.frames)


if __name__ == "__main__":
    main()
