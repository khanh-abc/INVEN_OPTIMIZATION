"""
Inventory Optimization Models
Implements key inventory optimization techniques from the branches and trees framework.
"""

import math
import numpy as np
import pandas as pd
from typing import List, Dict, Tuple, Union, Optional
from dataclasses import dataclass
from enum import Enum


class ItemClassification(Enum):
    """ABC Analysis classifications"""
    A = "A"  # High value items
    B = "B"  # Medium value items
    C = "C"  # Low value items


class XYZClassification(Enum):
    """XYZ Analysis classifications based on demand variability"""
    X = "X"  # Low variability
    Y = "Y"  # Medium variability
    Z = "Z"  # High variability


class FSNClassification(Enum):
    """FSN Analysis classifications based on movement"""
    F = "F"  # Fast moving
    S = "S"  # Slow moving
    N = "N"  # Non-moving


@dataclass
class InventoryItem:
    """Represents an inventory item with basic attributes"""
    item_id: str
    description: str
    annual_demand: float  # Units per year
    unit_cost: float      # Cost per unit
    ordering_cost: float  # Cost per order
    holding_cost_rate: float  # Holding cost as fraction of unit cost per year
    lead_time: float      # Lead time in days
    lead_time_std: float = 0.0  # Standard deviation of lead time
    demand_std: float = 0.0     # Standard deviation of demand (daily)
    service_level: float = 0.95 # Desired service level (probability of no stockout)

    def __post_init__(self):
        """Calculate derived values"""
        self.annual_holding_cost = self.unit_cost * self.holding_cost_rate


class EOQModel:
    """Economic Order Quantity Model"""

    @staticmethod
    def calculate_eoq(item: InventoryItem) -> float:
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

    @staticmethod
    def calculate_total_annual_cost(item: InventoryItem, order_quantity: float) -> float:
        """
        Calculate total annual inventory cost

        Formula: TC = (D/Q)*S + (Q/2)*H
        """
        ordering_cost = (item.annual_demand / order_quantity) * item.ordering_cost
        holding_cost = (order_quantity / 2) * item.annual_holding_cost
        return ordering_cost + holding_cost

    @staticmethod
    def calculate_number_of_orders(item: InventoryItem, order_quantity: float) -> float:
        """Calculate number of orders per year"""
        return item.annual_demand / order_quantity

    @staticmethod
    def calculate_time_between_orders(item: InventoryItem, order_quantity: float, days_per_year: float = 365) -> float:
        """Calculate time between orders in days"""
        eoq = EOQModel.calculate_eoq(item)
        if order_quantity <= 0:
            return float('inf')
        return (order_quantity / item.annual_demand) * days_per_year


