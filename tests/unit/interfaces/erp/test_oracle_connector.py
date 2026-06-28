"""
Unit tests for Oracle ERP connector.
"""

import unittest
import json
import sys
import os
from unittest.mock import Mock, patch, MagicMock

# Add the project root to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))

from interfaces.erp.oracle.connector import OracleConnector

class TestOracleConnector(unittest.TestCase):
    """Test cases for OracleConnector class."""

    def setUp(self):
        """Set up test fixtures."""
        self.config = {
            "username": "test_user",
            "password": "test_password",
            "hostname": "oracle-test.example.com",
            "port": "1521",
            "service_name": "ORCL",
            "schema": "INVENTORY"
        }
        self.connector = OracleConnector(self.config)

    def test_initialization(self):
        """Test connector initialization."""
        self.assertIsInstance(self.connector, OracleConnector)
        self.assertEqual(self.connector.config, self.config)
        self.assertIsNone(self.connector.connection)

    @patch('cx_Oracle.connect')
    def test_connect_success(self, mock_connect):
        """Test successful connection to Oracle."""
        # Arrange
        mock_conn = Mock()
        mock_connect.return_value = mock_conn
        
        # Act
        result = self.connector.connect()
        
        # Assert
        self.assertTrue(result)
        self.assertEqual(self.connector.connection, mock_conn)
        # Note: Actual connection string would depend on Oracle client version

    @patch('cx_Oracle.connect')
    def test_connect_failure(self, mock_connect):
        """Test failed connection to Oracle."""
        # Arrange
        mock_connect.side_effect = Exception("Connection failed")
        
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
        mock_conn = Mock()
        mock_conn.ping.return_value = None  # Successful ping means connected
        self.connector.connection = mock_conn
        
        # Should be connected now
        self.assertTrue(self.connector.is_connected())

    def test_disconnect(self):
        """Test disconnection from Oracle."""
        # Set up a mock connection
        mock_conn = Mock()
        self.connector.connection = mock_conn
        
        # Act
        self.connector.disconnect()
        
        # Assert
        mock_conn.close.assert_called_once()
        self.assertIsNone(self.connector.connection)

    @patch('cx_Oracle.connect')
    def test_execute_query_success(self, mock_connect):
        """Test successful query execution."""
        # Arrange
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_cursor.fetchall.return_value = [("COL1_VAL", "COL2_VAL"), ("VAL1", "VAL2")]
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn
        
        # Establish connection
        self.connector.connect()
        
        # Act
        result = self.connector.execute_query("SELECT * FROM INVENTORY_ITEMS WHERE ROWNUM <= 2")
        
        # Assert
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 2)
        mock_conn.cursor.assert_called_once()
        mock_cursor.execute.assert_called_once_with("SELECT * FROM INVENTORY_ITEMS WHERE ROWNUM <= 2")

    @patch('cx_Oracle.connect')
    def test_execute_query_failure(self, mock_connect):
        """Test failed query execution."""
        # Arrange
        mock_conn = Mock()
        mock_conn.cursor.side_effect = Exception("Query failed")
        mock_connect.return_value = mock_conn
        
        # Establish connection
        self.connector.connect()
        
        # Act
        result = self.connector.execute_query("SELECT * FROM INVALID_TABLE")
        
        # Assert
        self.assertIsNone(result)  # Should return None on failure

    def test_get_inventory_items(self):
        """Test getting inventory items from Oracle."""
        with patch.object(self.connector, 'execute_query') as mock_query:
            mock_query.return_value = [
                {"ITEM_ID": "ITEM001", "DESCRIPTION": "Item 1", "QUANTITY": 100},
                {"ITEM_ID": "ITEM002", "DESCRIPTION": "Item 2", "QUANTITY": 50}
            ]
            
            # Mock connection
            with patch.object(self.connector, 'is_connected', return_value=True):
                result = self.connector.get_inventory_items()
                
                # Verify query was called
                mock_query.assert_called()
                self.assertIsNotNone(result)
                self.assertEqual(len(result), 2)

    def test_update_inventory_levels(self):
        """Test updating inventory levels in Oracle."""
        with patch.object(self.connector, 'execute_query') as mock_query:
            mock_query.return_value = True
            
            # Mock connection
            with patch.object(self.connector, 'is_connected', return_value=True):
                result = self.connector.update_inventory_levels([
                    {"item_id": "ITEM001", "quantity": 150},
                    {"item_id": "ITEM002", "quantity": 75}
                ])
                
                # Verify query was called
                mock_query.assert_called()
                self.assertTrue(result)


if __name__ == '__main__':
    unittest.main()
