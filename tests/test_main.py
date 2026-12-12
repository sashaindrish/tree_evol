"""Integration tests: real app loop, UI layout, rendering, process launch."""

import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pygame
import pytest

from src.main import TreeEvolutionApp, SPEEDS
from src.world import LEAF, NEEDLE, MIXED

ROOT_DIR = Path(__file__).parent.parent


@pytest.fixture
def app(tmp_path):
    a = TreeEvolutionApp(initial_trees=4, cell_size=4, save_dir=str(tmp_path))
    yield a
    a.renderer.close()


def test_whole_ui_fits_in_window(app):
    r = app.renderer
    win = pygame.Rect(0, 0, r.window_width, r.window_height)
    assert win.contains(r.grid_rect)
    assert win.contains(r.panel_rect)
    for b in r.buttons:
        assert r.panel_rect.contains(b.rect), b.label
    assert r.panel_content_bottom + 2 * 19 + 4 <= r.panel_rect.bottom  # 2 hint lines
    # stats text block (status + 10 lines) must end above the first button
    assert r.panel_rect.y + 8 + 10 * 19 + 6 + 15 <= min(b.rect.y for b in r.buttons)


def test_auto_cell_size_fits_small_screen():
    from src.render import SimulationRenderer
    r = SimulationRenderer(128, 128, cell_size=None)
    assert 1 <= r.cell_size <= 6
    r.close()


def test_frames_draw_trees_on_screen(app):
    for _ in range(200):
        app.frame()
    assert app.simulation.step_count == 200
    sim = app.simulation
    rgb = app.renderer.build_world_rgb(sim.world, sim.get_tree_colors(),
                                       sim.get_seed_positions())
    leaf_mask = np.isin(sim.world.kind.T, (LEAF, NEEDLE))
    assert leaf_mask.sum() > 20
    healthy = [t for t in sim.trees if t.health > 0.9]
    assert healthy
    for t in healthy[:5]:
        x, y = next(p for p, k in t.cells.items() if k == t.leaf_kind)
        r, g, b = rgb[x, y]
        assert g > r and g > b, "healthy leaves should be green"
    # Screen pixels inside the grid differ from plain sky where trees grow.
    shot = pygame.surfarray.array3d(app.renderer.screen)
    gr = app.renderer.grid_rect
    region = shot[gr.left:gr.right, gr.top:gr.bottom]
    assert len(np.unique(region.reshape(-1, 3), axis=0)) > 20


def test_roots_drawn_black_and_root_stats(app):
    from src.render import ROOT_RGB, CHARTS
    from src.world import ROOT
    app.speed_index = SPEEDS.index(8)
    for _ in range(30):
        app.frame()
    sim = app.simulation
    rgb = app.renderer.build_world_rgb(sim.world, sim.get_tree_colors())
    mask = sim.world.kind.T == ROOT
    assert mask.any()
    assert (rgb[mask] == ROOT_RGB).all() and max(ROOT_RGB) < 30
    st = sim.get_population_stats()
    assert st["root_cells"] >= 1 and st["root_depth"] >= 1
    # every chart has recorded data
    for key, *_ in CHARTS:
        assert any(v is not None for v in app.stats.get_time_series(key)), key


def test_buttons_trigger_actions(app):
    r = app.renderer
    by_action = {b.action: b for b in r.buttons}
    assert r.actions_at(by_action["pause"].rect.center) == ["pause"]
    app.apply_action("pause")
    assert app.paused
    step = app.simulation.step_count
    app.frame()
    assert app.simulation.step_count == step
    app.apply_action("speed_up")
    assert app.speed == SPEEDS[SPEEDS.index(1) + 1]
    app.apply_action("mut_birth_up")
    assert app.simulation.reproduction_mutation_rate == pytest.approx(0.11)
    app.apply_action("mut_growth_down")
    assert app.simulation.growth_mutation_rate == pytest.approx(0.009)


def test_speed_changes_steps_per_frame(app):
    app.speed_index = SPEEDS.index(8)
    app.frame()
    assert app.simulation.step_count == 8
    app.speed_index = SPEEDS.index(0.5)
    app.frame()
    app.frame()
    assert app.simulation.step_count == 9


def test_stop_saves_and_shows_graphs(app, tmp_path):
    app.speed_index = SPEEDS.index(16)
    for _ in range(10):
        app.frame()
    app.apply_action("stop")
    assert app.paused and app.stopped and app.show_graphs
    assert list(tmp_path.glob("population_*.json"))
    assert list(tmp_path.glob("stats_*.json"))
    assert len(app.stats.get_population_trend()) > 2
    app.frame()  # graph view renders without errors


def test_soil_brush_paint_fill_and_rain(app):
    r, w = app.renderer, app.simulation.world
    by_action = {b.action: b for b in r.buttons}
    for a in ("brush_0", "brush_3", "fill_soil", "rain_up", "rain_down"):
        assert a in by_action
    app.apply_action("brush_0")
    app.apply_action("fill_soil")
    assert (w.soil[w.ground_y:] == 0).all()
    # click on soil with rock brush paints rock around the cursor
    app.apply_action("brush_3")
    sx = r.grid_rect.x + 64 * r.cell_size + 1
    sy = r.grid_rect.y + (w.ground_y + 5) * r.cell_size + 1
    for action in r.actions_at((sx, sy)):
        app.apply_action(action)
    assert w.soil[w.ground_y + 5, 64] == 3
    assert w.soil[w.ground_y + 5, 10] == 0
    rain = app.simulation.rain
    app.apply_action("rain_up")
    assert app.simulation.rain == pytest.approx(rain + 0.1)
    app.apply_action("brush_" + str(MIXED))
    app.apply_action("fill_soil")
    assert len(np.unique(w.soil[w.ground_y:])) > 1
    app.frame()


def test_reset_and_quit(app):
    for _ in range(5):
        app.frame()
    app.apply_action("reset")
    assert app.simulation.step_count == 0
    app.apply_action("quit")
    assert not app.running


def test_launch_script_as_user_does():
    """Run `python src/main.py` exactly like a user (headless, 60 frames)."""
    env = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    res = subprocess.run([sys.executable, "src/main.py", "--frames", "60"],
                         cwd=ROOT_DIR, env=env, capture_output=True, text=True,
                         timeout=60)
    assert res.returncode == 0, res.stderr
