"""
Inventory management endpoints for the Inventory Optimization System API.
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any
import logging
from datetime import datetime

# Import system components
try:
    from ....branches.data_validation.validator import InventoryDataValidator
except ImportError:
    # Fallback for different import paths
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
    from branches.data_validation.validator import InventoryDataValidator

# Import models
try:
    from ..models.request.inventory import InventoryDataRequest, InventorySummaryRequest
    from ..models.response.inventory import InventoryValidationResponse, InventorySummaryResponse, ValidationResult
except ImportError:
    # Fallback for different import paths
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
    from models.request.inventory import InventoryDataRequest, InventorySummaryRequest
    from models.response.inventory import InventoryValidationResponse, InventorySummaryResponse, ValidationResult

logger = logging.getLogger(__name__)

# Create router
router = APIRouter()

# Initialize components
data_validator = InventoryDataValidator()


@router.post("/validate", response_model=InventoryValidationResponse)
async def validate_inventory_data(request: InventoryDataRequest):
    """
    Validate inventory data.
    
    Validates inventory data according to business rules and data quality standards.
    """
    try:
        logger.info("Validating inventory data")
        
        # Get the data to validate
        data = request.data
        
        # Validate using the data validator
        is_valid, validation_results = data_validator.validate_item_data(data)
        
        # Convert validation results to response format
        validation_list = []
        for result in validation_results:
            validation_list.append(ValidationResult(
                is_valid=result.is_valid,
                field_name=result.field_name,
                message=result.message,
                severity=result.severity.value,
                suggested_value=result.suggested_value
            ))
        
        # Prepare response
        response_data = {
            "is_valid": is_valid,
            "validation_results": [v.dict() for v in validation_list],
            "total_checks": len(validation_results),
            "passed_checks": sum(1 for v in validation_results if v.is_valid),
            "failed_checks": sum(1 for v in validation_results if not v.is_valid)
        }
        
        return InventoryValidationResponse(
            status="success",
            data=response_data
        )
        
    except Exception as e:
        logger.error(f"Error validating inventory data: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/summary", response_model=InventorySummaryResponse)
async def get_inventory_summary():
    """
    Get inventory summary.
    
    Returns a summary of current inventory status including counts, values, and metrics.
    """
    try:
        logger.info("Getting inventory summary")
        
        # In a real implementation, this would fetch actual inventory data from the system
        # For now, we'll return a structured response that indicates the endpoint is working
        
        summary_data = {
            "total_items": 0,  # Would be fetched from actual inventory
            "total_value": 0.0,  # Would be calculated from actual inventory
            "categories": {
                "raw_materials": 0,
                "work_in_progress": 0,
                "finished_goods": 0,
                "maintenance_repair_operations": 0
            },
            "status_distribution": {
                "active": 0,
                "obsolete": 0,
                "excess": 0,
                "shortage": 0
            },
            "last_updated": datetime.now().isoformat(),
            "data_source": "system_inventory"
        }
        
        return InventorySummaryResponse(
            status="success",
            data=summary_data
        )
        
    except Exception as e:
        logger.error(f"Error getting inventory summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))


