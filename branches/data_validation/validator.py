"""
Data validation module for the inventory optimization system.
Handles data validation checks as part of the Data Collection & Validation branch.
"""
import logging
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
from core.exceptions import ValidationError


class ValidationSeverity(Enum):
    """Severity levels for validation issues."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class ValidationResult:
    """Result of a data validation check."""
    is_valid: bool
    field_name: str
    message: str
    severity: ValidationSeverity
    suggested_value: Optional[Any] = None


class InventoryDataValidator:
    """
    Validates inventory data according to business rules and data quality standards.
    Implements the validation checks from the Data Collection & Validation branch.
    """

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)

    def validate_item_data(self, data: Dict[str, Any]) -> Tuple[bool, List[ValidationResult]]:
        """
        Validate a single inventory item's data.

        Args:
            data: Dictionary containing inventory item data

        Returns:
            Tuple of (is_valid, list_of_validation_results)
        """
        validation_results = []
        is_valid = True

        # Define validation rules for different fields
        validation_rules = [
            # Required fields
            ('item_id', self._validate_required, "Item ID is required"),
            # Numeric fields that should be positive
            ('annual_demand', self._validate_positive_number, "Annual demand must be positive"),
            ('unit_cost', self._validate_positive_number, "Unit cost must be positive"),
            ('ordering_cost', self._validate_non_negative_number, "Ordering cost cannot be negative"),
            ('holding_cost_rate', self._validate_rate, "Holding cost rate must be between 0 and 1"),
            ('lead_time', self._validate_non_negative_number, "Lead time cannot be negative"),
            # Optional fields with validation if present
            ('demand_std', self._validate_non_negative_number, "Demand standard deviation cannot be negative"),
            ('lead_time_std', self._validate_non_negative_number, "Lead time standard deviation cannot be negative"),
            ('service_level', self._validate_service_level, "Service level must be between 0 and 1"),
        ]

        for field_name, validator_func, error_message in validation_rules:
            if field_name in data or validator_func.__name__ in ['_validate_required']:
                field_valid, result = validator_func(data, field_name, error_message)
                validation_results.append(result)
                if not field_valid:
                    is_valid = False

        # Cross-field validations
        cross_field_results = self._validate_cross_field_constraints(data)
        validation_results.extend(cross_field_results)
        if any(not r.is_valid for r in cross_field_results):
            is_valid = False

        # Log validation summary
        if validation_results:
            error_count = sum(1 for r in validation_results if not r.is_valid and r.severity in [ValidationSeverity.ERROR, ValidationSeverity.CRITICAL])
            warning_count = sum(1 for r in validation_results if not r.is_valid and r.severity == ValidationSeverity.WARNING)
            if error_count > 0:
                self.logger.warning(f"Validation failed for item {data.get('item_id', 'UNKNOWN')}: {error_count} errors, {warning_count} warnings")
            elif warning_count > 0:
                self.logger.info(f"Validation warnings for item {data.get('item_id', 'UNKNOWN')}: {warning_count} warnings")
            else:
                self.logger.debug(f"Validation passed for item {data.get('item_id', 'UNKNOWN')}")

        return is_valid, validation_results

    def _validate_required(self, data: Dict[str, Any], field_name: str, error_message: str) -> Tuple[bool, ValidationResult]:
        """Validate that a required field is present and not empty."""
        value = data.get(field_name)
        is_valid = value is not None and str(value).strip() != ""
        message = error_message if not is_valid else f"{field_name} is valid"
        severity = ValidationSeverity.ERROR if not is_valid else ValidationSeverity.INFO
        return is_valid, ValidationResult(is_valid, field_name, message, severity)

    def _validate_positive_number(self, data: Dict[str, Any], field_name: str, error_message: str) -> Tuple[bool, ValidationResult]:
        """Validate that a field is a positive number."""
        value = data.get(field_name)
        if value is None:
            return True, ValidationResult(True, field_name, f"{field_name} is optional", ValidationSeverity.INFO)

        try:
            num_value = float(value)
            is_valid = num_value > 0
            message = error_message if not is_valid else f"{field_name} is valid ({num_value})"
            severity = ValidationSeverity.ERROR if not is_valid else ValidationSeverity.INFO
            suggested_value = max(0.01, num_value) if not is_valid else None
            return is_valid, ValidationResult(is_valid, field_name, message, severity, suggested_value)
        except (ValueError, TypeError):
            message = f"{field_name} must be a valid number"
            severity = ValidationSeverity.ERROR
            return False, ValidationResult(False, field_name, message, severity)

    def _validate_non_negative_number(self, data: Dict[str, Any], field_name: str, error_message: str) -> Tuple[bool, ValidationResult]:
        """Validate that a field is a non-negative number."""
        value = data.get(field_name)
        if value is None:
            return True, ValidationResult(True, field_name, f"{field_name} is optional", ValidationSeverity.INFO)

        try:
            num_value = float(value)
            is_valid = num_value >= 0
            message = error_message if not is_valid else f"{field_name} is valid ({num_value})"
            severity = ValidationSeverity.ERROR if not is_valid else ValidationSeverity.INFO
            suggested_value = max(0, num_value) if not is_valid else None
            return is_valid, ValidationResult(is_valid, field_name, message, severity, suggested_value)
        except (ValueError, TypeError):
            message = f"{field_name} must be a valid number"
            severity = ValidationSeverity.ERROR
            return False, ValidationResult(False, field_name, message, severity)

    def _validate_rate(self, data: Dict[str, Any], field_name: str, error_message: str) -> Tuple[bool, ValidationResult]:
        """Validate that a field is a rate between 0 and 1."""
        value = data.get(field_name)
        if value is None:
            return True, ValidationResult(True, field_name, f"{field_name} is optional", ValidationSeverity.INFO)

        try:
            num_value = float(value)
            is_valid = 0 <= num_value <= 1
            message = error_message if not is_valid else f"{field_name} is valid ({num_value})"
            severity = ValidationSeverity.ERROR if not is_valid else ValidationSeverity.INFO
            suggested_value = max(0, min(1, num_value)) if not is_valid else None
            return is_valid, ValidationResult(is_valid, field_name, message, severity, suggested_value)
        except (ValueError, TypeError):
            message = f"{field_name} must be a valid number"
            severity = ValidationSeverity.ERROR
            return False, ValidationResult(False, field_name, message, severity)

    def _validate_service_level(self, data: Dict[str, Any], field_name: str, error_message: str) -> Tuple[bool, ValidationResult]:
        """Validate that service level is between 0 and 1."""
        return self._validate_rate(data, field_name, error_message)

    def _validate_cross_field_constraints(self, data: Dict[str, Any]) -> List[ValidationResult]:
        """Validate constraints that involve multiple fields."""
        results = []

        # Check that if we have lead_time_std, we also have lead_time
        if data.get('lead_time_std') is not None and data.get('lead_time') is None:
            results.append(ValidationResult(
                False, 'lead_time',
                "Lead time standard deviation provided but lead time is missing",
                ValidationSeverity.WARNING,
                suggested_value=1.0  # Suggest a default lead time
            ))

        # Check that if we have demand_std, we also have annual_demand
        if data.get('demand_std') is not None and data.get('annual_demand') is None:
            results.append(ValidationResult(
                False, 'annual_demand',
                "Demand standard deviation provided but annual demand is missing",
                ValidationSeverity.WARNING,
                suggested_value=100.0  # Suggest a default annual demand
            ))

        # Check consistency between annual_demand and lead_time for safety stock calculation
        annual_demand = data.get('annual_demand')
        lead_time = data.get('lead_time')
        if annual_demand is not None and lead_time is not None:
            try:
                annual_demand_float = float(annual_demand)
                lead_time_float = float(lead_time)
                # This is more of an info check - extremely high or low values might indicate data issues
                if annual_demand_float > 1000000:  # More than 1M units/year
                    results.append(ValidationResult(
                        True, 'annual_demand',
                        f"Very high annual demand ({annual_demand_float:,.0f}) - please verify",
                        ValidationSeverity.WARNING
                    ))
                if lead_time_float > 365:  # More than 1 year lead time
                    results.append(ValidationResult(
                        True, 'lead_time',
                        f"Very long lead time ({lead_time_float:.0f} days) - please verify",
                        ValidationSeverity.WARNING
                    ))
            except (ValueError, TypeError):
                pass  # Handled by other validators

        return results

    def validate_batch_data(self, data_batch: List[Dict[str, Any]]) -> Tuple[bool, List[ValidationResult], Dict[str, List[ValidationResult]]]:
        """
        Validate a batch of inventory data.

        Args:
            data_batch: List of inventory data dictionaries

        Returns:
            Tuple of (all_valid, overall_results, per_item_results)
        """
        all_valid = True
        overall_results = []
        per_item_results = {}

        self.logger.info(f"Starting validation of {len(data_batch)} inventory items")

        for index, data_item in enumerate(data_batch):
            item_id = data_item.get('item_id', f'ITEM_{index}')
            is_valid, item_results = self.validate_item_data(data_item)
            per_item_results[item_id] = item_results

            if not is_valid:
                all_valid = False

            # Add batch-level info
            if index == 0:  # Only add once for the batch
                overall_results.append(ValidationResult(
                    True, 'batch_info',
                    f"Begin validation of batch with {len(data_batch)} items",
                    ValidationSeverity.INFO
                ))
            elif index == len(data_batch) - 1:  # Last item
                overall_results.append(ValidationResult(
                    True, 'batch_info',
                    f"Completed validation of batch with {len(data_batch)} items",
                    ValidationSeverity.INFO
                ))

        # Add summary to overall results
        valid_count = sum(1 for item_id, results in per_item_results.items()
                         if any(r.is_valid for r in results) and
                         not any(not r.is_valid and r.severity in [ValidationSeverity.ERROR, ValidationSeverity.CRITICAL]
                                for r in results))
        invalid_count = len(per_item_results) - valid_count

        overall_results.append(ValidationResult(
            True, 'validation_summary',
            f"Validation complete: {valid_count} valid items, {invalid_count} items with issues",
            ValidationSeverity.INFO
        ))

        return all_valid, overall_results, per_item_results

    def get_data_quality_report(self, validation_results: List[ValidationResult]) -> Dict[str, Any]:
        """
        Generate a data quality report from validation results.

        Args:
            validation_results: List of validation results

        Returns:
            Data quality report dictionary
        """
        total_checks = len(validation_results)
        passed_checks = sum(1 for r in validation_results if r.is_valid)
        failed_checks = total_checks - passed_checks

        # Group by severity
        severity_counts = {}
        for severity in ValidationSeverity:
            severity_counts[severity.value] = sum(1 for r in validation_results
                                                if not r.is_valid and r.severity == severity)

        # Group by field
        field_issues = {}
        for result in validation_results:
            if not result.is_valid:
                if result.field_name not in field_issues:
                    field_issues[result.field_name] = []
                field_issues[result.field_name].append({
                    'message': result.message,
                    'severity': result.severity.value,
                    'suggested_value': result.suggested_value
                })

        return {
            'total_checks': total_checks,
            'passed_checks': passed_checks,
            'failed_checks': failed_checks,
            'pass_rate': passed_checks / total_checks if total_checks > 0 else 0,
            'severity_breakdown': severity_counts,
            'field_issues': field_issues,
            'overall_quality': 'GOOD' if failed_checks == 0 else
                             'FAIR' if severity_counts.get('critical', 0) == 0 and severity_counts.get('error', 0) <= 2 else
                             'POOR'
        }


# Factory function for easy instantiation
def create_validator() -> InventoryDataValidator:
    """Create and return a new InventoryDataValidator instance."""
    return InventoryDataValidator()


# Convenience functions for quick validation
def validate_inventory_item(data: Dict[str, Any]) -> Tuple[bool, List[ValidationResult]]:
    """
    Validate a single inventory item using a temporary validator.

    Args:
        data: Inventory item data dictionary

        Returns:
            Tuple of (is_valid, list_of_validation_results)
    """
    validator = InventoryDataValidator()
    return validator.validate_item_data(data)


def validate_inventory_batch(data_batch: List[Dict[str, Any]]) -> Tuple[bool, List[ValidationResult], Dict[str, List[ValidationResult]]]:
    """
    Validate a batch of inventory items using a temporary validator.

    Args:
        data_batch: List of inventory item data dictionaries

    Returns:
        Tuple of (all_valid, overall_results, per_item_results)
    """
    validator = InventoryDataValidator()
    return validator.validate_batch_data(data_batch)