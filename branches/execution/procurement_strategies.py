"""
Procurement strategies for the inventory optimization system.
Implements various ordering policies as part of the Execution branch.
"""
import logging
import math
from typing import Dict, Any, Optional, Tuple, Union
from dataclasses import dataclass
from enum import Enum

from inventory_models import InventoryItem


class StrategyType(Enum):
    """Types of procurement strategies."""
    FIXED_ORDER_QUANTITY = "fixed_order_quantity"
    FIXED_ORDER_PERIOD = "fixed_order_period"
    MIN_MAX = "min_max"


@dataclass
class ProcurementResult:
    """Result of procurement strategy calculation."""
    order_quantity: float
    reorder_point: float
    review_period: Optional[float] = None  # For P policy
    max_inventory: Optional[float] = None  # For (s,S) policy
    strategy_type: StrategyType = StrategyType.FIXED_ORDER_QUANTITY


class ProcurementStrategy:
    """Base class for procurement strategies."""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def calculate_order_parameters(self, item: InventoryItem,
                                 base_order_qty: float,
                                 base_safety_stock: float,
                                 base_reorder_point: float,
                                 demand_forecast: Optional[Any] = None) -> Tuple[float, float]:
        """
        Calculate order quantity and reorder point for the strategy.

        Args:
            item: Inventory item
            base_order_qty: Base order quantity (e.g., EOQ)
            base_safety_stock: Base safety stock
            base_reorder_point: Base reorder point
            demand_forecast: Demand forecast data (optional)

        Returns:
            Tuple of (order_quantity, reorder_point)
        """
        raise NotImplementedError("Subclasses must implement calculate_order_parameters")


class FixedOrderQuantityPolicy(ProcurementStrategy):
    """Fixed Order Quantity (Q) policy: Order fixed quantity when inventory reaches reorder point."""

    def __init__(self):
        super().__init__()
        self.strategy_type = StrategyType.FIXED_ORDER_QUANTITY

    def calculate_order_parameters(self, item: InventoryItem,
                                 base_order_qty: float,
                                 base_safety_stock: float,
                                 base_reorder_point: float,
                                 demand_forecast: Optional[Any] = None) -> Tuple[float, float]:
        """
        For Q policy: order quantity = EOQ (or base), reorder point = lead time demand + safety stock.
        """
        # Use base values directly
        order_qty = max(base_order_qty, 0)
        reorder_point = max(base_reorder_point, 0)
        return order_qty, reorder_point


class FixedOrderPeriodPolicy(ProcurementStrategy):
    """Fixed Order Period (P) policy: Review inventory at fixed intervals and order up to target level."""

    def __init__(self, review_period: float = 30.0):  # days
        super().__init__()
        self.strategy_type = StrategyType.FIXED_ORDER_PERIOD
        self.review_period = review_period  # days between reviews

    def calculate_order_parameters(self, item: InventoryItem,
                                 base_order_qty: float,
                                 base_safety_stock: float,
                                 base_reorder_point: float,
                                 demand_forecast: Optional[Any] = None) -> Tuple[float, float]:
        """
        For P policy: order quantity varies to bring inventory up to target level.
        Target level = demand during review period + lead time + safety stock.
        We return the average order quantity and the reorder point is not used; instead we have review period.
        For compatibility, we return (average order quantity, 0) where reorder point indicates time to next review.
        """
        # Calculate demand during review period + lead time
        daily_demand = item.annual_demand / 365.0
        protection_interval = self.review_period + item.lead_time  # days
        demand_during_protection = daily_demand * protection_interval

        # Target inventory level
        target_level = demand_during_protection + base_safety_stock

        # Average order quantity = demand during review period
        avg_order_qty = daily_demand * self.review_period

        # For P policy, we don't use reorder point in same way; return review period as second value
        # Using negative reorder_point to signal it's a P policy? Better to return tuple with review period.
        # We'll return (avg_order_qty, self.review_period) where second value is review period in days.
        return max(avg_order_qty, 0), max(self.review_period, 0)


class MinMaxPolicy(ProcurementStrategy):
    """Min-Max ((s,S)) policy: When inventory drops to minimum (s), order up to maximum (S)."""

    def __init__(self):
        super().__init__()
        self.strategy_type = StrategyType.MIN_MAX

    def calculate_order_parameters(self, item: InventoryItem,
                                 base_order_qty: float,
                                 base_safety_stock: float,
                                 base_reorder_point: float,
                                 demand_forecast: Optional[Any] = None) -> Tuple[float, float]:
        """
        For (s,S) policy:
        s = reorder point (base_reorder_point)
        S = reorder point + economic order quantity (or base_order_qty + safety stock adjustments)
        We return (order quantity up to S, reorder point s)
        """
        s = max(base_reorder_point, 0)  # minimum stock level
        # Maximum level: s + EOQ (or base order qty) + safety stock buffer
        S = s + max(base_order_qty, 0) + (base_safety_stock * 0.5)  # example formula
        order_quantity = S - s  # quantity to order when at s
        return max(order_quantity, 0), s


# Convenience factory functions
def create_fixed_order_quantity_policy() -> FixedOrderQuantityPolicy:
    """Factory function to create a FixedOrderQuantityPolicy instance."""
    return FixedOrderQuantityPolicy()


def create_fixed_order_period_policy(review_period: float = 30.0) -> FixedOrderPeriodPolicy:
    """Factory function to create a FixedOrderPeriodPolicy instance."""
    return FixedOrderPeriodPolicy(review_period)


def create_min_max_policy() -> MinMaxPolicy:
    """Factory function to create a MinMaxPolicy instance."""
    return MinMaxPolicy()