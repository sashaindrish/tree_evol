"""Energy system: light and nutrient distribution.

Light decreases with depth (exponential). Nutrients available at soil layer.
Highest tree in a column captures most light (competition).
"""

import numpy as np
from typing import Tuple


class EnergyField:
    """Manages light and nutrient distribution on grid."""
    
    def __init__(self, grid_height: int, grid_width: int):
        """Initialize energy field.
        
        Args:
            grid_height: Number of vertical cells
            grid_width: Number of horizontal cells
        """
        self.grid_height = grid_height
        self.grid_width = grid_width
        
        # Light distribution: 0.0 (dark) to 1.0 (full light)
        self.light_field = np.ones((grid_height, grid_width), dtype=np.float32)
        
        # Nutrient availability: primarily at soil layer (bottom 20%)
        self.nutrient_field = np.zeros((grid_height, grid_width), dtype=np.float32)
        soil_start = int(grid_height * 0.8)
        self.nutrient_field[soil_start:] = 1.0
    
    def update_light(self, absorption: np.ndarray) -> None:
        """Recompute light: sunlight falls from row 0, each cell absorbs part.
        
        light[y] = prod(1 - absorption[k]) for k < y, so the tallest tree in
        a column gets full light and everything under it is shaded.
        
        Args:
            absorption: [height, width] fraction absorbed per cell (0..1);
                a boolean occupancy array is treated as 0.3 per occupied cell.
        """
        if absorption.dtype == bool:
            absorption = absorption * np.float32(0.3)
        transmit = np.cumprod(1.0 - absorption.astype(np.float32), axis=0)
        self.light_field[0, :] = 1.0
        self.light_field[1:, :] = transmit[:-1, :]
    
    def get_light_energy(self, x: int, y: int) -> float:
        """Get light energy at cell [y, x].
        
        Args:
            x: Column (0 = left)
            y: Row (0 = top, increasing downward)
        
        Returns:
            Light energy 0.0-1.0
        """
        if 0 <= y < self.grid_height and 0 <= x < self.grid_width:
            return float(self.light_field[y, x])
        return 0.0
    
    def get_nutrient_energy(self, x: int, y: int) -> float:
        """Get nutrient availability at cell [y, x].
        
        Only available in soil (bottom layer) and roots.
        
        Args:
            x: Column
            y: Row
        
        Returns:
            Nutrient energy 0.0-1.0
        """
        if 0 <= y < self.grid_height and 0 <= x < self.grid_width:
            return float(self.nutrient_field[y, x])
        return 0.0
    
    def collect_energy(self, x: int, y: int, 
                      has_leaves: bool = False,
                      has_roots: bool = False) -> float:
        """Collect total energy at a cell.
        
        Leaves collect light, roots collect nutrients.
        
        Args:
            x, y: Cell position
            has_leaves: Whether this cell has leaves
            has_roots: Whether this cell has roots
        
        Returns:
            Total energy collected (0.0+)
        """
        energy = 0.0
        
        if has_leaves:
            energy += self.get_light_energy(x, y)
        
        if has_roots:
            energy += self.get_nutrient_energy(x, y)
        
        return energy
    
    def get_field_snapshot(self, field_type: str = "light") -> np.ndarray:
        """Get copy of field for visualization/analysis.
        
        Args:
            field_type: "light" or "nutrient"
        
        Returns:
            Copy of field array
        """
        if field_type == "light":
            return self.light_field.copy()
        elif field_type == "nutrient":
            return self.nutrient_field.copy()
        return np.zeros_like(self.light_field)
