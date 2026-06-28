"""
Oracle ERP Connector Configuration
Configuration settings for Oracle ERP connections.
"""

from typing import Dict, Any

# Default Oracle connection configuration
DEFAULT_ORACLE_CONFIG = {
    "erp_type": "oracle",
    "host": "localhost",
    "port": 1521,
    "service_name": "ORCL",
    "username": "",
    "password": "",
    "connection_timeout": 30,
    "use_ssl": False,
    "wallet_location": None,  # For Oracle Wallet authentication
    "wallet_password": None,  # For Oracle Wallet password
}

# Oracle-specific configuration options
ORACLE_SPECIFIC_CONFIG = {
    "use_tns": False,  # Use TNS names for connection
    "tns_name": "",    # TNS name if using TNS
    "edition": "",     # Edition for edition-based redefinition
    "events": False,   # Enable database event notifications
    "threaded": True,  # Use threaded mode
    "encoding": "UTF-8",
    "nencoding": "UTF-8",
    "disabled_sessions": [],
    "session_callback": None,
    "sharding_key": None,
    "super_sharding_key": None,
}

def get_oracle_config(custom_config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Get Oracle configuration with optional custom overrides.

    Args:
        custom_config: Optional dictionary to override default settings

    Returns:
        Dict containing complete Oracle configuration
    """
    config = DEFAULT_ORACLE_CONFIG.copy()
    
    if custom_config:
        config.update(custom_config)
    
    return config

def get_oracle_connection_string(config: Dict[str, Any]) -> str:
    """
    Generate Oracle connection string from configuration.

    Args:
        config: Oracle configuration dictionary

    Returns:
        str: Oracle connection string
    """
    host = config.get('host', 'localhost')
    port = config.get('port', 1521)
    service_name = config.get('service_name', 'ORCL')
    
    return f"{host}:{port}/{service_name}"

# Example usage configurations
EXAMPLE_CONFIGS = {
    "development": {
        "erp_type": "oracle",
        "host": "localhost",
        "port": 1521,
        "service_name": "ORCLPDB1",
        "username": "dev_user",
        "password": "dev_password",
        "use_ssl": False
    },
    "production": {
        "erp_type": "oracle",
        "host": "prod-db.company.com",
        "port": 1521,
        "service_name": "PROD_ORCL",
        "username": "prod_user",
        "password": "secure_password",
        "use_ssl": True,
        "wallet_location": "/opt/oracle/wallet",
        "wallet_password": "wallet_password"
    }
}
