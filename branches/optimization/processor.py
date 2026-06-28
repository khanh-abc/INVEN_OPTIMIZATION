"""
Optimization branch processor for the inventory optimization system.
Implements inventory optimization as part of the Optimization branch.
"""
import logging
import numpy as np
import time
from typing import Dict, Any, List, Optional, Tuple, Union
from dataclasses import dataclass
from enum import Enum

from core.exceptions import InventoryOptimizationError
from inventory_models import InventoryItem, ItemClassification, XYZClassification, FSNClassification

# Import optimization models
from .eoq_models import EOQModel, EOQWithQuantityDiscounts, EOQWithPlannedShortages
from .safety_stock_models import (
    SafetyStockModelNormal, SafetyStockModelPoisson, SafetyStockModelEmpirical,
    SafetyStockModelStatDemand, SafetyStockModelStatLeadTime, FixedSafetyStockModel
)
from .reorder_point_models import (
    ReorderPointModelBasic, ReorderPointModelDemandVar,
    ReorderPointModelLeadTimeVar, ReorderPointModelCombinedVar
)
from .lot_sizing_models import POQModel, EPQModel, WagnerWhitinModel
from .service_level_models import CycleServiceLevelModel, FillRateModel, StockoutProbabilityModel
from .constrained_models import (
    BudgetConstrainedModel, StorageConstrainedModel, ServiceLevelConstrainedModel
)


@dataclass
class OptimizationResult:
    """Result of inventory optimization analysis."""
    item_id: str
    eoq: Optional[float] = None
    poq: Optional[float] = None
    epq: Optional[float] = None
    safety_stock: Optional[float] = None
    reorder_point: Optional[float] = None
    order_quantity: Optional[float] = None
    total_annual_cost: Optional[float] = None
    number_of_orders: Optional[float] = None
    time_between_orders: Optional[float] = None
    fill_rate: Optional[float] = None
    cycle_service_level: Optional[float] = None
    stockout_probability: Optional[float] = None
    success: bool = True
    error_message: Optional[str] = None


