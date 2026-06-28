"""
Utility functions for the Inventory Optimization System CLI.
"""

import json
import os
from typing import Any, Optional


def output_result(data: Any, output_file: Optional[str] = None) -> None:
    """
    Output result data to file or stdout.
    
    Args:
        data: Data to output
        output_file: Optional file path to write output to
    """
    if output_file:
        # Ensure directory exists
        output_dir = os.path.dirname(output_file)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        with open(output_file, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"Results written to {output_file}")
    else:
        print(json.dumps(data, indent=2))


