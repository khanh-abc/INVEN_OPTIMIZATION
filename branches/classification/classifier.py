"""
Classification branch for the inventory optimization system.
Implements classification analysis as part of the Classification branch.
"""
import logging
import numpy as np
import time
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

from core.exceptions import InventoryOptimizationError
from inventory_models import (
    ItemClassification,
    XYZClassification,
    FSNClassification,
    InventoryItem,
    ABCAnalysis
)


@dataclass
class ClassificationResult:
    """Result of classification analysis."""
    item_id: str
    abc_classification: ItemClassification
    xyz_classification: Optional[XYZClassification] = None
    fsn_classification: Optional[FSNClassification] = None
    combined_abc_xyz: Optional[str] = None
    combined_abc_fsn: Optional[str] = None
    annual_consumption_value: float = 0.0
    demand_cv: Optional[float] = None  # Coefficient of variation
    turnover_rate: Optional[float] = None  # For FSN analysis
    success: bool = True
    error_message: Optional[str] = None


class ClassifierProcessor:
    """
    Main classification branch processor.
    Implements ABC, XYZ, FSN, and combined classification analysis.
    """

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)

        # Initialize analyzers
        self.abc_analyzer = ABCAnalyzer()
        self.xyz_analyzer = XYZAnalyzer()
        self.fsn_analyzer = FSNAnalyzer()
        self.combined_classifier = CombinedClassifier()

    def process(self, data: Dict[str, Any], branch_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process inventory data through the classification branch.

        Args:
            data: Inventory data dictionary for a single item
            branch_results: Results from previously processed branches

        Returns:
            Dictionary containing classification results
        """
        start_time = time.time()
        item_id = data.get('item_id', f'UNKNOWN_{int(time.time())}')

        try:
            self.logger.debug(f"Classifying item {item_id}")

            # Create InventoryItem from data
            item = self._create_inventory_item(data)

            # Perform classifications
            abc_class = self.abc_analyzer.classify_item(item)
            xyz_class = self.xyz_analyzer.classify_item(data) if 'demand_history' in data else None
            fsn_class = self.fsn_analyzer.classify_item(data) if 'transaction_history' in data else None

            # Combined classifications
            combined_abc_xyz = None
            combined_abc_fsn = None

            if abc_class and xyz_class:
                combined_abc_xyz = f"{abc_class.value}{xyz_class.value}"
            if abc_class and fsn_class:
                combined_abc_fsn = f"{abc_class.value}{fsn_class.value}"

            # Calculate additional metrics
            annual_consumption_value = item.annual_demand * item.unit_cost
            demand_cv = None
            turnover_rate = None

            if 'demand_history' in data and len(data['demand_history']) > 1:
                demand_mean = np.mean(data['demand_history'])
                demand_std = np.std(data['demand_history'])
                demand_cv = demand_std / demand_mean if demand_mean > 0 else None

            if 'transaction_history' in data and len(data['transaction_history']) > 0:
                # Simple turnover rate: total quantity / time period
                total_quantity = sum(t.get('quantity', 0) for t in data['transaction_history'])
                # Assuming transaction history covers 1 year for simplicity
                turnover_rate = total_quantity / 365.0 if len(data['transaction_history']) >= 365 else total_quantity

            # Create result
            result = ClassificationResult(
                item_id=item_id,
                abc_classification=abc_class,
                xyz_classification=xyz_class,
                fsn_classification=fsn_class,
                combined_abc_xyz=combined_abc_xyz,
                combined_abc_fsn=combined_abc_fsn,
                annual_consumption_value=annual_consumption_value,
                demand_cv=demand_cv,
                turnover_rate=turnover_rate,
                success=True
            )

            processing_time = time.time() - start_time
            self.logger.debug(f"Item {item_id} classified successfully in {processing_time:.3f} seconds")

            return {
                'classification': result,
                'success': True,
                'processing_time': processing_time
            }

        except Exception as e:
            processing_time = time.time() - start_time
            self.logger.error(f"Error classifying item {item_id}: {e}", exc_info=True)
            return {
                'classification': ClassificationResult(
                    item_id=item_id,
                    abc_classification=ItemClassification.C,  # Default fallback
                    success=False,
                    error_message=str(e)
                ),
                'success': False,
                'error': str(e),
                'processing_time': processing_time
            }

    def _create_inventory_item(self, data: Dict[str, Any]) -> InventoryItem:
        """Create InventoryItem from data dictionary."""
        return InventoryItem(
            item_id=data.get('item_id', 'UNKNOWN'),
            description=data.get('description', 'No description'),
            annual_demand=float(data.get('annual_demand', 0)),
            unit_cost=float(data.get('unit_cost', 0)),
            ordering_cost=float(data.get('ordering_cost', 0)),
            holding_cost_rate=float(data.get('holding_cost_rate', 0.2)),
            lead_time=float(data.get('lead_time', 0)),
            lead_time_std=float(data.get('lead_time_std', 0)),
            demand_std=float(data.get('demand_std', 0)),
            service_level=float(data.get('service_level', 0.95))
        )


class ABCAnalyzer:
    """ABC Analysis implementation based on annual consumption value."""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def classify_item(self, item: InventoryItem) -> ItemClassification:
        """
        Classify a single item using ABC analysis.

        Args:
            item: InventoryItem to classify

        Returns:
            ItemClassification (A, B, or C)
        """
        # Annual consumption value
        annual_value = item.annual_demand * item.unit_cost

        # ABC thresholds (can be configured)
        # A: Top 70-80% of value
        # B: Next 15-25% of value
        # C: Remaining 5-10% of value
        # For single item classification, we use the item's value relative to typical ranges
        # In practice, this would be done against a population of items

        # For now, we'll use a simplified approach based on value thresholds
        # In a real system, this would be calculated against the entire inventory
        if annual_value >= 10000:  # High value items
            return ItemClassification.A
        elif annual_value >= 1000:  # Medium value items
            return ItemClassification.B
        else:  # Low value items
            return ItemClassification.C

    def classify_items(self, items: List[InventoryItem]) -> Dict[str, ItemClassification]:
        """
        Classify multiple items using ABC analysis (population-based).

        Args:
            items: List of InventoryItem objects to classify

        Returns:
            Dictionary mapping item_id to classification
        """
        # Calculate annual consumption value for each item
        item_values = []
        for item in items:
            annual_consumption_value = item.annual_demand * item.unit_cost
            item_values.append((item.item_id, annual_consumption_value, item))

        # Sort by annual consumption value (descending)
        item_values.sort(key=lambda x: x[1], reverse=True)

        # Calculate total value
        total_value = sum(value for _, value, _ in item_values)

        # Classify items
        classifications = {}
        cumulative_value = 0

        for item_id, value, item in item_values:
            cumulative_value += value
            cumulative_percentage = cumulative_value / total_value if total_value > 0 else 0

            if cumulative_percentage <= 0.80:  # Top 80% of value
                classifications[item_id] = ItemClassification.A
            elif cumulative_percentage <= 0.95:  # Next 15%
                classifications[item_id] = ItemClassification.B
            else:  # Remaining 5%
                classifications[item_id] = ItemClassification.C

        return classifications

    def get_abc_summary(self, items: List[InventoryItem]) -> Dict:
        """Get summary statistics of ABC analysis."""
        # Delegate to existing ABCAnalysis class
        return ABCAnalysis.get_abc_summary(items)


class XYZAnalyzer:
    """XYZ Analysis implementation based on demand variability."""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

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
            return XYZClassification.Y  # Default to medium variability

        demand_data = data['demand_history']
        mean_demand = np.mean(demand_data)

        if mean_demand == 0:
            # If mean demand is zero, classify based on presence of demand
            total_demand = sum(demand_data)
            if total_demand == 0:
                return XYZClassification.Z  # No demand = high variability/irregular
            else:
                return XYZClassification.X  # Some demand but zero mean = sporadic but predictable

        std_demand = np.std(demand_data)
        cv = std_demand / mean_demand  # Coefficient of variation

        # XYZ thresholds
        # X: Low variability (CV < 0.5)
        # Y: Moderate variability (0.5 <= CV <= 1.0)
        # Z: High variability (CV > 1.0)

        if cv < 0.5:
            return XYZClassification.X
        elif cv <= 1.0:
            return XYZClassification.Y
        else:
            return XYZClassification.Z


class FSNAnalyzer:
    """FSN Analysis implementation based on movement/consumption frequency."""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def classify_item(self, data: Dict[str, Any]) -> FSNClassification:
        """
        Classify item using FSN analysis based on movement frequency.

        Args:
            data: Inventory data dictionary containing transaction_history

        Returns:
            FSNClassification (F, S, or N)
        """
        if 'transaction_history' not in data or len(data['transaction_history']) == 0:
            # No transaction history = non-moving
            return FSNClassification.N

        transactions = data['transaction_history']

        # Calculate movement metrics
        total_quantity = sum(t.get('quantity', 0) for t in transactions)
        num_transactions = len([t for t in transactions if t.get('quantity', 0) > 0])

        # Avoid division by zero
        if num_transactions == 0:
            return FSNClassification.N

        # Average quantity per transaction
        avg_quantity_per_transaction = total_quantity / num_transactions

        # Transaction frequency (transactions per time period)
        # Assuming transaction history covers a reasonable time period
        # For simplicity, we'll use count of transactions as proxy for frequency
        transaction_frequency = num_transactions

        # Combined movement score
        movement_score = avg_quantity_per_transaction * transaction_frequency

        # FSN thresholds (these would be calibrated based on actual inventory data)
        # F: Fast moving (high movement score)
        # S: Slow moving (medium movement score)
        # N: Non-moving (low/no movement score)

        if movement_score >= 1000:  # High movement
            return FSNClassification.F
        elif movement_score >= 100:  # Medium movement
            return FSNClassification.S
        else:  # Low movement
            return FSNClassification.N


class CombinedClassifier:
    """Combined multi-dimensional classification."""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def classify_abc_xyz(self, abc_class: ItemClassification, xyz_class: XYZClassification) -> str:
        """
        Create ABC-XYZ combined classification.

        Args:
            abc_class: ABC classification result
            xyz_class: XYZ classification result

        Returns:
            Combined classification string (e.g., "AX", "BY", "CZ")
        """
        if abc_class is None or xyz_class is None:
            return "UNKNOWN"
        return f"{abc_class.value}{xyz_class.value}"

    def classify_abc_fsn(self, abc_class: ItemClassification, fsn_class: FSNClassification) -> str:
        """
        Create ABC-FSN combined classification.

        Args:
            abc_class: ABC classification result
            fsn_class: FSN classification result

        Returns:
            Combined classification string (e.g., "AF", "BS", "CN")
        """
        if abc_class is None or fsn_class is None:
            return "UNKNOWN"
        return f"{abc_class.value}{fsn_class.value}"

    def get_classification_recommendation(self,
                                        abc_class: ItemClassification,
                                        xyz_class: Optional[XYZClassification] = None,
                                        fsn_class: Optional[FSNClassification] = None) -> Dict[str, Any]:
        """
        Get inventory management recommendations based on classification.

        Args:
            abc_class: ABC classification
            xyz_class: XYZ classification (optional)
            fsn_class: FSN classification (optional)

        Returns:
            Dictionary with management recommendations
        """
        recommendations = {
            'review_frequency': 'monthly',
            'safety_stock_approach': 'standard',
            'forecasting_method': 'moving_average',
            'reorder_point_review': 'quarterly',
            'notes': []
        }

        # ABC-based recommendations
        if abc_class == ItemClassification.A:
            recommendations.update({
                'review_frequency': 'weekly',
                'safety_stock_approach': 'service_level_based',
                'forecasting_method': 'exponential_smoothing',
                'reorder_point_review': 'monthly'
            })
            recommendations['notes'].append('High value items - tight control')
        elif abc_class == ItemClassification.B:
            recommendations.update({
                'review_frequency': 'monthly',
                'safety_stock_approach': 'service_level_based',
                'forecasting_method': 'weighted_moving_average',
                'reorder_point_review': 'quarterly'
            })
        else:  # C class
            recommendations.update({
                'review_frequency': 'quarterly',
                'safety_stock_approach': 'fixed_level',
                'forecasting_method': 'moving_average',
                'reorder_point_review': 'semi_annual'
            })
            recommendations['notes'].append('Low value items - simplified control')

        # XYZ-based adjustments
        if xyz_class == XYZClassification.X:  # Stable demand
            recommendations['forecasting_method'] = 'moving_average'
            recommendations['safety_stock_approach'] = 'service_level_based'
            recommendations['notes'].append('Stable demand - simple forecasting')
        elif xyz_class == XYZClassification.Z:  # Irregular demand
            recommendations['forecasting_method'] = 'exponential_smoothing'
            recommendations['safety_stock_approach'] = 'service_level_based_with_buffer'
            recommendations['notes'].append('Irregular demand - sophisticated forecasting needed')

        # FSN-based adjustments
        if fsn_class == FSNClassification.F:  # Fast moving
            recommendations['review_frequency'] = 'weekly'
            recommendations['reorder_point_review'] = 'monthly'
            recommendations['notes'].append('Fast moving - frequent review')
        elif fsn_class == FSNClassification.N:  # Non-moving
            recommendations['review_frequency'] = 'quarterly'
            recommendations['notes'].append('Non-moving - consider discontinuation or return to supplier')

        return recommendations


def create_classifier() -> ClassifierProcessor:
    """Factory function to create a ClassifierProcessor instance."""
    return ClassifierProcessor()