"""
Data quality checks for the inventory optimization system.
Implements completeness, accuracy, consistency, and timeliness checks
as part of the Data Collection & Validation branch.
"""
import logging
import numpy as np
from typing import Dict, Any, List, Optional, Tuple, Union
from datetime import datetime, timedelta
from core.exceptions import ValidationError
from .validator import ValidationResult, ValidationSeverity


class DataQualityChecker:
    """
    Performs comprehensive data quality checks on inventory data.
    Implements the four dimensions of data quality:
    - Completeness: Are all required data elements present?
    - Accuracy: How close are the data values to the true values?
    - Consistency: Are the data values consistent across related fields and over time?
    - Timeliness: Is the data up-to-date and available when needed?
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

    def check_completeness(self, data: Dict[str, Any],
                          required_fields: Optional[List[str]] = None) -> List[ValidationResult]:
        """
        Check completeness of data - are all required fields present?

        Args:
            data: Inventory data dictionary
            required_fields: List of field names that are required.
                           If None, uses a default set of essential fields.

        Returns:
            List of validation results for completeness checks
        """
        if required_fields is None:
            required_fields = [
                'item_id',           # Essential identifier
                'annual_demand',     # Needed for most calculations
                'unit_cost'          # Needed for valuation
            ]

        results = []
        for field in required_fields:
            value = data.get(field)
            is_valid = value is not None and str(value).strip() != "" if isinstance(value, str) else value is not None
            message = f"Field '{field}' is present" if is_valid else f"Required field '{field}' is missing"
            severity = ValidationSeverity.INFO if is_valid else ValidationSeverity.ERROR
            suggested_value = None if is_valid else self._get_suggested_default(field, data)
            results.append(ValidationResult(is_valid, field, message, severity, suggested_value))

        return results

    def check_accuracy(self, data: Dict[str, Any],
                      historical_data: Optional[List[Dict[str, Any]]] = None,
                      tolerance_pct: float = 10.0) -> List[ValidationResult]:
        """
        Check accuracy of data by comparing with historical values or expected ranges.

        Args:
            data: Current inventory data dictionary
            historical_data: List of historical data dictionaries for comparison
            tolerance_pct: Percentage tolerance for acceptable deviation (default: 10%)

        Returns:
            List of validation results for accuracy checks
        """
        results = []

        # Accuracy checks for numeric fields with historical comparison
        numeric_fields = ['annual_demand', 'unit_cost', 'ordering_cost', 'lead_time']

        if historical_data and len(historical_data) > 0:
            # Calculate historical averages for comparison
            historical_averages = {}
            for field in numeric_fields:
                values = []
                for hist_item in historical_data:
                    val = hist_item.get(field)
                    if val is not None:
                        try:
                            values.append(float(val))
                        except (ValueError, TypeError):
                            pass
                if values:
                    historical_averages[field] = np.mean(values)

            # Compare current values with historical averages
            for field, historical_avg in historical_averages.items():
                current_val = data.get(field)
                if current_val is not None:
                    try:
                        current_float = float(current_val)
                        if historical_avg != 0:
                            pct_diff = abs((current_float - historical_avg) / historical_avg) * 100
                            is_valid = pct_diff <= tolerance_pct
                            message = (f"Field '{field}' value ({current_float:.2f}) is within {tolerance_pct}% "
                                       f"of historical average ({historical_avg:.2f})" if is_valid else
                                       f"Field '{field}' value ({current_float:.2f}) deviates by {pct_diff:.1f}% "
                                       f"from historical average ({historical_avg:.2f})")
                            severity = ValidationSeverity.INFO if is_valid else ValidationSeverity.WARNING
                            suggested_value = historical_avg if not is_valid else None
                            results.append(ValidationResult(is_valid, field, message, severity, suggested_value))
                        else:
                            # Historical average is zero, just check if current value is reasonable
                            is_valid = current_float >= 0
                            message = f"Field '{field}' has valid non-negative value ({current_float:.2f})" if is_valid else \
                                    f"Field '{field}' has negative value ({current_float:.2f})"
                            severity = ValidationSeverity.INFO if is_valid else ValidationSeverity.ERROR
                            results.append(ValidationResult(is_valid, field, message, severity))
                    except (ValueError, TypeError):
                        results.append(ValidationResult(
                            False, field,
                            f"Field '{field}' contains non-numeric value: {current_val}",
                            ValidationSeverity.ERROR
                        ))
        else:
            # Without historical data, do basic range sanity checks
            accuracy_checks = [
                ('annual_demand', lambda x: x >= 0, "Annual demand cannot be negative"),
                ('unit_cost', lambda x: x > 0, "Unit cost must be positive"),
                ('ordering_cost', lambda x: x >= 0, "Ordering cost cannot be negative"),
                ('holding_cost_rate', lambda x: 0 <= x <= 1, "Holding cost rate must be between 0 and 1"),
                ('lead_time', lambda x: x >= 0, "Lead time cannot be negative"),
            ]

            for field_name, condition_func, error_msg in accuracy_checks:
                value = data.get(field_name)
                if value is not None:
                    try:
                        num_value = float(value)
                        is_valid = condition_func(num_value)
                        message = f"Field '{field_name}' has valid value ({num_value})" if is_valid else error_msg
                        severity = ValidationSeverity.INFO if is_valid else ValidationSeverity.ERROR
                        results.append(ValidationResult(is_valid, field_name, message, severity))
                    except (ValueError, TypeError):
                        results.append(ValidationResult(
                            False, field_name,
                            f"Field '{field_name}' contains non-numeric value: {value}",
                            ValidationSeverity.ERROR
                        ))

        return results

    def check_consistency(self, data: Dict[str, Any]) -> List[ValidationResult]:
        """
        Check consistency of data - are related fields logically consistent?

        Args:
            data: Inventory data dictionary

        Returns:
            List of validation results for consistency checks
        """
        results = []

        # Check 1: If we have lead time and lead time std, std should be reasonable compared to mean
        lead_time = data.get('lead_time')
        lead_time_std = data.get('lead_time_std')
        if lead_time is not None and lead_time_std is not None:
            try:
                lt = float(lead_time)
                lts = float(lead_time_std)
                if lt >= 0:
                    # Coefficient of variation should be reasonable (typically < 1 for lead time)
                    if lt > 0:
                        cv = lts / lt
                        is_valid = cv <= 2.0  # Allow up to 200% CV
                        message = (f"Lead time CV ({cv:.2f}) is reasonable" if is_valid else
                                   f"Lead time CV ({cv:.2f}) is unusually high (> 2.0)")
                        severity = ValidationSeverity.INFO if is_valid else ValidationSeverity.WARNING
                        results.append(ValidationResult(is_valid, 'lead_time_std', message, severity))
                    else:
                        # Lead time is zero, std should also be zero or very small
                        is_valid = lts <= 0.1
                        message = f"Lead time std is consistent with zero lead time" if is_valid else \
                                f"Lead time std ({lts}) should be near zero when lead time is zero"
                        severity = ValidationSeverity.INFO if is_valid else ValidationSeverity.WARNING
                        results.append(ValidationResult(is_valid, 'lead_time_std', message, severity))
            except (ValueError, TypeError):
                results.append(ValidationResult(
                    False, 'lead_time_std',
                    "Lead time or lead time std contains non-numeric value",
                    ValidationSeverity.ERROR
                ))

        # Check 2: If we have demand std and annual demand, std should be reasonable
        annual_demand = data.get('annual_demand')
        demand_std = data.get('demand_std')
        if annual_demand is not None and demand_std is not None:
            try:
                ad = float(annual_demand)
                ds = float(demand_std)
                if ad >= 0:
                    # For demand, CV can be higher but should still be reasonable
                    if ad > 0:
                        # Daily demand std vs annual demand - need to adjust
                        # Assuming demand_std is daily, annual demand is yearly
                        # Approximate daily demand = annual_demand / 250 (working days)
                        daily_demand_approx = ad / 250.0
                        if daily_demand_approx > 0:
                            cv_daily = ds / daily_demand_approx
                            is_valid = cv_daily <= 5.0  # Allow up to 500% CV for demand (more variable)
                            message = (f"Demand CV ({cv_daily:.2f}) is reasonable" if is_valid else
                                       f"Demand CV ({cv_daily:.2f}) is unusually high (> 5.0)")
                            severity = ValidationSeverity.INFO if is_valid else ValidationSeverity.WARNING
                            results.append(ValidationResult(is_valid, 'demand_std', message, severity))
                        else:
                            results.append(ValidationResult(
                                True, 'demand_std',
                                "Cannot calculate CV for zero annual demand",
                                ValidationSeverity.INFO
                            ))
                    else:
                        results.append(ValidationResult(
                            True, 'demand_std',
                            "No consistency check needed for zero annual demand",
                            ValidationSeverity.INFO
                        ))
            except (ValueError, TypeError):
                results.append(ValidationResult(
                    False, 'demand_std',
                    "Annual demand or demand std contains non-numeric value",
                    ValidationSeverity.ERROR
                ))

        # Check 3: Holding cost rate should be consistent with unit cost implications
        unit_cost = data.get('unit_cost')
        holding_cost_rate = data.get('holding_cost_rate')
        if unit_cost is not None and holding_cost_rate is not None:
            try:
                uc = float(unit_cost)
                hcr = float(holding_cost_rate)
                if uc > 0 and 0 <= hcr <= 1:
                    # Annual holding cost per unit = unit_cost * holding_cost_rate
                    annual_holding_cost = uc * hcr
                    # This should be a reasonable fraction of unit cost (typically 10-30%)
                    holding_cost_pct = hcr * 100  # Already a percentage
                    is_valid = 5 <= holding_cost_pct <= 50  # Reasonable range for annual holding cost %
                    message = (f"Holding cost rate ({holding_cost_pct:.1f}%) is reasonable" if is_valid else
                               f"Holding cost rate ({holding_cost_pct:.1f}%) is outside typical range (5-50%)")
                    severity = ValidationSeverity.INFO if is_valid else ValidationSeverity.WARNING
                    results.append(ValidationResult(is_valid, 'holding_cost_rate', message, severity))
                else:
                    results.append(ValidationResult(
                        False, 'holding_cost_rate',
                        "Unit cost must be positive and holding cost rate between 0 and 1",
                        ValidationSeverity.ERROR
                    ))
            except (ValueError, TypeError):
                results.append(ValidationResult(
                    False, 'holding_cost_rate',
                    "Unit cost or holding cost rate contains non-numeric value",
                    ValidationSeverity.ERROR
                ))

        return results

    def check_timeliness(self, data: Dict[str, Any],
                        max_age_days: int = 30,
                        timestamp_field: str = 'last_updated') -> List[ValidationResult]:
        """
        Check timeliness of data - is the data up-to-date?

        Args:
            data: Inventory data dictionary
            max_age_days: Maximum acceptable age in days (default: 30)
            timestamp_field: Field name containing the timestamp (default: 'last_updated')

        Returns:
            List of validation results for timeliness checks
        """
        results = []

        timestamp_value = data.get(timestamp_field)
        if timestamp_value is None:
            # No timestamp provided - can't check timeliness
            results.append(ValidationResult(
                True, timestamp_field,
                "No timestamp provided - timeliness check skipped",
                ValidationSeverity.INFO
            ))
            return results

        try:
            # Parse the timestamp - handle various formats
            if isinstance(timestamp_value, str):
                # Try common formats
                try:
                    # Try ISO format first
                    timestamp = datetime.fromisoformat(timestamp_value.replace('Z', '+00:00'))
                except ValueError:
                    try:
                        # Try common formats
                        for fmt in ('%Y-%m-%d', '%Y-%m-%d %H:%M:%S', '%m/%d/%Y', '%m/%d/%Y %H:%M:%S'):
                            try:
                                timestamp = datetime.strptime(timestamp_value, fmt)
                                break
                            except ValueError:
                                continue
                        else:
                            raise ValueError("Unable to parse timestamp")
                    except ValueError:
                        results.append(ValidationResult(
                            False, timestamp_field,
                            f"Unable to parse timestamp: {timestamp_value}",
                            ValidationSeverity.ERROR
                        ))
                        return results
            elif isinstance(timestamp_value, (int, float)):
                # Assume Unix timestamp
                timestamp = datetime.fromtimestamp(timestamp_value)
            else:
                results.append(ValidationResult(
                    False, timestamp_field,
                    f"Timestamp has unsupported type: {type(timestamp_value)}",
                    ValidationSeverity.ERROR
                ))
                return results

            # Calculate age
            now = datetime.now()
            age = now - timestamp
            age_days = age.total_seconds() / (24 * 3600)

            is_valid = age_days <= max_age_days
            message = (f"Data is {age_days:.1f} days old (within {max_age_days} day limit)" if is_valid else
                      f"Data is {age_days:.1f} days old (exceeds {max_age_days} day limit)")
            severity = ValidationSeverity.INFO if is_valid else ValidationSeverity.WARNING
            suggested_value = None if is_valid else "Refresh data from source"
            results.append(ValidationResult(is_valid, timestamp_field, message, severity, suggested_value))

        except Exception as e:
            results.append(ValidationResult(
                False, timestamp_field,
                f"Error checking timeliness: {str(e)}",
                ValidationSeverity.ERROR
            ))

        return results

    def run_all_quality_checks(self, data: Dict[str, Any],
                              historical_data: Optional[List[Dict[str, Any]]] = None,
                              required_fields: Optional[List[str]] = None,
                              max_age_days: int = 30) -> List[ValidationResult]:
        """
        Run all four dimensions of data quality checks.

        Args:
            data: Inventory data dictionary
            historical_data: List of historical data for accuracy comparison
            required_fields: List of required field names for completeness check
            max_age_days: Maximum acceptable age in days for timeliness check

        Returns:
            List of all validation results
        """
        self.logger.debug(f"Running all quality checks for item {data.get('item_id', 'UNKNOWN')}")

        all_results = []

        # Run each dimension of quality checks
        completeness_results = self.check_completeness(data, required_fields)
        accuracy_results = self.check_accuracy(data, historical_data)
        consistency_results = self.check_consistency(data)
        timeliness_results = self.check_timeliness(data, max_age_days=max_age_days)

        all_results.extend(completeness_results)
        all_results.extend(accuracy_results)
        all_results.extend(consistency_results)
        all_results.extend(timeliness_results)

        # Log summary
        total_checks = len(all_results)
        passed_checks = sum(1 for r in all_results if r.is_valid)
        failed_checks = total_checks - passed_checks

        if failed_checks > 0:
            error_count = sum(1 for r in all_results if not r.is_valid and r.severity == ValidationSeverity.ERROR)
            warning_count = sum(1 for r in all_results if not r.is_valid and r.severity == ValidationSeverity.WARNING)
            self.logger.debug(f"Quality checks for {data.get('item_id', 'UNKNOWN')}: {passed_checks}/{total_checks} passed, {error_count} errors, {warning_count} warnings")
        else:
            self.logger.debug(f"All quality checks passed for {data.get('item_id', 'UNKNOWN')} ({total_checks} checks)")

        return all_results

    def get_quality_score(self, validation_results: List[ValidationResult]) -> Dict[str, Any]:
        """
        Calculate a quality score from validation results.

        Args:
            validation_results: List of validation results

        Returns:
            Dictionary containing quality score and breakdown
        """
        if not validation_results:
            return {
                'score': 0.0,
                'grade': 'F',
                'details': 'No validation results provided'
            }

        total_checks = len(validation_results)
        passed_checks = sum(1 for r in validation_results if r.is_valid)

        # Weight different severities differently
        # Pass = 1.0, Warning = 0.5, Error/Critical = 0.0
        weight_map = {
            ValidationSeverity.INFO: 1.0,
            ValidationSeverity.WARNING: 0.5,
            ValidationSeverity.ERROR: 0.0,
            ValidationSeverity.CRITICAL: 0.0
        }

        weighted_score = sum(weight_map.get(r.severity, 0.0) for r in validation_results)
        max_possible_score = sum(weight_map.get(r.severity, 1.0) for r in validation_results)  # Assume all could pass

        if max_possible_score > 0:
            final_score = (weighted_score / max_possible_score) * 100
        else:
            final_score = 0.0

        # Convert to letter grade
        if final_score >= 90:
            grade = 'A'
        elif final_score >= 80:
            grade = 'B'
        elif final_score >= 70:
            grade = 'C'
        elif final_score >= 60:
            grade = 'D'
        else:
            grade = 'F'

        # Count issues by severity
        issue_counts = {
            'errors': sum(1 for r in validation_results if not r.is_valid and r.severity == ValidationSeverity.ERROR),
            'warnings': sum(1 for r in validation_results if not r.is_valid and r.severity == ValidationSeverity.WARNING),
            'info': sum(1 for r in validation_results if not r.is_valid and r.severity == ValidationSeverity.INFO)
        }

        return {
            'score': round(final_score, 2),
            'grade': grade,
            'passed_checks': passed_checks,
            'total_checks': total_checks,
            'pass_rate': round(passed_checks / total_checks, 4) if total_checks > 0 else 0.0,
            'issue_counts': issue_counts,
            'details': f"{passed_checks}/{total_checks} checks passed"
        }

    def _get_suggested_default(self, field_name: str, data: Dict[str, Any]) -> Any:
        """Get a suggested default value for a missing field."""
        defaults = {
            'item_id': 'UNKNOWN_' + datetime.now().strftime('%Y%m%d_%H%M%S'),
            'annual_demand': 0.0,
            'unit_cost': 0.01,
            'ordering_cost': 0.0,
            'holding_cost_rate': 0.0,
            'lead_time': 0.0,
            'demand_std': 0.0,
            'lead_time_std': 0.0,
            'service_level': 0.95,
            'description': 'No description provided',
        }

        return defaults.get(field_name, None)


# Convenience functions
def check_data_completeness(data: Dict[str, Any], required_fields: Optional[List[str]] = None) -> List[ValidationResult]:
    """Check data completeness."""
    checker = DataQualityChecker()
    return checker.check_completeness(data, required_fields)

def check_data_accuracy(data: Dict[str, Any], historical_data: Optional[List[Dict[str, Any]]] = None) -> List[ValidationResult]:
    """Check data accuracy."""
    checker = DataQualityChecker()
    return checker.check_accuracy(data, historical_data)

def check_data_consistency(data: Dict[str, Any]) -> List[ValidationResult]:
    """Check data consistency."""
    checker = DataQualityChecker()
    return checker.check_consistency(data)

def check_data_timeliness(data: Dict[str, Any], max_age_days: int = 30) -> List[ValidationResult]:
    """Check data timeliness."""
    checker = DataQualityChecker()
    return checker.check_timeliness(data, max_age_days)

def run_all_data_quality_checks(data: Dict[str, Any],
                               historical_data: Optional[List[Dict[str, Any]]] = None,
                               required_fields: Optional[List[str]] = None,
                               max_age_days: int = 30) -> List[ValidationResult]:
    """Run all data quality checks."""
    checker = DataQualityChecker()
    return checker.run_all_quality_checks(data, historical_data, required_fields, max_age_days)


def get_quality_score(validation_results: List[ValidationResult]) -> Dict[str, Any]:
    """Calculate quality score from validation results."""
    checker = DataQualityChecker()
    return checker.get_quality_score(validation_results)