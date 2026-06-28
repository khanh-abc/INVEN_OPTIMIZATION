"""
Execution policy engine for the inventory optimization system.
Implements high-level execution policy orchestration as part of the Execution branch.
"""
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass

from inventory_models import InventoryItem
from .processor import ExecutionProcessor
from .procurement_strategies import ProcurementStrategy
from .supplier_management import SupplierManager
from .ordering_policies import OrderingPolicyEngine, PolicyDecision


@dataclass
class ExecutionPolicyResult:
    """Result of execution policy engine for multiple items."""
    item_results: Dict[str, Any] = None
    summary: Dict[str, Any] = None
    success: bool = True
    error_message: Optional[str] = None

    def __post_init__(self):
        if self.item_results is None:
            self.item_results = {}
        if self.summary is None:
            self.summary = {}


class ExecutionPolicyEngine:
    """
    High-level execution policy engine.
    Orchestrates procurement strategies, supplier selection, and ordering policies
    for inventory execution decisions.
    """

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
        self.execution_processor = ExecutionProcessor()
        self.supplier_manager = SupplierManager()
        self.policy_engine = OrderingPolicyEngine()
        self.logger.info("ExecutionPolicyEngine initialized")

    def execute_item(self, item_data: Dict[str, Any],
                    branch_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute inventory decisions for a single item.

        Args:
            item_data: Inventory item data
            branch_results: Results from optimization, classification, forecasting branches

        Returns:
            Execution result dictionary
        """
        return self.execution_processor.process(item_data, branch_results)

    def execute_batch(self, items_data: List[Dict[str, Any]],
                     branch_results_list: List[Dict[str, Any]]) -> ExecutionPolicyResult:
        """
        Execute inventory decisions for multiple items.

        Args:
            items_data: List of inventory item data dictionaries
            branch_results_list: List of branch results dictionaries (same length as items_data)

        Returns:
            ExecutionPolicyResult with results for all items
        """
        if len(items_data) != len(branch_results_list):
            msg = f"Mismatch: {len(items_data)} items but {len(branch_results_list)} branch results"
            self.logger.error(msg)
            return ExecutionPolicyResult(
                success=False,
                error_message=msg
            )

        item_results = {}
        summary_stats = {
            'total_items': len(items_data),
            'successful_executions': 0,
            'failed_executions': 0,
            'total_recommended_order_qty': 0.0,
            'total_expected_annual_cost': 0.0,
            'strategy_distribution': {},
            'supplier_distribution': {}
        }

        try:
            for i, (item_data, branch_results) in enumerate(zip(items_data, branch_results_list)):
                item_id = item_data.get('item_id', f'ITEM_{i}')
                self.logger.debug(f"Processing item {item_id} in batch")

                result = self.execution_processor.process(item_data, branch_results)
                item_results[item_id] = result

                if result['success']:
                    summary_stats['successful_executions'] += 1
                    exec_result = result['execution']
                    if hasattr(exec_result, 'recommended_order_quantity') and exec_result.recommended_order_quantity:
                        summary_stats['total_recommended_order_qty'] += exec_result.recommended_order_quantity
                    if hasattr(exec_result, 'expected_annual_cost') and exec_result.expected_annual_cost:
                        summary_stats['total_expected_annual_cost'] += exec_result.expected_annual_cost

                    # Track strategy distribution
                    strategy = getattr(exec_result, 'selected_procurement_strategy', 'unknown')
                    summary_stats['strategy_distribution'][strategy] = summary_stats['strategy_distribution'].get(strategy, 0) + 1

                    # Track supplier distribution
                    supplier = getattr(exec_result, 'recommended_supplier', 'unknown')
                    summary_stats['supplier_distribution'][supplier] = summary_stats['supplier_distribution'].get(supplier, 0) + 1
                else:
                    summary_stats['failed_executions'] += 1

            # Calculate averages
            if summary_stats['successful_executions'] > 0:
                summary_stats['avg_order_quantity'] = summary_stats['total_recommended_order_qty'] / summary_stats['successful_executions']
                summary_stats['avg_annual_cost'] = summary_stats['total_expected_annual_cost'] / summary_stats['successful_executions']
            else:
                summary_stats['avg_order_quantity'] = 0.0
                summary_stats['avg_annual_cost'] = 0.0

            return ExecutionPolicyResult(
                item_results=item_results,
                summary=summary_stats,
                success=True
            )

        except Exception as e:
            self.logger.error(f"Error in batch execution: {e}", exc_info=True)
            return ExecutionPolicyResult(
                success=False,
                error_message=str(e),
                item_results=item_results,
                summary=summary_stats
            )

    def get_supplier_recommendations(self, item: InventoryItem,
                                   abc_class: Optional[Any] = None,
                                   xyz_class: Optional[Any] = None,
                                   fsn_class: Optional[Any] = None,
                                   top_n: int = 3) -> List[Dict[str, Any]]:
        """
        Get top supplier recommendations for an item.

        Args:
            item: Inventory item
            abc_class: ABC classification (optional)
            xyz_class: XYZ classification (optional)
            fsn_class: FSN classification (optional)
            top_n: Number of top suppliers to return

        Returns:
            List of supplier recommendations with scores
        """
        # Get all active suppliers and score them
        active_suppliers = [s for s in self.supplier_manager.suppliers.values() if s.is_active]
        scored_suppliers = []

        for supplier in active_suppliers:
            score = self.supplier_manager._score_supplier_for_item(supplier, item, abc_class, xyz_class, fsn_class)
            scored_suppliers.append({
                'supplier': supplier,
                'score': score,
                'performance': supplier.performance
            })

        # Sort by score descending
        scored_suppliers.sort(key=lambda x: x['score'], reverse=True)

        # Return top N
        top_suppliers = scored_suppliers[:top_n]
        results = []
        for supp_info in top_suppliers:
            supplier = supp_info['supplier']
            results.append({
                'supplier_id': supplier.supplier_id,
                'name': supplier.name,
                'score': supp_info['score'],
                'performance': {
                    'on_time_delivery': supplier.performance.on_time_delivery_rate,
                    'quality': supplier.performance.quality_rate,
                    'avg_lead_time': supplier.performance.avg_lead_time,
                    'lead_time_variance': supplier.performance.lead_time_variance,
                    'price_rating': supplier.performance.price_rating,
                    'overall_score': supplier.performance.overall_score
                },
                'lead_time': supplier.lead_time,
                'lead_time_std': supplier.lead_time_std,
                'price_per_unit': supplier.price_per_unit
            })

        return results

    def update_supplier_performance(self, supplier_id: str, **kwargs) -> bool:
        """Update performance metrics for a supplier."""
        return self.supplier_manager.update_supplier_performance(supplier_id, **kwargs)


def create_execution_policy_engine() -> ExecutionPolicyEngine:
    """Factory function to create an ExecutionPolicyEngine instance."""
    return ExecutionPolicyEngine()