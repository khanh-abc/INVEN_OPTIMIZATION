"""
Unit tests for monitoring API endpoint.
"""

import unittest
import json
import sys
import os
from fastapi.testclient import TestClient

# Add the project root to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))

from interfaces.api.main import app

class TestMonitoringEndpoint(unittest.TestCase):
    """Test cases for monitoring API endpoint."""

    def setUp(self):
        """Set up test client."""
        self.client = TestClient(app)

    def test_get_dashboard_data(self):
        """Test getting dashboard data."""
        # Act
        response = self.client.get("/api/v1/monitoring/dashboard")
        
        # Assert
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("execution_summary", data)
        self.assertIn("optimization_summary", data)
        self.assertIn("classification_summary", data)
        self.assertIn("forecasting_summary", data)
        self.assertIn("monitoring_history", data)

    def test_get_system_health(self):
        """Test getting system health."""
        # Act
        response = self.client.get("/api/v1/monitoring/health")
        
        # Assert
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("status", data)
        self.assertIn("timestamp", data)
        self.assertIn("version", data)
        self.assertIn("components", data)


if __name__ == '__main__':
    unittest.main()
