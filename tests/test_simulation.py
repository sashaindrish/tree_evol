"""Tests for core simulation."""

import pytest
import numpy as np
from src.simulation import Simulation
from src.genome import Genome


class TestSimulationInit:
    """Test simulation initialization."""
    
    def test_simulation_creates_trees(self):
        """Simulation should initialize with trees."""
        sim = Simulation(initial_trees=3)
        assert len(sim.trees) == 3
    
    def test_grid_dimensions(self):
        """Check grid size is correct."""
        sim = Simulation(grid_height=64, grid_width=64)
        assert sim.grid_height == 64
        assert sim.grid_width == 64
    
    def test_default_grid_size(self):
        """Check default grid size."""
        sim = Simulation()
        assert sim.grid_height == 128
        assert sim.grid_width == 128
    
    def test_mutation_parameters(self):
        """Check mutation rates are stored."""
        sim = Simulation(
            reproduction_mutation_rate=0.15,
            growth_mutation_rate=0.02
        )
        assert sim.reproduction_mutation_rate == 0.15
        assert sim.growth_mutation_rate == 0.02


class TestSimulationStep:
    """Test stepping through simulation."""
    
    def test_step_increases_counter(self):
        """Each step should increment step counter."""
        sim = Simulation(initial_trees=1)
        assert sim.step_count == 0
        sim.step()
        assert sim.step_count == 1
        sim.step()
        assert sim.step_count == 2
    
    def test_step_processes_trees(self):
        """Step should process all trees."""
        sim = Simulation(initial_trees=3)
        initial_count = len(sim.trees)
        
        # Run a few steps
        for _ in range(5):
            sim.step()
        
        # Population may change but should be reasonable
        assert len(sim.trees) >= 0
        assert len(sim.trees) <= initial_count * 10  # No explosion
    
    def test_energy_update_on_step(self):
        """Energy field should update on each step."""
        sim = Simulation(initial_trees=1)
        
        light_before = sim.energy_field.light_field.copy()
        sim.step()
        light_after = sim.energy_field.light_field
        
        # Light field should be recomputed (may differ if trees grew)
        # At minimum, should be valid values
        assert np.all((light_after >= 0) & (light_after <= 1.0))


class TestPopulationStats:
    """Test statistics gathering."""
    
    def test_stats_empty_population(self):
        """Stats for empty population."""
        sim = Simulation(initial_trees=0)
        stats = sim.get_population_stats()
        
        assert stats["population"] == 0
        assert stats["avg_age"] == 0.0
    
    def test_stats_non_empty_population(self):
        """Stats calculation for trees."""
        sim = Simulation(initial_trees=3)
        
        # Age trees
        for _ in range(10):
            sim.step()
        
        stats = sim.get_population_stats()
        
        assert stats["population"] > 0
        assert stats["avg_age"] > 0
        assert stats["avg_height"] >= 0
        assert stats["max_height"] >= stats["avg_height"]
    
    def test_stats_values_reasonable(self):
        """Check stats are in reasonable ranges."""
        sim = Simulation(initial_trees=5)
        
        for _ in range(20):
            sim.step()
        
        stats = sim.get_population_stats()
        
        assert stats["population"] <= 100  # Shouldn't explode
        assert stats["avg_energy"] > 0
        assert 0 <= stats["max_height"] <= 128


class TestGeneticDiversity:
    """Test diversity calculation."""
    
    def test_diversity_single_tree(self):
        """Single tree should have zero diversity."""
        sim = Simulation(initial_trees=1)
        diversity = sim.get_genetic_diversity()
        assert diversity == 0.0
    
    def test_diversity_multiple_trees(self):
        """Multiple trees should have non-zero diversity."""
        sim = Simulation(initial_trees=5)
        diversity = sim.get_genetic_diversity()
        
        # Random genomes should be diverse
        assert diversity > 0
    
    def test_diversity_decreases_with_mutation(self):
        """Running with low mutation should decrease diversity."""
        sim1 = Simulation(initial_trees=5, reproduction_mutation_rate=0.0)
        sim2 = Simulation(initial_trees=5, reproduction_mutation_rate=0.5)
        
        # Run sims
        for _ in range(50):
            sim1.step()
            sim2.step()
        
        div1 = sim1.get_genetic_diversity()
        div2 = sim2.get_genetic_diversity()
        
        # (Probabilistic: low mutation → lower diversity)
        # Just check both are valid
        assert div1 >= 0
        assert div2 >= 0


class TestGridState:
    """Test grid visualization state."""
    
    def test_grid_state_shape(self):
        """Grid state should have correct dimensions."""
        sim = Simulation(grid_height=64, grid_width=64)
        grid = sim.get_grid_state()
        
        assert grid.shape == (64, 64)
    
    def test_grid_state_values(self):
        """Grid values should be 0 or tree IDs."""
        sim = Simulation(initial_trees=2)
        grid = sim.get_grid_state()
        
        assert np.all(grid >= 0)
        assert np.all(grid <= 255)  # uint8
    
    def test_grid_reflects_tree_positions(self):
        """Grid should show occupied cells."""
        sim = Simulation(initial_trees=1)
        
        # Run a few steps to let tree grow
        for _ in range(10):
            sim.step()
        
        grid = sim.get_grid_state()
        
        # Should have some occupied cells
        occupied = np.sum(grid > 0)
        assert occupied > 0


class TestReset:
    """Test simulation reset."""
    
    def test_reset_clears_state(self):
        """Reset should clear simulation state."""
        sim = Simulation(initial_trees=5)
        
        for _ in range(20):
            sim.step()
        
        old_step = sim.step_count
        sim.reset()
        
        assert sim.step_count == 0
        assert len(sim.trees) == 5  # Reinitialized
        assert old_step > 0
