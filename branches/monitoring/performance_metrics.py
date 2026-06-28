"""
Performance Metrics Module for Inventory Monitoring
Calculates various KPIs and metrics for inventory performance evaluation.
"""

import logging
import math
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
from collections import defaultdict

# Import from other branches
try:
    from ..execution.processor import ExecutionResult
    from ..optimization.processor import OptimizationResult
    from ..classification.classifier import ClassificationResult
    from ..forecasting.engine import ForecastResult
except ImportError:
    # For development/testing purposes
    ExecutionResult = None
    OptimizationResult = None
    ClassificationResult = None
    ForecastResult = None

logger = logging.getLogger(__name__)


class PerformanceMetrics:
    """
    Calculates key performance indicators for inventory operations.
    Provides methods for calculating various inventory-related metrics.
    """

    @staticmethod
    def calculate_inventory_turnover(cogs: float, average_inventory: float) -> float:
        """
        Calculate inventory turnover ratio.

        Args:
            cogs: Cost of goods sold
            average_inventory: Average inventory value

        Returns:
            Inventory turnover ratio
        """
        if average_inventory == 0:
            return 0.0
        return cogs / average_inventory

    @staticmethod
    def calculate_days_of_inventory(inventory_turnover: float) -> float:
        """
        Calculate days of inventory on hand.

        Args:
            inventory_turnover: Inventory turnover ratio

        Returns:
            Days of inventory
        """
        if inventory_turnover == 0:
            return float('inf')
        return 365 / inventory_turnover

    @staticmethod
    def calculate_fill_rate(total_demand: float, fulfilled_demand: float) -> float:
        """
        Calculate fill rate (percentage of demand met from stock).

        Args:
            total_demand: Total demand
            fulfilled_demand: Demand fulfilled from stock

        Returns:
            Fill rate percentage
        """
        if total_demand == 0:
            return 100.0
        return (fulfilled_demand / total_demand) * 100

    @staticmethod
    def calculate_stockout_frequency(stockout_periods: int, total_periods: int) -> float:
        """
        Calculate stockout frequency.

        Args:
            stockout_periods: Number of periods with stockouts
            total_periods: Total number of periods

        Returns:
            Stockout frequency percentage
        """
        if total_periods == 0:
            return 0.0
        return (stockout_periods / total_periods) * 100

    @staticmethod
    def calculate_order_accuracy(correct_orders: int, total_orders: int) -> float:
        """
        Calculate order accuracy percentage.

        Args:
            correct_orders: Number of correctly fulfilled orders
            total_orders: Total number of orders

        Returns:
            Order accuracy percentage
        """
        if total_orders == 0:
            return 100.0
        return (correct_orders / total_orders) * 100

    @staticmethod
    def calculate_lead_time_variance(actual_lead_times: List[float],
                                   promised_lead_times: List[float]) -> float:
        """
        Calculate lead time variance.

        Args:
            actual_lead_times: List of actual lead times
            promised_lead_times: List of promised lead times

        Returns:
            Lead time variance percentage
        """
        if not actual_lead_times or not promised_lead_times or len(actual_lead_times) != len(promised_lead_times):
            return 0.0

        variances = []
        for actual, promised in zip(actual_lead_times, promised_lead_times):
            if promised > 0:
                variance = abs(actual - promised) / promised
                variances.append(variance)

        if not variances:
            return 0.0
        return (sum(variances) / len(variances)) * 100

    @staticmethod
    def calculate_perfect_order_percentage(defect_free_orders: int, total_orders: int) -> float:
        """
        Calculate perfect order percentage (on-time, complete, damage-free, documentation accurate).

        Args:
            defect_free_orders: Number of perfect orders
            total_orders: Total number of orders

        Returns:
            Perfect order percentage
        """
        if total_orders == 0:
            return 100.0
        return (defect_free_orders / total_orders) * 100

    @staticmethod
    def calculate_gmroi(gross_margin: float, average_inventory_cost: float) -> float:
        """
        Calculate Gross Margin Return on Investment.

        Args:
            gross_margin: Gross margin dollars
            average_inventory_cost: Average inventory cost

        Returns:
            GMROI ratio
        """
        if average_inventory_cost == 0:
            return 0.0
        return gross_margin / average_inventory_cost

    @staticmethod
    def calculate_carrying_cost_percentage(carrying_cost: float, average_inventory_value: float) -> float:
        """
        Calculate carrying cost as percentage of inventory value.

        Args:
            carrying_cost: Total carrying cost
            average_inventory_value: Average inventory value

        Returns:
            Carrying cost percentage
        """
        if average_inventory_value == 0:
            return 0.0
        return (carrying_cost / average_inventory_value) * 100

    @staticmethod
    def calculate_stockout_cost(stockout_incidents: int, avg_cost_per_stockout: float) -> float:
        """
        Calculate total stockout cost.

        Args:
            stockout_incidents: Number of stockout incidents
            avg_cost_per_stockout: Average cost per stockout incident

        Returns:
            Total stockout cost
        """
        return stockout_incidents * avg_cost_per_stockout

    @staticmethod
    def calculate_forecast_accuracy(actual_values: List[float],
                                  forecast_values: List[float]) -> Dict[str, float]:
        """
        Calculate forecast accuracy metrics.

        Args:
            actual_values: List of actual demand values
            forecast_values: List of forecasted demand values

        Returns:
            Dictionary of forecast accuracy metrics
        """
        if not actual_values or not forecast_values or len(actual_values) != len(forecast_values):
            return {
                'mape': 0.0,
                'mae': 0.0,
                'rmse': 0.0,
                'bias': 0.0
            }

        errors = []
        percentage_errors = []
        squared_errors = []

        for actual, forecast in zip(actual_values, forecast_values):
            if actual != 0:  # Avoid division by zero
                error = actual - forecast
                percentage_error = (error / actual) * 100
                errors.append(error)
                percentage_errors.append(abs(percentage_error))
                squared_errors.append(error ** 2)

        if not errors:
            return {
                'mape': 0.0,
                'mae': 0.0,
                'rmse': 0.0,
                'bias': 0.0
            }

        mae = sum(abs(e) for e in errors) / len(errors)
        mape = sum(percentage_errors) / len(percentage_errors)
        rmse = math.sqrt(sum(squared_errors) / len(squared_errors))
        bias = sum(errors) / len(errors)

        return {
            'mape': mape,
            'mae': mae,
            'rmse': rmse,
            'bias': bias
        }

    @staticmethod
    def calculate_abc_classification(items: List[Tuple[str, float]]) -> Dict[str, List[str]]:
        """
        Perform ABC classification based on annual consumption value.

        Args:
            items: List of tuples (item_id, annual_consumption_value)

        Returns:
            Dictionary with A, B, C classified items
        """
        if not items:
            return {'A': [], 'B': [], 'C': []}

        # Sort by annual consumption value (descending)
        sorted_items = sorted(items, key=lambda x: x[1], reverse=True)

        # Calculate cumulative percentage
        total_value = sum(value for _, value in items)
        cumulative_percentage = 0

        classified = {'A': [], 'B': [], 'C': []}

        for item_id, value in sorted_items:
            cumulative_percentage += (value / total_value) * 100

            if cumulative_percentage <= 80:
                classified['A'].append(item_id)
            elif cumulative_percentage <= 95:
                classified['B'].append(item_id)
            else:
                classified['C'].append(item_id)

        return classified

    @staticmethod
    def calculate_xyz_classification(items: List[Tuple[str, float]]) -> Dict[str, List[str]]:
        """
        Perform XYZ classification based on demand variability (Coefficient of Variation).

        Args:
            items: List of tuples (item_id, cv_value) where cv is coefficient of variation

        Returns:
            Dictionary with X, Y, Z classified items
        """
        if not items:
            return {'X': [], 'Y': [], 'Z': []}

        # Sort by CV (ascending - lower variability first)
        sorted_items = sorted(items, key=lambda x: x[1])

        # Calculate cumulative percentage
        total_items = len(items)
        classified = {'X': [], 'Y': [], 'Z': []}

        for i, (item_id, cv) in enumerate(sorted_items):
            cumulative_percentage = (i + 1) / total_items * 100

            if cumulative_percentage <= 40:
                classified['X'].append(item_id)
            elif cumulative_percentage <= 80:
                classified['Y'].append(item_id)
            else:
                classified['Z'].append(item_id)

        return classified

    @staticmethod
    def calculate_fsn_classification(items: List[Tuple[str, int]]) -> Dict[str, List[str]]:
        """
        Perform FSN classification based on transaction frequency/movement.

        Args:
            items: List of tuples (item_id, transaction_frequency)

        Returns:
            Dictionary with F, S, N classified items
        """
        if not items:
            return {'F': [], 'S': [], 'N': []}

        # Sort by transaction frequency (descending)
        sorted_items = sorted(items, key=lambda x: x[1], reverse=True)

        # Calculate cumulative percentage
        total_items = len(items)
        classified = {'F': [], 'S': [], 'N': []}

        for i, (item_id, frequency) in enumerate(sorted_items):
            cumulative_percentage = (i + 1) / total_items * 100

            if cumulative_percentage <= 80:
                classified['F'].append(item_id)
            elif cumulative_percentage <= 90:
                classified['S'].append(item_id)
            else:
                classified['N'].append(item_id)

        return classified

    @staticmethod
    def calculate_service_level(achieved_service_level: float, target_service_level: float) -> float:
        """
        Calculate service level achievement percentage.

        Args:
            achieved_service_level: Actually achieved service level
            target_service_level: Target service level

        Returns:
            Service level achievement percentage
        """
        if target_service_level == 0:
            return 0.0
        return min(100.0, (achieved_service_level / target_service_level) * 100)

    @staticmethod
    def calculate_obsolescence_risk(inventory_age_days: float,
                                  max_acceptable_age: float,
                                  turnover_rate: float) -> float:
        """
        Calculate obsolescence risk percentage.

        Args:
            inventory_age_days: Average age of inventory in days
            max_acceptable_age: Maximum acceptable inventory age
            turnover_rate: Inventory turnover rate

        Returns:
            Obsolescence risk percentage (0-100)
        """
        if max_acceptable_age == 0:
            return 0.0

        # Risk increases with age and decreases with turnover
        age_risk = min(100.0, (inventory_age_days / max_acceptable_age) * 100)
        turnover_factor = max(0.1, 1.0 / (turnover_rate + 0.1))  # Lower turnover = higher risk

        # Combined risk (simplified model)
        risk = age_risk * (turnover_factor / 2.0)  # Normalize
        return min(100.0, risk)

    @staticmethod
    def calculate_economic_order_quantity(demand_rate: float,
                                        ordering_cost: float,
                                        holding_cost_rate: float,
                                        unit_cost: float) -> float:
        """
        Calculate Economic Order Quantity.

        Args:
            demand_rate: Annual demand rate
            ordering_cost: Cost per order
            holding_cost_rate: Holding cost rate (as decimal)
            unit_cost: Cost per unit

        Returns:
            EOQ value
        """
        if holding_cost_rate * unit_cost == 0:
            return 0.0
        return math.sqrt((2 * demand_rate * ordering_cost) / (holding_cost_rate * unit_cost))

    @staticmethod
    def calculate_reorder_point(demand_rate_per_period: float,
                              lead_time_periods: float,
                              safety_stock: float) -> float:
        """
        Calculate reorder point.

        Args:
            demand_rate_per_period: Demand rate per time period
            lead_time_periods: Lead time in same time periods
            safety_stock: Safety stock quantity

        Returns:
            Reorder point
        """
        return (demand_rate_per_period * lead_time_periods) + safety_stock

    @staticmethod
    def calculate_safety_stock_normal(demand_std_dev: float,
                                    lead_time_std_dev: float,
                                    avg_demand: float,
                                    avg_lead_time: float,
                                    service_factor: float) -> float:
        """
        Calculate safety stock using normal distribution model.

        Args:
            demand_std_dev: Standard deviation of demand
            lead_time_std_dev: Standard deviation of lead time
            avg_demand: Average demand rate
            avg_lead_time: Average lead time
            service_factor: Z-score for desired service level

        Returns:
            Safety stock quantity
        """
        if avg_lead_time <= 0:
            return 0.0

        # Safety stock = Z * sqrt((LT * σ demand²) + (avg demand² * σ LT²))
        term1 = avg_lead_time * (demand_std_dev ** 2)
        term2 = (avg_demand ** 2) * (lead_time_std_dev ** 2)
        safety_stock = service_factor * math.sqrt(term1 + term2)
        return max(0.0, safety_stock)

    @staticmethod
    def calculate_investment_turnover(sales: float, average_inventory_investment: float) -> float:
        """
        Calculate investment turnover ratio.

        Args:
            sales: Net sales
            average_inventory_investment: Average inventory investment

        Returns:
            Investment turnover ratio
        """
        if average_inventory_investment == 0:
            return 0.0
        return sales / average_inventory_investment

    @staticmethod
    def calculate_gross_margin_return_on_investment(gross_margin: float,
                                                  average_inventory_at_cost: float) -> float:
        """
        Calculate Gross Margin Return on Investment (alternative calculation).

        Args:
            gross_margin: Gross margin in dollars
            average_inventory_at_cost: Average inventory at cost

        Returns:
            GMROI ratio
        """
        if average_inventory_at_cost == 0:
            return 0.0
        return gross_margin / average_inventory_at_cost


