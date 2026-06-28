"""
Optimization endpoints for the Inventory Optimization System API.
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, Any
import logging
from datetime import datetime

# Import system components
try:
    from ....branches.optimization.processor import OptimizationProcessor
except ImportError:
    # Fallback for different import paths
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
    from branches.optimization.processor import OptimizationProcessor

# Import models
try:
    from ..models.request.optimization import OptimizationRequest, OptimizationUpdateRequest
    from ..models.response.optimization import OptimizationResponse, OptimizationResult
except ImportError:
    # Fallback for different import paths
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
    from models.request.optimization import OptimizationRequest, OptimizationUpdateRequest
    from models.response.optimization import OptimizationResponse, OptimizationResult

logger = logging.getLogger(__name__)

# Create router
router = APIRouter()

# Initialize components
optimization_processor = OptimizationProcessor()


@router.post("/run", response_model=OptimizationResponse)
async def run_optimization(request: OptimizationRequest):
    """
    Run inventory optimization.
    
    Runs inventory optimization algorithms to calculate optimal order quantities,
    safety stock levels, reorder points, etc.
    """
    try:
        logger.info("Running inventory optimization")
        
        # Get the data for optimization
        data = request.data
        
        # Run optimization using the optimization processor
        # The processor expects data and branch_results parameters
        optimization_results = optimization_processor.process(
            data=data,
            branch_results={}  # In a real implementation, we'd pass results from other branches
        )
        
        # Format the response
        response_data = {
            "optimization_results": optimization_results,
            "optimization_type": request.optimization_type,
            "constraints_applied": request.constraints is not None,
            "service_level_target": request.service_level,
            "timestamp": datetime.now().isoformat()
        }
        
        return OptimizationResponse(
            status="success",
            data=response_data
        )
        
    except Exception as e:
        logger.error(f"Error running optimization: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/recommendations", response_model=OptimizationResponse)
async def get_optimization_recommendations():
    """
    Get current optimization recommendations.
    
    Returns current optimization recommendations for all items.
    """
    try:
        logger.info("Getting optimization recommendations")
        
        # In a real implementation, this would retrieve stored optimization recommendations
        # For now, we'll return a placeholder response
        
        recommendations_data = {
            "recommendations": [],
            "count": 0,
            "last_updated": datetime.now().isoformat(),
            "message": "Optimization recommendations would be retrieved from stored results"
        }
        
        return OptimizationResponse(
            status="success",
            data=recommendations_data
        )
        
    except Exception as e:
        logger.error(f"Error getting optimization recommendations: {e}")
        raise HTTPException(status_code=500, detail=str(e))


