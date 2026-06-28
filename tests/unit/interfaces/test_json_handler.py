"""
Unit tests for JSON file handler.
"""

import unittest
import json
import sys
import os
import tempfile
import shutil

# Add the project root to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from interfaces.file_io.json.handler import JSONFileHandler


class TestJSONFileHandler(unittest.TestCase):
    """Test cases for JSON file handler."""

    def setUp(self):
        """Set up test fixtures."""
        self.test_dir = tempfile.mkdtemp()
        self.test_file = os.path.join(self.test_dir, "test_inventory.json")

    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.test_dir)

    def test_write_and_read_json(self):
        """Test writing and reading JSON data."""
        # Arrange
        test_data = {
            "inventory": [
                {
                    "item_id": "ITEM001",
                    "description": "Test Item 1",
                    "quantity": 100,
                    "unit_cost": 25.50
                },
                {
                    "item_id": "ITEM002", 
                    "description": "Test Item 2",
                    "quantity": 50,
                    "unit_cost": 15.75
                }
            ]
        }
        
        handler = JSONFileHandler(self.test_file)

        # Act
        write_result = handler.write(test_data)
        read_data = handler.read()

        # Assert
        self.assertTrue(write_result)
        self.assertIsNotNone(read_data)
        self.assertEqual(read_data, test_data)

    def test_write_and_read_inventory_catalog(self):
        """Test writing and reading inventory catalog."""
        # Arrange
        inventory_data = [
            {
                "item_id": "ITEM001",
                "description": "Test Item 1",
                "category": "Electronics",
                "unit_cost": 25.50,
                "lead_time": 7,
                "demand_rate": 10.0,
                "holding_cost_rate": 0.25
            },
            {
                "item_id": "ITEM002",
                "description": "Test Item 2", 
                "category": "Books",
                "unit_cost": 15.75,
                "lead_time": 5,
                "demand_rate": 5.0,
                "holding_cost_rate": 0.20
            }
        ]
        
        handler = JSONFileHandler(self.test_file)

        # Act
        write_result = handler.write_inventory_catalog(inventory_data)
        read_data = handler.read_inventory_catalog()

        # Assert
        self.assertTrue(write_result)
        self.assertIsNotNone(read_data)
        self.assertEqual(len(read_data), 2)
        self.assertEqual(read_data[0]['item_id'], 'ITEM001')
        self.assertEqual(read_data[1]['item_id'], 'ITEM002')

    def test_validate_json_format(self):
        """Test JSON format validation."""
        # Arrange - create valid JSON file
        test_data = {
            "items": [
                {"item_id": "ITEM001", "description": "Test Item"}
            ]
        }
        
        with open(self.test_file, 'w') as f:
            json.dump(test_data, f)
        
        handler = JSONFileHandler(self.test_file)

        # Act
        is_valid = handler.validate_format()

        # Assert
        self.assertTrue(is_valid)

    def test_handle_invalid_json(self):
        """Test handling of invalid JSON file."""
        # Arrange - create invalid JSON file
        with open(self.test_file, 'w') as f:
            f.write('{"invalid": json}')
        
        handler = JSONFileHandler(self.test_file)

        # Act
        read_data = handler.read()
        is_valid = handler.validate_format()

        # Assert
        self.assertIsNone(read_data)
        self.assertFalse(is_valid)

if __name__ == '__main__':
    unittest.main()
