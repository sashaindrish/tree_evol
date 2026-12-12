"""Population statistics tracking and analysis.

Records snapshots of population state over time for visualization and export.
"""

import json
from typing import Dict, List, Any, Optional


class PopulationStats:
    """Track population statistics over simulation time."""
    
    def __init__(self):
        """Initialize statistics tracker."""
        self.history: List[Dict[str, Any]] = []
    
    def record(self, snapshot: Dict[str, Any]) -> None:
        """Record a population snapshot.
        
        Args:
            snapshot: Dictionary with keys like "step", "population", "avg_age", etc.
        """
        self.history.append(snapshot.copy())
    
    def get_time_series(self, key: str) -> List[Any]:
        """Extract time series for a specific metric.
        
        Args:
            key: Metric name (e.g., "population", "avg_age")
        
        Returns:
            List of values in chronological order
        """
        return [entry.get(key) for entry in self.history]
    
    def get_summary(self) -> Dict[str, Any]:
        """Get summary statistics over all recorded steps.
        
        Returns:
            Dictionary with min/max/mean for each metric
        """
        if not self.history:
            return {}
        
        # Collect all metrics
        metrics = set()
        for entry in self.history:
            metrics.update(entry.keys())
        
        summary = {}
        
        for metric in metrics:
            values = [e.get(metric) for e in self.history if isinstance(e.get(metric), (int, float))]
            
            if values:
                summary[f"max_{metric}"] = max(values)
                summary[f"min_{metric}"] = min(values)
                summary[f"avg_{metric}"] = sum(values) / len(values)
        
        return summary
    
    def get_diversity_trend(self) -> List[float]:
        """Get genetic diversity over time.
        
        Returns:
            List of diversity values
        """
        return self.get_time_series("diversity")
    
    def get_population_trend(self) -> List[int]:
        """Get population count over time.
        
        Returns:
            List of population counts
        """
        return self.get_time_series("population")
    
    def export_json(self) -> str:
        """Export all statistics as JSON.
        
        Returns:
            JSON string of history
        """
        return json.dumps(self.history, indent=2)
    
    def export_csv(self) -> str:
        """Export statistics as CSV format.
        
        Returns:
            CSV string with header and data rows
        """
        if not self.history:
            return ""
        
        # Get all keys from first entry
        keys = list(self.history[0].keys())
        
        lines = []
        lines.append(",".join(keys))
        
        for entry in self.history:
            values = [str(entry.get(key, "")) for key in keys]
            lines.append(",".join(values))
        
        return "\n".join(lines)
    
    def clear(self) -> None:
        """Clear all recorded history."""
        self.history.clear()
    
    def __len__(self) -> int:
        """Return number of recorded snapshots."""
        return len(self.history)
    
    def __getitem__(self, index: int) -> Dict[str, Any]:
        """Get snapshot by index."""
        return self.history[index]
