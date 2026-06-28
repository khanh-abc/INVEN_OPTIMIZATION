"""
Unit tests for execution API endpoint.
"""

import unittest
import json
import sys
import os
from fastapi.testclient import TestClient

# Add the project root to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))

from interfaces.api.main import app

class TestExecutionEndpoint(unittest.TestCase):
    """Test cases for execution API endpoint."""

    def setUp(self):
        """Set up test client."""
        self.client = TestClient(app)

    def test_process_execution_success(self):
        """Test successful execution processing."""
        # Arrange
        test_data = {
            "order_id": "ORD001",
            "item_id": "ITEM001",
            "quantity": 100,
            "execution_date": "2026-06-21",
            "status": "completed",
            "execution_cost": 2550.0
        }
        
        # Act
        response = self.client.post("/api/v1/execution/process", json=test_data)
        
        # Assert
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("execution_id", data)
        self.assertIn("status", data)
        self.assertEqual(data["status"], "completed")
        self.assertIn("execution_details", data)

    def test_get_execution_status(self):
        """Test getting execution status."""
        # Act
        response = self.client.get("/api/v1/execution/status")
        
        # Assert
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("active_orders", data)
        self.assertIn("pending_recommendations", data)
        self.assertIn("completed_today", data)
        self.assertIn("valuation", data)


if __name__ == '__main__':
    unittest.main()
