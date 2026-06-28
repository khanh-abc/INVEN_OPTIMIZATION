"""
Unit tests for the Performance Metrics component
"""

import unittest
import sys
import os

# Add the project root to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from branches.monitoring.performance_metrics import PerformanceMetrics

class TestPerformanceMetrics(unittest.TestCase):
    """Test cases for PerformanceMetrics class"""

    def setUp(self):
        """Set up test fixtures before each test method."""
        self.pm = PerformanceMetrics()

    def test_inventory_turnover_calculation(self):
        """Test inventory turnover calculation."""
        # Test normal case
        turnover = self.pm.calculate_inventory_turnover(100000, 20000)  # COGS=100k, Avg Inv=20k
        self.assertEqual(turnover, 5.0)

        # Test zero average inventory (should return 0)
        turnover_zero = self.pm.calculate_inventory_turnover(100000, 0)
        self.assertEqual(turnover_zero, 0.0)

        # Test zero COGS
        turnover_zero_cogs = self.pm.calculate_inventory_turnover(0, 20000)
        self.assertEqual(turnover_zero_cogs, 0.0)

    def test_days_of_inventory_calculation(self):
        """Test days of inventory calculation."""
        # Test normal case
        days = self.pm.calculate_days_of_inventory(4.0)  # 4 turns per year
        self.assertAlmostEqual(days, 91.25, places=2)  # 365/4

        # Test zero turnover (should return infinity)
        days_infinite = self.pm.calculate_days_of_inventory(0.0)
        self.assertEqual(days_infinite, float('inf'))

    def test_fill_rate_calculation(self):
        """Test fill rate calculation."""
        # Test normal case
        fill_rate = self.pm.calculate_fill_rate(1000, 950)  # 950/1000
        self.assertEqual(fill_rate, 95.0)

        # Test zero demand (should return 100%)
        fill_rate_zero_demand = self.pm.calculate_fill_rate(0, 0)
        self.assertEqual(fill_rate_zero_demand, 100.0)

        # Test zero fulfilled demand
        fill_rate_zero_fulfilled = self.pm.calculate_fill_rate(1000, 0)
        self.assertEqual(fill_rate_zero_fulfilled, 0.0)

    def test_order_accuracy_calculation(self):
        """Test order accuracy calculation."""
        # Test normal case
        accuracy = self.pm.calculate_order_accuracy(95, 100)  # 95/100
        self.assertEqual(accuracy, 95.0)

        # Test zero orders
        accuracy_zero = self.pm.calculate_order_accuracy(0, 0)
        self.assertEqual(accuracy_zero, 100.0)

    def test_lead_time_variance_calculation(self):
        """Test lead time variance calculation."""
        actual_times = [5, 6, 7, 8, 9]  # Average 7
        promised_times = [6, 6, 6, 6, 6]  # All 6

        # Variances: [(5-6)/6, (6-6)/6, (7-6)/6, (8-6)/6, (9-6)/6]
        # = [-0.1667, 0, 0.1667, 0.3333, 0.5]
        # Average = (0.1667+0+0.1667+0.3333+0.5)/5 = 0.23334
        # As percentage: 23.33%

        variance = self.pm.calculate_lead_time_variance(actual_times, promised_times)
        self.assertAlmostEqual(variance, 23.33, places=2)

        # Test with perfect match
        variance_perfect = self.pm.calculate_lead_time_variance([5, 5, 5], [5, 5, 5])
        self.assertEqual(variance_perfect, 0.0)

    def test_gmroi_calculation(self):
        """Test GMROI calculation."""
        # Test normal case
        gmroi = self.pm.calculate_gmroi(50000, 20000)  # GM=50k, Avg Inv=20k
        self.assertEqual(gmroi, 2.5)

        # Test zero average inventory
        gmroi_zero = self.pm.calculate_gmroi(50000, 0)
        self.assertEqual(gmroi_zero, 0.0)

    def test_forecast_accuracy_metrics(self):
        """Test forecast accuracy metrics calculation."""
        actual = [100, 120, 80, 110, 90]
        forecast = [90, 110, 85, 105, 95]

        # Errors: [10, 10, -5, 5, -5]
        # Abs errors: [10, 10, 5, 5, 5] -> MAE = 7.0
        # Abs % errors: [10%, 8.33%, 6.25%, 4.55%, 5.56%] -> MAPE ≈ 6.94%
        # Squared errors: [100, 100, 25, 25, 25] -> MSE = 55 -> RMSE ≈ 7.42
        # Bias: (10+10-5+5-5)/5 = 3.0

        metrics = self.pm.calculate_forecast_accuracy(actual, forecast)

        self.assertAlmostEqual(metrics['mae'], 7.0, places=1)
        self.assertAlmostEqual(metrics['mape'], 6.94, places=2)
        self.assertAlmostEqual(metrics['rmse'], 7.42, places=2)
        self.assertAlmostEqual(metrics['bias'], 3.0, places=1)

        # Test with empty lists
        empty_metrics = self.pm.calculate_forecast_accuracy([], [])
        self.assertEqual(empty_metrics['mae'], 0.0)
        self.assertEqual(empty_metrics['mape'], 0.0)
        self.assertEqual(empty_metrics['rmse'], 0.0)
        self.assertEqual(empty_metrics['bias'], 0.0)

    def test_abc_classification(self):
        """Test ABC classification calculation."""
        # Test with known values
        items = [
            ('ITEM_A', 10000),  # High value
            ('ITEM_B', 5000),   # Medium value
            ('ITEM_C', 2000),   # Low value
            ('ITEM_D', 1000),   # Very low value
            ('ITEM_E', 500)     # Minimal value
        ]

        # Total value = 18500
        # ITEM_A: 10000/18500 = 54.05% -> A (cumulative 54.05%)
        # ITEM_B: 5000/18500 = 27.03% -> B (cumulative 81.08%)
        # ITEM_C: 2000/18500 = 10.81% -> B (cumulative 91.89%)
        # ITEM_D: 1000/18500 = 5.41%  -> C (cumulative 97.29%)
        # ITEM_E: 500/18500 = 2.70%   -> C (cumulative 100.00%)

        result = self.pm.calculate_abc_classification(items)

        self.assertIn('A', result)
        self.assertIn('B', result)
        self.assertIn('C', result)
        self.assertEqual(set(result['A']), {'ITEM_A'})
        self.assertEqual(set(result['B']), {'ITEM_B', 'ITEM_C'})
        self.assertEqual(set(result['C']), {'ITEM_D', 'ITEM_E'})

        # Test with empty list
        empty_result = self.pm.calculate_abc_classification([])
        self.assertEqual(empty_result, {'A': [], 'B': [], 'C': []})

    def test_eoq_calculation(self):
        """Test Economic Order Quantity calculation."""
        # Test normal case
        # EOQ = sqrt(2 * demand * order_cost / (holding_rate * unit_cost))
        eoq = self.pm.calculate_economic_order_quantity(
            demand_rate=1000,      # Annual demand
            ordering_cost=50,      # Cost per order
            holding_cost_rate=0.2, # 20% holding cost
            unit_cost=25           # Cost per unit
        )
        # EOQ = sqrt(2 * 1000 * 50 / (0.2 * 25)) = sqrt(100000 / 5) = sqrt(20000) ≈ 141.42
        self.assertAlmostEqual(eoq, 141.42, places=2)

        # Test with zero holding cost (should return 0)
        eoq_zero_holding = self.pm.calculate_economic_order_quantity(1000, 50, 0, 25)
        self.assertEqual(eoq_zero_holding, 0.0)

        # Test with zero unit cost (should return 0)
        eoq_zero_unit = self.pm.calculate_economic_order_quantity(1000, 50, 0.2, 0)
        self.assertEqual(eoq_zero_unit, 0.0)

if __name__ == '__main__':
    unittest.main()