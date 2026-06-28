"""
Response models for forecasting endpoints.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, date


class ForecastPoint(BaseModel):
    """Single forecast point."""
    period: int
    date: date
    forecast: float
    lower_bound: Optional[float] = None
    upper_bound: Optional[float] = None


class ForecastResponse(BaseModel):
    """Response model for forecast generation."""
    status: str = Field(..., description="Response status: success or error")
    data: Dict[str, Any] = Field(..., description="Forecast results")
    timestamp: datetime = Field(default_factory=datetime.now, description="Response timestamp")


class ForecastAccuracyResponse(BaseModel):
    """Response model for forecast accuracy."""
    status: str = Field(..., description="Response status: success or error")
    data: Dict[str, Any] = Field(..., description="Forecast accuracy metrics")
    timestamp: datetime = Field(default_factory=datetime.now, description="Response timestamp")


