"""
Safety Stock Models for the inventory optimization system.
Implements various safety stock calculation methods as part of the Optimization branch.
"""
import logging
import math
import numpy as np
from typing import Dict, Any, List, Optional, Tuple, Union
from dataclasses import dataclass
from enum import Enum

from inventory_models import InventoryItem
from core.exceptions import InventoryOptimizationError


@dataclass
class SafetyStockResult:
    """Result of safety stock calculation."""
    safety_stock: float
    service_level: float
    z_score: Optional[float] = None
    demand_std_during_lt: Optional[float] = None
    lead_time_std: Optional[float] = None
    method_used: str = ""


class SafetyStockModelNormal:
    """Safety Stock Model using Normal Distribution"""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def calculate_safety_stock_service_level(
        self,
        item: InventoryItem,
        service_level: Optional[float] = None
    ) -> float:
        """
        Calculate safety stock using service level approach with normal distribution

        Formula: SS = Z * sqrt((LT * σd²) + (d² * σLT²))
        where:
        Z = Z-score for desired service level
        LT = average lead time
        σd = standard deviation of daily demand
        d = average daily demand
        σLT = standard deviation of lead time
        """
        if service_level is None:
            service_level = item.service_level

        # Z-score for service level (assuming normal distribution)
        z_scores = {
            0.90: 1.28,
            0.95: 1.65,
            0.99: 2.33
        }
        # For other values, approximate using inverse normal (simplified)
        z = z_scores.get(service_level, 1.65)  # Default to 95%

        # Convert annual demand to daily
        daily_demand = item.annual_demand / 365

        # Safety stock formula
        term1 = item.lead_time * (item.demand_std ** 2)
        term2 = (daily_demand ** 2) * (item.lead_time_std ** 2)
        safety_stock = z * math.sqrt(term1 + term2)

        return max(safety_stock, 0)


class SafetyStockModelPoisson:
    """Safety Stock Model using Poisson Distribution"""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def calculate_safety_stock_poisson(
        self,
        item: InventoryItem,
        service_level: Optional[float] = None
    ) -> float:
        """
        Calculate safety stock using Poisson distribution
        Appropriate for low-demand, intermittent items
        """
        if service_level is None:
            service_level = item.service_level

        # Convert annual demand to daily demand during lead time
        daily_demand = item.annual_demand / 365
        demand_during_lt = daily_demand * item.lead_time

        # For Poisson distribution, variance = mean
        # We need to find the smallest k such that P(X ≤ k) ≥ service_level
        # where X ~ Poisson(demand_during_lt)

        # Simple approximation for demonstration
        # In practice, would use Poisson CDF or normal approximation for large lambda
        if demand_during_lt < 30:  # Use exact Poisson for small lambda
            # This is a simplified approximation
            safety_stock = demand_during_lt * (service_level - 0.5) * 2  # Rough approximation
        else:  # Use normal approximation for large lambda
            z_scores = {0.90: 1.28, 0.95: 1.65, 0.99: 2.33}
            z = z_scores.get(service_level, 1.65)
            safety_stock = z * math.sqrt(demand_during_lt)  # Poisson: σ = sqrt(λ)

        return max(safety_stock, 0)


class SafetyStockModelEmpirical:
    """Safety Stock Model using Empirical/Custom Distribution"""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def calculate_safety_stock_empirical(
        self,
        item: InventoryItem,
        demand_during_lt_samples: List[float],
        service_level: Optional[float] = None
    ) -> float:
        """
        Calculate safety stock using empirical distribution of demand during lead time

        Args:
            item: InventoryItem
            demand_during_lt_samples: List of historical demand during lead time observations
            service_level: Desired service level (default from item)

        Returns:
            Safety stock level based on empirical percentile
        """
        if service_level is None:
            service_level = item.service_level

        if not demand_during_lt_samples or len(demand_during_lt_samples) == 0:
            # Fallback to normal model if no data
            return SafetyStockModelNormal().calculate_safety_stock_service_level(item, service_level)

        # Calculate the service_level percentile of demand during lead time
        # Safety stock = percentile - average demand during lead time
        sorted_samples = sorted(demand_during_lt_samples)
        index = int(math.ceil(service_level * len(sorted_samples))) - 1
        index = max(0, min(index, len(sorted_samples) - 1))  # Clamp to valid range

        percentile_demand = sorted_samples[index]
        average_demand_during_lt = (item.annual_demand / 365) * item.lead_time

        safety_stock = max(percentile_demand - average_demand_during_lt, 0)
        return safety_stock


