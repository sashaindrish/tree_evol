"""Tests for genome system."""

import pytest
import json
from src.genome import Genome


class TestGenomeCreation:
    """Test genome instantiation and defaults."""
    
    def test_default_genome(self):
        """Check default genome values are reasonable."""
        g = Genome()
        assert g.max_height == 20.0
        assert g.yield_rate == 0.7
        assert 0 <= g.brittleness <= 1.0
    
    def test_random_genome(self):
        """Check random genome is within expected ranges."""
        g = Genome.random()
        assert 10.0 <= g.max_height <= 40.0
        assert 1.0 <= g.branch_width <= 6.0
        assert 0.5 <= g.energy_cost_per_cell <= 2.0
        assert 0.4 <= g.yield_rate <= 0.95
        assert 0.0 <= g.brittleness <= 0.3
        assert 2.0 <= g.root_size <= 10.0


class TestMutation:
    """Test mutation system."""
    
    def test_mutation_creates_new_instance(self):
        """Mutation should not modify original."""
        g1 = Genome.random()
        g2 = g1.mutate()
        assert g1 is not g2
    
    def test_mutation_zero_rate_no_change(self):
        """Zero mutation rate should preserve genome."""
        g1 = Genome(max_height=20.0, branch_width=3.0)
        g2 = g1.mutate(mutation_rate=0.0)
        assert g1.to_dict() == g2.to_dict()
    
    def test_mutation_intensity(self):
        """Higher intensity should produce larger changes."""
        g = Genome(max_height=20.0)
        
        mutated_weak = g.mutate(mutation_rate=1.0, mutation_intensity=0.01)
        mutated_strong = g.mutate(mutation_rate=1.0, mutation_intensity=0.5)
        
        weak_change = abs(g.max_height - mutated_weak.max_height)
        strong_change = abs(g.max_height - mutated_strong.max_height)
        
        # Strong should change more (on average)
        assert strong_change >= weak_change * 0.8  # Allow variance
    
    def test_mutation_no_negative_values(self):
        """Mutation should never produce negative parameters."""
        for _ in range(50):
            g = Genome.random()
            m = g.mutate(mutation_rate=1.0, mutation_intensity=0.5)
            assert all(v > 0 for v in m.to_dict().values())


class TestSerialization:
    """Test save/load functionality."""
    
    def test_to_dict_from_dict(self):
        """Round-trip through dictionary."""
        g1 = Genome.random()
        d = g1.to_dict()
        g2 = Genome.from_dict(d)
        assert g1.to_dict() == g2.to_dict()
    
    def test_to_json_from_json(self):
        """Round-trip through JSON."""
        g1 = Genome.random()
        json_str = g1.to_json()
        assert isinstance(json_str, str)
        
        g2 = Genome.from_json(json_str)
        assert g1.to_dict() == g2.to_dict()
    
    def test_json_valid_format(self):
        """JSON should be parseable."""
        g = Genome.random()
        json_str = g.to_json()
        parsed = json.loads(json_str)
        
        assert "max_height" in parsed
        assert "yield_rate" in parsed


class TestDistance:
    """Test genetic distance metric."""
    
    def test_distance_zero_to_self(self):
        """Distance to self should be zero."""
        g = Genome.random()
        assert g.distance_to(g) < 1e-6
    
    def test_distance_symmetry(self):
        """Distance should be symmetric."""
        g1 = Genome.random()
        g2 = Genome.random()
        assert abs(g1.distance_to(g2) - g2.distance_to(g1)) < 1e-6
    
    def test_distance_triangle_inequality(self):
        """Distance should satisfy triangle inequality."""
        g1 = Genome.random()
        g2 = Genome.random()
        g3 = Genome.random()
        
        d12 = g1.distance_to(g2)
        d23 = g2.distance_to(g3)
        d13 = g1.distance_to(g3)
        
        assert d13 <= d12 + d23 + 1e-5  # Small epsilon for floating point
    
    def test_identical_genomes_zero_distance(self):
        """Identical genomes should have zero distance."""
        g1 = Genome(max_height=20.0, yield_rate=0.7)
        g2 = Genome(max_height=20.0, yield_rate=0.7)
        assert g1.distance_to(g2) < 1e-6
