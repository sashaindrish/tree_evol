"""Individual tree: gene-driven, always-connected growth.

Anatomy:
  * WOOD   - trunk (up to genome.max_height) and branches. Branches sprout
             every BRANCH_SPACING trunk rows with chance genome.branch_chance
             and grow outward or upward according to genome.branch_angle.
  * LEAF / NEEDLE - on wood; type from genome.leaf_type. Broad leaves give
             more energy but need more water; needles are frugal.
  * ROOT   - in soil; supply water and nutrients (depend on soil and rain).
Every new cell is 4-adjacent to the tree's own wood/root, so a tree is
always one connected shape and never overlaps other trees.
"""

import itertools
import random
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from src.genome import Genome
from src.world import World, WOOD, LEAF, ROOT, NEEDLE

Pos = Tuple[int, int]

CELL_COST = 1.0
UPKEEP = {WOOD: 0.015, LEAF: 0.025, NEEDLE: 0.015, ROOT: 0.01}
WATER_NEED = {LEAF: 0.3, NEEDLE: 0.08}    # per leaf cell
NUTRIENT_NEED = 0.15                      # per leaf cell
LEAF_YIELD = {LEAF: 1.0, NEEDLE: 0.5}
LEAF_RATIO = 1.6
ROOT_SUPPORT = 4
BRANCH_SPACING = 3
MATURITY_AGE = 25
SEED_BASE = 6.0
REPRO_CHANCE = 0.5   # chance per step once energy allows a seed

YELLOW = (225, 205, 60)
BROWN = (120, 75, 30)
DEAD = (90, 55, 25)

_ids = itertools.count(1)


def _lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


@dataclass
class Seed:
    """A falling seed (drawn as a white pixel)."""
    x: float
    y: float
    vx: float
    vy: float
    genome: Genome
    energy: float


