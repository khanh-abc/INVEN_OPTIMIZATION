"""
Combined Classification implementation for the inventory optimization system.
Provides multi-dimensional classification functionality (ABC-XYZ, ABC-FSN).
"""
import logging
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from inventory_models import ItemClassification, XYZClassification, FSNClassification


@dataclass
class CombinedClassificationResult:
    """Result of combined classification analysis."""
    item_id: str
    abc_classification: ItemClassification
    xyz_classification: Optional[XYZClassification] = None
    fsn_classification: Optional[FSNClassification] = None
    abc_xyz_combination: Optional[str] = None
    abc_fsn_combination: Optional[str] = None
    recommendations: Dict[str, Any] = None


class CombinedClassifier:
    """
    Combined multi-dimensional classifier.
    Creates ABC-XYZ and ABC-FSN matrix classifications for inventory management.
    """

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def classify_abc_xyz(self, abc_class: ItemClassification,
                        xyz_class: XYZClassification) -> str:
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

    def classify_abc_fsn(self, abc_class: ItemClassification,
                        fsn_class: FSNClassification) -> str:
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

    def get_classification_recommendations(self,
                                         abc_class: ItemClassification,
                                         xyz_class: Optional[XYZClassification] = None,
                                         fsn_class: Optional[FSNClassification] = None) -> Dict[str, Any]:
        """
        Get comprehensive inventory management recommendations based on classification.

        Args:
            abc_class: ABC classification (required)
            xyz_class: XYZ classification (optional)
            fsn_class: FSN classification (optional)

        Returns:
            Dictionary with management recommendations
        """
        # Start with ABC-based recommendations
        recommendations = self._get_abc_based_recommendations(abc_class)

        # Modify based on XYZ classification
        if xyz_class is not None:
            recommendations = self._apply_xyz_modifications(recommendations, xyz_class)

        # Modify based on FSN classification
        if fsn_class is not None:
            recommendations = self._apply_fsn_modifications(recommendations, fsn_class)

        # Add combination-specific notes
        recommendations['notes'] = self._get_combination_notes(
            abc_class, xyz_class, fsn_class
        )

        return recommendations

    def analyze_combined_classification(self,
                                      data: Dict[str, Any],
                                      abc_class: ItemClassification,
                                      xyz_class: Optional[XYZClassification] = None,
                                      fsn_class: Optional[FSNClassification] = None) -> CombinedClassificationResult:
        """
        Perform combined classification analysis.

        Args:
            data: Inventory data dictionary
            abc_class: ABC classification result
            xyz_class: XYZ classification result (optional)
            fsn_class: FSN classification result (optional)

        Returns:
            CombinedClassificationResult with complete analysis
        """
        item_id = data.get('item_id', 'UNKNOWN')

        # Get combinations
        abc_xyz_combination = None
        abc_fsn_combination = None

        if abc_class and xyz_class:
            abc_xyz_combination = self.classify_abc_xyz(abc_class, xyz_class)

        if abc_class and fsn_class:
            abc_fsn_combination = self.classify_abc_fsn(abc_class, fsn_class)

        # Get recommendations
        recommendations = self.get_classification_recommendations(
            abc_class, xyz_class, fsn_class
        )

        return CombinedClassificationResult(
            item_id=item_id,
            abc_classification=abc_class,
            xyz_classification=xyz_class,
            fsn_classification=fsn_class,
            abc_xyz_combination=abc_xyz_combination,
            abc_fsn_combination=abc_fsn_combination,
            recommendations=recommendations
        )

    def _get_abc_based_recommendations(self, abc_class: ItemClassification) -> Dict[str, Any]:
        """Get base recommendations based on ABC classification."""
        if abc_class == ItemClassification.A:
            return {
                'review_frequency': 'weekly',
                'safety_stock_approach': 'service_level_based',
                'forecasting_method': 'exponential_smoothing',
                'order_quantity_approach': 'eoq_with_service_level',
                'reorder_point_review': 'monthly',
                'stock_review_level': 'tight_control',
                'value_annotation': 'High value items'
            }
        elif abc_class == ItemClassification.B:
            return {
                'review_frequency': 'bi-weekly',
                'safety_stock_approach': 'service_level_based',
                'forecasting_method': 'weighted_moving_average',
                'order_quantity_approach': 'eoq_standard',
                'reorder_point_review': 'quarterly',
                'stock_review_level': 'moderate_control',
                'value_annotation': 'Medium value items'
            }
        else:  # C class
            return {
                'review_frequency': 'monthly',
                'safety_stock_approach': 'fixed_level_or_periodic',
                'forecasting_method': 'moving_average_or_simple_exp',
                'order_quantity_approach': 'fixed_order_quantity_or_period',
                'reorder_point_review': 'semi_annual',
                'stock_review_level': 'loose_control',
                'value_annotation': 'Low value items'
            }

    def _apply_xyz_modifications(self, recommendations: Dict[str, Any],
                               xyz_class: XYZClassification) -> Dict[str, Any]:
        """Modify recommendations based on XYZ classification."""
        if xyz_class == XYZClassification.X:  # Stable demand
            recommendations.update({
                'forecasting_method': 'moving_average',
                'safety_stock_method': 'standard_deviation_based',
                'forecast_accuracy_expectation': 'high',
                'notes_prefix': 'Stable demand pattern - '
            })
        elif xyz_class == XYZClassification.Y:  # Moderate variability
            recommendations.update({
                'forecasting_method': 'weighted_moving_average_or_exp_smoothing',
                'safety_stock_method': 'combined_variability',
                'forecast_accuracy_expectation': 'moderate',
                'notes_prefix': 'Moderate demand variability - '
            })
        else:  # Z class - High variability/Irregular demand
            recommendations.update({
                'forecasting_method': 'exponential_smoothing_or_advanced',
                'safety_stock_method': 'service_level_with_buffer_or_percentile',
                'forecast_accuracy_expectation': 'low_to_moderate',
                'notes_prefix': 'Irregular demand pattern - ',
                'special_handling': 'consider_safety_stock_buffer_or_intermittent_demand_models'
            })

        return recommendations

    def _apply_fsn_modifications(self, recommendations: Dict[str, Any],
                               fsn_class: FSNClassification) -> Dict[str, Any]:
        """Modify recommendations based on FSN classification."""
        if fsn_class == FSNClassification.F:  # Fast moving
            recommendations.update({
                'review_frequency': 'weekly',
                'reorder_point_review': 'monthly',
                'stock_review_level': 'tight_control',
                'replenishment_approach': 'continuous_review_or_kanban',
                'notes_prefix': 'Fast moving item - '
            })
        elif fsn_class == FSNClassification.S:  # Slow moving
            recommendations.update({
                'review_frequency': 'monthly',
                'reorder_point_review': 'quarterly',
                'stock_review_level': 'moderate_control',
                'replenishment_approach': 'periodic_review_or_min_max',
                'notes_prefix': 'Slow moving item - '
            })
        else:  # N class - Non-moving
            recommendations.update({
                'review_frequency': 'quarterly',
                'reorder_point_review': 'semi_annual',
                'stock_review_level': 'loose_control',
                'replenishment_approach': 'periodic_review_or_make_to_order',
                'notes_prefix': 'Non-moving item - ',
                'special_handling': 'consider_discontinuation_return_or_reduce_safety_stock'
            })

        return recommendations

    def _get_combination_notes(self,
                             abc_class: ItemClassification,
                             xyz_class: Optional[XYZClassification],
                             fsn_class: Optional[FSNClassification]) -> List[str]:
        """Generate notes based on combination of classifications."""
        notes = []

        # ABC-XYZ combination notes
        if abc_class and xyz_class:
            combo = f"{abc_class.value}{xyz_class.value}"
            notes.append(f"Classification: {combo}")

            # Specific insights for common combinations
            if abc_class == ItemClassification.A and xyz_class == XYZClassification.X:
                notes.append("AX item: High value, stable demand - Forecast reliably, keep optimal stock")
            elif abc_class == ItemClassification.A and xyz_class == XYZClassification.Z:
                notes.append("AZ item: High value, erratic demand - Safety stock critical, monitor closely")
            elif abc_class == ItemClassification.C and xyz_class == XYZClassification.X:
                notes.append("CX item: Low value, stable demand - Consider bulk ordering, minimal monitoring")
            elif abc_class == ItemClassification.C and xyz_class == XYZClassification.Z:
                notes.append("CZ item: Low value, erratic demand - Consider dropping or special ordering")

        # ABC-FSN combination notes
        if abc_class and fsn_class:
            combo = f"{abc_class.value}{fsn_class.value}"
            notes.append(f"Classification: {combo}")

            # Specific insights for common combinations
            if abc_class == ItemClassification.A and fsn_class == FSNClassification.F:
                notes.append("AF item: High value, fast moving - Critical item, optimize replenishment")
            elif abc_class == ItemClassification.A and fsn_class == FSNClassification.N:
                notes.append("AN item: High value, non-moving - Investigate, consider return or disposition")
            elif abc_class == ItemClassification.C and fsn_class == FSNClassification.F:
                notes.append("CF item: Low value, fast moving - Consider vendor managed inventory")
            elif abc_class == ItemClassification.C and fsn_class == FSNClassification.N:
                notes.append("CN item: Low value, non-moving - Prime candidate for review or discontinuation")

        return notes

    def get_all_possible_combinations(self) -> Dict[str, List[str]]:
        """
        Get all possible classification combinations.

        Returns:
            Dictionary with ABC-XYZ and ABC-FSN combinations
        """
        abc_values = [cls.value for cls in ItemClassification]
        xyz_values = [cls.value for cls in XYZClassification]
        fsn_values = [cls.value for cls in FSNClassification]

        abc_xyz_combinations = [f"{abc}{xyz}" for abc in abc_values for xyz in xyz_values]
        abc_fsn_combinations = [f"{abc}{fsn}" for abc in abc_values for fsn in fsn_values]

        return {
            'abc_xyz': abc_xyz_combinations,
            'abc_fsn': abc_fsn_combinations,
            'total_abc_xyz': len(abc_xyz_combinations),
            'total_abc_fsn': len(abc_fsn_combinations)
        }


def create_combined_classifier() -> CombinedClassifier:
    """Factory function to create a CombinedClassifier instance."""
    return CombinedClassifier()