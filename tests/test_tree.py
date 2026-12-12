"""Tests for tree growth: connected shape, no overlap, life cycle."""

import numpy as np

from src.genome import Genome
from src.simulation import Simulation
from src.tree import Tree
from src.world import World, WOOD, LEAF, ROOT


def _connected(cells) -> bool:
    """True if all cells form one 8-connected component (diagonals allowed)."""
    cells = set(cells)
    start = next(iter(cells))
    seen, stack = {start}, [start]
    while stack:
        x, y = stack.pop()
        for n in ((x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
            if n in cells and n not in seen:
                seen.add(n)
                stack.append(n)
    return len(seen) == len(cells)


def _grown_sim(steps=300, seed=3):
    sim = Simulation(grid_height=96, grid_width=96, initial_trees=4, seed=seed)
    for _ in range(steps):
        sim.step()
    return sim


def test_new_tree_has_trunk_and_root():
    t = Tree(x=5, y=10, genome=Genome())
    assert t.cells == {(5, 10): WOOD, (5, 11): ROOT}
    assert t.get_height() == 1


def test_lone_tree_grows_up_with_leaves_and_roots():
    world = World(64, 64)
    light = np.ones((64, 64), dtype=np.float32)
    t = Tree(x=32, y=world.ground_y - 1, genome=Genome(max_height=20), energy=20)
    assert t.plant(world)
    for _ in range(150):
        t.step(world, light, growth_mutation_rate=0.0)
    assert t.is_alive
    assert t.get_height() >= 8
    assert t.count(LEAF) > 5
    assert t.count(ROOT) > 1
    assert _connected(t.cells)


def test_trees_stay_connected_and_never_overlap():
    sim = _grown_sim()
    assert sim.trees, "population died out"
    owner_counts = {}
    for t in sim.trees:
        assert _connected(t.cells), f"tree {t.id} is fragmented"
        for x, y in t.cells:
            assert sim.world.owner[y, x] == t.id
            owner_counts[(x, y)] = owner_counts.get((x, y), 0) + 1
    assert max(owner_counts.values()) == 1


def test_world_grid_matches_trees():
    sim = _grown_sim(200)
    total = sum(len(t.cells) for t in sim.trees + [c[0] for c in sim.corpses])
    assert int(np.count_nonzero(sim.world.owner)) == total


def test_leaves_above_soil_roots_below():
    sim = _grown_sim(200)
    g = sim.world.ground_y
    for t in sim.trees:
        for (x, y), k in t.cells.items():
            if k == ROOT:
                assert y >= g
            else:
                assert y < g


def test_population_reproduces_and_dies():
    sim = _grown_sim(600)
    assert sim.births > 0
    assert sim.deaths > 0
    assert sim.trees


def test_tallest_tree_gets_more_light():
    sim = Simulation(grid_height=64, grid_width=64, initial_trees=0)
    kind = sim.world.kind
    kind[10:50, 20] = WOOD
    kind[10, 19:22] = LEAF
    sim.energy_field.update_light(np.array([0, .35, .6, 0], np.float32)[kind])
    light = sim.energy_field.light_field
    assert light[10, 20] == 1.0
    assert light[30, 20] < 0.1
    assert light[30, 30] == 1.0


def test_old_age_kills():
    world = World(32, 32)
    t = Tree(x=10, y=world.ground_y - 1, genome=Genome(), energy=1e6)
    t.plant(world)
    light = np.ones((32, 32), dtype=np.float32)
    for _ in range(t.lifespan + 1):
        t.step(world, light, 0.0)
    assert not t.is_alive