@dataclass
class Tree:
    """A plant rooted at (x, y); y is the last row above soil."""

    x: int
    y: int
    genome: Genome
    energy: float = 10.0
    age: int = 0
    is_alive: bool = True
    cells: Dict[Pos, int] = field(default_factory=dict)
    id: int = field(default_factory=lambda: next(_ids))

    def __post_init__(self):
        if not self.cells:
            self.cells = {(self.x, self.y): WOOD, (self.x, self.y + 1): ROOT}
        self.top_y = min(y for (x, y), k in self.cells.items()
                         if k == WOOD and x == self.x)
        self.leaf_kind = NEEDLE if self.genome.is_needle else LEAF
        mult = 1.15 if self.genome.is_needle else 1.0
        self.lifespan = int((150 + 6 * self.genome.max_height) * mult)
        self.branches: List[list] = []   # [tip_x, tip_y, dir, length]
        self.health = 1.0
        self.last_income = 0.0

    # ---- geometry -----------------------------------------------------
    def get_height(self) -> int:
        """Trunk height in cells above the soil."""
        return self.y - self.top_y + 1

    def get_width(self) -> int:
        xs = [x for x, _ in self.cells]
        return max(xs) - min(xs) + 1

    def count(self, kind: int) -> int:
        return sum(1 for k in self.cells.values() if k == kind)

    def root_depth(self) -> int:
        """Actual root depth below the soil surface (cells)."""
        return max(y for (_, y), k in self.cells.items() if k == ROOT) - self.y

    def count_leaves(self) -> int:
        return self.count(self.leaf_kind)

    def leaf_rgb(self) -> tuple:
        """Leaf color by health: own color -> yellow (starving) -> brown."""
        if not self.is_alive:
            return DEAD
        h = self.health
        if h >= 0.5:
            return _lerp(self.genome.color(), YELLOW, (1 - h) / 0.5)
        return _lerp(YELLOW, BROWN, (0.5 - h) / 0.5)

    # ---- world interaction -------------------------------------------
    def plant(self, world: World) -> bool:
        """Claim initial cells in the world. Returns False if blocked."""
        if not all(world.is_free(x, y) for x, y in self.cells):
            return False
        for (x, y), k in self.cells.items():
            world.set(x, y, self.id, k)
        return True

    def remove_from(self, world: World) -> None:
        for x, y in self.cells:
            if world.owner[y, x] == self.id:
                world.clear(x, y)

    def _place(self, world: World, pos: Pos, kind: int) -> None:
        self.cells[pos] = kind
        world.set(pos[0], pos[1], self.id, kind)

    def _usable(self, world: World, x: int, y: int) -> bool:
        """Free air cell, or our own leaf (wood may overgrow it)."""
        if not world.in_bounds(x, y) or y >= world.ground_y:
            return False
        if world.owner[y, x] == 0:
            return True
        return self.cells.get((x, y)) == self.leaf_kind

    # ---- energy ------------------------------------------------------
    def collect(self, world: World, light) -> float:
        """Energy income: leaf light, limited by root water and nutrients."""
        leaves = [p for p, k in self.cells.items() if k == self.leaf_kind]
        if not leaves:
            return 0.0
        light_sum = float(sum(light[y, x] for x, y in leaves))
        roots = [p for p, k in self.cells.items() if k == ROOT]
        water = float(sum(world.water[y, x] for x, y in roots))
        nutr = float(sum(world.nutrients[y, x] for x, y in roots))
        n = len(leaves)
        eff = min(1.0, water / (n * WATER_NEED[self.leaf_kind]),
                  nutr / (n * NUTRIENT_NEED))
        return light_sum * self.genome.yield_rate * LEAF_YIELD[self.leaf_kind] * eff

    def upkeep(self) -> float:
        return sum(UPKEEP[k] for k in self.cells.values())

    # ---- growth ------------------------------------------------------
    def _on_trunk_grown(self) -> None:
        g = self.genome
        h = self.get_height()
        if g.has_branches and h >= max(2, int(g.max_height * 0.3)) \
                and h % BRANCH_SPACING == 0:
            for d in (-1, 1):
                if random.random() < g.branch_chance:
                    self.branches.append([self.x, self.top_y, d, 0])

    def _branch_step(self, world: World, br: list) -> Optional[Pos]:
        """Next branch cell: sideways, diagonal (up-out) or up.

        branch_angle a: 0 -> mostly sideways, 0.5 -> mostly diagonal,
        1 -> mostly vertical. Diagonal cells touch by corner.
        """
        tx, ty, d, length = br
        a = self.genome.branch_angle
        steps = [((tx + d, ty), (1 - a) ** 2),
                 ((tx + d, ty - 1), 2 * a * (1 - a) + 0.05)]
        if length > 0:  # first step always leaves the trunk
            steps.append(((tx, ty - 1), a * a))
        while steps:
            total = sum(w for _, w in steps)
            r = random.random() * total
            for i, (pos, w) in enumerate(steps):
                r -= w
                if r <= 0:
                    break
            pos = steps.pop(i)[0]
            if self._usable(world, *pos):
                return pos
        return None

    def _grow_wood(self, world: World) -> bool:
        trunk_ok = self.get_height() < int(self.genome.max_height) and \
            self._usable(world, self.x, self.top_y - 1)
        max_len = int(round(self.genome.branch_width))
        active = [b for b in self.branches if b[3] < max_len]
        choices = (["trunk"] * 3 if trunk_ok else []) + active
        random.shuffle(choices)
        for c in choices:
            if c == "trunk":
                self.top_y -= 1
                self._place(world, (self.x, self.top_y), WOOD)
                self._on_trunk_grown()
                return True
            pos = self._branch_step(world, c)
            if pos is None:
                c[3] = max_len  # blocked: branch stops growing
                continue
            self._place(world, pos, WOOD)
            c[0], c[1], c[3] = pos[0], pos[1], c[3] + 1
            return True
        return False

    def _leaf_options(self, world: World) -> List[Pos]:
        opts = []
        for (cx, cy), k in self.cells.items():
            if k == WOOD:
                for nx, ny in ((cx, cy - 1), (cx - 1, cy), (cx + 1, cy), (cx, cy + 1)):
                    if ny < world.ground_y and world.is_free(nx, ny):
                        opts.append((nx, ny))
        return opts

    def _root_options(self, world: World) -> List[Pos]:
        """Free soil cells next to roots within the root_depth/root_spread genes."""
        g = self.genome
        max_y = world.ground_y + int(g.root_depth)
        spread = int(g.root_spread)
        opts = []
        for (cx, cy), k in self.cells.items():
            if k != ROOT:
                continue
            for nx, ny in ((cx, cy + 1), (cx - 1, cy), (cx + 1, cy),
                           (cx - 1, cy + 1), (cx + 1, cy + 1)):
                if world.ground_y <= ny < max_y and abs(nx - self.x) <= spread \
                        and world.is_free(nx, ny):
                    opts.append((nx, ny))
        return opts

    def _grow_root(self, world: World) -> bool:
        """Try a few root cells; hard soil (clay, rock) often stops them."""
        opts = self._root_options(world)
        random.shuffle(opts)
        for x, y in opts[:3]:
            if random.random() >= world.hardness[y, x]:
                self._place(world, (x, y), ROOT)
                return True
        return False

    def grow(self, world: World) -> int:
        """Spend energy on at most one new cell. Returns cells added."""
        cost = CELL_COST * self.genome.energy_cost_per_cell
        if self.energy < cost + self.upkeep() * 3:
            return 0
        leaves, wood, roots = self.count_leaves(), self.count(WOOD), self.count(ROOT)
        max_roots = self.genome.root_size * 3
        plans = ["root"] if roots * ROOT_SUPPORT < leaves + 2 and roots < max_roots else []
        plans += ["leaf", "wood"] if leaves < wood * LEAF_RATIO else ["wood", "leaf"]
        plans.append("root")
        for plan in plans:
            if plan == "wood":
                if self._grow_wood(world):
                    self.energy -= cost
                    return 1
            elif plan == "leaf":
                opts = self._leaf_options(world)
                if opts:
                    self._place(world, random.choice(opts), self.leaf_kind)
                    self.energy -= cost * (0.6 if self.leaf_kind == LEAF else 0.8)
                    return 1
            elif roots < max_roots:
                if self._grow_root(world):
                    self.energy -= cost * 0.5
                    return 1
        return 0

    # ---- life cycle --------------------------------------------------
    def step(self, world: World, light, growth_mutation_rate: float = 0.01) -> None:
        """One life step: collect, pay upkeep, grow, age, maybe die."""
        if not self.is_alive:
            return
        upkeep = self.upkeep()
        self.last_income = self.collect(world, light)
        self.energy += self.last_income - upkeep
        target = 0.6 * min(1.0, self.last_income / (2 * upkeep)) + \
            0.4 * min(1.0, max(0.0, self.energy) / (upkeep * 40 + 1))
        self.health = 0.9 * self.health + 0.1 * target
        self.grow(world)
        if random.random() < growth_mutation_rate:
            self.genome = self.genome.mutate(mutation_rate=0.3, mutation_intensity=0.1)
        self.age_step(world)
        if self.energy <= 0 or self.age >= self.lifespan:
            self.is_alive = False

    def age_step(self, world: Optional[World] = None) -> None:
        """Age one step; brittle trees randomly drop a leaf."""
        self.age += 1
        if random.random() < self.genome.brittleness * 0.05:
            leaves = [p for p, k in self.cells.items() if k == self.leaf_kind]
            if leaves:
                pos = random.choice(leaves)
                del self.cells[pos]
                if world is not None:
                    world.clear(*pos)

    def try_reproduce(self, reproduction_mutation_rate: float = 0.1) -> Optional[Seed]:
        """Release a mutated seed from a leaf if mature and well fed."""
        if not self.is_alive or self.age < MATURITY_AGE:
            return None
        g = self.genome
        seed_energy = SEED_BASE * (0.4 + g.seed_size)
        if self.energy < seed_energy * 2 + self.upkeep() * 5 or \
                random.random() > REPRO_CHANCE:
            return None
        leaves = [p for p, k in self.cells.items() if k == self.leaf_kind]
        sx, sy = random.choice(leaves) if leaves else (self.x, self.top_y)
        self.energy -= seed_energy * 1.25
        # light seeds fly far and fall slowly, heavy seeds drop nearby
        return Seed(x=sx + 0.5, y=float(sy),
                    vx=random.choice((-1, 1)) * random.uniform(0.3, 1.0)
                    * (0.6 + 2.4 * (1.0 - g.seed_size)),
                    vy=0.15 + 0.35 * g.seed_size,
                    genome=g.mutate(mutation_rate=reproduction_mutation_rate),
                    energy=seed_energy)
