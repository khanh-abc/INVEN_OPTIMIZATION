"""
Unit tests for inventory API endpoint.
"""

import unittest
import json
import sys
import os
from fastapi.testclient import TestClient

# Add the project root to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))

from interfaces.api.main import app

class TestInventoryEndpoint(unittest.TestCase):
    """Test cases for inventory API endpoint."""

    def setUp(self):
        """Set up test client."""
        self.client = TestClient(app)

    def test_validate_inventory_data_success(self):
        """Test successful inventory data validation."""
        # Arrange
        test_data = {
            "data": {
                "item_id": "TEST001",
                "description": "Test Item",
                "quantity_on_hand": 100,
                "unit_cost": 25.5,
                "lead_time": 7,
                "demand_rate": 10,
                "demand_variability": 2,
                "holding_cost_rate": 0.25
            },
            "validation_level": "standard"
        }
        
        # Act
        response = self.client.post("/api/v1/inventory/validate", json=test_data)
        
        # Assert
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "success")
        self.assertTrue(data["data"]["is_valid"])
        # All validations should pass (is_valid should be True for each)
        for result in data["data"]["validation_results"]:
            self.assertTrue(result["is_valid"], f"Validation failed: {result.get('message', 'No message')}")

    def test_validate_inventory_data_failure(self):
        """Test failed inventory data validation."""
        # Arrange
        test_data = {
            "data": {
                "item_id": "",  # Invalid: empty item_id
                "description": "Test Item",
                "quantity_on_hand": -10,  # Invalid: negative quantity
                "unit_cost": -5.0  # Invalid: negative cost
            },
            "validation_level": "standard"
        }
        
        # Act
        response = self.client.post("/api/v1/inventory/validate", json=test_data)
        
        # Assert
        self.assertEqual(response.status_code, 200)  # Validation endpoint returns 200 even for invalid data
        data = response.json()
        self.assertEqual(data["status"], "success")
        self.assertFalse(data["data"]["is_valid"])  # Should be invalid
        self.assertGreater(len(data["data"]["validation_results"]), 0)  # Should have validation errors
        # At least one validation should fail
        failed_validations = [r for r in data["data"]["validation_results"] if not r["is_valid"]]
        self.assertGreater(len(failed_validations), 0)

    def test_get_inventory_summary(self):
        """Test getting inventory summary."""
        # Act
        response = self.client.get("/api/v1/inventory/summary")
        
        # Assert
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "success")
        self.assertIn("total_items", data["data"])
        self.assertIn("total_value", data["data"])
        self.assertIn("categories", data["data"])
        self.assertIn("status_distribution", data["data"])


if __name__ == '__main__':
    unittest.main()
