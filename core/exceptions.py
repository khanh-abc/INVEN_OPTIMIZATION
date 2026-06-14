"""
Custom exceptions for the inventory optimization system.
"""


class InventoryOptimizationError(Exception):
    """Base exception for all inventory optimization errors."""
    pass


class ValidationError(InventoryOptimizationError):
    """Raised when data validation fails."""
    pass


class ConfigurationError(InventoryOptimizationError):
    """Raised when there's an issue with configuration."""
    pass


class BranchExecutionError(InventoryOptimizationError):
    """Raised when a branch fails to execute properly."""
    pass


class DataNotFoundError(InventoryOptimizationError):
    """Raised when required data is not found."""
    pass


class ModelNotFoundError(InventoryOptimizationError):
    """Raised when a requested model is not available."""
    pass


class OptimizationError(InventoryOptimizationError):
    """Raised when optimization calculations fail."""
    pass