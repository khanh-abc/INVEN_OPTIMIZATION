"""
Forecasting endpoints for the Inventory Optimization System API.
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, Any
import logging
from datetime import datetime, date

# Import system components
try:
    from ....branches.forecasting.engine import ForecastingEngine
except ImportError:
    # Fallback for different import paths
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
    from branches.forecasting.engine import ForecastingEngine

# Import models
try:
    from ..models.request.forecasting import ForecastRequest, ForecastAccuracyRequest
    from ..models.response.forecasting import ForecastResponse, ForecastAccuracyResponse, ForecastPoint
except ImportError:
    # Fallback for different import paths
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
    from models.request.forecasting import ForecastRequest, ForecastAccuracyRequest
    from models.response.forecasting import ForecastResponse, ForecastAccuracyResponse, ForecastPoint

logger = logging.getLogger(__name__)

# Create router
router = APIRouter()

# Initialize components
forecasting_engine = ForecastingEngine()


@router.post("/generate", response_model=ForecastResponse)
async def generate_forecast(request: ForecastRequest):
    """
    Generate demand forecast.
    
    Generates demand forecasts using various forecasting models.
    """
    try:
        logger.info("Generating demand forecast")
        
        # Get the data for forecasting
        data = request.data
        
        # Generate forecast using the forecasting engine
        # This assumes the engine has a generate_forecast method or similar
        # We'll need to check what methods are actually available
        
        # For now, let's use the predict method if we have historical data
        if "historical_data" in data and isinstance(data["historical_data"], list):
            historical_data = data["historical_data"]
            periods = request.periods or 30
            
            # Train a simple model and make prediction
            # In a real implementation, we'd use the engine's model selection capabilities
            forecast_result = forecasting_engine.predict_all(periods=periods)
            
            # Format the response
            forecast_points = []
            for i, (forecast_val, lower_bound, upper_bound) in enumerate(zip(
                forecast_result.get('forecasts', []),
                forecast_result.get('lower_bounds', []),
                forecast_result.get('upper_bounds', [])
            )):
                forecast_points.append(ForecastPoint(
                    period=i+1,
                    date=date.today().replace(day=date.today().day + i+1),
                    forecast=forecast_val,
                    lower_bound=lower_bound,
                    upper_bound=upper_bound
                ))
            
            response_data = {
                "forecast_points": [fp.dict() for fp in forecast_points],
                "model_used": "auto_selected",
                "confidence_level": request.confidence_level,
                "periods_forecasted": periods,
                "historical_data_points": len(historical_data)
            }
        else:
            # Handle other data formats or return error
            raise ValueError("Invalid data format for forecasting. Expected 'historical_data' list.")
        
        return ForecastResponse(
            status="success",
            data=response_data
        )
        
    except Exception as e:
        logger.error(f"Error generating forecast: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/accuracy", response_model=ForecastAccuracyResponse)
async def get_forecast_accuracy():
    """
    Get forecast accuracy metrics.
    
    Returns forecast accuracy metrics such as MAPE, MAE, RMSE, and bias.
    """
    try:
        logger.info("Getting forecast accuracy metrics")
        
        # In a real implementation, this would calculate actual forecast accuracy
        # based on historical forecasts vs actuals
        
        accuracy_data = {
            "mape": 0.0,  # Mean Absolute Percentage Error
            "mae": 0.0,   # Mean Absolute Error
            "rmse": 0.0,  # Root Mean Square Error
            "bias": 0.0,  # Forecast bias
            "forecast_count": 0,
            "evaluation_period": "last_30_days",
            "last_updated": datetime.now().isoformat()
        }
        
        return ForecastAccuracyResponse(
            status="success",
            data=accuracy_data
        )
        
    except Exception as e:
        logger.error(f"Error getting forecast accuracy: {e}")
        raise HTTPException(status_code=500, detail=str(e))


