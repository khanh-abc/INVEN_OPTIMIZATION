"""
Base ERP Connector for Inventory Optimization System
Defines the interface for ERP system connectors.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
import logging

logger = logging.getLogger(__name__)

class BaseERPConnector(ABC):
    """
    Abstract base class for ERP system connectors.
    All ERP connectors should inherit from this class and implement the required methods.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the ERP connector with configuration.

        Args:
            config: Configuration dictionary for the ERP connection
        """
        self.config = config
        self.connected = False
        logger.info(f"Initializing {self.__class__.__name__} connector")

    @abstractmethod
    def connect(self) -> bool:
        """
        Establish connection to the ERP system.

        Returns:
            bool: True if connection successful, False otherwise
        """
        pass

    @abstractmethod
    def disconnect(self) -> bool:
        """
        Close connection to the ERP system.

        Returns:
            bool: True if disconnection successful, False otherwise
        """
        pass

    @abstractmethod
    def get_inventory_data(self) -> Dict[str, Any]:
        """
        Retrieve inventory data from the ERP system.

        Returns:
            Dict containing inventory data
        """
        pass

    @abstractmethod
    def get_purchase_orders(self) -> List[Dict[str, Any]]:
        """
        Retrieve purchase orders from the ERP system.

        Returns:
            List of purchase order dictionaries
        """
        pass

    @abstractmethod
    def get_sales_orders(self) -> List[Dict[str, Any]]:
        """
        Retrieve sales orders from the ERP system.

        Returns:
            List of sales order dictionaries
        """
        pass

    @abstractmethod
    def get_suppliers(self) -> List[Dict[str, Any]]:
        """
        Retrieve supplier information from the ERP system.

        Returns:
            List of supplier dictionaries
        """
        pass

    @abstractmethod
    def get_items(self) -> List[Dict[str, Any]]:
        """
        Retrieve item/master data from the ERP system.

        Returns:
            List of item dictionaries
        """
        pass

    @abstractmethod
    def create_purchase_order(self, po_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a purchase order in the ERP system.

        Args:
            po_data: Purchase order data

        Returns:
            Dict containing the created purchase order information
        """
        pass

    @abstractmethod
    def update_inventory_levels(self, inventory_updates: List[Dict[str, Any]]) -> bool:
        """
        Update inventory levels in the ERP system.

        Args:
            inventory_updates: List of inventory update dictionaries

        Returns:
            bool: True if update successful, False otherwise
        """
        pass

    @abstractmethod
    def post_goods_receipt(self, gr_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Post a goods receipt in the ERP system.

        Args:
            gr_data: Goods receipt data

        Returns:
            Dict containing the posted goods receipt information
        """
        pass

    def is_connected(self) -> bool:
        """
        Check if the connector is connected to the ERP system.

        Returns:
            bool: True if connected, False otherwise
        """
        return self.connected

    def get_connection_info(self) -> Dict[str, Any]:
        """
        Get information about the ERP connection.

        Returns:
            Dict containing connection information
        """
        return {
            "connected": self.connected,
            "connector_type": self.__class__.__name__,
            "config": self.config
        }

# Example usage would be in concrete implementations like SAPConnector, OracleConnector, etc.