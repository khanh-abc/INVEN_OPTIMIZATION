"""
Reorder Point Models for the inventory optimization system.
Implements various reorder point calculation methods as part of the Optimization branch.
"""
import logging
import math
from typing import Dict, Any, List, Optional, Tuple, Union
from dataclasses import dataclass

from inventory_models import InventoryItem


@dataclass
class ReorderPointResult:
    """Result of reorder point calculation."""
    reorder_point: float
    safety_stock: float
    lead_time_demand: float
    method_used: str = ""


class ReorderPointModelBasic:
    """Basic Reorder Point Model"""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def calculate_rop_basic(self, item: InventoryItem, safety_stock: float) -> float:
        """
        Calculate basic reorder point

        Formula: ROP = (d * LT) + SS
        where:
        d = average daily demand
        LT = lead time in days
        SS = safety stock
        """
        daily_demand = item.annual_demand / 365
        return (daily_demand * item.lead_time) + safety_stock


class ReorderPointModelDemandVar:
    """Reorder Point Model with Demand Variability"""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def calculate_rop_with_demand_variability(
        self,
        item: InventoryItem,
        safety_stock: float
    ) -> float:
        """
        Calculate reorder point considering demand variability
        Same formula as basic but safety stock already includes demand variability
        """
        # The safety stock should already account for demand variability
        # So we use the same basic formula
        return ReorderPointModelBasic().calculate_rop_basic(item, safety_stock)


class ReorderPointModelLeadTimeVar:
    """Reorder Point Model with Lead Time Variability"""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def calculate_rop_with_lead_time_variability(
        self,
        item: InventoryItem,
        safety_stock: float
    ) -> float:
        """
        Calculate reorder point considering lead time variability
        Formula: ROP = d * LT + Z * d * σLT
        where the safety stock should = Z * d * σLT
        """
        # The safety stock should already account for lead time variability
        # So we use the same basic formula
        return ReorderPointModelBasic().calculate_rop_basic(item, safety_stock)


class ReorderPointModelCombinedVar:
    """Reorder Point Model with Both Demand and Lead Time Variability"""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def calculate_rop_with_both_variabilities(
        self,
        item: InventoryItem,
        safety_stock: float
    ) -> float:
        """
        Calculate reorder point considering both demand and lead time variability
        Formula: ROP = d * LT + SS
        where SS = Z * sqrt((LT * σd²) + (d² * σLT²))
        """
        # The safety stock should already account for both variabilities
        # So we use the same basic formula
        return ReorderPointModelBasic().calculate_rop_basic(item, safety_stock)


def create_reorder_point_model_basic() -> ReorderPointModelBasic:
    """Factory function to create a ReorderPointModelBasic instance."""
    return ReorderPointModelBasic()


def create_reorder_point_model_demand_var() -> ReorderPointModelDemandVar:
    """Factory function to create a ReorderPointModelDemandVar instance."""
    return ReorderPointModelDemandVar()


def create_reorder_point_model_lead_time_var() -> ReorderPointModelLeadTimeVar:
    """Factory function to create a ReorderPointModelLeadTimeVar instance."""
    return ReorderPointModelLeadTimeVar()


def create_reorder_point_model_combined_var() -> ReorderPointModelCombinedVar:
    """Factory function to create a ReorderPointModelCombinedVar instance."""
    return ReorderPointModelCombinedVar()