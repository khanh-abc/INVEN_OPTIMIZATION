"""
ABC Analysis implementation for the inventory optimization system.
Provides specialized ABC analysis functionality.
"""
import logging
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass

from inventory_models import ItemClassification, InventoryItem, ABCAnalysis


@dataclass
class ABCAnalysisResult:
    """Result of ABC analysis."""
    item_id: str
    classification: ItemClassification
    annual_consumption_value: float
    cumulative_percentage: float


class ABCAnalyzer:
    """
    Specialized ABC Analysis calculator.
    Provides detailed ABC analysis capabilities beyond basic classification.
    """

    def __init__(self, a_threshold: float = 0.8, b_threshold: float = 0.95):
        """
        Initialize ABC Analyzer with customizable thresholds.

        Args:
            a_threshold: Cumulative percentage threshold for A items (default 0.8 for 80%)
            b_threshold: Cumulative percentage threshold for B items (default 0.95 for 95%)
        """
        self.logger = logging.getLogger(self.__class__.__name__)
        self.a_threshold = a_threshold
        self.b_threshold = b_threshold

    def classify_item(self, item: InventoryItem,
                     reference_items: Optional[List[InventoryItem]] = None) -> ItemClassification:
        """
        Classify a single item using ABC analysis.

        Args:
            item: InventoryItem to classify
            reference_items: Optional list of items for population-based classification.
                           If None, uses value-based thresholds.

        Returns:
            ItemClassification (A, B, or C)
        """
        annual_value = item.annual_demand * item.unit_cost

        if reference_items is None or len(reference_items) == 0:
            # Value-based classification (simplified)
            # These thresholds would typically be determined from the full inventory
            if annual_value >= 10000:  # High value threshold
                return ItemClassification.A
            elif annual_value >= 1000:  # Medium value threshold
                return ItemClassification.B
            else:  # Low value
                return ItemClassification.C
        else:
            # Population-based classification
            return self._classify_against_population(item, reference_items)

    def classify_items(self, items: List[InventoryItem]) -> Dict[str, ItemClassification]:
        """
        Classify multiple items using population-based ABC analysis.

        Args:
            items: List of InventoryItem objects to classify

        Returns:
            Dictionary mapping item_id to classification
        """
        if not items:
            return {}

        # Calculate annual consumption value for each item
        item_values = []
        for item in items:
            annual_consumption_value = item.annual_demand * item.unit_cost
            item_values.append((item.item_id, annual_consumption_value, item))

        # Sort by annual consumption value (descending)
        item_values.sort(key=lambda x: x[1], reverse=True)

        # Calculate total value
        total_value = sum(value for _, value, _ in item_values)

        # Classify items based on cumulative percentage
        classifications = {}
        cumulative_value = 0

        for item_id, value, item in item_values:
            cumulative_value += value
            cumulative_percentage = cumulative_value / total_value if total_value > 0 else 0

            if cumulative_percentage <= self.a_threshold:
                classifications[item_id] = ItemClassification.A
            elif cumulative_percentage <= self.b_threshold:
                classifications[item_id] = ItemClassification.B
            else:
                classifications[item_id] = ItemClassification.C

        return classifications

    def analyze_inventory(self, items: List[InventoryItem]) -> Dict[str, Any]:
        """
        Perform comprehensive ABC analysis on inventory.

        Args:
            items: List of InventoryItem objects to analyze

        Returns:
            Dictionary with detailed ABC analysis results
        """
        if not items:
            return {
                'total_items': 0,
                'total_value': 0.0,
                'classifications': {},
                'summary': {}
            }

        # Get classifications
        classifications = self.classify_items(items)

        # Calculate detailed results
        results = []
        total_value = 0
        a_value = b_value = c_value = 0
        a_count = b_count = c_count = 0

        for item in items:
            annual_value = item.annual_demand * item.unit_cost
            total_value += annual_value
            classification = classifications[item.item_id]

            result = ABCAnalysisResult(
                item_id=item.item_id,
                classification=classification,
                annual_consumption_value=annual_value,
                cumulative_percentage=0  # Will calculate below
            )
            results.append(result)

            # Accumulate by classification
            if classification == ItemClassification.A:
                a_value += annual_value
                a_count += 1
            elif classification == ItemClassification.B:
                b_value += annual_value
                b_count += 1
            else:  # C
                c_value += annual_value
                c_count += 1

        # Calculate cumulative percentages
        sorted_results = sorted(results, key=lambda x: x.annual_consumption_value, reverse=True)
        cumulative = 0
        for result in sorted_results:
            cumulative += result.annual_consumption_value
            result.cumulative_percentage = cumulative / total_value if total_value > 0 else 0

        # Create summary
        summary = {
            'total_items': len(items),
            'total_annual_value': total_value,
            'A': {
                'count': a_count,
                'percentage_of_items': (a_count / len(items)) * 100 if len(items) > 0 else 0,
                'annual_value': a_value,
                'percentage_of_value': (a_value / total_value) * 100 if total_value > 0 else 0
            },
            'B': {
                'count': b_count,
                'percentage_of_items': (b_count / len(items)) * 100 if len(items) > 0 else 0,
                'annual_value': b_value,
                'percentage_of_value': (b_value / total_value) * 100 if total_value > 0 else 0
            },
            'C': {
                'count': c_count,
                'percentage_of_items': (c_count / len(items)) * 100 if len(items) > 0 else 0,
                'annual_value': c_value,
                'percentage_of_value': (c_value / total_value) * 100 if total_value > 0 else 0
            }
        }

        return {
            'total_items': len(items),
            'total_value': total_value,
            'results': results,
            'summary': summary,
            'classifications': classifications
        }

    def get_abc_summary(self, items: List[InventoryItem]) -> Dict:
        """Get summary statistics using the enhanced analysis."""
        analysis = self.analyze_inventory(items)
        return analysis['summary']

    def _classify_against_population(self, item: InventoryItem,
                                   reference_items: List[InventoryItem]) -> ItemClassification:
        """Classify item against a population of reference items."""
        all_items = reference_items + [item]
        classifications = self.classify_items(all_items)
        return classifications[item.item_id]


def create_abc_analyzer(a_threshold: float = 0.8, b_threshold: float = 0.95) -> ABCAnalyzer:
    """Factory function to create an ABCAnalyzer instance."""
    return ABCAnalyzer(a_threshold=a_threshold, b_threshold=b_threshold)