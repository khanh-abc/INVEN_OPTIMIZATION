"""
Monitoring commands for the Inventory Optimization System CLI.
"""

import json
import logging
from typing import Dict, Any, List, Optional
from ..utils import output_result
from datetime import date

logger = logging.getLogger(__name__)

# Import system components
try:
    from ....branches.monitoring import MonitoringProcessor, prepare_dashboard_data
except ImportError:
    # Fallback for different import paths
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
    from branches.monitoring import MonitoringProcessor, prepare_dashboard_data

# Initialize components
monitoring_processor = MonitoringProcessor()


def process_monitoring(args) -> int:
    """Process monitoring command."""
    try:
        # Load data files
        execution_results = []
        optimization_results = []
        classification_results = []
        forecast_results = []

        if args.execution_file:
            with open(args.execution_file, 'r') as f:
                data = json.load(f)
                # Ensure it's a list
                if isinstance(data, list):
                    execution_results = data
                else:
                    execution_results = [data]
                    
        if args.optimization_file:
            with open(args.optimization_file, 'r') as f:
                data = json.load(f)
                # Ensure it's a list
                if isinstance(data, list):
                    optimization_results = data
                else:
                    optimization_results = [data]
                    
        if args.classification_file:
            with open(args.classification_file, 'r') as f:
                data = json.load(f)
                # Ensure it's a list
                if isinstance(data, list):
                    classification_results = data
                else:
                    classification_results = [data]
                    
        if args.forecast_file:
            with open(args.forecast_file, 'r') as f:
                data = json.load(f)
                # Ensure it's a list
                if isinstance(data, list):
                    forecast_results = data
                else:
                    forecast_results = [data]

        # Process monitoring
        monitoring_results = monitoring_processor.process_execution_results(
            execution_results=execution_results,
            optimization_results=optimization_results,
            classification_results=classification_results,
            forecast_results=forecast_results
        )

        # Generate dashboard data
        dashboard_data = prepare_dashboard_data(
            execution_results=execution_results,
            optimization_results=optimization_results,
            classification_results=classification_results,
            forecast_results=forecast_results,
            monitoring_history=[monitoring_results] if monitoring_results else []
        )

        # Output results
        output = {
            "monitoring_results": monitoring_results,
            "dashboard_data": dashboard_data,
            "processed_at": "2026-06-21T12:00:00Z"
        }

        if args.output_file:
            with open(args.output_file, 'w') as f:
                json.dump(output, f, indent=2)
            print(f"Results written to {args.output_file}")
        else:
            print(json.dumps(output, indent=2))

        return 0
    except Exception as e:
        logger.error(f"Error processing monitoring: {e}")
        print(f"Error: {e}")
        return 1


def get_dashboard_data(args) -> int:
    """Get dashboard data command."""
    try:
        # Generate dashboard data (would normally get from system)
        dashboard_data = prepare_dashboard_data(
            execution_results=[],
            optimization_results=[],
            classification_results=[],
            forecast_results=[],
            monitoring_history=[]
        )

        if args.output_file:
            with open(args.output_file, 'w') as f:
                json.dump(dashboard_data, f, indent=2)
            print(f"Dashboard data written to {args.output_file}")
        else:
            print(json.dumps(dashboard_data, indent=2))

        return 0
    except Exception as e:
        logger.error(f"Error generating dashboard: {e}")
        print(f"Error: {e}")
        return 1
