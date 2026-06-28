"""
Execution branch processor for the inventory optimization system.
Implements execution models as part of the Execution branch.
"""
import logging
import time
from typing import Dict, Any, Optional, Tuple, Union
from dataclasses import dataclass, field
from enum import Enum

from inventory_models import InventoryItem, ItemClassification, XYZClassification, FSNClassification
from core.exceptions import InventoryOptimizationError

# Import optimization models for consuming results
try:
    from branches.optimization import (
        EOQModel,
        SafetyStockModelNormal,
        ReorderPointModelBasic,
        CycleServiceLevelModel,
        FillRateModel,
        StockoutProbabilityModel
    )
except ImportError:
    # Fallback for relative import
    from ..optimization import (
        EOQModel,
        SafetyStockModelNormal,
        ReorderPointModelBasic,
        CycleServiceLevelModel,
        FillRateModel,
        StockoutProbabilityModel
    )

# Import execution components
from .procurement_strategies import ProcurementStrategy, FixedOrderQuantityPolicy, FixedOrderPeriodPolicy, MinMaxPolicy
from .supplier_management import SupplierManager
from .ordering_policies import OrderingPolicyEngine


@dataclass
class ExecutionResult:
    """Result of inventory execution analysis."""
    item_id: str
    recommended_order_quantity: Optional[float] = None
    recommended_reorder_point: Optional[float] = None
    recommended_safety_stock: Optional[float] = None
    selected_procurement_strategy: Optional[str] = None
    recommended_supplier: Optional[str] = None
    expected_order_frequency: Optional[float] = None  # orders per year
    expected_annual_cost: Optional[float] = None
    service_level_achieved: Optional[float] = None
    success: bool = True
    error_message: Optional[str] = None
    # Additional details
    details: Dict[str, Any] = field(default_factory=dict)


