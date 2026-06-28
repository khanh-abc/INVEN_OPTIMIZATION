"""
Response models for optimization endpoints.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class OptimizationResult(BaseModel):
    """Single optimization result."""
    item_id: str
    parameter_name: str
    recommended_value: float
    current_value: Optional[float] = None
    unit: str
    confidence: Optional[float] = None


class OptimizationResponse(BaseModel):
    """Response model for optimization results."""
    status: str = Field(..., description="Response status: success or error")
    data: Dict[str, Any] = Field(..., description="Optimization results")
    timestamp: datetime = Field(default_factory=datetime.now, description="Response timestamp")


