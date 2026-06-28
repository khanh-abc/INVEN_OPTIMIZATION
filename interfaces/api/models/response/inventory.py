"""
Response models for inventory management endpoints.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class ValidationResult(BaseModel):
    """Response model for validation results."""
    is_valid: bool
    field_name: str
    message: str
    severity: str
    suggested_value: Optional[Any] = None


class InventoryValidationResponse(BaseModel):
    """Response model for inventory data validation."""
    status: str = Field(..., description="Response status: success or error")
    data: Dict[str, Any] = Field(..., description="Validation results")
    timestamp: datetime = Field(default_factory=datetime.now, description="Response timestamp")


class InventorySummaryResponse(BaseModel):
    """Response model for inventory summary."""
    status: str = Field(..., description="Response status: success or error")
    data: Dict[str, Any] = Field(..., description="Inventory summary data")
    timestamp: datetime = Field(default_factory=datetime.now, description="Response timestamp")