# Utility functions for batch processing
def calculate_kpis_for_item_set(execution_results: List[ExecutionResult]) -> Dict[str, float]:
    """
    Calculate KPIs for a set of execution results.

    Args:
        execution_results: List of execution results

    Returns:
        Dictionary of aggregated KPIs
    """
    if not execution_results:
        return {}

    pm = PerformanceMetrics()

    # Aggregate data for KPI calculation
    total_demand = sum(getattr(r, 'total_demand', 0) for r in execution_results)
    fulfilled_demand = sum(getattr(r, 'fulfilled_demand', 0) for r in execution_results)
    total_orders = len([r for r in execution_results if getattr(r, 'order_placed', False)])
    correct_orders = len([r for r in execution_results if getattr(r, 'order_correct', False)])
    stockout_periods = sum(1 for r in execution_results if getattr(r, 'had_stockout', False))

    # Calculate costs (simplified)
    total_cogs = sum(getattr(r, 'cogs', 0) for r in execution_results)
    total_inventory_value = sum(getattr(r, 'inventory_value', 0) for r in execution_results)
    avg_inventory_value = total_inventory_value / len(execution_results) if execution_results else 0

    kpis = {}

    # Fill rate
    kpis['fill_rate'] = pm.calculate_fill_rate(total_demand, fulfilled_demand)

    # Order accuracy
    kpis['order_accuracy'] = pm.calculate_order_accuracy(correct_orders, total_orders)

    # Inventory turnover
    kpis['inventory_turnover'] = pm.calculate_inventory_turnover(total_cogs, avg_inventory_value)

    # Days of inventory
    kpis['days_of_inventory'] = pm.calculate_days_of_inventory(kpis['inventory_turnover'])

    # Stockout frequency
    kpis['stockout_frequency'] = pm.calculate_stockout_frequency(stockout_periods, len(execution_results))

    # GMROI (simplified)
    gross_margin = total_cogs * 0.3  # Assuming 30% gross margin for simplification
    kpis['gmroi'] = pm.calculate_gmroi(gross_margin, avg_inventory_value)

    return kpis


# Export classes and functions
__all__ = [
    'PerformanceMetrics',
    'calculate_kpis_for_item_set'
]