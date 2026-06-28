"""
JSON File Handler for Inventory Optimization System
Handles import/export of inventory data in JSON format.
"""

from typing import Dict, Any, List, Optional, Union
from ..base import BaseFileHandler
import json
import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

class JSONFileHandler(BaseFileHandler):
    """
    JSON file handler for inventory data import/export.
    Supports reading and writing inventory-related JSON files.
    """

    def __init__(self, file_path: str):
        """
        Initialize JSON file handler.

        Args:
            file_path: Path to the JSON file
        """
        super().__init__(file_path)

    def read(self) -> Optional[Union[Dict[str, Any], List[Dict[str, Any]]]]:
        """
        Read inventory data from JSON file.

        Returns:
            Union[Dict, List[Dict]]: Data read from JSON file or None if error
        """
        try:
            with open(self.file_path, 'r') as f:
                data = json.load(f)
            
            logger.info(f"Successfully read JSON data from {self.file_path}")
            return data
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON format in {self.file_path}: {e}")
            return None
        except Exception as e:
            logger.error(f"Error reading JSON from {self.file_path}: {e}")
            return None

    def write(self, data: Any) -> bool:
        """
        Write inventory data to JSON file.

        Args:
            data: Data to write to JSON file (dict, list, or other JSON-serializable object)

        Returns:
            bool: True if write successful, False otherwise
        """
        try:
            # Ensure directory exists
            import os
            os.makedirs(os.path.dirname(self.file_path) if os.path.dirname(self.file_path) else '.', exist_ok=True)
            
            with open(self.file_path, 'w') as f:
                json.dump(data, f, indent=2, default=self._json_serializer)
            
            logger.info(f"Successfully wrote JSON data to {self.file_path}")
            return True
        except Exception as e:
            logger.error(f"Error writing JSON to {self.file_path}: {e}")
            return False

    def validate_format(self) -> bool:
        """
        Validate that the JSON file has expected inventory structure.

        Returns:
            bool: True if format is valid, False otherwise
        """
        try:
            with open(self.file_path, 'r') as f:
                data = json.load(f)
            
            # Check if it's a valid JSON structure
            if not isinstance(data, (dict, list)):
                logger.error(f"JSON file {self.file_path} does not contain a dict or list")
                return False
            
            # For dictionaries, check if it looks like inventory data
            if isinstance(data, dict):
                # Look for common inventory-related keys
                inventory_indicators = [
                    'items', 'inventory', 'stock', 'products', 'catalog',
                    'item_id', 'product_id', 'sku', 'quantity', 'stock_level'
                ]
                
                # Check top-level keys
                has_inventory_key = any(key.lower() in ''.join(str(k).lower() for k in data.keys()) 
                                      for key in inventory_indicators)
                
                # Check if any values are lists/dicts that might contain inventory items
                has_nested_structure = any(isinstance(v, (list, dict)) and len(str(v)) > 10 
                                         for v in data.values())
                
                if not has_inventory_key and not has_nested_structure:
                    logger.warning(f"JSON file {self.file_path} may not contain inventory data")
                    # Not necessarily invalid - could be config or metadata
            
            # For lists, check if items look like inventory records
            elif isinstance(data, list) and len(data) > 0:
                # Check first few items for inventory-like structure
                sample_size = min(3, len(data))
                sample_items = data[:sample_size]
                
                inventory_fields = [
                    'item_id', 'product_id', 'sku', 'id', 'code',
                    'name', 'description', 'title',
                    'quantity', 'stock', 'qty', 'amount',
                    'price', 'cost', 'value', 'unit_price',
                    'category', 'type', 'group', 'classification'
                ]
                
                items_with_inventory_fields = 0
                for item in sample_items:
                    if isinstance(item, dict):
                        item_keys = set(str(k).lower() for k in item.keys())
                        if any(field in item_keys for field in inventory_fields):
                            items_with_inventory_fields += 1
                
                # If at least half the sample items have inventory-like fields, consider it valid
                if items_with_inventory_fields < sample_size // 2 and sample_size > 0:
                    logger.warning(f"JSON file {self.file_path} may not contain inventory data")
                    # Still return True as it might be valid for other purposes
            
            return True
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON format in {self.file_path}: {e}")
            return False
        except Exception as e:
            logger.error(f"Error validating JSON format for {self.file_path}: {e}")
            return False

    def read_inventory_catalog(self) -> Optional[List[Dict[str, Any]]]:
        """
        Read inventory catalog specifically formatted for the optimization system.

        Expected format:
        [
            {
                "item_id": "unique_identifier",
                "description": "Item description",
                "category": "Item category",
                "unit_cost": 25.50,
                "lead_time": 7,
                "demand_rate": 10.0,
                "holding_cost_rate": 0.25
            },
            ...
        ]
        Also handles our internal format:
        {
            "inventory_catalog": [...],
            "metadata": {...}
        }

        Returns:
            List of inventory item dictionaries or None if error
        """
        try:
            data = self.read()
            if data is None:
                return None
            
            inventory_list = None
            
            # Handle our internal format with metadata
            if isinstance(data, dict) and 'inventory_catalog' in data:
                if isinstance(data['inventory_catalog'], list):
                    inventory_list = data['inventory_catalog']
            # Handle direct list format
            elif isinstance(data, list):
                inventory_list = data
            # Handle dictionary with common inventory keys
            elif isinstance(data, dict):
                # Look for common keys that might contain the inventory list
                possible_keys = ['items', 'inventory', 'products', 'catalog', 'data', 'records', 'inventory_list']
                
                for key in possible_keys:
                    if key in data and isinstance(data[key], list):
                        inventory_list = data[key]
                        break
                
                # If no standard key found, check if the dict itself represents a single item
                if inventory_list is None:
                    # Check if this dict looks like an inventory item
                    item_indicators = ['item_id', 'product_id', 'sku', 'description', 'quantity']
                    if any(indicator in data for indicator in item_indicators):
                        # This looks like an inventory item - wrap it in a list
                        inventory_list = [data]
            
            if inventory_list is None:
                logger.warning(f"Could not find inventory list in JSON {self.file_path}")
                return None
            
            # Validate and normalize inventory items
            validated_items = []
            for i, item in enumerate(inventory_list):
                if not isinstance(item, dict):
                    logger.warning(f"Skipping non-dict item at index {i} in {self.file_path}")
                    continue
                
                try:
                    validated_item = {
                        'item_id': str(item.get('item_id', item.get('product_id', item.get('sku', f'ITEM_{i:03d}')))),
                        'description': str(item.get('description', item.get('name', item.get('title', 'No description')))),
                        'category': str(item.get('category', item.get('type', item.get('group', 'UNCATEGORIZED')))),
                        'unit_cost': float(item.get('unit_cost', item.get('cost', item.get('unit_price', 0.0)))),
                        'lead_time': float(item.get('lead_time', item.get('delivery_time', item.get('lead_days', 0)))),
                        'demand_rate': float(item.get('demand_rate', item.get('demand', item.get('avg_daily_demand', 0.0)))),
                        'holding_cost_rate': float(item.get('holding_cost_rate', item.get('carrying_cost', item.get('hc_rate', 0.25))))
                    }
                    validated_items.append(validated_item)
                except (ValueError, TypeError) as e:
                    logger.warning(f"Skipping invalid inventory item at index {i}: {e}")
                    continue
            
            logger.info(f"Successfully read {len(validated_items)} inventory items from JSON catalog")
            return validated_items if validated_items else None
            
        except Exception as e:
            logger.error(f"Error reading inventory catalog from JSON {self.file_path}: {e}")
            return None

    def write_inventory_catalog(self, data: List[Dict[str, Any]]) -> bool:
        """
        Write inventory catalog to JSON file.

        Args:
            data: List of inventory item dictionaries

        Returns:
            bool: True if write successful, False otherwise
        """
        try:
            if not data:
                logger.warning("No inventory data to write to JSON")
                return False
            
            # Validate input data
            validated_data = []
            for item in data:
                if not isinstance(item, dict):
                    logger.error(f"Invalid item type in inventory data: {type(item)}")
                    return False
                
                # Ensure required fields are present with defaults
                validated_item = {
                    'item_id': str(item.get('item_id', '')),
                    'description': str(item.get('description', '')),
                    'category': str(item.get('category', 'UNCATEGORIZED')),
                    'unit_cost': float(item.get('unit_cost', 0.0)),
                    'lead_time': float(item.get('lead_time', 0.0)),
                    'demand_rate': float(item.get('demand_rate', 0.0)),
                    'holding_cost_rate': float(item.get('holding_cost_rate', 0.25))
                }
                validated_data.append(validated_item)
            
            # Write as a JSON array with metadata
            output_data = {
                "inventory_catalog": validated_data,
                "metadata": {
                    "record_count": len(validated_data),
                    "generated_at": datetime.now(timezone.utc).isoformat(),
                    "format_version": "1.0"
                }
            }
            
            return self.write(output_data)
            
        except Exception as e:
            logger.error(f"Error writing inventory catalog to JSON {self.file_path}: {e}")
            return False

    def _json_serializer(self, obj):
        """
        Custom JSON serializer for objects not serializable by default json code.

        Args:
            obj: Object to serialize

        Returns:
            String representation of the object
        """
        if isinstance(obj, datetime):
            return obj.isoformat()
        raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")
