"""Save and load genome populations.

Exports population state at simulation end for analysis and future runs.
"""

import json
import os
from pathlib import Path
from datetime import datetime
from typing import List, Dict
from src.genome import Genome
from src.tree import Tree


class GenomeRepository:
    """Manage genome save/load operations."""
    
    def __init__(self, save_dir: str = "data/saved_genomes"):
        """Initialize repository.
        
        Args:
            save_dir: Directory for genome saves
        """
        self.save_dir = Path(save_dir)
        self.save_dir.mkdir(parents=True, exist_ok=True)
    
    def save_population(self, trees: List[Tree], 
                       metadata: Dict = None) -> str:
        """Save population genomes to file.
        
        Args:
            trees: List of Tree objects
            metadata: Optional metadata (step, duration, etc.)
        
        Returns:
            Path to saved file
        """
        genomes = [tree.genome.to_dict() for tree in trees]
        
        data = {
            "timestamp": datetime.now().isoformat(),
            "population_size": len(trees),
            "genomes": genomes,
            "metadata": metadata or {},
        }
        
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = self.save_dir / f"population_{timestamp}.json"
        
        with open(filename, "w") as f:
            json.dump(data, f, indent=2)
        
        return str(filename)
    
    def load_population(self, filepath: str) -> List[Genome]:
        """Load genomes from file.
        
        Args:
            filepath: Path to saved file
        
        Returns:
            List of Genome objects
        """
        with open(filepath, "r") as f:
            data = json.load(f)
        
        genomes = [Genome.from_dict(g) for g in data["genomes"]]
        return genomes
    
    def list_populations(self) -> List[Dict]:
        """List all saved populations.
        
        Returns:
            List of dictionaries with file info and metadata
        """
        populations = []
        
        for filepath in sorted(self.save_dir.glob("population_*.json")):
            try:
                with open(filepath, "r") as f:
                    data = json.load(f)
                
                populations.append({
                    "file": str(filepath),
                    "timestamp": data.get("timestamp"),
                    "population_size": data.get("population_size"),
                    "metadata": data.get("metadata"),
                })
            except Exception as e:
                print(f"Warning: Could not load {filepath}: {e}")
        
        return populations
    
    def export_stats(self, stats_data: List[Dict], 
                    format: str = "json") -> str:
        """Export statistics history.
        
        Args:
            stats_data: List of stats dictionaries
            format: "json" or "csv"
        
        Returns:
            Path to exported file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if format == "json":
            filename = self.save_dir / f"stats_{timestamp}.json"
            with open(filename, "w") as f:
                json.dump(stats_data, f, indent=2)
        
        elif format == "csv":
            filename = self.save_dir / f"stats_{timestamp}.csv"
            if stats_data:
                keys = stats_data[0].keys()
                with open(filename, "w") as f:
                    f.write(",".join(keys) + "\n")
                    for entry in stats_data:
                        values = [str(entry.get(k, "")) for k in keys]
                        f.write(",".join(values) + "\n")
        
        return str(filename)
    
    def get_save_dir(self) -> Path:
        """Get save directory path."""
        return self.save_dir
    
    def clear_old_files(self, keep_count: int = 10) -> int:
        """Remove oldest save files, keeping only recent ones.
        
        Args:
            keep_count: Number of recent files to keep
        
        Returns:
            Number of files deleted
        """
        files = sorted(self.save_dir.glob("population_*.json"))
        
        to_delete = files[:-keep_count] if len(files) > keep_count else []
        
        for f in to_delete:
            f.unlink()
        
        return len(to_delete)
