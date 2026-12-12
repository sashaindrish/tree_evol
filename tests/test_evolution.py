"""Tests for gene-driven shape, leaves, seeds, soil, rain, health, evolution."""

import numpy as np
import pytest

from src.genome import Genome
from src.simulation import Simulation
from src.tree import Tree, DEAD, YELLOW
from src.world import World, WOOD, LEAF, NEEDLE, ROOT, MIXED, SOILS


def grow_alone(genome, steps=250, rain=1.0, soil="loam"):
    world = World(96, 64, soil=soil, rain=rain)
    light = np.ones((96, 64), dtype=np.float32)
    t = Tree(x=32, y=world.ground_y - 1, genome=genome, energy=30)
    assert t.plant(world)
    for _ in range(steps):
        t.step(world, light, growth_mutation_rate=0.0)
    return t, world


def wood_off_trunk(t):
    return [(x, y) for (x, y), k in t.cells.items() if k == WOOD and x != t.x]


def test_no_branch_gene_means_no_branches():
    t, _ = grow_alone(Genome(max_height=25, branch_chance=0.01))
    assert t.get_height() > 10
    assert wood_off_trunk(t) == []


def test_branch_angle_controls_direction():
    flat, _ = grow_alone(Genome(max_height=25, branch_chance=1.0, branch_angle=0.01,
                                branch_width=6))
    steep, _ = grow_alone(Genome(max_height=25, branch_chance=1.0, branch_angle=0.95,
                                 branch_width=6))
    assert wood_off_trunk(flat) and wood_off_trunk(steep)
    spread = lambda t: max(abs(x - t.x) for x, _ in wood_off_trunk(t))
    assert spread(flat) > spread(steep)


def _diagonal_branch_steps(t):
    """Branch wood cells touching other wood only by a corner (diagonal step)."""
    wood = {p for p, k in t.cells.items() if k == WOOD}
    n = 0
    for x, y in wood:
        if x == t.x:
            continue
        side = {(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)} & wood
        if not side and ({(x - 1, y + 1), (x + 1, y + 1)} & wood):
            n += 1
    return n


def test_diagonal_branches_by_gene():
    diag, _ = grow_alone(Genome(max_height=25, branch_chance=1.0, branch_angle=0.5,
                                branch_width=6))
    flat, _ = grow_alone(Genome(max_height=25, branch_chance=1.0, branch_angle=0.01,
                                branch_width=6))
    assert _diagonal_branch_steps(diag) > 3
    assert _diagonal_branch_steps(diag) > _diagonal_branch_steps(flat)


def roots(t):
    return [p for p, k in t.cells.items() if k == ROOT]


def test_root_depth_and_spread_limited_by_genes():
    g = Genome(root_size=20, root_depth=4, root_spread=10)
    t, w = grow_alone(g, steps=300)
    assert max(y for _, y in roots(t)) < w.ground_y + 4
    deep, w = grow_alone(Genome(root_size=20, root_depth=20, root_spread=2), steps=300)
    assert all(abs(x - deep.x) <= 2 for x, _ in roots(deep))
    assert max(y for _, y in roots(deep)) >= w.ground_y + 6


def test_hard_soil_restricts_roots():
    g = Genome(root_size=20, root_depth=20, root_spread=8)
    soft, _ = grow_alone(g, steps=200, soil="loam")
    hard, _ = grow_alone(g, steps=200, soil="rock")
    assert len(roots(hard)) < len(roots(soft))


def test_water_deeper_nutrients_shallower():
    w = World(128, 64, soil="loam")
    top, bottom = w.ground_y, w.height - 1
    assert w.water[bottom, 0] > w.water[top, 0]
    assert w.nutrients[top, 0] > w.nutrients[bottom, 0]
    assert w.hardness[top, 0] == SOILS[0][4]
    w.fill_soil(3)
    assert w.hardness[top, 0] == SOILS[3][4]


def test_leaf_type_gene_selects_leaves_or_needles():
    broad, _ = grow_alone(Genome(leaf_type=0.1), steps=80)
    needle, _ = grow_alone(Genome(leaf_type=0.9), steps=80)
    assert broad.count(LEAF) > 0 and broad.count(NEEDLE) == 0
    assert needle.count(NEEDLE) > 0 and needle.count(LEAF) == 0


