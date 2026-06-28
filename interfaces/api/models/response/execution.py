"""
Response models for execution endpoints.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, date


class ExecutionResult(BaseModel):
    """Single execution result."""
    item_id: str
    action_taken: str
    quantity: float
    cost: float
    timestamp: date
    status: str


class ExecutionResponse(BaseModel):
    """Response model for execution results."""
    status: str = Field(..., description="Response status: success or error")
    data: Dict[str, Any] = Field(..., description="Execution results")
    timestamp: datetime = Field(default_factory=datetime.now, description="Response timestamp")


