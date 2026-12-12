"""Genetic system for tree evolution.

Genes control shape (trunk height, branching chance/angle/length), leaf
type (broad leaves vs needles), roots, seeds and energy economy.
Mutations occur at reproduction and (rarely) during growth.
"""

import json
import random
from dataclasses import asdict, dataclass, fields
from typing import Dict

#: Allowed (min, max) range per gene.
BOUNDS = {
    "max_height": (1.0, 75.0),           # trunk height; < 2 = no trunk
    "branch_width": (1.0, 12.0),         # branch length (cells)
    "energy_cost_per_cell": (0.3, 3.0),
    "yield_rate": (0.1, 1.0),
    "leaf_type": (0.01, 1.0),            # < 0.5 broad leaves, >= 0.5 needles
    "brittleness": (0.01, 1.0),
    "root_size": (1.0, 20.0),            # root mass (max cells / 3)
    "root_depth": (1.0, 25.0),           # how deep roots may go (cells)
    "root_spread": (1.0, 15.0),          # how wide roots may go (cells each side)
    "branch_chance": (0.01, 1.0),        # < NO_BRANCH = no branches at all
    "branch_angle": (0.01, 1.0),         # 0 horizontal .. 1 vertical
    "seed_size": (0.1, 1.0),             # big = more energy, falls straighter
}
NO_BRANCH = 0.1


@dataclass
class Genome:
    """Tree genetic parameters (see BOUNDS for meaning and ranges)."""

    max_height: float = 20.0
    branch_width: float = 3.0
    energy_cost_per_cell: float = 1.0
    yield_rate: float = 0.7
    leaf_type: float = 0.2
    brittleness: float = 0.1
    root_size: float = 5.0
    branch_chance: float = 0.6
    branch_angle: float = 0.3
    seed_size: float = 0.5
    root_depth: float = 6.0
    root_spread: float = 4.0

    @classmethod
    def random(cls) -> "Genome":
        """Random genome (complex trees)."""
        return cls(
            max_height=random.uniform(10.0, 40.0),
            branch_width=random.uniform(1.0, 6.0),
            energy_cost_per_cell=random.uniform(0.5, 2.0),
            yield_rate=random.uniform(0.4, 0.95),
            leaf_type=random.uniform(0.01, 1.0),
            brittleness=random.uniform(0.01, 0.3),
            root_size=random.uniform(2.0, 10.0),
            branch_chance=random.uniform(0.01, 1.0),
            branch_angle=random.uniform(0.01, 1.0),
            seed_size=random.uniform(0.1, 1.0),
            root_depth=random.uniform(2.0, 15.0),
            root_spread=random.uniform(1.0, 8.0),
        )

    @classmethod
    def primitive(cls) -> "Genome":
        """Simplest plant: no trunk, no branches, a few leaves on a stub."""
        return cls(max_height=1.0, branch_width=1.0, energy_cost_per_cell=1.0,
                   yield_rate=0.7, leaf_type=random.uniform(0.1, 0.9),
                   brittleness=0.05, root_size=2.0, branch_chance=0.01,
                   branch_angle=0.3, seed_size=0.5, root_depth=2.0, root_spread=2.0)

    def mutate(self, mutation_rate: float = 0.1,
               mutation_intensity: float = 0.2) -> "Genome":
        """Mutated copy; each gene changes with probability mutation_rate.

        Step size is relative to the gene's range, so tiny genes (e.g. a
        trunk of height 1) can still evolve.
        """
        genes = asdict(self)
        for key, value in genes.items():
            if random.random() < mutation_rate:
                lo, hi = BOUNDS[key]
                delta = (hi - lo) * mutation_intensity * 0.3 * random.uniform(-1, 1)
                genes[key] = min(hi, max(lo, value + delta))
        return Genome(**genes)

    @property
    def is_needle(self) -> bool:
        return self.leaf_type >= 0.5

    @property
    def has_branches(self) -> bool:
        return self.branch_chance >= NO_BRANCH

    def species_key(self) -> tuple:
        """Coarse genome bucket used to count species."""
        return (int(self.max_height // 6), self.has_branches,
                int(self.branch_angle * 3), self.is_needle,
                int(self.root_depth // 6), int(self.root_spread // 4),
                int(self.seed_size * 3))

    def color(self) -> tuple:
        """Healthy leaf RGB: broad leaves bright green, needles blue-green."""
        if self.is_needle:
            return (30, int(95 + 40 * self.yield_rate), int(70 + 40 * self.seed_size))
        return (int(50 + 60 * self.seed_size), int(150 + 80 * self.yield_rate), 40)

    def to_dict(self) -> Dict[str, float]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, float]) -> "Genome":
        """Create from dict; unknown keys (old saves) are ignored."""
        names = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in data.items() if k in names})

    def to_json(self) -> str:
        return json.dumps(self.to_dict())

    @classmethod
    def from_json(cls, json_str: str) -> "Genome":
        return cls.from_dict(json.loads(json_str))

    def distance_to(self, other: "Genome") -> float:
        """Euclidean distance with each gene normalised to its range."""
        a, b = self.to_dict(), other.to_dict()
        return sum(((a[k] - b[k]) / (BOUNDS[k][1] - BOUNDS[k][0])) ** 2
                   for k in a) ** 0.5
