"""
Response models for monitoring endpoints.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, date


class KPIResult(BaseModel):
    """Key Performance Indicator result."""
    name: str
    value: float
    target: Optional[float] = None
    unit: str
    trend: str  # improving, declining, stable
    status: str  # good, warning, critical


class ExceptionResult(BaseModel):
    """Exception detection result."""
    exception_id: str
    item_id: str
    exception_type: str
    severity: str  # info, warning, error, critical
    description: str
    detected_at: date
    expected_resolution: Optional[date] = None


class RecommendationResult(BaseModel):
    """Improvement recommendation result."""
    recommendation_id: str
    item_id: str
    title: str
    description: str
    expected_impact: str
    priority: str  # low, medium, high, critical
    estimated_savings: Optional[float] = None


class MonitoringResponse(BaseModel):
    """Response model for monitoring results."""
    status: str = Field(..., description="Response status: success or error")
    data: Dict[str, Any] = Field(..., description="Monitoring results")
    timestamp: datetime = Field(default_factory=datetime.now, description="Response timestamp")


class DashboardResponse(BaseModel):
    """Response model for dashboard data."""
    status: str = Field(..., description="Response status: success or error")
    data: Dict[str, Any] = Field(..., description="Dashboard data for visualization")
    timestamp: datetime = Field(default_factory=datetime.now, description="Response timestamp")


