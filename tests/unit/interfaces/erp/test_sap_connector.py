"""
Unit tests for SAP ERP connector.
"""

import unittest
import json
import sys
import os
from unittest.mock import Mock, patch, MagicMock

# Add the project root to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))

from interfaces.erp.sap.connector import SAPConnector

class TestSAPConnector(unittest.TestCase):
    """Test cases for SAPConnector class."""

    def setUp(self):
        """Set up test fixtures."""
        self.config = {
            "client": "100",
            "username": "test_user",
            "password": "test_password",
            "host": "sap-test.example.com",
            "system_number": "00"
        }
        self.connector = SAPConnector(self.config)

    def test_initialization(self):
        """Test connector initialization."""
        self.assertIsInstance(self.connector, SAPConnector)
        self.assertEqual(self.connector.config, self.config)
        self.assertIsNone(self.connector.connection)

    @patch('pyrfc.Connection')
    def test_connect_success(self, mock_connection):
        """Test successful connection to SAP."""
        # Arrange
        mock_conn_instance = Mock()
        mock_connection.return_value = mock_conn_instance
        
        # Act
        result = self.connector.connect()
        
        # Assert
        self.assertTrue(result)
        self.assertEqual(self.connector.connection, mock_conn_instance)
        mock_connection.assert_called_once_with(
            ashost="sap-test.example.com",
            sysnr="00",
            client="100",
            user="test_user",
            passwd="test_password"
        )

    @patch('pyrfc.Connection')
    def test_connect_failure(self, mock_connection):
        """Test failed connection to SAP."""
        # Arrange
        mock_connection.side_effect = Exception("Connection failed")
        
        # Act
        result = self.connector.connect()
        
        # Assert
        self.assertFalse(result)
        self.assertIsNone(self.connector.connection)

    def test_is_connected(self):
        """Test connection status check."""
        # Initially not connected
        self.assertFalse(self.connector.is_connected())
        
        # Mock a connection
        self.connector.connection = Mock()
        self.connector.connection.alive.return_value = True
        
        # Should be connected now
        self.assertTrue(self.connector.is_connected())

    def test_disconnect(self):
        """Test disconnection from SAP."""
        # Set up a mock connection
        mock_conn = Mock()
        self.connector.connection = mock_conn
        
        # Act
        self.connector.disconnect()
        
        # Assert
        mock_conn.close.assert_called_once()
        self.assertIsNone(self.connector.connection)

    @patch('pyrfc.Connection')
    def test_call_function_success(self, mock_connection):
        """Test successful function call to SAP."""
        # Arrange
        mock_conn_instance = Mock()
        mock_conn_instance.call_function.return_value = {"result": "success"}
        mock_connection.return_value = mock_conn_instance
        
        # Establish connection
        self.connector.connect()
        
        # Act
        result = self.connector.call_function("BAPI_TEST", {"param": "value"})
        
        # Assert
        self.assertEqual(result, {"result": "success"})
        mock_conn_instance.call_function.assert_called_once_with("BAPI_TEST", param="value")

    @patch('pyrfc.Connection')
    def test_call_function_failure(self, mock_connection):
        """Test failed function call to SAP."""
        # Arrange
        mock_conn_instance = Mock()
        mock_conn_instance.call_function.side_effect = Exception("Function call failed")
        mock_connection.return_value = mock_conn_instance
        
        # Establish connection
        self.connector.connect()
        
        # Act
        result = self.connector.call_function("BAPI_TEST", {"param": "value"})
        
        # Assert
        self.assertIsNone(result)  # Should return None on failure

    def test_get_material_data(self):
        """Test getting material data from SAP."""
        # This would typically involve calling SAP RFC functions
        # For now, we'll test that the method exists and handles connection properly
        with patch.object(self.connector, 'call_function') as mock_call:
            mock_call.return_value = {
                "MATERIAL": "MAT001",
                "DESCRIPTION": "Test Material",
                "QUANTITY": 100
            }
            
            # Mock connection
            with patch.object(self.connector, 'is_connected', return_value=True):
                result = self.connector.get_material_data("MAT001")
                
                # Verify the function was called with correct parameters
                mock_call.assert_called()
                self.assertIsNotNone(result)

    def test_post_goods_movement(self):
        """Test posting goods movement to SAP."""
        with patch.object(self.connector, 'call_function') as mock_call:
            mock_call.return_value = {
                "MATERIAL_DOCUMENT": "1234567890",
                "DOCUMENT_YEAR": "2026"
            }
            
            # Mock connection
            with patch.object(self.connector, 'is_connected', return_value=True):
                result = self.connector.post_goods_movement({
                    "material": "MAT001",
                    "quantity": 100,
                    "plant": "PLANT001",
                    "storage_location": "STOR001"
                })
                
                # Verify the function was called
                mock_call.assert_called()
                self.assertIsNotNone(result)


if __name__ == '__main__':
    unittest.main()
