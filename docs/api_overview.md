# Inventory Optimization System API Overview

## Introduction

The Inventory Optimization System provides a RESTful API for integrating with external systems such as ERP platforms, e-commerce solutions, and custom applications. This document outlines the available endpoints, authentication methods, request/response formats, and usage examples.

## Base URL

All API endpoints are accessible under the base path:

```
http://localhost:8000/api/v1
```

## Authentication

The API currently does not require authentication for development purposes. In production deployments, authentication should be implemented using API keys, OAuth tokens, or other secure methods.

## Response Format

All API responses follow a consistent JSON format:

```json
{
  "status": "success|error",
  "data": {},
  "message": "Optional message",
  "timestamp": "ISO 8601 timestamp"
}
```

## Error Handling

Errors are returned with appropriate HTTP status codes:

- `400 Bad Request` - Invalid request parameters
- `401 Unauthorized` - Authentication required or failed
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - Resource not found
- `429 Too Many Requests` - Rate limiting
- `500 Internal Server Error` - Server-side error
- `503 Service Unavailable` - Service temporarily unavailable

## Endpoints

### Health Check

```http
GET /health
```

Check the health status of the API and all system components.

**Response:**
```json
{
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
```

### Inventory Management

#### Validate Inventory Data
```http
POST /api/v1/inventory/validate
```
Validate inventory data before processing.

**Request Body:**
```json
{
  "items": [
    {
      "item_id": "ITEM001",
      "description": "Example Product",
      "quantity_on_hand": 100,
      "unit_cost": 25.50
    }
  ]
}
```

**Response:**
```json
{
  "status": "success",
  "data": {
    "validated_items": [...],
    "validation_errors": [],
    "warnings": []
  }
}
```

#### Get Inventory Summary
```http
GET /api/v1/inventory/summary
```
Get a summary of current inventory levels and values.

**Response:**
```json
{
  "status": "success",
  "data": {
    "total_items": 1250,
    "total_value": 2450000.00,
    "total_locations": 5,
    "last_updated": "2026-06-21T12:00:00Z"
  }
}
```

### Forecasting

#### Generate Demand Forecast
```http
POST /api/v1/forecasting/generate
```
Generate demand forecast for inventory items.

**Request Body:**
```json
{
  "historical_data": [
    {
      "item_id": "ITEM001",
      "date": "2026-01-01",
      "demand": 45
    }
  ],
  "forecast_horizon": 30,
  "confidence_level": 0.95
}
```

**Response:**
```json
{
  "status": "success",
  "data": {
    "forecasts": [
      {
        "item_id": "ITEM001",
        "date": "2026-06-22",
        "forecasted_demand": 47.5,
        "lower_bound": 42.0,
        "upper_bound": 53.0
      }
    ],
    "model_used": "Exponential Smoothing",
    "accuracy_metrics": {
      "mape": 8.5,
      "mae": 3.2
    }
  }
}
```

#### Get Forecast Accuracy
```http
GET /api/v1/forecasting/accuracy
```
Get forecast accuracy metrics for evaluating model performance.

**Response:**
```json
{
  "status": "success",
  "data": {
    "mape": 8.5,
    "mae": 3.2,
    "rmse": 4.1,
    "bias": 0.5,
    "forecast_count": 1250,
    "evaluation_period": "Last 30 days"
  }
}
```

### Optimization

#### Run Inventory Optimization
```http
POST /api/v1/optimization/run
```
Run optimization algorithms to determine optimal inventory policies.

**Request Body:**
```json
{
  "inventory_items": [
    {
      "item_id": "ITEM001",
      "demand_rate": 10.0,
      "ordering_cost": 50.0,
      "holding_cost_rate": 0.25,
      "unit_cost": 25.00,
      "lead_time": 7
    }
  ],
  "optimization_goals": ["minimize_cost", "maximize_service_level"],
  "constraints": {
    "budget_limit": 100000,
    "max_inventory_days": 90
  }
}
```

**Response:**
```json
{
  "status": "success",
  "data": {
    "recommendations": [
      {
        "item_id": "ITEM001",
        "optimal_order_quantity": 141,
        "reorder_point": 85,
        "safety_stock": 25,
        "expected_annual_cost": 1850.00,
        "service_level": 0.95
      }
    ],
    "optimization_summary": {
      "total_items_optimized": 1250,
      "potential_cost_savings": 45000.00,
      "average_service_level_improvement": 0.08
    }
  }
}
```

#### Get Optimization Recommendations
```http
GET /api/v1/optimization/recommendations
```
Get current optimization recommendations.

**Response:**
```json
{
  "status": "success",
  "data": {
    "recommendations": [...],
    "count": 42,
    "last_updated": "2026-06-21T12:00:00Z"
  }
}
```

### Execution

#### Process Execution Recommendations
```http
POST /api/v1/execution/process
```
Process execution recommendations to generate actionable orders.

**Request Body:**
```json
{
  "optimization_results": [
    {
      "item_id": "ITEM001",
      "recommended_order_quantity": 141,
      "recommended_reorder_point": 85
    }
  ],
  "execution_parameters": {
    "auto_create_pos": true,
    "preferred_vendors": ["VEND001", "VEND002"],
    "budget_available": 50000
  }
}
```

