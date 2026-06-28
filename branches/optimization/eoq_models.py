"""
EOQ Models for the inventory optimization system.
Implements Economic Order Quantity and variants as part of the Optimization branch.
"""
import logging
import math
import numpy as np
from typing import Dict, Any, List, Optional, Tuple, Union
from dataclasses import dataclass

from inventory_models import InventoryItem


@dataclass
class EOQResult:
    """Result of EOQ calculation."""
    eoq: float
    total_annual_cost: float
    number_of_orders: float
    time_between_orders: float
    ordering_cost_component: float
    holding_cost_component: float
    shortage_cost_component: float = 0.0


class EOQModel:
    """Basic Economic Order Quantity Model"""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def calculate_eoq(self, item: InventoryItem) -> float:
        """
        Calculate Economic Order Quantity

        Formula: EOQ = sqrt((2 * D * S) / H)
        where:
        D = annual demand
        S = ordering cost per order
        H = holding cost per unit per year
        """
        if item.annual_holding_cost <= 0:
            raise ValueError("Holding cost must be positive")

        eoq = math.sqrt((2 * item.annual_demand * item.ordering_cost) / item.annual_holding_cost)
        return max(eoq, 0)  # Ensure non-negative

    def calculate_total_annual_cost(self, item: InventoryItem, order_quantity: float) -> float:
        """
        Calculate total annual inventory cost

        Formula: TC = (D/Q)*S + (Q/2)*H
        """
        ordering_cost = (item.annual_demand / order_quantity) * item.ordering_cost
        holding_cost = (order_quantity / 2) * item.annual_holding_cost
        return ordering_cost + holding_cost

    def calculate_number_of_orders(self, item: InventoryItem, order_quantity: float) -> float:
        """Calculate number of orders per year"""
        return item.annual_demand / order_quantity

    def calculate_time_between_orders(self, item: InventoryItem, order_quantity: float,
                                    days_per_year: float = 365) -> float:
        """Calculate time between orders in days"""
        eoq = self.calculate_eoq(item)
        if order_quantity <= 0:
            return float('inf')
        return (order_quantity / item.annual_demand) * days_per_year


class EOQWithQuantityDiscounts:
    """EOQ Model with Quantity Discounts"""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def calculate_eoq_with_discounts(self, item: InventoryItem,
                                   discount_schedule: List[Tuple[float, float]]) -> Dict[str, Any]:
        """
        Calculate EOQ with quantity discounts

        Args:
            item: InventoryItem
            discount_schedule: List of (minimum_quantity, unit_cost) tuples, sorted by quantity ascending

        Returns:
            Dictionary with optimal order quantity and total cost
        """
        if not discount_schedule or len(discount_schedule) == 0:
            # No discounts, use basic EOQ
            basic_eoq = EOQModel().calculate_eoq(item)
            total_cost = EOQModel().calculate_total_annual_cost(item, basic_eoq)
            return {
                'order_quantity': basic_eoq,
                'total_cost': total_cost,
                'eoq_without_discounts': basic_eoq,
                'selected_price': item.unit_cost
            }

        # Sort discount schedule by quantity
        sorted_schedule = sorted(discount_schedule, key=lambda x: x[0])

        best_quantity = 0
        best_cost = float('inf')
        selected_price = item.unit_cost

        # For each price tier, calculate EOQ and total cost
        for min_qty, unit_price in sorted_schedule:
            # Create temporary item with discounted price
            temp_item = InventoryItem(
                item_id=item.item_id,
                description=item.description,
                annual_demand=item.annual_demand,
                unit_cost=unit_price,
                ordering_cost=item.ordering_cost,
                holding_cost_rate=item.holding_cost_rate,
                lead_time=item.lead_time,
                lead_time_std=item.lead_time_std,
                demand_std=item.demand_std,
                service_level=item.service_level
            )

            # Calculate EOQ for this price
            eoq = EOQModel().calculate_eoq(temp_item)

            # Adjust EOQ to be within valid range for this price
            if eoq < min_qty:
                eoq = min_qty  # Not feasible, use minimum quantity for this tier

            # Calculate total cost for this quantity and price
            annual_purchase_cost = item.annual_demand * unit_price
            annual_ordering_cost = (item.annual_demand / eoq) * item.ordering_cost
            annual_holding_cost = (eoq / 2) * (unit_price * item.holding_cost_rate)
            total_cost = annual_purchase_cost + annual_ordering_cost + annual_holding_cost

            # Update best solution
            if total_cost < best_cost:
                best_cost = total_cost
                best_quantity = eoq
                selected_price = unit_price

        return {
            'order_quantity': best_quantity,
            'total_cost': best_cost,
            'eoq_without_discounts': EOQModel().calculate_eoq(item),
            'selected_price': selected_price
        }


class EOQWithPlannedShortages:
    """EOQ Model with Planned Shortages (Backordering)"""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def calculate_eoq_with_shortages(self, item: InventoryItem,
                                   shortage_cost_per_unit_per_year: float) -> Dict[str, float]:
        """
        Calculate EOQ with planned shortages

        Formula:
        Q* = sqrt((2*D*S)/H * (H+Bs)/Bs)
        S* = Q* * Bs/(H+Bs)
        where:
        D = annual demand
        S = ordering cost per order
        H = holding cost per unit per year
        Bs = shortage cost per unit per year
        S* = maximum shortage level
        """
        if item.annual_holding_cost <= 0:
            raise ValueError("Holding cost must be positive")
        if shortage_cost_per_unit_per_year <= 0:
            raise ValueError("Shortage cost must be positive")

        D = item.annual_demand
        S = item.ordering_cost
        H = item.annual_holding_cost
        Bs = shortage_cost_per_unit_per_year

        # Calculate optimal order quantity
        qoq = math.sqrt((2 * D * S) / H * (H + Bs) / Bs)

        # Calculate optimal shortage level
        soq = qoq * Bs / (H + Bs)

        # Calculate maximum inventory level
        max_inventory = qoq - soq

        # Calculate total annual cost
        annual_purchase_cost = D * item.unit_cost
        annual_ordering_cost = (D / qoq) * S
        annual_holding_cost = (max_inventory ** 2) / (2 * qoq) * H
        annual_shortage_cost = (soq ** 2) / (2 * qoq) * Bs
        total_cost = annual_purchase_cost + annual_ordering_cost + annual_holding_cost + annual_shortage_cost

        return {
            'order_quantity': qoq,
            'max_inventory': max_inventory,
            'shortage_level': soq,
            'total_annual_cost': total_cost,
            'annual_ordering_cost': annual_ordering_cost,
            'annual_holding_cost': annual_holding_cost,
            'annual_shortage_cost': annual_shortage_cost,
            'number_of_orders': D / qoq
        }


def create_eoq_model() -> EOQModel:
    """Factory function to create an EOQModel instance."""
    return EOQModel()


def create_eoq_with_quantity_discounts_model() -> EOQWithQuantityDiscounts:
    """Factory function to create an EOQWithQuantityDiscounts instance."""
    return EOQWithQuantityDiscounts()


def create_eoq_with_planned_shortages_model() -> EOQWithPlannedShortages:
    """Factory function to create an EOQWithPlannedShortages instance."""
    return EOQWithPlannedShortages()