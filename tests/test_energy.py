"""Tests for energy system."""

import pytest
import numpy as np
from src.energy import EnergyField


class TestEnergyFieldInit:
    """Test energy field initialization."""
    
    def test_field_dimensions(self):
        """Check field has correct dimensions."""
        ef = EnergyField(128, 128)
        assert ef.light_field.shape == (128, 128)
        assert ef.nutrient_field.shape == (128, 128)
    
    def test_light_initialized_full(self):
        """Light should start at full strength."""
        ef = EnergyField(100, 100)
        assert np.all(ef.light_field == 1.0)
    
    def test_nutrient_in_soil_layer(self):
        """Nutrients should only be in soil (bottom 20%)."""
        ef = EnergyField(100, 100)
        soil_start = 80
        
        # Check soil layer has nutrients
        assert np.all(ef.nutrient_field[soil_start:] > 0)
        # Check above soil has no nutrients
        assert np.all(ef.nutrient_field[:soil_start] == 0)


class TestLightUpdate:
    """Test light distribution updates."""
    
    def test_light_blocked_by_tree(self):
        """Tree blocks light below it."""
        ef = EnergyField(100, 100)
        occupied = np.zeros((100, 100), dtype=bool)
        
        # Place tree at column 50, rows 0-5
        occupied[0:6, 50] = True
        
        ef.update_light(occupied)
        
        # Check light is reduced below tree
        assert ef.light_field[6, 50] < 1.0
        assert ef.light_field[3, 50] > ef.light_field[6, 50]
        assert ef.light_field[20, 50] <= ef.light_field[6, 50]
    
    def test_light_exponential_decay(self):
        """Light should decay exponentially with depth."""
        ef = EnergyField(100, 100)
        occupied = np.zeros((100, 100), dtype=bool)
        occupied[10, 50] = True
        
        ef.update_light(occupied)
        
        # Check exponential pattern
        light_11 = ef.light_field[11, 50]
        light_12 = ef.light_field[12, 50]
        light_13 = ef.light_field[13, 50]
        
        ratio = light_11 / light_12
        ratio2 = light_12 / light_13
        
        # Ratios should be consistent (exponential)
        assert abs(ratio - ratio2) < 0.1
    
    def test_light_unblocked_columns(self):
        """Columns without trees stay full light."""
        ef = EnergyField(100, 100)
        occupied = np.zeros((100, 100), dtype=bool)
        occupied[5:10, 25] = True
        
        ef.update_light(occupied)
        
        # Unblocked column should have full light everywhere
        assert np.all(ef.light_field[:, 50] == 1.0)


class TestEnergyCollection:
    """Test energy collection mechanics."""
    
    def test_leaf_collects_light(self):
        """Leaves should collect light energy."""
        ef = EnergyField(100, 100)
        ef.light_field.fill(0.8)
        
        energy = ef.collect_energy(50, 50, has_leaves=True, has_roots=False)
        assert abs(energy - 0.8) < 1e-6
    
    def test_roots_collect_nutrients(self):
        """Roots should collect nutrient energy."""
        ef = EnergyField(100, 100)
        soil_start = 80
        
        # In soil layer
        energy = ef.collect_energy(50, 85, has_leaves=False, has_roots=True)
        assert energy > 0
        
        # Above soil
        energy = ef.collect_energy(50, 50, has_leaves=False, has_roots=True)
        assert energy == 0
    
    def test_combined_collection(self):
        """Cell with both leaves and roots collects both."""
        ef = EnergyField(100, 100)
        ef.light_field.fill(0.5)
        ef.nutrient_field[85:] = 0.6
        
        # Above soil with leaves+roots
        energy = ef.collect_energy(50, 50, has_leaves=True, has_roots=True)
        assert energy == 0.5  # Only light
        
        # In soil with leaves+roots
        energy = ef.collect_energy(50, 85, has_leaves=True, has_roots=True)
        assert abs(energy - 1.1) < 0.001  # Light + nutrient


class TestBoundaryConditions:
    """Test edge cases and boundaries."""
    
    def test_get_light_out_of_bounds(self):
        """Out of bounds should return 0."""
        ef = EnergyField(100, 100)
        assert ef.get_light_energy(-1, 50) == 0.0
        assert ef.get_light_energy(50, -1) == 0.0
        assert ef.get_light_energy(150, 50) == 0.0
    
    def test_get_nutrient_out_of_bounds(self):
        """Out of bounds should return 0."""
        ef = EnergyField(100, 100)
        assert ef.get_nutrient_energy(-1, 50) == 0.0
        assert ef.get_nutrient_energy(50, 150) == 0.0
    
    def test_field_snapshot(self):
        """Get field snapshots for visualization."""
        ef = EnergyField(50, 50)
        
        light_snap = ef.get_field_snapshot("light")
        nutrient_snap = ef.get_field_snapshot("nutrient")
        
        assert light_snap.shape == (50, 50)
        assert nutrient_snap.shape == (50, 50)
        assert not np.shares_memory(light_snap, ef.light_field)  # Should be copy
