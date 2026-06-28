"""
Unit tests for CLI forecast command.
"""

import unittest
import json
import sys
import os

# Add the project root to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from interfaces.cli.commands.forecast import generate_forecast
from argparse import Namespace


class TestCLIForecast(unittest.TestCase):
    """Test cases for CLI forecast command."""

    def setUp(self):
        """Set up test fixtures."""
        pass

    def test_forecast_valid_data(self):
        """Test forecast generation with valid data."""
        # Arrange
        test_data = {
            "item_id": "FORECAST001",
            "description": "Forecast Test Item",
            "category": "Electronics",
            "quantity_on_hand": 100,
            "unit_cost": 25.5,
            "lead_time": 7,
            "lead_time_std": 1,
            "demand_rate": 10,
            "demand_std": 2,
            "service_level": 0.95,
             "historical_data": [8, 12, 9, 11, 10, 13, 9, 11, 10, 12]
        }
        args = Namespace(
            data=json.dumps(test_data),
            data_file=None,
            output_file=None
        )

        # Act
        result = generate_forecast(args)

        # Assert
        self.assertEqual(result, 0)  # Success

    def test_forecast_missing_data(self):
        """Test forecast with missing data."""
        # Arrange
        args = Namespace(
            data=None,
            data_file=None,
            output_file=None
        )

        # Act
        result = generate_forecast(args)

        # Assert
        self.assertEqual(result, 1)  # Error


if __name__ == '__main__':
    unittest.main()
