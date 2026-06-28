"""
REST API for Inventory Optimization System
Provides HTTP endpoints for integrating with external systems.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import logging
from typing import Dict, Any

# Import endpoint routers
from .endpoints import inventory, forecasting, optimization, execution, monitoring

# Initialize FastAPI app
app = FastAPI(
    title="Inventory Optimization System API",
    description="REST API for integrating with the Inventory Optimization System",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include endpoint routers
app.include_router(inventory.router, prefix="/api/v1/inventory", tags=["inventory"])
app.include_router(forecasting.router, prefix="/api/v1/forecasting", tags=["forecasting"])
app.include_router(optimization.router, prefix="/api/v1/optimization", tags=["optimization"])
app.include_router(execution.router, prefix="/api/v1/execution", tags=["execution"])
app.include_router(monitoring.router, prefix="/api/v1/monitoring", tags=["monitoring"])

logger = logging.getLogger(__name__)

@app.get("/")
async def root():
    """Root endpoint returning API information."""
    return {
        "message": "Inventory Optimization System API",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "health": "/health",
            "inventory": "/api/v1/inventory",
            "forecasting": "/api/v1/forecasting",
            "optimization": "/api/v1/optimization",
            "execution": "/api/v1/execution",
            "monitoring": "/api/v1/monitoring"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": "2026-06-21T12:00:00Z",
        "components": {
            "api": "operational",
            "monitoring": "operational",
            "execution": "operational",
            "optimization": "operational",
            "forecasting": "operational",
            "classification": "operational",
            "data_validation": "operational"
        }
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
