"""
Lot Sizing Models for the inventory optimization system.
Implements POQ, EPQ and other lot sizing techniques as part of the Optimization branch.
"""
import logging
import math
from typing import Dict, Any, List, Optional, Tuple, Union
from dataclasses import dataclass

from inventory_models import InventoryItem


@dataclass
class LotSizingResult:
    """Result of lot sizing calculation."""
    quantity: float
    total_annual_cost: float
    number_of_setups: float
    time_between_setups: float
    max_inventory: float
    method_used: str = ""


class POQModel:
    """Production Order Quantity Model"""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def calculate_poq(
        self,
        item: InventoryItem,
        production_rate: float  # Units per year
    ) -> float:
        """
        Calculate Production Order Quantity (EPQ/POQ)

        Formula: POQ = sqrt((2 * D * S) / H * p/(p - d))
        where:
        D = annual demand
        S = setup cost per setup
        H = holding cost per unit per year
        p = production rate (units per year)
        d = demand rate (units per year)
        """
        if item.annual_holding_cost <= 0:
            raise ValueError("Holding cost must be positive")
        if production_rate <= item.annual_demand:
            raise ValueError("Production rate must be greater than demand rate")

        D = item.annual_demand
        S = item.ordering_cost  # Treat ordering cost as setup cost
        H = item.annual_holding_cost
        p = production_rate  # Production rate per year
        d = item.annual_demand  # Demand rate per year

        # POQ formula
        poq = math.sqrt((2 * D * S) / H * p / (p - d))
        return max(poq, 0)


class EPQModel:
    """Economic Production Quantity Model (alias for POQ)"""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def calculate_epq(
        self,
        item: InventoryItem,
        production_rate: float,  # Units per year
        setup_cost: Optional[float] = None
    ) -> float:
        """
        Calculate Economic Production Quantity

        Same as POQ - Economic Production Quantity model
        """
        if setup_cost is not None:
            # Temporarily override ordering cost with setup cost
            original_ordering_cost = item.ordering_cost
            item.ordering_cost = setup_cost

        try:
            epq = self._calculate_epq_internal(item, production_rate)
            return epq
        finally:
            # Restore original ordering cost if we changed it
            if setup_cost is not None:
                item.ordering_cost = original_ordering_cost

    def _calculate_epq_internal(self, item: InventoryItem, production_rate: float) -> float:
        """Internal EPQ calculation."""
        if item.annual_holding_cost <= 0:
            raise ValueError("Holding cost must be positive")
        if production_rate <= item.annual_demand:
            raise ValueError("Production rate must be greater than demand rate")

        D = item.annual_demand
        S = item.ordering_cost  # Setup cost
        H = item.annual_holding_cost
        p = production_rate  # Production rate per year
        d = item.annual_demand  # Demand rate per year

        # EPQ formula (same as POQ)
        epq = math.sqrt((2 * D * S) / H * p / (p - d))
        return max(epq, 0)


class WagnerWhitinModel:
    """Wagner-Whitin Dynamic Lot Sizing Model"""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def calculate_wagner_whitin(
        self,
        demands: List[float],
        setup_cost: float,
        holding_cost_rate: float,
        unit_cost: float
    ) -> Dict[str, Any]:
        """
        Calculate Wagner-Whitin dynamic lot sizing for time-varying demand

        Args:
            demands: List of demands for each period
            setup_cost: Setup cost per order
            holding_cost_rate: Holding cost rate (fraction of unit cost per period)
            unit_cost: Unit cost

        Returns:
            Dictionary with lot sizing schedule and total cost
        """
        n = len(demands)
        if n == 0:
            return {'lot_sizes': [], 'total_cost': 0, 'periods': 0}

        # Holding cost per unit per period
        h = unit_cost * holding_cost_rate

        # Initialize arrays
        # cost[t] = minimum cost to meet demand for periods t through n
        cost = [0] * (n + 1)
        # lot_size[t] = optimal lot size for period t
        lot_size = [0] * n
        # next_period[t] = first period after the lot that starts at t
        next_period = [0] * n

        # Work backwards from period n
        for t in range(n - 1, -1, -1):
            cost[t] = float('inf')
            accumulated_demand = 0
            accumulated_holding_cost = 0

            # Consider lot sizes that cover periods t through k
            for k in range(t, n):
                accumulated_demand += demands[k]
                if k > t:
                    accumulated_holding_cost += demands[k] * (k - t) * h

                # Cost = setup cost + holding cost for periods t-k + cost for period k+1 onwards
                total_cost = setup_cost + accumulated_holding_cost + cost[k + 1]

                if total_cost < cost[t]:
                    cost[t] = total_cost
                    lot_size[t] = accumulated_demand
                    next_period[t] = k + 1

        # Construct the solution
        lot_sizes = []
        t = 0
        while t < n:
            lot_sizes.append(lot_size[t])
            t = next_period[t]

        return {
            'lot_sizes': lot_sizes,
            'total_cost': cost[0],
            'number_of_orders': len(lot_sizes),
            'periods': n,
            'demands': demands
        }


def create_poq_model() -> POQModel:
    """Factory function to create a POQModel instance."""
    return POQModel()


def create_epq_model() -> EPQModel:
    """Factory function to create an EPQModel instance."""
    return EPQModel()


def create_wagner_whitin_model() -> WagnerWhitinModel:
    """Factory function to create a WagnerWhitinModel instance."""
    return WagnerWhitinModel()