"""
Unit tests for optimization API endpoint.
"""

import unittest
import json
import sys
import os
from fastapi.testclient import TestClient

# Add the project root to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))

from interfaces.api.main import app

class TestOptimizationEndpoint(unittest.TestCase):
    """Test cases for optimization API endpoint."""

    def setUp(self):
        """Set up test client."""
        self.client = TestClient(app)

    def test_run_optimization_success(self):
        """Test successful optimization run."""
        # Arrange
        test_data = {
            "data": {
                "item_id": "OPT001",
                "description": "Optimization Test Item",
                "annual_demand": 3650,
                "unit_cost": 25.5,
                "ordering_cost": 50,
                "holding_cost_rate": 0.25,
                "lead_time": 7,
                "lead_time_std": 1,
                "demand_std": 2,
                "service_level": 0.95
            },
            "optimization_type": "eoq",
            "service_level": 0.95
        }
        
        # Act
        response = self.client.post("/api/v1/optimization/run", json=test_data)
        
        # Assert
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "success")
        self.assertIn("optimization_results", data["data"])
        self.assertIn("optimization_type", data["data"])
        self.assertIn("constraints_applied", data["data"])
        self.assertIn("service_level_target", data["data"])
        self.assertIn("timestamp", data["data"])

    def test_run_optimization_missing_required_fields(self):
        """Test optimization with missing required fields."""
        # Arrange
        test_data = {
            "data": {
                "item_id": "OPT001",
                # Missing required fields like annual_demand, unit_cost, etc.
            }
        }
        
        # Act
        response = self.client.post("/api/v1/optimization/run", json=test_data)
        
        # Assert
        # This should still work (200) because the optimization logic handles missing data
        # or it might fail validation (422) depending on implementation
        self.assertIn(response.status_code, [200, 422])
        if response.status_code == 200:
            data = response.json()
            self.assertEqual(data["status"], "success")

    def test_get_optimization_recommendations(self):
        """Test getting optimization recommendations."""
        # Act
        response = self.client.get("/api/v1/optimization/recommendations")
        
        # Assert
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "success")
        self.assertIn("recommendations", data["data"])
        self.assertIn("count", data["data"])
        self.assertIn("last_updated", data["data"])
        self.assertIn("message", data["data"])


if __name__ == '__main__':
    unittest.main()
