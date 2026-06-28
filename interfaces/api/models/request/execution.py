"""
Request models for execution endpoints.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import date, datetime


class ExecutionRequest(BaseModel):
    """Request model for processing execution."""
    data: Dict[str, Any] = Field(..., description="Execution data to process")
    execution_type: Optional[str] = Field("procurement", description="Type of execution: procurement, production, distribution")
    priority: Optional[str] = Field("normal", description="Priority level: low, normal, high, urgent")


class ExecutionStatusRequest(BaseModel):
    """Request model for getting execution status."""
    item_ids: Optional[List[str]] = Field(None, description="Specific item IDs to get status for")
    start_date: Optional[date] = Field(None, description="Start date for status query")
    end_date: Optional[date] = Field(None, description="End date for status query")


