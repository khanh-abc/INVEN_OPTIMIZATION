"""
Request models for monitoring endpoints.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import date, datetime


class MonitoringRequest(BaseModel):
    """Request model for processing monitoring data."""
    execution_results: Optional[List[Dict[str, Any]]] = Field(None, description="Execution results data")
    optimization_results: Optional[List[Dict[str, Any]]] = Field(None, description="Optimization results data")
    classification_results: Optional[List[Dict[str, Any]]] = Field(None, description="Classification results data")
    forecast_results: Optional[List[Dict[str, Any]]] = Field(None, description="Forecast results data")
    time_period: Optional[str] = Field("daily", description="Time period for monitoring: hourly, daily, weekly, monthly")


class DashboardRequest(BaseModel):
    """Request model for getting dashboard data."""
    refresh: Optional[bool] = Field(False, description="Whether to force refresh of cached data")
    include_history: Optional[bool] = Field(True, description="Whether to include historical data")


