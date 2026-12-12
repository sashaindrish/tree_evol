"""Tests for statistics module."""

import pytest
from src.stats import PopulationStats
from src.simulation import Simulation


class TestPopulationStats:
    """Test statistics tracking."""
    
    def test_stats_initialization(self):
        """Stats object should initialize."""
        stats = PopulationStats()
        assert stats.history is not None
        assert len(stats.history) == 0
    
    def test_record_snapshot(self):
        """Should record population snapshot."""
        stats = PopulationStats()
        snapshot = {
            "step": 0,
            "population": 5,
            "avg_age": 2.5,
            "avg_height": 3.0,
        }
        
        stats.record(snapshot)
        assert len(stats.history) == 1
        assert stats.history[0] == snapshot
    
    def test_multiple_snapshots(self):
        """Should handle multiple snapshots."""
        stats = PopulationStats()
        
        for step in range(10):
            stats.record({"step": step, "population": 5 + step})
        
        assert len(stats.history) == 10
        assert stats.history[9]["step"] == 9
    
    def test_get_time_series(self):
        """Should extract time series data."""
        stats = PopulationStats()
        
        for step in range(5):
            stats.record({
                "step": step,
                "population": 10 + step,
                "avg_age": 2.0 + step * 0.5,
            })
        
        pop_series = stats.get_time_series("population")
        assert pop_series == [10, 11, 12, 13, 14]
    
    def test_get_summary(self):
        """Should provide summary statistics."""
        stats = PopulationStats()
        
        for step in range(10):
            stats.record({"step": step, "population": 5 + step})
        
        summary = stats.get_summary()
        
        assert "max_population" in summary
        assert "min_population" in summary
        assert summary["max_population"] == 14
        assert summary["min_population"] == 5
    
    def test_export_data(self):
        """Should export data as JSON."""
        stats = PopulationStats()
        
        for step in range(3):
            stats.record({"step": step, "population": 5})
        
        json_str = stats.export_json()
        assert isinstance(json_str, str)
        assert "population" in json_str
    
    def test_clear_history(self):
        """Should clear recorded history."""
        stats = PopulationStats()
        
        for _ in range(5):
            stats.record({"step": 0, "population": 5})
        
        assert len(stats.history) == 5
        stats.clear()
        assert len(stats.history) == 0


class TestIntegrationWithSimulation:
    """Test statistics integration with simulation."""
    
    def test_stats_from_simulation(self):
        """Should collect stats from running simulation."""
        sim = Simulation(initial_trees=3)
        stats = PopulationStats()
        
        for step in range(5):
            sim.step()
            sim_stats = sim.get_population_stats()
            sim_stats["step"] = step
            stats.record(sim_stats)
        
        assert len(stats.history) == 5
        
        # Check data consistency
        pop_series = stats.get_time_series("population")
        assert len(pop_series) == 5
