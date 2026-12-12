"""Main simulation loop and world management.

Handles light, tree life cycle, falling seeds, corpses, soil and rain.
"""

import random
from typing import Dict, List, Optional

import numpy as np

from src.energy import EnergyField
from src.genome import Genome
from src.tree import Seed, Tree, DEAD
from src.world import World, SOIL_NAMES, ROOT

#: Fraction of light absorbed by each cell kind (EMPTY, WOOD, LEAF, ROOT, NEEDLE).
ABSORPTION = np.array([0.0, 0.35, 0.6, 0.0, 0.45], dtype=np.float32)
RESEED_EVERY = 50   # steps between reseeding an extinct world
CORPSE_STEPS = 30   # dead trees stay (brown) this long
MAX_SEEDS = 400


class Simulation:
    """Core simulation engine for tree evolution."""

    def __init__(self,
                 grid_height: int = 128,
                 grid_width: int = 128,
                 reproduction_mutation_rate: float = 0.1,
                 growth_mutation_rate: float = 0.01,
                 initial_trees: int = 5,
                 seed: Optional[int] = None,
                 soil: str = "loam",
                 rain: float = 1.0,
                 start: str = "primitive"):
        """Initialize simulation.

        Args:
            soil: one of world.SOIL_NAMES ("mixed" = patchy random)
            rain: precipitation multiplier (0 = drought, 1 = normal, 2 = wet)
            start: "primitive" (no trunk/branches) or "random" genomes
        """
        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)
        self.grid_height = grid_height
        self.grid_width = grid_width
        self.reproduction_mutation_rate = reproduction_mutation_rate
        self.growth_mutation_rate = growth_mutation_rate
        self.initial_trees = initial_trees
        self.start = start
        self.step_count = 0
        self.births = 0
        self.deaths = 0

        self.world = World(grid_height, grid_width, soil=soil, rain=rain)
        self.energy_field = EnergyField(grid_height, grid_width)
        self.trees: List[Tree] = []
        self.corpses: List[list] = []   # [tree, steps_left]
        self.seeds: List[Seed] = []
        self._spawn(initial_trees)

    @property
    def rain(self) -> float:
        return self.world.rain

    def set_rain(self, rain: float) -> None:
        self.world.set_rain(min(3.0, rain))

    def _new_genome(self) -> Genome:
        return Genome.random() if self.start == "random" else Genome.primitive()

    def _spawn(self, count: int) -> None:
        """Plant `count` starter plants at evenly spread positions."""
        if count <= 0:
            return
        step = self.grid_width / count
        for i in range(count):
            t = Tree(x=int(step * (i + 0.5)), y=self.world.ground_y - 1,
                     genome=self._new_genome(), energy=15.0)
            if t.plant(self.world):
                self.trees.append(t)

    def _update_seeds(self) -> None:
        """Move falling seeds; germinate the ones that reach the ground."""
        g = self.world.ground_y
        flying = []
        for s in self.seeds:
            s.x += s.vx
            s.y += s.vy
            s.vx *= 0.9
            if not 0 <= s.x < self.grid_width:
                continue
            if s.y >= g - 1:
                t = Tree(x=int(s.x), y=g - 1, genome=s.genome, energy=s.energy)
                if t.plant(self.world):
                    self.trees.append(t)
                    self.births += 1
            else:
                flying.append(s)
        self.seeds = flying

    def step(self) -> None:
        """Advance one step: light -> trees -> seeds -> deaths -> corpses."""
        self.energy_field.update_light(ABSORPTION[self.world.kind])
        light = self.energy_field.light_field

        random.shuffle(self.trees)
        for tree in self.trees:
            tree.step(self.world, light, self.growth_mutation_rate)
            if tree.is_alive and len(self.seeds) < MAX_SEEDS:
                seed = tree.try_reproduce(self.reproduction_mutation_rate)
                if seed:
                    self.seeds.append(seed)

        alive = []
        for tree in self.trees:
            if tree.is_alive:
                alive.append(tree)
            else:
                self.corpses.append([tree, CORPSE_STEPS])
                self.deaths += 1
        self.trees = alive

        for c in self.corpses:
            c[1] -= 1
            if c[1] <= 0:
                c[0].remove_from(self.world)
        self.corpses = [c for c in self.corpses if c[1] > 0]

        self._update_seeds()
        if not self.trees and not self.seeds and self.step_count % RESEED_EVERY == 0:
            self._spawn(max(1, self.initial_trees))
        self.step_count += 1

    # ---- statistics --------------------------------------------------
    def get_population_stats(self) -> Dict[str, float]:
        """Current population statistics (incl. average genes)."""
        base = {"population": 0, "avg_age": 0.0, "avg_height": 0.0,
                "avg_energy": 0.0, "max_height": 0.0, "species": 0,
                "seeds": len(self.seeds), "needle_share": 0.0,
                "branchy_share": 0.0, "gene_height": 0.0, "avg_health": 0.0,
                "gene_root_depth": 0.0, "gene_root_spread": 0.0,
                "root_cells": 0.0, "root_depth": 0.0}
        if not self.trees:
            return base
        n = len(self.trees)
        heights = [t.get_height() for t in self.trees]
        base.update({
            "population": n,
            "avg_age": sum(t.age for t in self.trees) / n,
            "avg_height": sum(heights) / n,
            "avg_energy": sum(t.energy for t in self.trees) / n,
            "max_height": float(max(heights)),
            "species": self.get_species_count(),
            "needle_share": sum(t.genome.is_needle for t in self.trees) / n,
            "branchy_share": sum(t.genome.has_branches for t in self.trees) / n,
            "gene_height": sum(t.genome.max_height for t in self.trees) / n,
            "gene_root_depth": sum(t.genome.root_depth for t in self.trees) / n,
            "gene_root_spread": sum(t.genome.root_spread for t in self.trees) / n,
            "root_cells": sum(t.count(ROOT) for t in self.trees) / n,
            "root_depth": sum(t.root_depth() for t in self.trees) / n,
            "avg_health": sum(t.health for t in self.trees) / n,
        })
        return base

    def get_species_count(self) -> int:
        """Number of distinct genome buckets (coarse species)."""
        return len({t.genome.species_key() for t in self.trees})

    def get_genetic_diversity(self, sample: int = 40) -> float:
        """Mean pairwise genome distance over a random sample of trees."""
        trees = self.trees if len(self.trees) <= sample else random.sample(self.trees, sample)
        if len(trees) < 2:
            return 0.0
        total, pairs = 0.0, 0
        for i, a in enumerate(trees):
            for b in trees[i + 1:]:
                total += a.genome.distance_to(b.genome)
                pairs += 1
        return total / pairs

    def get_grid_state(self) -> np.ndarray:
        """Cell kinds [height, width] uint8 (see world.py constants)."""
        return self.world.kind

    def get_tree_colors(self) -> Dict[int, tuple]:
        """Map tree id -> current leaf RGB (health-tinted; corpses brown)."""
        colors = {t.id: t.leaf_rgb() for t in self.trees}
        colors.update({c[0].id: DEAD for c in self.corpses})
        return colors

    def get_seed_positions(self) -> List[tuple]:
        return [(int(s.x), int(s.y)) for s in self.seeds]

    def reset(self) -> None:
        """Restart life with the same settings; painted soil is kept."""
        soil, rain = self.world.soil.copy(), self.world.rain
        self.__init__(self.grid_height, self.grid_width,
                      self.reproduction_mutation_rate, self.growth_mutation_rate,
                      self.initial_trees, start=self.start, rain=rain)
        self.world.soil[:] = soil
        self.world.set_rain(rain)


__all__ = ["Simulation", "SOIL_NAMES", "ABSORPTION"]