**Response:**
```json
{
  "status": "success",
  "data": {
    "purchase_orders": [
      {
        "po_number": "PO001234",
        "item_id": "ITEM001",
        "quantity": 141,
        "estimated_cost": 3523.50,
        "recommended_vendor": "VEND001"
      }
    ],
    "execution_summary": {
      "pos_created": 5,
      "total_value": 175000.00,
      "budget_utilization": 0.35
    }
  }
}
```

#### Get Execution Status
```http
GET /api/v1/execution/status
```
Get current execution system status.

**Response:**
```json
{
  "status": "success",
  "data": {
    "active_orders": 23,
    "pending_recommendations": 12,
    "pos_today": 5,
    "pos_this_week": 28,
    "last_updated": "2026-06-21T12:00:00Z"
  }
}
```

### Monitoring

#### Process Monitoring Data
```http
POST /api/v1/monitoring/process
```
Process monitoring data from execution results to generate insights and recommendations.

**Request Body:**
```json
{
  "execution_results": [...],
  "optimization_results": [...],
  "classification_results": [...],
  "forecast_results": [...]
}
```

**Response:**
```json
{
  "status": "success",
  "data": {
    "monitoring_results": {
      "kpis": {...},
      "exceptions": [...],
      "recommendations": [...]
    },
    "dashboard_data": {
      "summary": {...},
      "kpis": {...},
      "exceptions": {...},
      "trends": {...},
      "inventory_health": {...},
      "supply_chain": {...},
      "forecasting": {...},
      "classification": {...},
      "alerts": {...},
      "recommendations": [...]
    }
  }
}
```

#### Get Dashboard Data
```http
GET /api/v1/monitoring/dashboard
```
Get dashboard-ready data for visualization in monitoring interfaces.

**Response:**
```json
{
  "status": "success",
  "data": {
    "summary": {
      "total_items": 1250,
      "overall_health_score": 78.5,
      "status": "good",
      "exception_counts": {
        "critical": 2,
        "warning": 15,
        "info": 8
      }
    },
    "kpis": {
      "inventory_turnover": {
        "name": "Inventory Turnover",
        "value": 4.5,
        "unit": "turns/year",
        "status": "good",
        "trend": "up"
      },
      "fill_rate": {
        "name": "Fill Rate",
        "value": 94.2,
        "unit": "%",
        "status": "good",
        "trend": "stable"
      }
      // ... additional KPIs
    },
    "exceptions": {
      "total_exceptions": 25,
      "by_severity": {
        "critical": 2,
        "warning": 15,
        "info": 8
      },
      "by_type": {
        "stockout_risk": 8,
        "excess_inventory": 12,
        "supplier_performance": 5
      },
      "recent_exceptions": [...]
    },
    // ... additional dashboard sections
  }
}
```

## Usage Examples

### Python Example
```python
import requests
import json

# Generate a forecast
url = "http://localhost:8000/api/v1/forecasting/generate"
payload = {
    "historical_data": [
        {"item_id": "ITEM001", "date": "2026-01-01", "demand": 45},
        {"item_id": "ITEM001", "date": "2026-01-02", "demand": 52}
    ],
    "forecast_horizon": 30
}
response = requests.post(url, json=payload)
forecast_data = response.json()

# Run optimization based on forecast
optimization_url = "http://localhost:8000/api/v1/optimization/run"
optimization_payload = {
    "inventory_items": [
        {
            "item_id": "ITEM001",
            "demand_rate": forecast_data['data']['forecasts'][0]['forecasted_demand'] * 30,  # Annualize
            "ordering_cost": 50.0,
            "holding_cost_rate": 0.25,
            "unit_cost": 25.00,
            "lead_time": 7
        }
    ]
}
opt_response = requests.post(optimization_url, json=optimization_payload)
recommendations = opt_response.json()
```

### cURL Example
```bash
# Check system health
curl -X GET http://localhost:8000/health

# Generate forecast
curl -X POST http://localhost:8000/api/v1/forecasting/generate \
  -H "Content-Type: application/json" \
  -d '{
    "historical_data": [
      {"item_id": "ITEM001", "date": "2026-01-01", "demand": 45},
      {"item_id": "ITEM001", "date": "2026-01-02", "demand": 52}
    ],
    "forecast_horizon": 30
  }'

# Get monitoring dashboard
curl -X GET http://localhost:8000/api/v1/monitoring/dashboard
```

## Rate Limiting

The API implements rate limiting to ensure fair usage and prevent abuse:
- 1000 requests per hour per IP address
- 10 requests per second burst limit

Rate limit headers are included in responses:
- `X-RateLimit-Limit`: Maximum requests allowed in current window
- `X-RateLimit-Remaining`: Requests remaining in current window
- `X-RateLimit-Reset`: Time when rate limit window resets (Unix timestamp)

## Versioning

The API follows semantic versioning. The current version is v1.0.0.
Breaking changes will result in a new version path (e.g., `/api/v2/`).

## Support

For API-related questions and support:
- Email: api-support@inventorysystem.example.com
- Documentation: https://docs.inventorysystem.example.com/api
- Status Page: https://status.inventorysystem.example.com

---
*Last updated: 2026-06-21*