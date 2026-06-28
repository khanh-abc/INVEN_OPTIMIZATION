"""
Execution endpoints for the Inventory Optimization System API.
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, Any
import logging
from datetime import datetime, date

# Import system components
try:
    from ....branches.execution.processor import ExecutionProcessor
except ImportError:
    # Fallback for different import paths
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
    from branches.execution.processor import ExecutionProcessor

# Import models
try:
    from ..models.request.execution import ExecutionRequest, ExecutionStatusRequest
    from ..models.response.execution import ExecutionResponse, ExecutionResult
except ImportError:
    # Fallback for different import paths
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
    from models.request.execution import ExecutionRequest, ExecutionStatusRequest
    from models.response.execution import ExecutionResponse, ExecutionResult

logger = logging.getLogger(__name__)

# Create router
router = APIRouter()

# Initialize components
execution_processor = ExecutionProcessor()


@router.post("/process", response_model=ExecutionResponse)
async def process_execution(request: ExecutionRequest):
    """
    Process execution recommendations.
    
    Processes execution recommendations to generate purchase orders, production orders,
    or other execution actions.
    """
    try:
        logger.info("Processing execution recommendations")
        
        # Get the data for execution
        data = request.data
        
        # Process execution using the execution processor
        execution_results = execution_processor.process(
            data=data,
            branch_results={}  # In a real implementation, we'd pass results from other branches
        )
        
        # Format the response
        response_data = {
            "execution_results": execution_results if isinstance(execution_results, list) else [execution_results],
            "execution_type": request.execution_type,
            "priority": request.priority,
            "processed_count": len(execution_results) if isinstance(execution_results, list) else 1,
            "timestamp": datetime.now().isoformat()
        }
        
        return ExecutionResponse(
            status="success",
            data=response_data
        )
        
    except Exception as e:
        logger.error(f"Error processing execution: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/status", response_model=ExecutionResponse)
async def get_execution_status():
    """
    Get execution status.
    
    Returns current execution status including active orders, pending recommendations, etc.
    """
    try:
        logger.info("Getting execution status")
        
        # In a real implementation, this would retrieve actual execution status from the system
        
        status_data = {
            "active_orders": 0,
            "pending_recommendations": 0,
            "completed_today": 0,
            "valuation": {
                "total_order_value": 0.0,
                "total_inventory_value": 0.0
            },
            "last_updated": datetime.now().isoformat()
        }
        
        return ExecutionResponse(
            status="success",
            data=status_data
        )
        
    except Exception as e:
        logger.error(f"Error getting execution status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


