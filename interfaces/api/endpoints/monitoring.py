"""
Monitoring endpoints for the Inventory Optimization System API.
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, Any, List, Optional
import logging
from datetime import datetime

# Import system components
try:
    from ....branches.monitoring import MonitoringProcessor, prepare_dashboard_data
except ImportError:
    # Fallback for different import paths
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
    from branches.monitoring import MonitoringProcessor, prepare_dashboard_data

# Import models
try:
    from ..models.request.monitoring import MonitoringRequest, DashboardRequest
    from ..models.response.monitoring import MonitoringResponse, DashboardResponse, KPIResult, ExceptionResult, RecommendationResult
except ImportError:
    # Fallback for different import paths
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
    from models.request.monitoring import MonitoringRequest, DashboardRequest
    from models.response.monitoring import MonitoringResponse, DashboardResponse, KPIResult, ExceptionResult, RecommendationResult

logger = logging.getLogger(__name__)

# Create router
router = APIRouter()

# Initialize components
monitoring_processor = MonitoringProcessor()


@router.post("/process", response_model=MonitoringResponse)
async def process_monitoring(request: MonitoringRequest):
    """
    Process monitoring data.
    
    Processes execution results from all branches to calculate KPIs, detect exceptions,
    and generate improvement recommendations.
    """
    try:
        logger.info("Processing monitoring data")
        
        # Extract data from request
        execution_results = request.execution_results or []
        optimization_results = request.optimization_results or []
        classification_results = request.classification_results or []
        forecast_results = request.forecast_results or []
        
        # Process through monitoring processor
        monitoring_results = monitoring_processor.process_execution_results(
            execution_results=execution_results,
            optimization_results=optimization_results,
            classification_results=classification_results,
            forecast_results=forecast_results
        )
        
        # Generate dashboard data
        dashboard_data = prepare_dashboard_data(
            execution_results=execution_results,
            optimization_results=optimization_results,
            classification_results=classification_results,
            forecast_results=forecast_results,
            monitoring_history=[monitoring_results] if monitoring_results else []
        )
        
        # Format the response
        response_data = {
            "monitoring_results": monitoring_results,
            "dashboard_data": dashboard_data,
            "processed_at": datetime.now().isoformat(),
            "data_sources": {
                "execution": len(execution_results),
                "optimization": len(optimization_results),
                "classification": len(classification_results),
                "forecast": len(forecast_results)
            }
        }
        
        return MonitoringResponse(
            status="success",
            data=response_data
        )
        
    except Exception as e:
        logger.error(f"Error processing monitoring data: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/dashboard", response_model=DashboardResponse)
async def get_dashboard_data():
    """
    Get dashboard data for visualization.
    
    Returns formatted dashboard data suitable for frontend visualization components.
    """
    try:
        logger.info("Getting dashboard data")
        
        # Get dashboard data (would normally get recent data from the system)
        dashboard_data = prepare_dashboard_data(
            execution_results=[],
            optimization_results=[],
            classification_results=[],
            forecast_results=[],
            monitoring_history=[]
        )
        
        return DashboardResponse(
            status="success",
            data=dashboard_data
        )
        
    except Exception as e:
        logger.error(f"Error getting dashboard data: {e}")
        raise HTTPException(status_code=500, detail=str(e))


