"""
XYZ Analysis implementation for the inventory optimization system.
Provides demand variability classification functionality.
"""
import logging
import numpy as np
from typing import Dict, Any, List, Optional
from dataclasses import dataclass

from inventory_models import XYZClassification


@dataclass
class XYZAnalysisResult:
    """Result of XYZ analysis."""
    item_id: str
    classification: XYZClassification
    coefficient_of_variation: float
    mean_demand: float
    demand_std: float


class XYZAnalyzer:
    """
    XYZ Analysis calculator based on demand variability.
    Classifies items based on the coefficient of variation of demand.
    """

    def __init__(self, x_threshold: float = 0.5, y_threshold: float = 1.0):
        """
        Initialize XYZ Analyzer with customizable thresholds.

        Args:
            x_threshold: Maximum CV for X classification (low variability)
            y_threshold: Maximum CV for Y classification (moderate variability)
        """
        self.logger = logging.getLogger(self.__class__.__name__)
        self.x_threshold = x_threshold
        self.y_threshold = y_threshold

    def classify_item(self, data: Dict[str, Any]) -> XYZClassification:
        """
        Classify item using XYZ analysis based on demand variability.

        Args:
            data: Inventory data dictionary containing demand_history

        Returns:
            XYZClassification (X, Y, or Z)
        """
        if 'demand_history' not in data or len(data['demand_history']) < 2:
            # Not enough data for variability calculation
            self.logger.warning("Insufficient demand history for XYZ classification")
            return XYZClassification.Y  # Default to medium variability

        demand_data = data['demand_history']
        mean_demand = np.mean(demand_data)

        # Handle zero mean demand
        if mean_demand == 0:
            total_demand = sum(demand_data)
            if total_demand == 0:
                return XYZClassification.Z  # No demand = high variability/irregular
            else:
                # Has demand but zero mean suggests sporadic demand
                return XYZClassification.X  # Treat as low variability for planning

        std_demand = np.std(demand_data)
        cv = std_demand / mean_demand  # Coefficient of variation

        # XYZ thresholds
        # X: Low variability (CV < x_threshold)
        # Y: Moderate variability (x_threshold <= CV <= y_threshold)
        # Z: High variability (CV > y_threshold)

        if cv < self.x_threshold:
            return XYZClassification.X
        elif cv <= self.y_threshold:
            return XYZClassification.Y
        else:
            return XYZClassification.Z

    def analyze_demand_variability(self, data: Dict[str, Any]) -> XYZAnalysisResult:
        """
        Perform detailed XYZ analysis on demand data.

        Args:
            data: Inventory data dictionary containing demand_history and item_id

        Returns:
            XYZAnalysisResult with detailed analysis
        """
        item_id = data.get('item_id', 'UNKNOWN')

        if 'demand_history' not in data or len(data['demand_history']) < 2:
            # Return default result for insufficient data
            return XYZAnalysisResult(
                item_id=item_id,
                classification=XYZClassification.Y,
                coefficient_of_variation=0.0,
                mean_demand=0.0,
                demand_std=0.0
            )

        demand_data = data['demand_history']
        mean_demand = np.mean(demand_data)
        demand_std = np.std(demand_data)
        cv = demand_std / mean_demand if mean_demand > 0 else float('inf')

        classification = self.classify_item(data)

        return XYZAnalysisResult(
            item_id=item_id,
            classification=classification,
            coefficient_of_variation=cv,
            mean_demand=mean_demand,
            demand_std=demand_std
        )

    def analyze_multiple_items(self, items_data: List[Dict[str, Any]]) -> Dict[str, XYZAnalysisResult]:
        """
        Perform XYZ analysis on multiple items.

        Args:
            items_data: List of inventory data dictionaries

        Returns:
            Dictionary mapping item_id to XYZAnalysisResult
        """
        results = {}
        for data in items_data:
            result = self.analyze_demand_variability(data)
            results[data.get('item_id', 'UNKNOWN')] = result
        return results

    def get_xyz_summary(self, items_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Get summary statistics of XYZ analysis.

        Args:
            items_data: List of inventory data dictionaries

        Returns:
            Dictionary with XYZ analysis summary
        """
        if not items_data:
            return {
                'total_items': 0,
                'classifications': {},
                'summary': {}
            }

        results = self.analyze_multiple_items(items_data)

        # Count classifications
        x_count = y_count = z_count = 0
        total_items = len(results)

        for result in results.values():
            if result.classification == XYZClassification.X:
                x_count += 1
            elif result.classification == XYZClassification.Y:
                y_count += 1
            else:  # Z
                z_count += 1

        summary = {
            'total_items': total_items,
            'X': {
                'count': x_count,
                'percentage': (x_count / total_items) * 100 if total_items > 0 else 0
            },
            'Y': {
                'count': y_count,
                'percentage': (y_count / total_items) * 100 if total_items > 0 else 0
            },
            'Z': {
                'count': z_count,
                'percentage': (z_count / total_items) * 100 if total_items > 0 else 0
            }
        }

        return {
            'total_items': total_items,
            'results': results,
            'summary': summary
        }


def create_xyz_analyzer(x_threshold: float = 0.5, y_threshold: float = 1.0) -> XYZAnalyzer:
    """Factory function to create an XYZAnalyzer instance."""
    return XYZAnalyzer(x_threshold=x_threshold, y_threshold=y_threshold)