"""
Request models for forecasting endpoints.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any, Union
from datetime import datetime, date


class ForecastRequest(BaseModel):
    """Request model for generating forecasts."""
    data: Dict[str, Any] = Field(..., description="Historical data for forecasting")
    model_type: Optional[str] = Field("auto", description="Forecasting model to use")
    periods: Optional[int] = Field(30, description="Number of periods to forecast")
    confidence_level: Optional[float] = Field(0.95, description="Confidence level for prediction intervals")


class ForecastAccuracyRequest(BaseModel):
    """Request model for getting forecast accuracy."""
    item_ids: Optional[List[str]] = Field(None, description="Specific item IDs to get accuracy for")
    start_date: Optional[date] = Field(None, description="Start date for accuracy calculation")
    end_date: Optional[date] = Field(None, description="End date for accuracy calculation")


