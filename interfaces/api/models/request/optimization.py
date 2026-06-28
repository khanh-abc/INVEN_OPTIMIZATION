"""
Request models for optimization endpoints.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import date


class OptimizationRequest(BaseModel):
    """Request model for running optimization."""
    data: Dict[str, Any] = Field(..., description="Inventory data for optimization")
    optimization_type: Optional[str] = Field("eoq", description="Type of optimization: eoq, safety_stock, reorder_point, etc.")
    constraints: Optional[Dict[str, Any]] = Field(None, description="Constraints to apply to optimization")
    service_level: Optional[float] = Field(0.95, description="Target service level (0-1)")


class OptimizationUpdateRequest(BaseModel):
    """Request model for updating optimization parameters."""
    item_id: str = Field(..., description="Item ID to update")
    parameters: Dict[str, Any] = Field(..., description="Optimization parameters to update")