def test_primitive_plant_has_no_trunk_or_branches():
    g = Genome.primitive()
    t, _ = grow_alone(g, steps=100)
    assert t.get_height() == 1
    assert wood_off_trunk(t) == []
    assert t.count_leaves() >= 1
    sim = Simulation(initial_trees=5)
    assert all(tr.genome.max_height < 2 for tr in sim.trees)


def test_drought_starves_plant_and_health_turns_yellow():
    t, _ = grow_alone(Genome(leaf_type=0.1), steps=150, rain=0.0)
    assert t.health < 0.6 or not t.is_alive
    if t.is_alive:
        r, g, b = t.leaf_rgb()
        assert r > 150 and g > 120 and b < 120  # yellowish
    t.is_alive = False
    assert t.leaf_rgb() == DEAD


def test_healthy_plant_is_green():
    t, _ = grow_alone(Genome(), steps=120)
    assert t.health > 0.8
    r, g, b = t.leaf_rgb()
    assert g > r and g > b and t.leaf_rgb() != YELLOW


def test_soil_and_rain_change_water():
    w = World(64, 64, soil="sand", rain=1.0)
    g = w.ground_y
    sand_water = w.water[g, 0]
    w.fill_soil(2)  # clay
    assert w.water[g, 0] > sand_water
    w.set_rain(0.0)
    assert w.water.max() == 0
    assert w.water[:g].max() == 0 and w.nutrients[:g].max() == 0


def test_mixed_soil_is_non_uniform():
    w = World(128, 128, soil="mixed")
    soil = w.soil[w.ground_y:]
    counts = np.bincount(soil.ravel(), minlength=len(SOILS))
    assert (counts > 0).sum() >= 3
    left, right = soil[:, :32], soil[:, -32:]
    assert np.bincount(left.ravel(), minlength=4).tolist() != \
        np.bincount(right.ravel(), minlength=4).tolist()


def test_paint_soil_only_in_soil_layer():
    w = World(64, 64, soil="loam")
    w.paint_soil(30, w.ground_y + 3, 3, radius=2)
    assert w.soil[w.ground_y + 3, 30] == 3
    assert w.soil[:w.ground_y].max() == 0
    w.paint_soil(10, w.ground_y + 3, MIXED, radius=4)


def test_seeds_fall_and_germinate():
    sim = Simulation(grid_height=96, grid_width=96, initial_trees=3, seed=4, soil="loam")
    seen_falling = False
    for _ in range(300):
        before = {id(s): s.y for s in sim.seeds}
        sim.step()
        for s in sim.seeds:
            if id(s) in before:
                assert s.y > before[id(s)]  # seeds move down
                seen_falling = True
    assert seen_falling
    assert sim.births > 0
    assert all(0 <= x < 96 and 0 <= y < sim.world.ground_y
               for x, y in sim.get_seed_positions())


def test_dead_tree_stays_brown_then_disappears():
    sim = Simulation(grid_height=64, grid_width=64, initial_trees=1)
    t = sim.trees[0]
    t.energy = -1
    t.is_alive = False
    sim.step()
    assert sim.get_tree_colors()[t.id] == DEAD
    for _ in range(40):
        sim.step()
    assert t.id not in sim.get_tree_colors()
    assert not (sim.world.owner == t.id).any()


@pytest.mark.parametrize("seed", [2])
def test_conditions_drive_evolution(seed):
    """From primitive plants: drought -> needles & short, wet loam -> taller, broad."""
    def run(soil, rain):
        s = Simulation(initial_trees=6, seed=seed, soil=soil, rain=rain)
        for _ in range(3000):
            s.step()
        return s.get_population_stats()
    wet, dry = run("loam", 1.5), run("sand", 0.3)
    assert wet["population"] > 10 and dry["population"] > 10
    assert wet["gene_height"] > 3 and wet["gene_height"] > dry["gene_height"]
    assert dry["needle_share"] > wet["needle_share"] + 0.3
