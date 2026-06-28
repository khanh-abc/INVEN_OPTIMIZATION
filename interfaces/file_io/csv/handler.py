"""
CSV File Handler for Inventory Optimization System
Handles import/export of inventory data in CSV format.
"""

from typing import Dict, Any, List, Optional
from ..base import BaseFileHandler
import csv
import logging

logger = logging.getLogger(__name__)

class CSVFileHandler(BaseFileHandler):
    """
    CSV file handler for inventory data import/export.
    Supports reading and writing inventory-related CSV files.
    """

    def __init__(self, file_path: str):
        """
        Initialize CSV file handler.

        Args:
            file_path: Path to the CSV file
        """
        super().__init__(file_path)

    def read(self) -> Optional[List[Dict[str, Any]]]:
        """
        Read inventory data from CSV file.

        Returns:
            List of dictionaries representing inventory records or None if error
        """
        return self.read_csv()

    def write(self, data: List[Dict[str, Any]]) -> bool:
        """
        Write inventory data to CSV file.

        Args:
            data: List of dictionaries to write as CSV

        Returns:
            bool: True if write successful, False otherwise
        """
        return self.write_csv(data)

    def validate_format(self) -> bool:
        """
        Validate that the CSV file has expected inventory columns.

        Returns:
            bool: True if format is valid, False otherwise
        """
        try:
            # Try to read the first few rows to check format
            with open(self.file_path, 'r') as f:
                # Sniff the dialect to handle different CSV formats
                sample = f.read(1024)
                f.seek(0)
                sniffer = csv.Sniffer()
                dialect = sniffer.sniff(sample)
                f.seek(0)

                reader = csv.DictReader(f, dialect=dialect)
                if not reader.fieldnames:
                    logger.error("CSV file has no headers")
                    return False

                # Check for common inventory columns (at least one should be present)
                expected_columns = [
                    'item_id', 'material_number', 'sku', 'product_code',
                    'description', 'quantity', 'stock', 'inventory',
                    'unit_cost', 'cost', 'price', 'value',
                    'location', 'warehouse', 'bin',
                    'supplier', 'vendor'
                ]

                # Check if any expected column is present in the headers
                headers_lower = [col.lower().strip() for col in reader.fieldnames]
                has_expected_column = any(
                    any(expected in header for expected in expected_columns)
                    for header in headers_lower
                )

                if not has_expected_column:
                    logger.warning(f"CSV file may not contain inventory data. Headers: {reader.fieldnames}")
                    # Not necessarily invalid - could be a different format
                    # We'll still return True but log a warning

                return True
        except Exception as e:
            logger.error(f"Error validating CSV format for {self.file_path}: {e}")
            return False

    def read_inventory_batch(self) -> Optional[List[Dict[str, Any]]]:
        """
        Read inventory batch data specifically formatted for the optimization system.

        Expected columns:
        - item_id: Unique identifier for the item
        - description: Item description
        - quantity_on_hand: Current inventory quantity
        - unit_cost: Cost per unit
        - lead_time: Supplier lead time in days
        - demand_rate: Average daily demand
        - demand_variability: Standard deviation of demand
        - holding_cost_rate: Annual holding cost rate (as decimal)

        Returns:
            List of inventory item dictionaries or None if error
        """
        try:
            data = self.read_csv()
            if not data:
                return None

            # Convert and validate data types
            processed_data = []
            for row in data:
                try:
                    processed_row = {
                        'item_id': str(row.get('item_id', '')),
                        'description': str(row.get('description', '')),
                        'quantity_on_hand': float(row.get('quantity_on_hand', 0)),
                        'unit_cost': float(row.get('unit_cost', 0)),
                        'lead_time': float(row.get('lead_time', 0)),
                        'demand_rate': float(row.get('demand_rate', 0)),
                        'demand_variability': float(row.get('demand_variability', 0)),
                        'holding_cost_rate': float(row.get('holding_cost_rate', 0))
                    }
                    processed_data.append(processed_row)
                except (ValueError, KeyError) as e:
                    logger.warning(f"Skipping invalid row in CSV: {row}. Error: {e}")
                    continue

            logger.info(f"Successfully read {len(processed_data)} inventory items from CSV")
            return processed_data

        except Exception as e:
            logger.error(f"Error reading inventory batch from CSV {self.file_path}: {e}")
            return None

    def write_inventory_batch(self, data: List[Dict[str, Any]]) -> bool:
        """
        Write inventory batch data to CSV file.

        Args:
            data: List of inventory item dictionaries

        Returns:
            bool: True if write successful, False otherwise
        """
        try:
            if not data:
                logger.warning("No inventory data to write to CSV")
                return False

            # Define output columns
            fieldnames = [
                'item_id', 'description', 'quantity_on_hand', 'unit_cost',
                'lead_time', 'demand_rate', 'demand_variability', 'holding_cost_rate'
            ]

            with open(self.file_path, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()

                for row in data:
                    # Ensure all required fields are present
                    output_row = {field: row.get(field, 0 if field not in ['item_id', 'description'] else '')
                                for field in fieldnames}
                    writer.writerow(output_row)

            logger.info(f"Successfully wrote {len(data)} inventory items to CSV {self.file_path}")
            return True

        except Exception as e:
            logger.error(f"Error writing inventory batch to CSV {self.file_path}: {e}")
            return False

# Example usage functions
def create_inventory_csv_template(file_path: str) -> bool:
    """
    Create a CSV template file for inventory data import.

    Args:
        file_path: Path where to create the template

    Returns:
        bool: True if template created successfully
    """
    try:
        template_data = [
            {
                'item_id': 'ITEM001',
                'description': 'Example Item 1',
                'quantity_on_hand': 100.0,
                'unit_cost': 25.50,
                'lead_time': 7.0,
                'demand_rate': 10.0,
                'demand_variability': 2.0,
                'holding_cost_rate': 0.25
            },
            {
                'item_id': 'ITEM002',
                'description': 'Example Item 2',
                'quantity_on_hand': 50.0,
                'unit_cost': 15.75,
                'lead_time': 5.0,
                'demand_rate': 5.0,
                'demand_variability': 1.0,
                'holding_cost_rate': 0.25
            }
        ]

        handler = CSVFileHandler(file_path)
        return handler.write_inventory_batch(template_data)

    except Exception as e:
        logger.error(f"Error creating inventory CSV template: {e}")
        return False