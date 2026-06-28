"""
Execution commands for the Inventory Optimization System CLI.
"""

import json
import logging
from typing import Dict, Any
from ..utils import output_result
from datetime import date

logger = logging.getLogger(__name__)

# Import system components
try:
    from ....branches.execution.processor import ExecutionProcessor
except ImportError:
    # Fallback for different import paths
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
    from branches.execution.processor import ExecutionProcessor

# Initialize components
execution_processor = ExecutionProcessor()


def _make_serializable(obj):
    """Convert an object to a JSON-serializable format."""
    if hasattr(obj, '__dict__'):
        # For objects with __dict__, recursively process their attributes
        result = {}
        for key, value in obj.__dict__.items():
            result[key] = _make_serializable(value)
        return result
    elif isinstance(obj, dict):
        # For dictionaries, recursively process values
        return {key: _make_serializable(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        # For lists, recursively process items
        return [_make_serializable(item) for item in obj]
    elif isinstance(obj, (str, int, float, bool)) or obj is None:
        # Basic types are already serializable
        return obj
    else:
        # For other types, convert to string
        return str(obj)


def process_execution(args) -> int:
    """Process execution command."""
    try:
        # Load data
        if args.data_file:
            with open(args.data_file, 'r') as f:
                data = json.load(f)
        else:
            if args.data:
                data = json.loads(args.data)
            else:
                print("Error: No data provided for execution")
                return 1

        # Process execution
        execution_response = execution_processor.process(
            data=data,
            branch_results={}  # In a real implementation, we'd pass results from other branches
        )
        
        # Make the response JSON serializable
        serializable_response = _make_serializable(execution_response)
        
        output_result(serializable_response, args.output_file)
        return 0
    except Exception as e:
        logger.error(f"Error processing execution: {e}")
        print(f"Error: {e}")
        return 1


def get_execution_status(args) -> int:
    """Get execution status command."""
    try:
        # In a real implementation, this would retrieve actual execution status from the system
        status_data = {
            "active_orders": 0,
            "pending_recommendations": 0,
            "completed_today": 0,
            "valuation": {
                "total_order_value": 0.0,
                "total_inventory_value": 0.0
            },
            "last_updated": "2026-06-21T12:00:00Z"
        }
        
        output_result(status_data, args.output_file)
        return 0
    except Exception as e:
        logger.error(f"Error getting execution status: {e}")
        print(f"Error: {e}")
        return 1
