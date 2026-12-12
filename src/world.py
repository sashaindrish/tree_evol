"""Shared world grid: cell owners/kinds, soil types and water.

Row 0 is the sky top; rows >= ground_y are soil.
"""

import numpy as np

EMPTY, WOOD, LEAF, ROOT, NEEDLE = 0, 1, 2, 3, 4

#: name, fertility (nutrients), water retention, rgb, hardness (0 soft .. 1 impenetrable)
SOILS = [
    ("loam", 1.0, 0.7, (110, 75, 45), 0.1),
    ("sand", 0.45, 0.3, (205, 180, 115), 0.0),
    ("clay", 0.7, 1.0, (150, 95, 75), 0.5),
    ("rock", 0.15, 0.15, (115, 115, 120), 0.85),
]
MIXED = len(SOILS)  # brush index meaning "random patchy mix"
SOIL_NAMES = [s[0] for s in SOILS] + ["mixed"]


class World:
    """Occupancy + soil grid shared by all trees (prevents overlap)."""

    def __init__(self, height: int, width: int, soil_fraction: float = 0.2,
                 soil: str = "loam", rain: float = 1.0):
        self.height = height
        self.width = width
        self.ground_y = int(height * (1.0 - soil_fraction))
        self.owner = np.zeros((height, width), dtype=np.int32)  # 0 = nobody
        self.kind = np.zeros((height, width), dtype=np.uint8)
        self.soil = np.zeros((height, width), dtype=np.uint8)
        self.rain = rain
        self.soil_version = 0
        self.fill_soil(SOIL_NAMES.index(soil))

    # ---- cells -------------------------------------------------------
    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height

    def is_free(self, x: int, y: int) -> bool:
        return self.in_bounds(x, y) and self.owner[y, x] == 0

    def set(self, x: int, y: int, owner_id: int, kind: int) -> None:
        self.owner[y, x] = owner_id
        self.kind[y, x] = kind

    def clear(self, x: int, y: int) -> None:
        self.owner[y, x] = 0
        self.kind[y, x] = EMPTY

    # ---- soil & water ------------------------------------------------
    def _random_mix(self, shape) -> np.ndarray:
        """Patchy, non-uniform mix: coarse blobs plus per-cell speckle."""
        h, w = shape
        blob = np.random.randint(0, len(SOILS), (h // 5 + 1, w // 8 + 1))
        mix = np.kron(blob, np.ones((5, 8), dtype=int))[:h, :w]
        speckle = np.random.random((h, w)) < 0.2
        mix[speckle] = np.random.randint(0, len(SOILS), int(speckle.sum()))
        return mix.astype(np.uint8)

    def fill_soil(self, soil_type: int) -> None:
        """Fill the whole soil layer with one type, or MIXED patches."""
        g = self.ground_y
        if soil_type == MIXED:
            self.soil[g:] = self._random_mix(self.soil[g:].shape)
        else:
            self.soil[g:] = soil_type
        self._update_resources()

    def paint_soil(self, x: int, y: int, soil_type: int, radius: int = 3) -> None:
        """Paint a disc of soil (MIXED = random types per cell)."""
        ys, xs = np.ogrid[:self.height, :self.width]
        mask = ((xs - x) ** 2 + (ys - y) ** 2 <= radius ** 2) & (ys >= self.ground_y)
        if soil_type == MIXED:
            self.soil[mask] = np.random.randint(0, len(SOILS), int(mask.sum()))
        else:
            self.soil[mask] = soil_type
        self._update_resources()

    def set_rain(self, rain: float) -> None:
        self.rain = max(0.0, rain)
        self._update_resources()

    def _update_resources(self) -> None:
        """Per-cell water, nutrients and hardness for a root in that cell.

        Nutrients are richest near the surface, water collects deeper down,
        so shallow-wide and deep roots are different survival strategies.
        """
        fert = np.array([s[1] for s in SOILS], dtype=np.float32)
        ret = np.array([s[2] for s in SOILS], dtype=np.float32)
        hard = np.array([s[4] for s in SOILS], dtype=np.float32)
        g = self.ground_y
        depth = np.zeros((self.height, 1), dtype=np.float32)
        depth[g:, 0] = np.linspace(0, 1, self.height - g)
        self.nutrients = fert[self.soil] * (1.3 - 0.9 * depth)
        self.water = np.minimum(1.0, self.rain * ret[self.soil] * (0.6 + 1.6 * depth))
        self.hardness = hard[self.soil]
        self.nutrients[:g] = 0
        self.water[:g] = 0
        self.hardness[:g] = 0
        self.soil_version += 1