class SafetyStockModel:
    """Safety Stock Calculation Models"""

    @staticmethod
    def calculate_safety_stock_service_level(
        item: InventoryItem,
        service_level: Optional[float] = None
    ) -> float:
        """
        Calculate safety stock using service level approach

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

    @staticmethod
    def calculate_safety_stock_fixed_period(
        item: InventoryItem,
        review_period: float,  # Review period in days
        service_level: Optional[float] = None
    ) -> float:
        """
        Calculate safety stock for periodic review system

        Formula: SS = Z * σd * sqrt(LT + R)
        where R = review period
        """
        if service_level is None:
            service_level = item.service_level

        z_scores = {0.90: 1.28, 0.95: 1.65, 0.99: 2.33}
        z = z_scores.get(service_level, 1.65)

        daily_demand = item.annual_demand / 365
        safety_stock = z * item.demand_std * math.sqrt(item.lead_time + review_period)

        return max(safety_stock, 0)


class ReorderPointModel:
    """Reorder Point Calculation Models"""

    @staticmethod
    def calculate_rop_basic(item: InventoryItem, safety_stock: float) -> float:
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

    @staticmethod
    def calculate_rop_with_var_demand(item: InventoryItem, safety_stock: float) -> float:
        """
        Calculate reorder point considering demand variability
        Same as basic but safety stock already includes variability
        """
        return ReorderPointModel.calculate_rop_basic(item, safety_stock)

    @staticmethod
    def calculate_rop_with_var_lead_time(item: InventoryItem, safety_stock: float) -> float:
        """
        Calculate reorder point considering lead time variability
        """
        return ReorderPointModel.calculate_rop_basic(item, safety_stock)


class ABCAnalysis:
    """ABC Analysis for Inventory Classification"""

    @staticmethod
    def classify_items(items: List[InventoryItem]) -> Dict[str, ItemClassification]:
        """
        Classify items using ABC analysis based on annual consumption value

        Returns dictionary mapping item_id to classification
        """
        # Calculate annual consumption value for each item
        item_values = []
        for item in items:
            annual_consumption_value = item.annual_demand * item.unit_cost
            item_values.append((item.item_id, annual_consumption_value, item))

        # Sort by annual consumption value (descending)
        item_values.sort(key=lambda x: x[1], reverse=True)

        # Calculate total value
        total_value = sum(value for _, value, _ in item_values)

        # Classify items
        classifications = {}
        cumulative_value = 0

        for item_id, value, item in item_values:
            cumulative_value += value
            cumulative_percentage = cumulative_value / total_value if total_value > 0 else 0

            if cumulative_percentage <= 0.80:  # Top 80% of value
                classifications[item_id] = ItemClassification.A
            elif cumulative_percentage <= 0.95:  # Next 15%
                classifications[item_id] = ItemClassification.B
            else:  # Remaining 5%
                classifications[item_id] = ItemClassification.C

        return classifications

    @staticmethod
    def get_abc_summary(items: List[InventoryItem]) -> Dict:
        """Get summary statistics of ABC analysis"""
        classifications = ABCAnalysis.classify_items(items)

        # Group items by classification
        a_items = [item for item in items if classifications[item.item_id] == ItemClassification.A]
        b_items = [item for item in items if classifications[item.item_id] == ItemClassification.B]
        c_items = [item for item in items if classifications[item.item_id] == ItemClassification.C]

        # Calculate statistics
        total_items = len(items)
        total_value = sum(item.annual_demand * item.unit_cost for item in items)

        summary = {
            'total_items': total_items,
            'total_annual_value': total_value,
            'A': {
                'count': len(a_items),
                'percentage_of_items': len(a_items) / total_items * 100 if total_items > 0 else 0,
                'annual_value': sum(item.annual_demand * item.unit_cost for item in a_items),
                'percentage_of_value': sum(item.annual_demand * item.unit_cost for item in a_items) / total_value * 100 if total_value > 0 else 0
            },
            'B': {
                'count': len(b_items),
                'percentage_of_items': len(b_items) / total_items * 100 if total_items > 0 else 0,
                'annual_value': sum(item.annual_demand * item.unit_cost for item in b_items),
                'percentage_of_value': sum(item.annual_demand * item.unit_cost for item in b_items) / total_value * 100 if total_value > 0 else 0
            },
            'C': {
                'count': len(c_items),
                'percentage_of_items': len(c_items) / total_items * 100 if total_items > 0 else 0,
                'annual_value': sum(item.annual_demand * item.unit_cost for item in c_items),
                'percentage_of_value': sum(item.annual_demand * item.unit_cost for item in c_items) / total_value * 100 if total_value > 0 else 0
            }
        }

        return summary


class ForecastingModels:
    """Enhanced forecasting models for demand prediction"""

    @staticmethod
    def moving_average(data: List[float], window: int) -> List[float]:
        """
        Calculate moving average forecast

        Args:
            data: Historical demand data
            window: Number of periods to average

        Returns:
            List of forecasted values (same length as input, with NaN for insufficient data)
        """
        if window <= 0:
            raise ValueError("Window size must be positive")

        forecasts = [float('nan')] * len(data)

        for i in range(window - 1, len(data)):
            forecasts[i] = np.mean(data[i - window + 1:i + 1])

        return forecasts

    @staticmethod
    def exponential_smoothing(data: List[float], alpha: float) -> List[float]:
        """
        Calculate exponential smoothing forecast

        Formula: Ft+1 = α * Dt + (1-α) * Ft

        Args:
            data: Historical demand data
            alpha: Smoothing constant (0 < α ≤ 1)

        Returns:
            List of forecasted values
        """
        if not 0 < alpha <= 1:
            raise ValueError("Alpha must be between 0 and 1")

        if len(data) == 0:
            return []

        forecasts = [float('nan')] * len(data)
        forecasts[0] = data[0]  # First forecast equals first actual

        for i in range(1, len(data)):
            forecasts[i] = alpha * data[i-1] + (1 - alpha) * forecasts[i-1]

        return forecasts

    @staticmethod
    def weighted_moving_average(data: List[float], weights: List[float]) -> List[float]:
        """
        Calculate weighted moving average forecast

        Args:
            data: Historical demand data
            weights: Weights for each period (most recent first)

        Returns:
            List of forecasted values
        """
        if len(weights) == 0:
            raise ValueError("Weights list cannot be empty")

        window = len(weights)
        # Normalize weights to sum to 1
        total_weight = sum(weights)
        normalized_weights = [w / total_weight for w in weights]

        forecasts = [float('nan')] * len(data)

        for i in range(window - 1, len(data)):
            weighted_sum = 0
            for j in range(window):
                weighted_sum += data[i - j] * normalized_weights[j]
            forecasts[i] = weighted_sum

        return forecasts

    @staticmethod
    def linear_trend_forecast(data: List[float]) -> List[float]:
        """
        Calculate linear trend forecast using least squares regression

        Args:
            data: Historical demand data

        Returns:
            List of forecasted values (same length as input)
        """
        if len(data) < 2:
            return [float('nan')] * len(data)

        n = len(data)
        x = np.arange(n)
        y = np.array(data)

        # Calculate linear regression coefficients
        # y = mx + b
        # m = (n*Σxy - Σx*Σy) / (n*Σx² - (Σx)²)
        # b = (Σy - m*Σx) / n

        sum_x = np.sum(x)
        sum_y = np.sum(y)
        sum_xy = np.sum(x * y)
        sum_x2 = np.sum(x * x)

        m = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x * sum_x)
        b = (sum_y - m * sum_x) / n

        # Generate forecasts
        forecasts = m * x + b

        return forecasts.tolist()

    @staticmethod
    def simple_exponential_smoothing_with_trend(data: List[float],
                                              alpha: float = 0.3,
                                              beta: float = 0.1) -> List[float]:
        """
        Calculate exponential smoothing with trend (Holt's method)

        Args:
            data: Historical demand data
            alpha: Level smoothing constant (0 < α ≤ 1)
            beta: Trend smoothing constant (0 < β ≤ 1)

        Returns:
            List of forecasted values (same length as input)
        """
        if not 0 < alpha <= 1 or not 0 < beta <= 1:
            raise ValueError("Alpha and beta must be between 0 and 1")

        if len(data) == 0:
            return []
        if len(data) == 1:
            return [data[0], float('nan')]  # Need at least 2 points for trend

        # Initialize level and trend
        level = [float('nan')] * len(data)
        trend = [float('nan')] * len(data)
        forecasts = [float('nan')] * len(data)

        # Initial values
        level[0] = data[0]
        trend[0] = data[1] - data[0] if len(data) > 1 else 0

        for i in range(1, len(data)):
            # Update level
            level[i] = alpha * data[i] + (1 - alpha) * (level[i-1] + trend[i-1])
            # Update trend
            trend[i] = beta * (level[i] - level[i-1]) + (1 - beta) * trend[i-1]
            # Forecast for next period
            if i < len(data) - 1:
                forecasts[i+1] = level[i] + trend[i]

        # Set one-step-ahead forecasts
        for i in range(1, len(data)):
            forecasts[i] = level[i-1] + trend[i-1]

        return forecasts

    @staticmethod
    def arima_like_forecast(data: List[float],
                           p: int = 1,
                           d: int = 1,
                           q: int = 1) -> List[float]:
        """
        Simplified ARIMA-like forecast (autoregressive integrated moving average)
        This is a basic implementation for demonstration purposes

        Args:
            data: Historical demand data
            p: Autoregressive order
            d: Degree of differencing
            q: Moving average order

        Returns:
            List of forecasted values (same length as input)
        """
        if len(data) < max(p, q) + d:
            return [float('nan')] * len(data)

        # Difference the data if needed
        diff_data = np.array(data, dtype=float)
        for _ in range(d):
            if len(diff_data) > 1:
                diff_data = np.diff(diff_data)
            else:
                break

        if len(diff_data) < p + q:
            # Not enough data after differencing
            return [float('nan')] * len(data)

        # Simple AR(p) model: Yt = c + φ1*Yt-1 + ... + φp*Yt-p + εt
        # Simple MA(q) model: Yt = μ + εt + θ1*εt-1 + ... + θq*εt-q
        # We'll use a very simplified version

        forecasts = [float('nan')] * len(data)

        # For simplicity, use a naive approach: predict last value for AR(1)
        if p >= 1 and len(data) > 0:
            last_value = data[-1]
            for i in range(len(data)):
                if i >= len(data) - 1:  # We can only forecast one step ahead properly with this simple model
                    break
                forecasts[i+1] = last_value

        return forecasts

    @staticmethod
    def seasonal_decompose_forecast(data: List[float],
                                   period: int,
                                   model: str = 'additive') -> List[float]:
        """
        Simple seasonal decomposition forecast

        Args:
            data: Historical demand data
            period: Length of seasonal period
            model: Type of decomposition ('additive' or 'multiplicative')

        Returns:
            List of forecasted values (same length as input)
        """
        if len(data) < 2 * period:
            return [float('nan')] * len(data)

        if model not in ['additive', 'multiplicative']:
            raise ValueError("Model must be 'additive' or 'multiplicative'")

        # Calculate trend using moving average
        trend = ForecastingModels.moving_average(data, period)

        # Detrend the data
        if model == 'additive':
            detrended = [data[i] - trend[i] if not np.isnan(trend[i]) else float('nan')
                        for i in range(len(data))]
        else:  # multiplicative
            detrended = [data[i] / trend[i] if not np.isnan(trend[i]) and trend[i] != 0 else float('nan')
                        for i in range(len(data))]

        # Calculate seasonal indices
        seasonal_sums = [0.0] * period
        seasonal_counts = [0] * period

        for i in range(len(data)):
            if not np.isnan(detrended[i]):
                seasonal_index = i % period
                seasonal_sums[seasonal_index] += detrended[i]
                seasonal_counts[seasonal_index] += 1

        seasonal_indices = []
        for i in range(period):
            if seasonal_counts[i] > 0:
                seasonal_indices.append(seasonal_sums[i] / seasonal_counts[i])
            else:
                seasonal_indices.append(0.0 if model == 'additive' else 1.0)

        # Adjust seasonal indices to sum to zero (additive) or mean to 1 (multiplicative)
        if model == 'additive':
            seasonal_mean = np.mean(seasonal_indices)
            seasonal_indices = [s - seasonal_mean for s in seasonal_indices]
        else:
            seasonal_mean = np.mean(seasonal_indices)
            if seasonal_mean != 0:
                seasonal_indices = [s / seasonal_mean for s in seasonal_indices]

        # Generate forecasts
        forecasts = [float('nan')] * len(data)
        for i in range(len(data)):
            if not np.isnan(trend[i]):
                seasonal_index = i % period
                seasonal_component = seasonal_indices[seasonal_index]
                if model == 'additive':
                    forecasts[i] = trend[i] + seasonal_component
                else:
                    forecasts[i] = trend[i] * seasonal_component

        return forecasts


def calculate_economic_order_quantity(
    annual_demand: float,
    ordering_cost: float,
    unit_cost: float,
    holding_cost_rate: float
) -> Dict[str, float]:
    """
    Convenience function to calculate EOQ and related metrics

    Returns:
        Dictionary with EOQ, number of orders, time between orders, and costs
    """
    item = InventoryItem(
        item_id="TEMP",
        description="Temporary item for calculation",
        annual_demand=annual_demand,
        unit_cost=unit_cost,
        ordering_cost=ordering_cost,
        holding_cost_rate=holding_cost_rate,
        lead_time=0  # Not needed for EOQ calculation
    )

    eoq = EOQModel.calculate_eoq(item)
    total_cost = EOQModel.calculate_total_annual_cost(item, eoq)
    num_orders = EOQModel.calculate_number_of_orders(item, eoq)
    time_between = EOQModel.calculate_time_between_orders(item, eoq)

    return {
        'eoq': eoq,
        'total_annual_cost': total_cost,
        'number_of_orders_per_year': num_orders,
        'time_between_orders_days': time_between,
        'ordering_cost_component': (annual_demand / eoq) * ordering_cost,
        'holding_cost_component': (eoq / 2) * (unit_cost * holding_cost_rate)
    }


def calculate_reorder_point_with_safety_stock(
    annual_demand: float,
    lead_time_days: float,
    unit_cost: float,
    holding_cost_rate: float,
    ordering_cost: float,
    demand_std_daily: float = 0,
    lead_time_std: float = 0,
    service_level: float = 0.95
) -> Dict[str, float]:
    """
    Convenience function to calculate reorder point with safety stock

    Returns:
        Dictionary with safety stock, reorder point, and EOQ
    """
    item = InventoryItem(
        item_id="TEMP",
        description="Temporary item for calculation",
        annual_demand=annual_demand,
        unit_cost=unit_cost,
        ordering_cost=ordering_cost,
        holding_cost_rate=holding_cost_rate,
        lead_time=lead_time_days,
        demand_std=demand_std_daily,
        lead_time_std=lead_time_std,
        service_level=service_level
    )

    # Calculate EOQ for order quantity
    eoq = EOQModel.calculate_eoq(item)

    # Calculate safety stock
    safety_stock = SafetyStockModel.calculate_safety_stock_service_level(item)

    # Calculate reorder point
    reorder_point = ReorderPointModel.calculate_rop_basic(item, safety_stock)

    return {
        'eoq': eoq,
        'safety_stock': safety_stock,
        'reorder_point': reorder_point,
        'daily_demand': annual_demand / 365,
        'lead_time_demand': (annual_demand / 365) * lead_time_days
    }


# Example usage and testing functions
def demo_eoq_model():
    """Demonstrate EOQ model with example data"""
    print("=== EOQ Model Demo ===")

    # Example: Retailer selling a product
    result = calculate_economic_order_quantity(
        annual_demand=10000,      # 10,000 units per year
        ordering_cost=50,         # $50 per order
        unit_cost=10,             # $10 per unit
        holding_cost_rate=0.2     # 20% of unit cost per year
    )

    print(f"Annual Demand: {10000:,} units")
    print(f"Unit Cost: ${10}")
    print(f"Ordering Cost: ${50} per order")
    print(f"Holding Cost Rate: {20}%")
    print()
    print(f"Economic Order Quantity (EOQ): {result['eoq']:.0f} units")
    print(f"Number of Orders per Year: {result['number_of_orders_per_year']:.1f}")
    print(f"Time Between Orders: {result['time_between_orders_days']:.0f} days")
    print(f"Total Annual Cost: ${result['total_annual_cost']:.2f}")
    print(f"  - Ordering Cost: ${result['ordering_cost_component']:.2f}")
    print(f"  - Holding Cost: ${result['holding_cost_component']:.2f}")
    print()


def demo_reorder_point_model():
    """Demonstrate reorder point with safety stock"""
    print("=== Reorder Point with Safety Stock Demo ===")

    result = calculate_reorder_point_with_safety_stock(
        annual_demand=5000,       # 5,000 units per year
        lead_time_days=10,        # 10 days lead time
        unit_cost=25,             # $25 per unit
        holding_cost_rate=0.25,   # 25% holding cost
        ordering_cost=75,         # $75 per order
        demand_std_daily=5,       # 5 units daily std dev
        lead_time_std=1.5,        # 1.5 days lead time std dev
        service_level=0.95        # 95% service level
    )

    print(f"Annual Demand: {5000:,} units")
    print(f"Daily Demand: {result['daily_demand']:.1f} units")
    print(f"Lead Time: {10} days")
    print(f"Lead Time Demand: {result['lead_time_demand']:.0f} units")
    print(f"Demand Std Dev (daily): {5} units")
    print(f"Lead Time Std Dev: {1.5} days")
    print(f"Service Level: {95}%")
    print()
    print(f"Economic Order Quantity (EOQ): {result['eoq']:.0f} units")
    print(f"Safety Stock: {result['safety_stock']:.0f} units")
    print(f"Reorder Point: {result['reorder_point']:.0f} units")
    print()


def demo_abc_analysis():
    """Demonstrate ABC analysis"""
    print("=== ABC Analysis Demo ===")

    # Create sample items with different values
    items = [
        InventoryItem("ITEM001", "High-value electronics", 500, 100.0, 25.0, 0.2, 5),
        InventoryItem("ITEM002", "Medium-value components", 1200, 25.0, 20.0, 0.2, 7),
        InventoryItem("ITEM003", "Low-value consumables", 5000, 2.0, 15.0, 0.2, 3),
        InventoryItem("ITEM004", "Another high-value item", 300, 150.0, 30.0, 0.2, 10),
        InventoryItem("ITEM005", "Fast-moving low-cost item", 8000, 1.5, 10.0, 0.2, 2),
    ]

    abc_summary = ABCAnalysis.get_abc_summary(items)

    print("Item Details:")
    for item in items:
        annual_value = item.annual_demand * item.unit_cost
        print(f"  {item.item_id}: {item.description}")
        print(f"    Demand: {item.annual_demand:,} units/yr, Unit Cost: ${item.unit_cost:.2f}")
        print(f"    Annual Value: ${annual_value:,.2f}")
        print()

    print("ABC Analysis Results:")
    print(f"Total Items: {abc_summary['total_items']}")
    print(f"Total Annual Value: ${abc_summary['total_annual_value']:,.2f}")
    print()

    for category in ['A', 'B', 'C']:
        cat = abc_summary[category]
        print(f"Category {category}:")
        print(f"  Items: {cat['count']} ({cat['percentage_of_items']:.1f}% of total)")
        print(f"  Value: ${cat['annual_value']:,.2f} ({cat['percentage_of_value']:.1f}% of total)")
        print()


def demo_forecasting():
    """Demonstrate forecasting models"""
    print("=== Forecasting Models Demo ===")

    # Simulate monthly demand data with trend and seasonality
    np.random.seed(42)  # For reproducible results
    base_demand = 100
    trend = np.linspace(0, 20, 24)  # Upward trend over 24 months
    seasonality = 10 * np.sin(np.arange(24) * np.pi / 6)  # Yearly seasonality
    noise = np.random.normal(0, 5, 24)  # Random noise
    demand_data = (base_demand + trend + seasonality + noise).tolist()

    print("Historical Demand (last 24 months):")
    for i, demand in enumerate(demand_data[-6:], start=len(demand_data)-5):  # Show last 6
        print(f"  Month {i+1}: {demand:.1f} units")
    print()

    # Moving average (3-month)
    ma_forecast = ForecastingModels.moving_average(demand_data, 3)
    print(f"3-Month Moving Average Forecast for next month: {ma_forecast[-1]:.1f} units")

    # Exponential smoothing (α=0.3)
    es_forecast = ForecastingModels.exponential_smoothing(demand_data, 0.3)
    print(f"Exponential Smoothing (α=0.3) Forecast for next month: {es_forecast[-1]:.1f} units")

    # Weighted moving average (weights: 0.5, 0.3, 0.2 for most recent to oldest)
    wma_forecast = ForecastingModels.weighted_moving_average(demand_data, [0.5, 0.3, 0.2])
    print(f"Weighted Moving Average (0.5,0.3,0.2) Forecast for next month: {wma_forecast[-1]:.1f} units")

    # Linear trend forecast
    linear_forecast = ForecastingModels.linear_trend_forecast(demand_data)
    print(f"Linear Trend Forecast for next month: {linear_forecast[-1]:.1f} units")

    # Exponential smoothing with trend (Holt's method)
    holt_forecast = ForecastingModels.simple_exponential_smoothing_with_trend(demand_data, 0.3, 0.1)
    print(f"Holt's Linear Trend Forecast for next month: {holt_forecast[-1]:.1f} units")

    # Simple seasonal decomposition
    try:
        seasonal_forecast = ForecastingModels.seasonal_decompose_forecast(demand_data, period=12, model='additive')
        print(f"Seasonal Decomposition Forecast for next month: {seasonal_forecast[-1]:.1f} units")
    except Exception as e:
        print(f"Seasonal decomposition failed: {e}")

    print()


if __name__ == "__main__":
    """Run demonstrations when script is executed directly"""
    print("Inventory Optimization Models Demo")
    print("=" * 50)
    print()

    demo_eoq_model()
    demo_reorder_point_model()
    demo_abc_analysis()
    demo_forecasting()

    print("Demo completed. These models implement key techniques from the")
    print("inventory optimization branches and trees framework.")