"""
Service Level Models for the inventory optimization system.
Implements service level optimization methods as part of the Optimization branch.
"""
import logging
import math
from typing import Dict, Any, List, Optional, Tuple, Union
from dataclasses import dataclass

from inventory_models import InventoryItem
import numpy as np


@dataclass
class ServiceLevelResult:
    """Result of service level calculation."""
    service_level: float
    fill_rate: Optional[float] = None
    cycle_service_level: Optional[float] = None
    stockout_probability: Optional[float] = None
    expected_shortage_per_cycle: Optional[float] = None
    expected_number_of_stockouts_per_year: Optional[float] = None
    method_used: str = ""


class CycleServiceLevelModel:
    """Cycle Service Level Model"""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def calculate_cycle_service_level(
        self,
        item: InventoryItem,
        safety_stock: float,
        lead_time_demand_std: Optional[float] = None
    ) -> float:
        """
        Calculate cycle service level (probability of no stockout during lead time)

        Formula: CSL = Φ(SS / σLT)
        where:
        Φ = cumulative distribution function of standard normal
        SS = safety stock
        σLT = standard deviation of demand during lead time
        """
        if lead_time_demand_std is None:
            # Calculate σLT if not provided
            daily_demand_std = item.demand_std
            lead_time_demand_std = math.sqrt(
                item.lead_time * (daily_demand_std ** 2) +
                ((item.annual_demand / 365) ** 2) * (item.lead_time_std ** 2)
            )

        if lead_time_demand_std <= 0:
            return 0.5  # Default if no variability

        z_score = safety_stock / lead_time_demand_std

        # Approximate standard normal CDF
        # Using the Abramowitz and Stegun approximation
        csl = self._normal_cdf(z_score)
        return max(0.0, min(1.0, csl))  # Clamp to [0,1]

    def _normal_cdf(self, x: float) -> float:
        """Approximate standard normal cumulative distribution function."""
        # Abramowitz and Stegun formula 26.2.17
        # Absolute value of x
        abs_x = abs(x)

        # Constants
        t = 1.0 / (1.0 + 0.2316419 * abs_x)
        cdf = 1.0 - (1.0 / math.sqrt(2 * math.pi)) * math.exp(-abs_x * abs_x / 2.0) * \
              t * (0.319381530 + t * (-0.356563782 + t * (1.781477937 + t * (-1.821255978 + t * 1.330274429))))

        if x < 0:
            cdf = 1.0 - cdf

        return cdf


class FillRateModel:
    """Fill Rate Model"""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def calculate_fill_rate(
        self,
        item: InventoryItem,
        safety_stock: float,
        order_quantity: float,
        lead_time_demand_std: Optional[float] = None
    ) -> float:
        """
        Calculate fill rate (proportion of demand satisfied from stock)

        Formula: FR = 1 - ESC / Q
        where:
        ESC = expected shortage per cycle
        Q = order quantity
        """
        if order_quantity <= 0:
            return 0.0

        if lead_time_demand_std is None:
            # Calculate σLT if not provided
            daily_demand_std = item.demand_std
            lead_time_demand_std = math.sqrt(
                item.lead_time * (daily_demand_std ** 2) +
                ((item.annual_demand / 365) ** 2) * (item.lead_time_std ** 2)
            )

        if lead_time_demand_std <= 0:
            return 1.0  # No variability means perfect fill rate

        # Calculate expected shortage per cycle (ESC) for normal distribution
        z_score = safety_stock / lead_time_demand_std
        esc = self._expected_shortage_per_cycle_normal(z_score, lead_time_demand_std)

        fill_rate = 1.0 - (esc / order_quantity)
        return max(0.0, min(1.0, fill_rate))  # Clamp to [0,1]

    def _expected_shortage_per_cycle_normal(self, z: float, sigma: float) -> float:
        """Calculate expected shortage per cycle for normal distribution."""
        # ESC = σ * L(z) where L(z) is the standard normal loss function
        # L(z) = φ(z) - z * (1 - Φ(z))
        # where φ = PDF, Φ = CDF

        pdf = self._normal_pdf(z)
        cdf = self._normal_cdf(z)
        loss_function = pdf - z * (1 - cdf)
        return sigma * loss_function

    def _normal_pdf(self, x: float) -> float:
        """Standard normal probability density function."""
        return (1.0 / math.sqrt(2 * math.pi)) * math.exp(-x * x / 2.0)

    def _normal_cdf(self, x: float) -> float:
        """Approximate standard normal cumulative distribution function."""
        # Abramowitz and Stegun formula 26.2.17
        # Absolute value of x
        abs_x = abs(x)

        # Constants
        t = 1.0 / (1.0 + 0.2316419 * abs_x)
        cdf = 1.0 - (1.0 / math.sqrt(2 * math.pi)) * math.exp(-abs_x * abs_x / 2.0) * \
              t * (0.319381530 + t * (-0.356563782 + t * (1.781477937 + t * (-1.821255978 + t * 1.330274429))))

        if x < 0:
            cdf = 1.0 - cdf

        return cdf


class StockoutProbabilityModel:
    """Stockout Probability Model"""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def calculate_stockout_probability(
        self,
        item: InventoryItem,
        safety_stock: float,
        lead_time_demand_std: Optional[float] = None
    ) -> float:
        """
        Calculate stockout probability (probability of stockout during lead time)

        Formula: SP = 1 - CSL
        where:
        CSL = cycle service level
        """
        csl_model = CycleServiceLevelModel()
        csl = csl_model.calculate_cycle_service_level(item, safety_stock, lead_time_demand_std)
        return max(0.0, min(1.0, 1.0 - csl))  # Clamp to [0,1]


def create_cycle_service_level_model() -> CycleServiceLevelModel:
    """Factory function to create a CycleServiceLevelModel instance."""
    return CycleServiceLevelModel()


def create_fill_rate_model() -> FillRateModel:
    """Factory function to create a FillRateModel instance."""
    return FillRateModel()


def create_stockout_probability_model() -> StockoutProbabilityModel:
    """Factory function to create a StockoutProbabilityModel instance."""
    return StockoutProbabilityModel()