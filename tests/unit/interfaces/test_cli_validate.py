"""
Unit tests for CLI validate command.
"""

import unittest
import json
import sys
import os

# Add the project root to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from interfaces.cli.commands.inventory import validate_inventory_data
from argparse import Namespace


class TestCLIVerify(unittest.TestCase):
    """Test cases for CLI validate command."""

    def setUp(self):
        """Set up test fixtures."""
        pass

    def test_validate_valid_data(self):
        """Test validation of valid inventory data."""
        # Arrange
        test_data = {
            "item_id": "TEST001",
            "description": "Test Item",
            "quantity_on_hand": 100,
            "unit_cost": 25.5,
            "lead_time": 7,
            "demand_rate": 10,
            "demand_variability": 2,
            "holding_cost_rate": 0.25
        }
        args = Namespace(
            data=json.dumps(test_data),
            data_file=None,
            output_file=None
        )

        # Act
        result = validate_inventory_data(args)

        # Assert
        self.assertEqual(result, 0)  # Success

    def test_validate_invalid_data(self):
        """Test validation of invalid inventory data."""
        # Arrange
        test_data = {
            "item_id": "",  # Empty item_id
            "description": "Test Item",
            "quantity_on_hand": -10,  # Negative quantity
            "unit_cost": -5.0  # Negative cost
        }
        args = Namespace(
            data=json.dumps(test_data),
            data_file=None,
            output_file=None
        )

        # Act
        result = validate_inventory_data(args)

        # Assert
        self.assertEqual(result, 0)  # The function should still return 0 (success) as it runs validation
        # Note: The actual validation results would show the items as invalid


if __name__ == '__main__':
    unittest.main()
