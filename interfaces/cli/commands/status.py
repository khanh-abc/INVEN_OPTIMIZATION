"""
Status command for the Inventory Optimization System CLI.
"""

import json
import logging
from typing import Dict, Any
from ..utils import output_result
from datetime import datetime

logger = logging.getLogger(__name__)


def get_system_status(args) -> int:
    """System status command."""
    try:
        status_info = {
            "system": "Inventory Optimization System",
            "version": "1.0.0",
            "status": "operational",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "components": {
                "api": "available",
                "cli": "operational",
                "monitoring": "operational",
                "execution": "operational",
                "optimization": "operational",
                "forecasting": "operational",
                "classification": "operational",
                "data_validation": "operational"
            }
        }

        if args.output_file:
            with open(args.output_file, 'w') as f:
                json.dump(status_info, f, indent=2)
            print(f"Status written to {args.output_file}")
        else:
            print(json.dumps(status_info, indent=2))

        return 0
    except Exception as e:
        logger.error(f"Error getting status: {e}")
        print(f"Error: {e}")
        return 1