class SafetyStockModelStatDemand:
    """Safety Stock Model considering only Demand Variability"""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def calculate_safety_stock_stat_demand(
        self,
        item: InventoryItem,
        service_level: Optional[float] = None
    ) -> float:
        """
        Calculate safety stock considering only demand variability
        Formula: SS = Z * σd * sqrt(LT)
        """
        if service_level is None:
            service_level = item.service_level

        z_scores = {0.90: 1.28, 0.95: 1.65, 0.99: 2.33}
        z = z_scores.get(service_level, 1.65)

        daily_demand_std = item.demand_std
        safety_stock = z * daily_demand_std * math.sqrt(item.lead_time)

        return max(safety_stock, 0)


class SafetyStockModelStatLeadTime:
    """Safety Stock Model considering only Lead Time Variability"""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def calculate_safety_stock_stat_lead_time(
        self,
        item: InventoryItem,
        service_level: Optional[float] = None
    ) -> float:
        """
        Calculate safety stock considering only lead time variability
        Formula: SS = Z * d * σLT
        """
        if service_level is None:
            service_level = item.service_level

        z_scores = {0.90: 1.28, 0.95: 1.65, 0.99: 2.33}
        z = z_scores.get(service_level, 1.65)

        average_daily_demand = item.annual_demand / 365
        safety_stock = z * average_daily_demand * item.lead_time_std

        return max(safety_stock, 0)


class FixedSafetyStockModel:
    """Fixed Safety Stock Model (Policy-based)"""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def calculate_fixed_safety_stock(
        self,
        item: InventoryItem,
        policy_level: Optional[float] = None,
        policy_type: str = "days_of_supply"
    ) -> float:
        """
        Calculate fixed safety stock based on policy

        Args:
            item: InventoryItem
            policy_level: Policy level (e.g., days of supply, units)
            policy_type: Type of policy ("days_of_supply", "weeks_of_supply", "fixed_units", "percentage_of_lt")

        Returns:
            Fixed safety stock level
        """
        if policy_level is None:
            policy_level = 7.0  # Default to 1 week of supply

        daily_demand = item.annual_demand / 365

        if policy_type == "days_of_supply":
            safety_stock = policy_level * daily_demand
        elif policy_type == "weeks_of_supply":
            safety_stock = policy_level * 7 * daily_demand
        elif policy_type == "fixed_units":
            safety_stock = policy_level
        elif policy_type == "percentage_of_lt":
            safety_stock = (policy_level / 100) * (daily_demand * item.lead_time)
        else:
            # Default to days of supply
            safety_stock = policy_level * daily_demand

        return max(safety_stock, 0)


def create_safety_stock_model_normal() -> SafetyStockModelNormal:
    """Factory function to create a SafetyStockModelNormal instance."""
    return SafetyStockModelNormal()


def create_safety_stock_model_poisson() -> SafetyStockModelPoisson:
    """Factory function to create a SafetyStockModelPoisson instance."""
    return SafetyStockModelPoisson()


def create_safety_stock_model_empirical() -> SafetyStockModelEmpirical:
    """Factory function to create a SafetyStockModelEmpirical instance."""
    return SafetyStockModelEmpirical()


def create_safety_stock_model_stat_demand() -> SafetyStockModelStatDemand:
    """Factory function to create a SafetyStockModelStatDemand instance."""
    return SafetyStockModelStatDemand()


def create_safety_stock_model_stat_lead_time() -> SafetyStockModelStatLeadTime:
    """Factory function to create a SafetyStockModelStatLeadTime instance."""
    return SafetyStockModelStatLeadTime()


def create_fixed_safety_stock_model() -> FixedSafetyStockModel:
    """Factory function to create a FixedSafetyStockModel instance."""
    return FixedSafetyStockModel()