class ExecutionProcessor:
    """
    Main execution branch processor.
    Implements procurement strategy selection, supplier selection, and ordering policy execution.
    Consumes results from optimization and classification branches.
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

        # Initialize execution components
        self.eoq_model = EOQModel()
        self.safety_stock_model = SafetyStockModelNormal()
        self.rop_model = ReorderPointModelBasic()
        self.cycle_service_model = CycleServiceLevelModel()
        self.fill_rate_model = FillRateModel()
        self.stockout_model = StockoutProbabilityModel()
        self.procurement_strategy = FixedOrderQuantityPolicy()  # Default strategy
        self.supplier_manager = SupplierManager()
        self.policy_engine = OrderingPolicyEngine()

    def process(self, data: Dict[str, Any], branch_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process inventory data through the execution branch.

        Args:
            data: Inventory data dictionary for a single item
            branch_results: Results from previously processed branches (optimization, classification, forecasting)

        Returns:
            Dictionary containing execution results
        """
        start_time = time.time()
        item_id = data.get('item_id', f'UNKNOWN_{int(time.time())}')

        try:
            self.logger.debug(f"Executing inventory decisions for item {item_id}")

            # Create InventoryItem from data
            item = self._create_inventory_item(data)

            # Extract results from previous branches
            optimization_result = branch_results.get('optimization', {})
            classification_result = branch_results.get('classification', {})
            forecasting_result = branch_results.get('forecasting', {})

            # Get optimization outputs
            eoq = optimization_result.get('eoq') if isinstance(optimization_result, dict) else getattr(optimization_result, 'eoq', None)
            safety_stock = optimization_result.get('safety_stock') if isinstance(optimization_result, dict) else getattr(optimization_result, 'safety_stock', None)
            reorder_point = optimization_result.get('reorder_point') if isinstance(optimization_result, dict) else getattr(optimization_result, 'reorder_point', None)
            fill_rate = optimization_result.get('fill_rate') if isinstance(optimization_result, dict) else getattr(optimization_result, 'fill_rate', None)
            cycle_service_level = optimization_result.get('cycle_service_level') if isinstance(optimization_result, dict) else getattr(optimization_result, 'cycle_service_level', None)

            # Get classification outputs
            abc_class = None
            xyz_class = None
            fsn_class = None
            if classification_result and 'classification' in classification_result:
                class_data = classification_result['classification']
                abc_class = getattr(class_data, 'abc_classification', None)
                xyz_class = getattr(class_data, 'xyz_classification', None)
                fsn_class = getattr(class_data, 'fsn_classification', None)
            elif isinstance(classification_result, dict):
                abc_class = classification_result.get('abc_class')
                xyz_class = classification_result.get('xyz_class')
                fsn_class = classification_result.get('fsn_class')

            # Get forecasting outputs
            demand_forecast = None
            forecast_accuracy = None
            if forecasting_result:
                demand_forecast = forecasting_result.get('forecast_values')
                forecast_accuracy = forecasting_result.get('forecast_accuracy')

            # Determine procurement strategy based on classification and item characteristics
            selected_strategy = self._select_procurement_strategy(item, abc_class, xyz_class, fsn_class, demand_forecast)

            # Select supplier based on item characteristics and supplier performance
            selected_supplier = self._select_supplier(item, abc_class, xyz_class, fsn_class)

            # Calculate final order quantity and reorder point using selected strategy
            order_qty, reorder_pt = self._calculate_order_parameters(
                item, eoq, safety_stock, reorder_point, selected_strategy, demand_forecast
            )

            # Calculate expected annual cost and order frequency
            annual_cost, order_freq = self._calculate_execution_costs(
                item, order_qty, reorder_pt, safety_stock
            )

            # Estimate achieved service level
            achieved_service_level = self._estimate_service_level(
                item, safety_stock, order_qty
            )

            # Create result
            result = ExecutionResult(
                item_id=item_id,
                recommended_order_quantity=order_qty,
                recommended_reorder_point=reorder_pt,
                recommended_safety_stock=safety_stock,
                selected_procurement_strategy=selected_strategy.strategy_type.value if hasattr(selected_strategy, 'strategy_type') else str(selected_strategy),
                recommended_supplier=selected_supplier.supplier_id if selected_supplier else None,
                expected_order_frequency=order_freq,
                expected_annual_cost=annual_cost,
                service_level_achieved=achieved_service_level,
                success=True,
                details={
                    'eoq': eoq,
                    'optimization_safety_stock': safety_stock,
                    'optimization_reorder_point': reorder_point,
                    'classification': {
                        'abc': abc_class.value if abc_class else None,
                        'xyz': xyz_class.value if xyz_class else None,
                        'fsn': fsn_class.value if fsn_class else None
                    },
                    'selected_strategy': selected_strategy.value if hasattr(selected_strategy, 'value') else str(selected_strategy),
                    'selected_supplier': selected_supplier.supplier_id if selected_supplier else None
                }
            )

            processing_time = time.time() - start_time
            self.logger.debug(f"Item {item_id} executed successfully in {processing_time:.3f} seconds")

            return {
                'execution': result,
                'success': True,
                'processing_time': processing_time
            }

        except Exception as e:
            processing_time = time.time() - start_time
            self.logger.error(f"Error executing item {item_id}: {e}", exc_info=True)
            return {
                'execution': ExecutionResult(
                    item_id=item_id,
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

    def _select_procurement_strategy(self, item: InventoryItem,
                                   abc_class: Optional[ItemClassification],
                                   xyz_class: Optional[XYZClassification],
                                   fsn_class: Optional[FSNClassification],
                                   demand_forecast: Optional[Any] = None) -> 'ProcurementStrategy':
        """
        Select appropriate procurement strategy based on item classification and demand forecast.
        Returns a ProcurementStrategy instance.
        """
        # Default to Fixed Order Quantity (Q) policy
        strategy = FixedOrderQuantityPolicy()

        # ABC analysis: A items might benefit from more frequent review (P policy)
        # XYZ analysis: Z items (irregular demand) might need (s,S) policy
        # FSN analysis: F items (fast moving) might use Q policy, S items (slow moving) might use P policy
        # Demand forecast can influence decision: high variability or uncertainty might favor safety stock policies

        if abc_class and abc_class == ItemClassification.A:
            # A items: high value, consider period-based review for better control
            strategy = FixedOrderPeriodPolicy()
        elif xyz_class and xyz_class == XYZClassification.Z:
            # Z items: irregular demand, consider min-max ((s,S)) policy
            strategy = MinMaxPolicy()
        elif fsn_class and fsn_class == FSNClassification.S:
            # S items: slow moving, consider period-based review
            strategy = FixedOrderPeriodPolicy()
        # Otherwise default to Q policy for A/X/Y, F/N items

        return strategy

    def _select_supplier(self, item: InventoryItem,
                        abc_class: Optional[ItemClassification],
                        xyz_class: Optional[XYZClassification],
                        fsn_class: Optional[FSNClassification]) -> Optional['Supplier']:
        """
        Select appropriate supplier based on item characteristics and supplier performance.
        """
        # Use supplier manager to select best supplier
        return self.supplier_manager.select_supplier(
            item, abc_class, xyz_class, fsn_class
        )

    def _calculate_order_parameters(self, item: InventoryItem,
                                  eoq: Optional[float],
                                  safety_stock: Optional[float],
                                  reorder_point: Optional[float],
                                  strategy: 'ProcurementStrategy',
                                  demand_forecast: Optional[Any]) -> Tuple[Optional[float], Optional[float]]:
        """
        Calculate order quantity and reorder point using selected procurement strategy.
        """
        # Use EOQ as base if available, otherwise calculate from demand
        base_qty = eoq if eoq and eoq > 0 else self._calculate_base_order_quantity(item, demand_forecast)
        base_ss = safety_stock if safety_stock and safety_stock >= 0 else self._calculate_safety_stock(item)
        base_rp = reorder_point if reorder_point and reorder_point >= 0 else self._calculate_reorder_point(item, base_ss)

        # Apply strategy adjustments
        order_qty, reorder_pt = strategy.calculate_order_parameters(
            item, base_qty, base_ss, base_rp, demand_forecast
        )

        return order_qty, reorder_pt

    def _calculate_base_order_quantity(self, item: InventoryItem, demand_forecast: Optional[Any]) -> float:
        """Calculate base order quantity when EOQ not available."""
        # Use annual demand and a default order cycle (e.g., monthly)
        annual_demand = item.annual_demand
        # Default to EOQ-like calculation with default costs if not available
        if item.ordering_cost > 0 and item.annual_holding_cost > 0:
            return self.eoq_model.calculate_eoq(item)
        else:
            # Fallback: order quantity for 1 month supply
            return annual_demand / 12.0

    def _calculate_safety_stock(self, item: InventoryItem) -> float:
        """Calculate safety stock."""
        try:
            return self.safety_stock_model.calculate_safety_stock_service_level(item)
        except Exception:
            # Simple approximation: z * sigma_LT
            z = 1.65  # 95% service level
            daily_demand_std = item.demand_std
            lead_time_demand_std = (
                item.lead_time * (daily_demand_std ** 2) +
                ((item.annual_demand / 365) ** 2) * (item.lead_time_std ** 2)
            ) ** 0.5
            return z * lead_time_demand_std

    def _calculate_reorder_point(self, item: InventoryItem, safety_stock: float) -> float:
        """Calculate reorder point."""
        try:
            return self.rop_model.calculate_rop_basic(item, safety_stock)
        except Exception:
            daily_demand = item.annual_demand / 365.0
            return daily_demand * item.lead_time + safety_stock

    def _calculate_execution_costs(self, item: InventoryItem,
                                 order_qty: Optional[float],
                                 reorder_pt: Optional[float],
                                 safety_stock: Optional[float]) -> Tuple[Optional[float], Optional[float]]:
        """Calculate expected annual cost and order frequency."""
        if not order_qty or order_qty <= 0:
            return None, None

        annual_demand = item.annual_demand
        order_freq = annual_demand / order_qty  # orders per year

        # Annual ordering cost
        annual_ordering_cost = order_freq * item.ordering_cost

        # Annual holding cost (safety stock + cycle stock)
        avg_inventory = (order_qty / 2.0) + safety_stock if safety_stock else (order_qty / 2.0)
        annual_holding_cost = avg_inventory * item.annual_holding_cost

        # Annual purchase cost
        annual_purchase_cost = annual_demand * item.unit_cost

        total_annual_cost = annual_purchase_cost + annual_ordering_cost + annual_holding_cost

        return total_annual_cost, order_freq

    def _estimate_service_level(self, item: InventoryItem,
                              safety_stock: Optional[float],
                              order_qty: Optional[float]) -> Optional[float]:
        """Estimate achieved service level based on safety stock."""
        if not safety_stock or safety_stock < 0:
            return None

        try:
            # Calculate cycle service level from safety stock
            lead_time_demand_std = (
                item.lead_time * (item.demand_std ** 2) +
                ((item.annual_demand / 365) ** 2) * (item.lead_time_std ** 2)
            ) ** 0.5

            if lead_time_demand_std <= 0:
                return 0.5

            z = safety_stock / lead_time_demand_std
            return self.cycle_service_model.calculate_cycle_service_level(item, safety_stock, lead_time_demand_std)
        except Exception:
            return None


def create_execution_processor() -> ExecutionProcessor:
    """Factory function to create an ExecutionProcessor instance."""
    return ExecutionProcessor()