class OptimizationProcessor:
    """
    Main optimization branch processor.
    Implements EOQ, POQ/EPQ, safety stock, reorder point, service level, and constrained optimization.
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

        # Initialize optimization models
        self.eoq_model = EOQModel()
        self.eoq_qty_discount_model = EOQWithQuantityDiscounts()
        self.eoq_planned_shortage_model = EOQWithPlannedShortages()
        self.safety_stock_normal = SafetyStockModelNormal()
        self.safety_stock_poisson = SafetyStockModelPoisson()
        self.safety_stock_empirical = SafetyStockModelEmpirical()
        self.safety_stock_stat_demand = SafetyStockModelStatDemand()
        self.safety_stock_stat_lead_time = SafetyStockModelStatLeadTime()
        self.fixed_safety_stock = FixedSafetyStockModel()
        self.rop_basic = ReorderPointModelBasic()
        self.rop_demand_var = ReorderPointModelDemandVar()
        self.rop_lead_time_var = ReorderPointModelLeadTimeVar()
        self.rop_combined_var = ReorderPointModelCombinedVar()
        self.poq_model = POQModel()
        self.epq_model = EPQModel()
        self.wagner_whitin = WagnerWhitinModel()
        self.cycle_service_model = CycleServiceLevelModel()
        self.fill_rate_model = FillRateModel()
        self.stockout_model = StockoutProbabilityModel()

    def process(self, data: Dict[str, Any], branch_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process inventory data through the optimization branch.

        Args:
            data: Inventory data dictionary for a single item
            branch_results: Results from previously processed branches

        Returns:
            Dictionary containing optimization results
        """
        start_time = time.time()
        item_id = data.get('item_id', f'UNKNOWN_{int(time.time())}')

        try:
            self.logger.debug(f"Optimizing inventory for item {item_id}")

            # Create InventoryItem from data
            item = self._create_inventory_item(data)

            # Extract classification results (if available)
            classification_result = branch_results.get('classification', {})
            abc_class = None
            xyz_class = None
            fsn_class = None

            if classification_result and 'classification' in classification_result:
                class_data = classification_result['classification']
                abc_class = getattr(class_data, 'abc_classification', None)
                xyz_class = getattr(class_data, 'xyz_classification', None)
                fsn_class = getattr(class_data, 'fsn_classification', None)

            # Extract forecasting results (if available)
            forecasting_result = branch_results.get('forecasting', {})
            demand_forecast = None
            forecast_accuracy = None

            if forecasting_result:
                demand_forecast = forecasting_result.get('forecast_values')
                forecast_accuracy = forecasting_result.get('forecast_accuracy')

            # Perform optimizations
            eoq = self._calculate_eoq(item)
            safety_stock = self._calculate_safety_stock(item, branch_results)
            reorder_point = self._calculate_reorder_point(item, safety_stock, branch_results)
            poq = self._calculate_poq(item, branch_results)
            epq = self._calculate_epq(item, branch_results)

            # Calculate order quantity (using EOQ as default, could be optimized based on constraints)
            order_quantity = eoq  # Default to EOQ

            # Calculate annual costs
            total_annual_cost = self._calculate_total_annual_cost(item, order_quantity)
            number_of_orders = self._calculate_number_of_orders(item, order_quantity)
            time_between_orders = self._calculate_time_between_orders(item, order_quantity)

            # Calculate service levels
            fill_rate = self._calculate_fill_rate(item, safety_stock, branch_results)
            cycle_service_level = self._calculate_cycle_service_level(item, safety_stock, branch_results)
            stockout_probability = self._calculate_stockout_probability(item, safety_stock, branch_results)

            # Create result
            result = OptimizationResult(
                item_id=item_id,
                eoq=eoq,
                poq=poq,
                epq=epq,
                safety_stock=safety_stock,
                reorder_point=reorder_point,
                order_quantity=order_quantity,
                total_annual_cost=total_annual_cost,
                number_of_orders=number_of_orders,
                time_between_orders=time_between_orders,
                fill_rate=fill_rate,
                cycle_service_level=cycle_service_level,
                stockout_probability=stockout_probability,
                success=True
            )

            processing_time = time.time() - start_time
            self.logger.debug(f"Item {item_id} optimized successfully in {processing_time:.3f} seconds")

            return {
                'optimization': result,
                'success': True,
                'processing_time': processing_time
            }

        except Exception as e:
            processing_time = time.time() - start_time
            self.logger.error(f"Error optimizing item {item_id}: {e}", exc_info=True)
            return {
                'optimization': OptimizationResult(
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

    def _calculate_eoq(self, item: InventoryItem) -> Optional[float]:
        """Calculate Economic Order Quantity."""
        try:
            return self.eoq_model.calculate_eoq(item)
        except Exception as e:
            self.logger.warning(f"EOQ calculation failed: {e}")
            return None

    def _calculate_safety_stock(self, item: InventoryItem, branch_results: Dict[str, Any]) -> Optional[float]:
        """Calculate safety stock using appropriate model based on data characteristics."""
        try:
            # Try to determine best safety stock model based on data
            # For now, use normal distribution model as default
            return self.safety_stock_normal.calculate_safety_stock_service_level(item)
        except Exception as e:
            self.logger.warning(f"Safety stock calculation failed: {e}")
            return None

    def _calculate_reorder_point(self, item: InventoryItem, safety_stock: Optional[float],
                                branch_results: Dict[str, Any]) -> Optional[float]:
        """Calculate reorder point."""
        try:
            if safety_stock is None:
                safety_stock = self._calculate_safety_stock(item, branch_results)

            # Use basic ROP model for now
            return self.rop_basic.calculate_rop_basic(item, safety_stock)
        except Exception as e:
            self.logger.warning(f"Reorder point calculation failed: {e}")
            return None

    def _calculate_poq(self, item: InventoryItem, branch_results: Dict[str, Any]) -> Optional[float]:
        """Calculate Production Order Quantity."""
        try:
            # For now, we'll use a default production rate if not specified
            # In a real implementation, this would come from item data or branch results
            production_rate = branch_results.get('production_rate', item.annual_demand * 2)  # Default to 2x demand
            if production_rate and production_rate > item.annual_demand:
                # TODO: Actually implement POQ calculation using POQModel
                # For now, return None as placeholder
                return None
            return None
        except Exception as e:
            self.logger.warning(f"POQ calculation failed: {e}")
            return None

    def _calculate_epq(self, item: InventoryItem, branch_results: Dict[str, Any]) -> Optional[float]:
        """Calculate Economic Production Quantity."""
        try:
            # For now, we'll use a default production rate if not specified
            # In a real implementation, this would come from item data or branch results
            production_rate = branch_results.get('production_rate', item.annual_demand * 2)  # Default to 2x demand
            if production_rate and production_rate > item.annual_demand:
                # TODO: Actually implement EPQ calculation using EPQModel
                # For now, return None as placeholder
                return None
            return None
        except Exception as e:
            self.logger.warning(f"EPQ calculation failed: {e}")
            return None

    def _calculate_total_annual_cost(self, item: InventoryItem, order_quantity: Optional[float]) -> Optional[float]:
        """Calculate total annual inventory cost."""
        try:
            if order_quantity is None or order_quantity <= 0:
                return None
            return self.eoq_model.calculate_total_annual_cost(item, order_quantity)
        except Exception as e:
            self.logger.warning(f"Total annual cost calculation failed: {e}")
            return None

    def _calculate_number_of_orders(self, item: InventoryItem, order_quantity: Optional[float]) -> Optional[float]:
        """Calculate number of orders per year."""
        try:
            if order_quantity is None or order_quantity <= 0:
                return None
            return self.eoq_model.calculate_number_of_orders(item, order_quantity)
        except Exception as e:
            self.logger.warning(f"Number of orders calculation failed: {e}")
            return None

    def _calculate_time_between_orders(self, item: InventoryItem, order_quantity: Optional[float]) -> Optional[float]:
        """Calculate time between orders in days."""
        try:
            if order_quantity is None or order_quantity <= 0:
                return None
            return self.eoq_model.calculate_time_between_orders(item, order_quantity)
        except Exception as e:
            self.logger.warning(f"Time between orders calculation failed: {e}")
            return None

    def _calculate_fill_rate(self, item: InventoryItem, safety_stock: Optional[float],
                           branch_results: Dict[str, Any]) -> Optional[float]:
        """Calculate fill rate."""
        try:
            if safety_stock is None or safety_stock <= 0:
                return 0.0

            # Calculate EOQ for order quantity
            eoq = self._calculate_eoq(item)
            if eoq is None or eoq <= 0:
                return 0.0

            # Calculate lead time demand standard deviation
            daily_demand_std = item.demand_std
            lead_time_demand_std = (
                item.lead_time * (daily_demand_std ** 2) +
                ((item.annual_demand / 365) ** 2) * (item.lead_time_std ** 2)
            ) ** 0.5

            if lead_time_demand_std <= 0:
                return 1.0  # No variability means perfect fill rate

            # Use fill rate model
            return self.fill_rate_model.calculate_fill_rate(
                item, safety_stock, eoq, lead_time_demand_std
            )
        except Exception as e:
            self.logger.warning(f"Fill rate calculation failed: {e}")
            return None

    def _calculate_cycle_service_level(self, item: InventoryItem, safety_stock: Optional[float],
                                     branch_results: Dict[str, Any]) -> Optional[float]:
        """Calculate cycle service level."""
        try:
            if safety_stock is None:
                return 0.5  # Default if no safety stock

            # Calculate lead time demand standard deviation
            daily_demand_std = item.demand_std
            lead_time_demand_std = (
                item.lead_time * (daily_demand_std ** 2) +
                ((item.annual_demand / 365) ** 2) * (item.lead_time_std ** 2)
            ) ** 0.5

            if lead_time_demand_std <= 0:
                return 0.5  # Default if no variability

            # Use cycle service level model
            return self.cycle_service_model.calculate_cycle_service_level(
                item, safety_stock, lead_time_demand_std
            )
        except Exception as e:
            self.logger.warning(f"Cycle service level calculation failed: {e}")
            return None

    def _calculate_stockout_probability(self, item: InventoryItem, safety_stock: Optional[float],
                                      branch_results: Dict[str, Any]) -> Optional[float]:
        """Calculate stockout probability."""
        try:
            if safety_stock is None:
                return 0.5  # Default if no safety stock (50% chance of stockout)

            # Calculate lead time demand standard deviation
            daily_demand_std = item.demand_std
            lead_time_demand_std = (
                item.lead_time * (daily_demand_std ** 2) +
                ((item.annual_demand / 365) ** 2) * (item.lead_time_std ** 2)
            ) ** 0.5

            if lead_time_demand_std <= 0:
                return 0.5  # Default if no variability

            # Use stockout probability model
            return self.stockout_model.calculate_stockout_probability(
                item, safety_stock, lead_time_demand_std
            )
        except Exception as e:
            self.logger.warning(f"Stockout probability calculation failed: {e}")
            return None


def create_optimization_processor() -> OptimizationProcessor:
    """Factory function to create an OptimizationProcessor instance."""
    return OptimizationProcessor()