"""
Inventory management commands for the Inventory Optimization System CLI.
"""

import json
import logging
from typing import Dict, Any
from ..utils import output_result

logger = logging.getLogger(__name__)

# Import system components
try:
    from ....branches.data_validation.validator import InventoryDataValidator
except ImportError:
    # Fallback for different import paths
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
    from branches.data_validation.validator import InventoryDataValidator

# Initialize components
data_validator = InventoryDataValidator()


def validate_inventory_data(args) -> int:
    """Validate inventory data command."""
    try:
        # Load data from file if provided
        if args.data_file:
            with open(args.data_file, 'r') as f:
                data = json.load(f)
        else:
            # Use sample data or stdin
            if args.data:
                data = json.loads(args.data)
            else:
                print("Error: No data provided. Use --data or --data-file")
                return 1

        # Validate the data
        is_valid, validation_results = data_validator.validate_item_data(data)
        
        # Format results for output
        results = {
            "is_valid": is_valid,
            "validation_results": [
                {
                    "is_valid": result.is_valid,
                    "field_name": result.field_name,
                    "message": result.message,
                    "severity": result.severity.value,
                    "suggested_value": result.suggested_value
                }
                for result in validation_results
            ],
            "total_checks": len(validation_results),
            "passed_checks": sum(1 for v in validation_results if v.is_valid),
            "failed_checks": sum(1 for v in validation_results if not v.is_valid)
        }
        
        output_result(results, args.output_file)
        return 0
    except Exception as e:
        logger.error(f"Error validating data: {e}")
        print(f"Error: {e}")
        return 1


def get_inventory_summary(args) -> int:
    """Get inventory summary command."""
    try:
        # In a real implementation, this would fetch actual inventory data
        summary_data = {
            "total_items": 0,
            "total_value": 0.0,
            "categories": {
                "raw_materials": 0,
                "work_in_progress": 0,
                "finished_goods": 0,
                "maintenance_repair_operations": 0
            },
            "status_distribution": {
                "active": 0,
                "obsolete": 0,
                "excess": 0,
                "shortage": 0
            },
            "last_updated": "2026-06-21T12:00:00Z"
        }
        
        output_result(summary_data, args.output_file)
        return 0
    except Exception as e:
        logger.error(f"Error getting inventory summary: {e}")
        print(f"Error: {e}")
        return 1


