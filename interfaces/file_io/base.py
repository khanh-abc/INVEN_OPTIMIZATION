"""
Base File I/O Handler for Inventory Optimization System
Defines the interface for file import/export operations.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
import json
import csv
import logging

logger = logging.getLogger(__name__)

class BaseFileHandler(ABC):
    """
    Abstract base class for file import/export handlers.
    All file handlers should inherit from this class and implement the required methods.
    """

    def __init__(self, file_path: str):
        """
        Initialize the file handler with a file path.

        Args:
            file_path: Path to the file to be processed
        """
        self.file_path = file_path
        logger.info(f"Initializing {self.__class__.__name__} for file: {file_path}")

    @abstractmethod
    def read(self) -> Any:
        """
        Read data from the file.

        Returns:
            Data read from the file
        """
        pass

    @abstractmethod
    def write(self, data: Any) -> bool:
        """
        Write data to the file.

        Args:
            data: Data to write to the file

        Returns:
            bool: True if write successful, False otherwise
        """
        pass

    @abstractmethod
    def validate_format(self) -> bool:
        """
        Validate that the file format is correct.

        Returns:
            bool: True if format is valid, False otherwise
        """
        pass

    def read_json(self) -> Optional[Dict[str, Any]]:
        """
        Read JSON data from file (helper method).

        Returns:
            Dict containing JSON data or None if error
        """
        try:
            with open(self.file_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error reading JSON from {self.file_path}: {e}")
            return None

    def write_json(self, data: Dict[str, Any]) -> bool:
        """
        Write JSON data to file (helper method).

        Args:
            data: Dictionary to write as JSON

        Returns:
            bool: True if write successful, False otherwise
        """
        try:
            with open(self.file_path, 'w') as f:
                json.dump(data, f, indent=2)
            return True
        except Exception as e:
            logger.error(f"Error writing JSON to {self.file_path}: {e}")
            return False

    def read_csv(self) -> Optional[List[Dict[str, Any]]]:
        """
        Read CSV data from file (helper method).

        Returns:
            List of dictionaries representing CSV rows or None if error
        """
        try:
            with open(self.file_path, 'r') as f:
                reader = csv.DictReader(f)
                return list(reader)
        except Exception as e:
            logger.error(f"Error reading CSV from {self.file_path}: {e}")
            return None

    def write_csv(self, data: List[Dict[str, Any]]) -> bool:
        """
        Write CSV data to file (helper method).

        Args:
            data: List of dictionaries to write as CSV

        Returns:
            bool: True if write successful, False otherwise
        """
        try:
            if not data:
                logger.warning("No data to write to CSV")
                return False

            with open(self.file_path, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=data[0].keys())
                writer.writeheader()
                writer.writerows(data)
            return True
        except Exception as e:
            logger.error(f"Error writing CSV to {self.file_path}: {e}")
            return False

# Specific file format handlers would inherit from this base class