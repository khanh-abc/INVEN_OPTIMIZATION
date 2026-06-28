"""
Optimization commands for the Inventory Optimization System CLI.
"""

import json
import logging
from typing import Dict, Any
from ..utils import output_result

logger = logging.getLogger(__name__)

# Import system components
try:
    from ....branches.optimization.processor import OptimizationProcessor
except ImportError:
    # Fallback for different import paths
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
    from branches.optimization.processor import OptimizationProcessor

# Initialize components
optimization_processor = OptimizationProcessor()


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


def run_optimization(args) -> int:
    """Run optimization command."""
    try:
        # Load data
        if args.data_file:
            with open(args.data_file, 'r') as f:
                data = json.load(f)
        else:
            if args.data:
                data = json.loads(args.data)
            else:
                print("Error: No data provided for optimization")
                return 1

        # Run optimization
        optimization_results = optimization_processor.process(
            data=data,
            branch_results={}  # In a real implementation, we'd pass results from other branches
        )
        
        # Make the results JSON serializable
        serializable_results = _make_serializable(optimization_results)
        
        output_result(serializable_results, args.output_file)
        return 0
    except Exception as e:
        logger.error(f"Error running optimization: {e}")
        print(f"Error: {e}")
        return 1


def get_optimization_recommendations(args) -> int:
    """Get optimization recommendations command."""
    try:
        # In a real implementation, this would retrieve stored optimization recommendations
        recommendations_data = {
            "recommendations": [],
            "count": 0,
            "last_updated": "2026-06-21T12:00:00Z",
            "message": "Optimization recommendations would be retrieved from stored results"
        }
        
        output_result(recommendations_data, args.output_file)
        return 0
    except Exception as e:
        logger.error(f"Error getting optimization recommendations: {e}")
        print(f"Error: {e}")
        return 1


