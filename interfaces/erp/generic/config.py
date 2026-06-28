"""
Generic ERP Connector Configuration
Configuration settings for generic ERP connections.
"""

from typing import Dict, Any, Optional

# Default generic ERP connection configuration
DEFAULT_GENERIC_CONFIG = {
    "erp_type": "generic",
    "connection_params": {},
    "api_endpoint": None,
    "auth_type": "none",
    "auth_credentials": {},
    "timeout": 30,
    "retry_attempts": 3,
    "retry_delay": 1,
}

# Common configuration templates for different ERP types
ERP_TYPE_TEMPLATES = {
    "rest_api": {
        "auth_type": "bearer_token",
        "connection_params": {
            "base_url": "https://api.example.com",
            "headers": {
                "Content-Type": "application/json",
                "Accept": "application/json"
            }
        }
    },
    "database": {
        "auth_type": "username_password",
        "connection_params": {
            "host": "localhost",
            "port": 5432,
            "database": "erp_db",
            "schema": "public"
        }
    },
    "file_system": {
        "auth_type": "none",
        "connection_params": {
            "base_path": "/var/data/erp",
            "file_format": "csv",
            "encoding": "utf-8"
        }
    }
}

def get_generic_config(erp_type: str = "generic", custom_config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Get generic ERP configuration with optional custom overrides.

    Args:
        erp_type: Type of ERP system to get template for
        custom_config: Optional dictionary to override default settings

    Returns:
        Dict containing complete ERP configuration
    """
    # Start with default configuration
    config = DEFAULT_GENERIC_CONFIG.copy()
    
    # Apply ERP type template if available
    if erp_type in ERP_TYPE_TEMPLATES:
        template = ERP_TYPE_TEMPLATES[erp_type]
        # Deep merge template into config
        for key, value in template.items():
            if key in config and isinstance(config[key], dict) and isinstance(value, dict):
                config[key].update(value)
            else:
                config[key] = value
    
    # Apply custom overrides
    if custom_config:
        # Deep merge custom config
        for key, value in custom_config.items():
            if key in config and isinstance(config[key], dict) and isinstance(value, dict):
                config[key].update(value)
            else:
                config[key] = value
    
    return config

def get_connection_info(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract connection information from configuration (excluding sensitive data).

    Args:
        config: ERP configuration dictionary

    Returns:
        Dict containing safe connection information for logging/display
    """
    safe_config = config.copy()
    
    # Remove sensitive information
    if 'auth_credentials' in safe_config:
        safe_config['auth_credentials'] = {k: '***REDACTED***' for k in safe_config['auth_credentials']}
    
    if 'connection_params' in safe_config:
        # Remove passwords, tokens, keys from connection params
        sensitive_keys = ['password', 'secret', 'key', 'token', 'credential']
        for key in list(safe_config['connection_params'].keys()):
            if any(sensitive in key.lower() for sensitive in sensitive_keys):
                safe_config['connection_params'][key] = '***REDACTED***'
    
    return safe_config

# Example usage configurations
EXAMPLE_CONFIGS = {
    "rest_api_json": {
        "erp_type": "rest_api",
        "api_endpoint": "https://api.company.com/v1/erp",
        "auth_type": "bearer_token",
        "auth_credentials": {
            "token": "your_api_token_here"
        },
        "connection_params": {
            "base_url": "https://api.company.com/v1/erp",
            "timeout": 30
        }
    },
    "mysql_database": {
        "erp_type": "database",
        "connection_params": {
            "host": "db-server.company.com",
            "port": 3306,
            "database": "erp_production",
            "username": "erp_user",
            "password": "secure_password"
        },
        "auth_type": "username_password"
    },
    "file_based_legacy": {
        "erp_type": "file_system",
        "connection_params": {
            "base_path": "/data/erp_legacy",
            "file_format": "fixed_width",
            "encoding": "cp1252",
            "archive_path": "/data/erp_archive"
        }
    }
}
