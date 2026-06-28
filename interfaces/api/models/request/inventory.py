"""
Request models for inventory management endpoints.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class InventoryDataRequest(BaseModel):
    """Request model for inventory data validation."""
    data: Dict[str, Any] = Field(..., description="Inventory data to validate")
    validation_level: Optional[str] = Field("standard", description="Validation level: basic, standard, strict")


class InventorySummaryRequest(BaseModel):
    """Request model for inventory summary."""
    filters: Optional[Dict[str, Any]] = Field(None, description="Filters to apply to inventory data")
    include_values: Optional[bool] = Field(True, description="Whether to include monetary values")


