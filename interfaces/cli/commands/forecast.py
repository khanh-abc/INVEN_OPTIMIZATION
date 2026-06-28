"""
Forecasting commands for the Inventory Optimization System CLI.
"""

import json
import logging
from typing import Dict, Any
from ..utils import output_result
from datetime import date

logger = logging.getLogger(__name__)

# Import system components
try:
    from ....branches.forecasting.engine import ForecastingEngine
except ImportError:
    # Fallback for different import paths
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
    from branches.forecasting.engine import ForecastingEngine

# Initialize components
forecasting_engine = ForecastingEngine()


def generate_forecast(args) -> int:
    """Generate forecast command."""
    try:
        # Load data
        if args.data_file:
            with open(args.data_file, 'r') as f:
                data = json.load(f)
        else:
            if args.data:
                data = json.loads(args.data)
            else:
                print("Error: No data provided for forecasting")
                return 1

        # Generate forecast
        # For simplicity, we'll assume the data contains historical_data
        if "historical_data" in data and isinstance(data["historical_data"], list):
            historical_data = data["historical_data"]
            periods = getattr(args, 'periods', 30) or 30
            
            # Use the forecasting engine to make predictions
            forecast_result = forecasting_engine.predict_all(periods=periods)
            
            # Format results
            results = {
                "forecast_result": forecast_result,
                "periods_forecasted": periods,
                "historical_data_points": len(historical_data),
                "generated_at": "2026-06-21T12:00:00Z"
            }
        else:
            print("Error: Data must contain 'historical_data' list for forecasting")
            return 1

        output_result(results, args.output_file)
        return 0
    except Exception as e:
        logger.error(f"Error generating forecast: {e}")
        print(f"Error: {e}")
        return 1


def get_forecast_accuracy(args) -> int:
    """Get forecast accuracy command."""
    try:
        # In a real implementation, this would calculate actual forecast accuracy
        accuracy_data = {
            "mape": 0.0,
            "mae": 0.0,
            "rmse": 0.0,
            "bias": 0.0,
            "forecast_count": 0,
            "evaluation_period": "last_30_days",
            "calculated_at": "2026-06-21T12:00:00Z"
        }
        
        output_result(accuracy_data, args.output_file)
        return 0
    except Exception as e:
        logger.error(f"Error getting forecast accuracy: {e}")
        print(f"Error: {e}")
        return 1


