"""
Unit tests for Excel file handler.
"""

import unittest
import tempfile
import os
import sys
import json

# Add the project root to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from interfaces.file_io.excel.handler import ExcelFileHandler


class TestExcelFileHandler(unittest.TestCase):
    """Test cases for Excel file handler."""

    def setUp(self):
        """Set up test fixtures."""
        # Create a temporary file for testing
        self.temp_file = tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False)
        self.temp_file.close()
        self.handler = ExcelFileHandler(self.temp_file.name)
        
        # Sample inventory data for testing
        self.sample_data = [
            {
                'item_id': 'ITEM001',
                'description': 'Test Item 1',
                'category': 'Electronics',
                'unit_cost': 25.50,
                'lead_time': 7,
                'demand_rate': 10.0,
                'holding_cost_rate': 0.25,
                'current_stock': 100,
                'reorder_point': 50,
                'eoq': 40,
                'safety_stock': 15,
                'supplier': 'Supplier A',
                'location': 'Warehouse 1'
            },
            {
                'item_id': 'ITEM002',
                'description': 'Test Item 2',
                'category': 'Office Supplies',
                'unit_cost': 15.75,
                'lead_time': 5,
                'demand_rate': 5.0,
                'holding_cost_rate': 0.20,
                'current_stock': 50,
                'reorder_point': 25,
                'eoq': 20,
                'safety_stock': 10,
                'supplier': 'Supplier B',
                'location': 'Warehouse 2'
            }
        ]

    def tearDown(self):
        """Clean up test fixtures."""
        # Remove temporary file
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)

    def test_initialization(self):
        """Test handler initialization."""
        self.assertIsInstance(self.handler, ExcelFileHandler)
        self.assertEqual(self.handler.file_path, self.temp_file.name)

    def test_write_and_read_excel(self):
        """Test writing and reading Excel data."""
        # Act - Write data
        write_result = self.handler.write(self.sample_data)
        
        # Assert - Write successful
        self.assertTrue(write_result)
        
        # Act - Read data
        read_data = self.handler.read()
        
        # Assert - Read successful and data matches
        self.assertIsNotNone(read_data)
        self.assertIsInstance(read_data, list)
        self.assertEqual(len(read_data), 2)
        
        # Check first item
        self.assertEqual(read_data[0]['item_id'], 'ITEM001')
        self.assertEqual(read_data[0]['description'], 'Test Item 1')
        self.assertEqual(float(read_data[0]['unit_cost']), 25.50)
        
        # Check second item
        self.assertEqual(read_data[1]['item_id'], 'ITEM002')
        self.assertEqual(read_data[1]['description'], 'Test Item 2')
        self.assertEqual(float(read_data[1]['unit_cost']), 15.75)

    def test_validate_format_empty_file(self):
        """Validating format of non-existent or empty file."""
        # Create a new handler with a non-existent file
        non_existent_file = tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False)
        non_existent_file.close()
        handler = ExcelFileHandler(non_existent_file.name)
        
        try:
            # Act
            result = handler.validate_format()
            
            # Assert - Should handle gracefully (likely False for non-existent file)
            # The exact behavior may vary, but it shouldn't crash
            self.assertIsInstance(result, bool)
        finally:
            # Clean up
            if os.path.exists(non_existent_file.name):
                os.unlink(non_existent_file.name)

    def test_validate_format_after_writing(self):
        """Test format validation after writing data."""
        # Act - Write data first
        write_result = self.handler.write(self.sample_data)
        self.assertTrue(write_result)
        
        # Act - Validate format
        result = self.handler.validate_format()
        
        # Assert
        self.assertTrue(result)

    def test_write_empty_data(self):
        """Test writing empty data list."""
        # Act
        result = self.handler.write([])
        
        # Assert
        self.assertFalse(result)  # Should return False for empty data

    def test_write_none_data(self):
        """Test writing None data."""
        # Act
        result = self.handler.write(None)
        
        # Assert
        self.assertFalse(result)  # Should return False for None data

    def test_read_nonexistent_file(self):
        """Test reading from a non-existent file."""
        # Arrange
        non_existent_file = tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False)
        non_existent_file.close()
        handler = ExcelFileHandler(non_existent_file.name)
        
        try:
            # Act
            result = handler.read()
            
            # Assert
            self.assertIsNone(result)  # Should return None for non-existent file
        finally:
            # Clean up
            if os.path.exists(non_existent_file.name):
                os.unlink(non_existent_file.name)

    def test_specialized_inventory_methods(self):
        """Test specialized inventory read/write methods."""
        # Act - Write inventory data
        write_result = self.handler.write_inventory_sheet(self.sample_data, "TestInventory")
        self.assertTrue(write_result)
        
        # Act - Read inventory data
        read_data = self.handler.read_inventory_sheet("TestInventory")
        
        # Assert
        self.assertIsNotNone(read_data)
        self.assertIsInstance(read_data, list)
        self.assertEqual(len(read_data), 2)
        self.assertEqual(read_data[0]['item_id'], 'ITEM001')


if __name__ == '__main__':
    unittest.main()
