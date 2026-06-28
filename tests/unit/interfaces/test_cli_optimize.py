"""
Unit tests for CLI optimize command.
"""

import unittest
import json
import sys
import os

# Add the project root to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from interfaces.cli.commands.optimize import run_optimization, get_optimization_recommendations
from argparse import Namespace


class TestCLIOptimize(unittest.TestCase):
    """Test cases for CLI optimize command."""

    def setUp(self):
        """Set up test fixtures."""
        pass

    def test_optimize_valid_data(self):
        """Test optimization of valid inventory data."""
        # Arrange
        test_data = {
            "item_id": "TEST001",
            "description": "Test Item",
            "annual_demand": 3650,
            "unit_cost": 25.5,
            "ordering_cost": 50,
            "holding_cost_rate": 0.25,
            "lead_time": 7,
            "lead_time_std": 1,
            "demand_std": 2,
            "service_level": 0.95
        }
        args = Namespace(
            data=json.dumps(test_data),
            data_file=None,
            output_file=None
        )

        # Act
        result = run_optimization(args)

        # Assert
        self.assertEqual(result, 0)  # Success

    def test_optimize_missing_data(self):
        """Test optimization with missing data."""
        # Arrange
        args = Namespace(
            data=None,
            data_file=None,
            output_file=None
        )

        # Act
        result = run_optimization(args)

        # Assert
        self.assertEqual(result, 1)  # Error


if __name__ == '__main__':
    unittest.main()
