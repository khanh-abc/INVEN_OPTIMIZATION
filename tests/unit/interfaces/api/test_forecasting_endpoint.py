"""
Unit tests for forecasting API endpoint.
"""

import unittest
import json
import sys
import os
from fastapi.testclient import TestClient

# Add the project root to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))

from interfaces.api.main import app

class TestForecastingEndpoint(unittest.TestCase):
    """Test cases for forecasting API endpoint."""

    def setUp(self):
        """Set up test client."""
        self.client = TestClient(app)

    def test_generate_forecast_success(self):
        """Test successful forecast generation."""
        # Arrange
        test_data = {
            "data": {
                "historical_data": [8, 12, 9, 11, 10, 13, 9, 11, 10, 12],
                "item_id": "FORECAST001",
                "description": "Forecast Test Item",
                "category": "Electronics",
                "quantity_on_hand": 100,
                "unit_cost": 25.5,
                "lead_time": 7,
                "lead_time_std": 1,
                "demand_rate": 10,
                "demand_std": 2,
                "service_level": 0.95
            },
            "model_type": "auto",
            "periods": 30,
            "confidence_level": 0.95
        }
        
        # Act
        response = self.client.post("/api/v1/forecasting/generate", json=test_data)
        
        # Assert
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "success")
        self.assertIn("forecast_points", data["data"])
        self.assertIn("model_used", data["data"])
        self.assertIn("confidence_level", data["data"])
        self.assertIn("periods_forecasted", data["data"])
        self.assertIn("historical_data_points", data["data"])

    def test_generate_forecast_missing_data(self):
        """Test forecast generation with missing historical data."""
        # Arrange
        test_data = {
            "data": {
                "item_id": "FORECAST001",
                "description": "Forecast Test Item",
                # Missing historical_data
            },
            "model_type": "auto",
            "periods": 30
        }
        
        # Act
        response = self.client.post("/api/v1/forecasting/generate", json=test_data)
        
        # Assert
        # This should return a 400 error because of invalid data format
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertIn("detail", data)

    def test_get_forecast_accuracy(self):
        """Test getting forecast accuracy."""
        # Act
        response = self.client.get("/api/v1/forecasting/accuracy")
        
        # Assert
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "success")
        self.assertIn("mape", data["data"])
        self.assertIn("mae", data["data"])
        self.assertIn("rmse", data["data"])
        self.assertIn("bias", data["data"])
        self.assertIn("forecast_count", data["data"])
        self.assertIn("evaluation_period", data["data"])
        self.assertIn("last_updated", data["data"])


if __name__ == '__main__':
    unittest.main()
