"""
Unit tests for generic ERP connector.
"""

import unittest
import json
import sys
import os
from unittest.mock import Mock, patch

# Add the project root to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))

from interfaces.erp.generic.connector import GenericERPConnector

class TestGenericERPConnector(unittest.TestCase):
    """Test cases for GenericERPConnector class."""

    def setUp(self):
        """Set up test fixtures."""
        self.config = {
            "api_url": "https://api.example.com/erp",
            "api_key": "test-api-key",
            "timeout": 30
        }
        self.connector = GenericERPConnector(self.config)

    def test_initialization(self):
        """Test connector initialization."""
        self.assertIsInstance(self.connector, GenericERPConnector)
        self.assertEqual(self.connector.config, self.config)
        self.assertIsNone(self.connector.session)

    @patch('requests.Session')
    def test_connect_success(self, mock_session):
        """Test successful connection setup."""
        # Arrange
        mock_session_instance = Mock()
        mock_session.return_value = mock_session_instance
        
        # Act
        result = self.connector.connect()
        
        # Assert
        self.assertTrue(result)
        self.assertEqual(self.connector.session, mock_session_instance)
        mock_session.assert_called_once()

    def test_is_connected(self):
        """Test connection status check."""
        # Initially not connected
        self.assertFalse(self.connector.is_connected())
        
        # Mock a session
        self.connector.session = Mock()
        
        # Should be connected now
        self.assertTrue(self.connector.is_connected())

    def test_disconnect(self):
        """Test disconnection/cleanup."""
        # Set up a mock session
        mock_session = Mock()
        self.connector.session = mock_session
        
        # Act
        self.connector.disconnect()
        
        # Assert
        mock_session.close.assert_called_once()
        self.assertIsNone(self.connector.session)

    @patch('requests.Session')
    def test_get_request_success(self, mock_session):
        """Test successful GET request."""
        # Arrange
        mock_session_instance = Mock()
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"data": [{"id": 1, "name": "Test"}]}
        mock_session_instance.get.return_value = mock_response
        mock_session.return_value = mock_session_instance
        
        # Establish connection
        self.connector.connect()
        
        # Act
        result = self.connector.get("/inventory/items")
        
        # Assert
        self.assertIsNotNone(result)
        self.assertEqual(result, {"data": [{"id": 1, "name": "Test"}]})
        mock_session_instance.get.assert_called_once_with(
            "https://api.example.com/erp/inventory/items",
            headers={"Authorization": "Bearer test-api-key", "Content-Type": "application/json"},
            timeout=30
        )

    @patch('requests.Session')
    def test_get_request_failure(self, mock_session):
        """Test failed GET request."""
        # Arrange
        mock_session_instance = Mock()
        mock_session_instance.get.side_effect = Exception("Request failed")
        mock_session.return_value = mock_session_instance
        
        # Establish connection
        self.connector.connect()
        
        # Act
        result = self.connector.get("/inventory/items")
        
        # Assert
        self.assertIsNone(result)  # Should return None on failure

    @patch('requests.Session')
    def test_post_request_success(self, mock_session):
        """Test successful POST request."""
        # Arrange
        mock_session_instance = Mock()
        mock_response = Mock()
        mock_response.status_code = 201
        mock_response.json.return_value = {"id": 123, "status": "created"}
        mock_session_instance.post.return_value = mock_response
        mock_session.return_value = mock_session_instance
        
        # Establish connection
        self.connector.connect()
        
        # Act
        data = {"item_id": "ITEM001", "quantity": 100}
        result = self.connector.post("/inventory/items", data)
        
        # Assert
        self.assertIsNotNone(result)
        self.assertEqual(result, {"id": 123, "status": "created"})
        mock_session_instance.post.assert_called_once_with(
            "https://api.example.com/erp/inventory/items",
            json=data,
            headers={"Authorization": "Bearer test-api-key", "Content-Type": "application/json"},
            timeout=30
        )

    def test_get_inventory_catalog(self):
        """Test getting inventory catalog from ERP."""
        with patch.object(self.connector, 'get') as mock_get:
            mock_get.return_value = {
                "items": [
                    {"item_id": "ITEM001", "description": "Item 1", "quantity": 100},
                    {"item_id": "ITEM002", "description": "Item 2", "quantity": 50}
                ]
            }
            
            # Mock connection
            with patch.object(self.connector, 'is_connected', return_value=True):
                result = self.connector.get_inventory_catalog()
                
                # Verify GET was called
                mock_get.assert_called()
                self.assertIsNotNone(result)
                self.assertIn("items", result)
                self.assertEqual(len(result["items"]), 2)

    def test_update_inventory_levels(self):
        """Test updating inventory levels in ERP."""
        with patch.object(self.connector, 'post') as mock_post:
            mock_post.return_value = {"status": "success", "updated_count": 2}
            
            # Mock connection
            with patch.object(self.connector, 'is_connected', return_value=True):
                result = self.connector.update_inventory_levels([
                    {"item_id": "ITEM001", "quantity": 150},
                    {"item_id": "ITEM002", "quantity": 75}
                ])
                
                # Verify POST was called
                mock_post.assert_called()
                self.assertIsNotNone(result)
                self.assertEqual(result["status"], "success")


if __name__ == '__main__':
    unittest.main()
