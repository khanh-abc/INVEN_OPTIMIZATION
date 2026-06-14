"""
Demand signal processing for the inventory optimization system.
Implements noise filtering, outlier detection, demand segmentation, and promotional effect isolation
as part of the Data Collection & Validation branch.
"""
import logging
import numpy as np
from typing import Dict, Any, List, Optional, Tuple, Union
from scipy import stats
from core.exceptions import ValidationError


class DemandSignalProcessor:
    """
    Processes demand signals to improve data quality for inventory optimization.
    Handles noise filtering, outlier detection, demand segmentation, and promotional effect isolation.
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

    def filter_noise(self, demand_data: List[float],
                    method: str = 'moving_average',
                    window_size: int = 3,
                    **kwargs) -> List[float]:
        """
        Filter noise from demand data using various techniques.

        Args:
            demand_data: List of demand values (typically time series)
            method: Filtering method ('moving_average', 'exponential_smoothing', 'median', 'gaussian')
            window_size: Size of the window for local methods
            **kwargs: Additional parameters for specific methods

        Returns:
            Filtered demand data (same length as input)
        """
        if len(demand_data) == 0:
            return demand_data

        if method == 'moving_average':
            return self._moving_average_filter(demand_data, window_size)
        elif method == 'exponential_smoothing':
            alpha = kwargs.get('alpha', 0.3)
            return self._exponential_smoothing_filter(demand_data, alpha)
        elif method == 'median':
            return self._median_filter(demand_data, window_size)
        elif method == 'gaussian':
            sigma = kwargs.get('sigma', 1.0)
            return self._gaussian_filter(demand_data, sigma)
        else:
            self.logger.warning(f"Unknown filtering method: {method}. Returning original data.")
            return demand_data

    def _moving_average_filter(self, data: List[float], window_size: int) -> List[float]:
        """Apply moving average filter."""
        if window_size < 1:
            window_size = 1
        if window_size > len(data):
            window_size = len(data)

        filtered = []
        for i in range(len(data)):
            start_idx = max(0, i - window_size // 2)
            end_idx = min(len(data), i + window_size // 2 + 1)
            window = data[start_idx:end_idx]
            filtered.append(np.mean(window))
        return filtered

    def _exponential_smoothing_filter(self, data: List[float], alpha: float) -> List[float]:
        """Apply exponential smoothing filter."""
        if not 0 < alpha <= 1:
            alpha = 0.3  # Default to reasonable value

        if len(data) == 0:
            return data

        filtered = [float('nan')] * len(data)
        filtered[0] = data[0]  # First value unchanged

        for i in range(1, len(data)):
            filtered[i] = alpha * data[i-1] + (1 - alpha) * filtered[i-1]

        return filtered

    def _median_filter(self, data: List[float], window_size: int) -> List[float]:
        """Apply median filter."""
        if window_size < 1:
            window_size = 1
        if window_size % 2 == 0:
            window_size += 1  # Make odd
        if window_size > len(data):
            window_size = len(data) if len(data) % 2 == 1 else len(data) - 1
            if window_size < 1:
                window_size = 1

        filtered = []
        half_window = window_size // 2
        for i in range(len(data)):
            start_idx = max(0, i - half_window)
            end_idx = min(len(data), i + half_window + 1)
            window = data[start_idx:end_idx]
            filtered.append(np.median(window))
        return filtered

    def _gaussian_filter(self, data: List[float], sigma: float) -> List[float]:
        """Apply Gaussian filter."""
        if sigma <= 0:
            sigma = 1.0  # Default to reasonable value

        from scipy.ndimage import gaussian_filter1d
        try:
            filtered = gaussian_filter1d(np.array(data), sigma=sigma)
            return filtered.tolist()
        except Exception as e:
            self.logger.warning(f"Gaussian filtering failed: {e}. Returning original data.")
            return data

    def detect_outliers(self, demand_data: List[float],
                       method: str = 'iqr',
                       threshold: float = 1.5,
                       **kwargs) -> List[bool]:
        """
        Detect outliers in demand data.

        Args:
            demand_data: List of demand values
            method: Detection method ('iqr', 'zscore', 'modified_zscore')
            threshold: Threshold for outlier detection
            **kwargs: Additional parameters for specific methods

        Returns:
            List of booleans indicating whether each point is an outlier (True = outlier)
        """
        if len(demand_data) == 0:
            return []

        if method == 'iqr':
            return self._detect_outliers_iqr(demand_data, threshold)
        elif method == 'zscore':
            return self._detect_outliers_zscore(demand_data, threshold)
        elif method == 'modified_zscore':
            return self._detect_outliers_modified_zscore(demand_data, threshold)
        else:
            self.logger.warning(f"Unknown outlier detection method: {method}. Returning all False.")
            return [False] * len(demand_data)

    def _detect_outliers_iqr(self, data: List[float], threshold: float) -> List[bool]:
        """Detect outliers using Interquartile Range method."""
        if len(data) < 4:
            return [False] * len(data)  # Need at least 4 points for IQR

        q1 = np.percentile(data, 25)
        q3 = np.percentile(data, 75)
        iqr = q3 - q1

        if iqr == 0:
            # All values are the same - no outliers by IQR method
            return [False] * len(data)

        lower_bound = q1 - threshold * iqr
        upper_bound = q3 + threshold * iqr

        return [(x < lower_bound) or (x > upper_bound) for x in data]

    def _detect_outliers_zscore(self, data: List[float], threshold: float) -> List[bool]:
        """Detect outliers using Z-score method."""
        if len(data) < 2:
            return [False] * len(data)  # Need at least 2 points for std

        mean_val = np.mean(data)
        std_val = np.std(data)

        if std_val == 0:
            # All values are the same - no outliers
            return [False] * len(data)

        z_scores = np.abs((np.array(data) - mean_val) / std_val)
        return (z_scores > threshold).tolist()

    def _detect_outliers_modified_zscore(self, data: List[float], threshold: float) -> List[bool]:
        """Detect outliers using Modified Z-score method (more robust to outliers)."""
        if len(data) < 2:
            return [False] * len(data)

        median_val = np.median(data)
        mad = np.median(np.abs(np.array(data) - median_val))

        if mad == 0:
            # All values are the same - no outliers
            return [False] * len(data)

        # Modified Z-score = 0.6745 * (x - median) / MAD
        modified_z_scores = 0.6745 * np.abs(np.array(data) - median_val) / mad
        return (modified_z_scores > threshold).tolist()

    def remove_outliers(self, demand_data: List[float],
                       method: str = 'iqr',
                       threshold: float = 1.5,
                       replacement_method: str = 'interpolate',
                       **kwargs) -> List[float]:
        """
        Remove or replace outliers in demand data.

        Args:
            demand_data: List of demand values
            method: Outlier detection method
            threshold: Threshold for outlier detection
            replacement_method: How to replace outliers ('remove', 'interpolate', 'median', 'mean')
            **kwargs: Additional parameters

        Returns:
            Demand data with outliers handled
        """
        if len(demand_data) == 0:
            return demand_data

        outliers = self.detect_outliers(demand_data, method, threshold, **kwargs)

        if not any(outliers):
            return demand_data  # No outliers found

        self.logger.info(f"Detected {sum(outliers)} outliers in demand data")

        if replacement_method == 'remove':
            # Return only non-outlier values
            return [demand_data[i] for i in range(len(demand_data)) if not outliers[i]]
        elif replacement_method == 'interpolate':
            # Interpolate outlier values
            return self._interpolate_outliers(demand_data, outliers)
        elif replacement_method == 'median':
            # Replace outliers with median of non-outliers
            non_outlier_values = [demand_data[i] for i in range(len(demand_data)) if not outliers[i]]
            if non_outlier_values:
                median_val = np.median(non_outlier_values)
                return [median_val if outliers[i] else demand_data[i] for i in range(len(demand_data))]
            else:
                return demand_data  # All are outliers, return original
        elif replacement_method == 'mean':
            # Replace outliers with mean of non-outliers
            non_outlier_values = [demand_data[i] for i in range(len(demand_data)) if not outliers[i]]
            if non_outlier_values:
                mean_val = np.mean(non_outlier_values)
                return [mean_val if outliers[i] else demand_data[i] for i in range(len(demand_data))]
            else:
                return demand_data  # All are outliers, return original
        else:
            self.logger.warning(f"Unknown replacement method: {replacement_method}. Returning original data.")
            return demand_data

    def _interpolate_outliers(self, data: List[float], outliers: List[bool]) -> List[float]:
        """Interpolate outlier values using neighboring non-outlier values."""
        if len(data) == 0:
            return data

        result = data.copy()
        n = len(data)

        for i in range(n):
            if outliers[i]:
                # Find previous non-outlier
                prev_val = None
                prev_idx = None
                for j in range(i-1, -1, -1):
                    if not outliers[j]:
                        prev_val = data[j]
                        prev_idx = j
                        break

                # Find next non-outlier
                next_val = None
                next_idx = None
                for j in range(i+1, n):
                    if not outliers[j]:
                        next_val = data[j]
                        next_idx = j
                        break

                # Interpolate if we have both neighbors
                if prev_val is not None and next_val is not None:
                    # Linear interpolation
                    if next_idx != prev_idx:  # Avoid division by zero
                        ratio = (i - prev_idx) / (next_idx - prev_idx)
                        result[i] = prev_val + ratio * (next_val - prev_val)
                    else:
                        result[i] = prev_val  # Shouldn't happen, but just in case
                elif prev_val is not None:
                    # Only previous value available
                    result[i] = prev_val
                elif next_val is not None:
                    # Only next value available
                    result[i] = next_val
                # If neither available, keep original (shouldn't happen if we checked for any outliers)

        return result

    def segment_demand(self, demand_data: List[float],
                      timestamps: Optional[List[Union[str, float]]] = None,
                      method: str = 'xyz',
                      **kwargs) -> Dict[str, Any]:
        """
        Segment demand data based on variability patterns (XYZ analysis).

        Args:
            demand_data: List of demand values
            timestamps: Optional timestamps for the demand data
            method: Segmentation method ('xyz', 'volume_variability', 'seasonal')
            **kwargs: Additional parameters for specific methods

        Returns:
            Dictionary containing segmentation results
        """
        if method == 'xyz':
            return self._xyz_segmentation(demand_data, **kwargs)
        elif method == 'volume_variability':
            return self._volume_variability_segmentation(demand_data, **kwargs)
        elif method == 'seasonal':
            return self._seasonal_segmentation(demand_data, timestamps, **kwargs)
        else:
            self.logger.warning(f"Unknown segmentation method: {method}. Returning empty result.")
            return {'segments': {}, 'summary': {'total_items': 0}}

    def _xyz_segmentation(self, demand_data: List[float], **kwargs) -> Dict[str, Any]:
        """
        Perform XYZ segmentation based on demand variability.
        X: Low variability (stable demand)
        Y: Medium variability
        Z: High variability (irregular demand)
        """
        if len(demand_data) < 4:
            return {
                'segments': {'X': [], 'Y': [], 'Z': []},
                'summary': {'total_items': len(demand_data),
                           'X_count': 0, 'Y_count': 0, 'Z_count': 0,
                           'X_pct': 0.0, 'Y_pct': 0.0, 'Z_pct': 0.0}
            }

        # Calculate coefficient of variation (CV) for each item
        # For time series data, we calculate CV of the series
        mean_demand = np.mean(demand_data)
        if mean_demand == 0:
            # Handle zero mean case
            cv_values = [float('inf') if x > 0 else 0.0 for x in demand_data]
        else:
            cv_values = [np.std(demand_data) / mean_demand] * len(demand_data)  # Same CV for all points in simple case

        # Actually, for XYZ analysis we typically need multiple time periods per item
        # But since we're dealing with a single time series, we'll treat the whole series as one "item"
        # In a real implementation, you'd have multiple items each with their own time series
        mean_cv = np.mean(cv_values) if cv_values else 0.0

        # Define thresholds for X, Y, Z classification
        # These are typically-based on the distribution of CV values across items
        # For simplicity, we'll use fixed thresholds based on common practice
        x_threshold = 0.5   # CV < 0.5 -> Low variability (X)
        y_threshold = 1.5   # CV < 1.5 -> Medium variability (Y), else -> High variability (Z)

        if mean_cv < x_threshold:
            segment = 'X'
        elif mean_cv < y_threshold:
            segment = 'Y'
        else:
            segment = 'Z'

        # For a single time series, all points belong to the same segment
        segments = {
            'X': demand_data if segment == 'X' else [],
            'Y': demand_data if segment == 'Y' else [],
            'Z': demand_data if segment == 'Z' else []
        }

        summary = {
            'total_items': 1,
            'X_count': 1 if segment == 'X' else 0,
            'Y_count': 1 if segment == 'Y' else 0,
            'Z_count': 1 if segment == 'Z' else 0,
            'X_pct': 100.0 if segment == 'X' else 0.0,
            'Y_pct': 100.0 if segment == 'Y' else 0.0,
            'Z_pct': 100.0 if segment == 'Z' else 0.0,
            'mean_cv': mean_cv
        }

        return {
            'segments': segments,
            'summary': summary,
            'method': 'xyz',
            'parameters': {'x_threshold': x_threshold, 'y_threshold': y_threshold}
        }

    def _volume_variability_segmentation(self, demand_data: List[float], **kwargs) -> Dict[str, Any]:
        """Segment based on volume and variability (simplified version)."""
        # This would typically require multiple items with their volume and variability metrics
        # For single time series, return a simplified result
        mean_volume = np.mean(demand_data) if demand_data else 0.0
        cv = np.std(demand_data) / mean_volume if mean_volume > 0 else 0.0

        # Simple classification based on volume and variability
        if mean_volume > np.percentile(demand_data, 75) if len(demand_data) > 0 else False:
            volume_category = 'HIGH'
        elif mean_volume > np.percentile(demand_data, 25) if len(demand_data) > 0 else False:
            volume_category = 'MEDIUM'
        else:
            volume_category = 'LOW'

        if cv < 0.5:
            variability_category = 'LOW'
        elif cv < 1.5:
            variability_category = 'MEDIUM'
        else:
            variability_category = 'HIGH'

        return {
            'segments': {
                f'{volume_category}_{variability_category}': demand_data
            },
            'summary': {
                'total_items': 1,
                'mean_volume': mean_volume,
                'coefficient_of_variation': cv,
                'volume_category': volume_category,
                'variability_category': variability_category
            },
            'method': 'volume_variability'
        }

    def _seasonal_segmentation(self, demand_data: List[float],
                              timestamps: Optional[List[Union[str, float]]] = None,
                              **kwargs) -> Dict[str, Any]:
        """Segment based on seasonal patterns."""
        # Simplified seasonal detection
        if len(demand_data) < 4:
            return {'segments': {}, 'summary': {'total_items': len(demand_data)}, 'method': 'seasonal'}

        # Try to detect seasonality using autocorrelation (simplified)
        # In practice, you'd use more sophisticated methods like FFT or seasonal decomposition
        try:
            # Check for yearly seasonality (assuming monthly data)
            if len(demand_data) >= 12:
                # Simple seasonal strength calculation
                seasonal_strength = self._calculate_seasonal_strength(demand_data, 12)
                is_seasonal = seasonal_strength > 0.3  # Arbitrary threshold
            else:
                is_seasonal = False
                seasonal_strength = 0.0
        except Exception:
            is_seasonal = False
            seasonal_strength = 0.0

        return {
            'segments': {
                'seasonal' if is_seasonal else 'non_seasonal': demand_data
            },
            'summary': {
                'total_items': 1,
                'is_seasonal': is_seasonal,
                'seasonal_strength': seasonal_strength,
                'recommended_period': 12 if is_seasonal else None
            },
            'method': 'seasonal'
        }

    def _calculate_seasonal_strength(self, data: List[float], period: int) -> float:
        """Calculate strength of seasonal pattern (simplified)."""
        if len(data) < 2 * period:
            return 0.0

        try:
            # Simple approach: compare variance of residuals with and without seasonal adjustment
            # This is a simplified version - real seasonal decomposition is more complex
            seasonal_component = np.zeros(len(data))
            for i in range(period, len(data)):
                seasonal_component[i] = data[i - period]

            # Detrended data (simple approach)
            detrended = np.array(data) - seasonal_component
            residual_variance = np.var(detrended)
            original_variance = np.var(data)

            if original_variance > 0:
                seasonal_strength = 1.0 - (residual_variance / original_variance)
                return max(0.0, min(1.0, seasonal_strength))  # Clamp between 0 and 1
            else:
                return 0.0
        except Exception:
            return 0.0

    def isolate_promotional_effects(self, demand_data: List[float],
                                   promotional_flags: Optional[List[bool]] = None,
                                   baseline_method: str = 'median',
                                   **kwargs) -> Dict[str, Any]:
        """
        Isolate promotional effects from demand data.

        Args:
            demand_data: List of demand values
            promotional_flags: Optional list indicating which periods had promotions
            baseline_method: Method to calculate baseline ('median', 'mean', 'moving_average')
            **kwargs: Additional parameters

        Returns:
            Dictionary containing baseline demand and promotional uplift
        """
        if len(demand_data) == 0:
            return {
                'baseline_demand': [],
                'promotional_uplift': [],
                'is_promotional': [],
                'summary': {'total_periods': 0, 'promotional_periods': 0}
            }

        # If promotional flags not provided, attempt to detect promotions
        if promotional_flags is None:
            promotional_flags = self._detect_promotional_periods(demand_data, **kwargs)

        # Calculate baseline demand
        if baseline_method == 'median':
            # Use median of non-promotional periods as baseline
            non_promo_demand = [demand_data[i] for i in range(len(demand_data))
                               if i < len(promotional_flags) and not promotional_flags[i]]
            if non_promo_demand:
                baseline_value = np.median(non_promo_demand)
                baseline_demand = [baseline_value] * len(demand_data)
            else:
                # Fallback to overall median if no non-promotional periods
                baseline_value = np.median(demand_data) if demand_data else 0.0
                baseline_demand = [baseline_value] * len(demand_data)
        elif baseline_method == 'mean':
            non_promo_demand = [demand_data[i] for i in range(len(demand_data))
                               if i < len(promotional_flags) and not promotional_flags[i]]
            if non_promo_demand:
                baseline_value = np.mean(non_promo_demand)
                baseline_demand = [baseline_value] * len(demand_data)
            else:
                # Fallback to overall mean if no non-promotional periods
                baseline_value = np.mean(demand_data) if demand_data else 0.0
                baseline_demand = [baseline_value] * len(demand_data)
        elif baseline_method == 'moving_average':
            window_size = kwargs.get('window_size', 3)
            baseline_demand = self._moving_average_filter(demand_data, window_size)
            # For promotional periods, we might want to adjust this - simplified approach
            baseline_demand = [bd if not promo else bd * 0.8  # Assume promo increases demand by 25%
                              for bd, promo in zip(baseline_demand, promotional_flags +
                                                  [False] * max(0, len(demand_data) - len(promotional_flags)))]
        else:
            # Default to median
            baseline_value = np.median(demand_data) if demand_data else 0.0
            baseline_demand = [baseline_value] * len(demand_data)

        # Calculate promotional uplift
        promotional_uplift = []
        for i in range(len(demand_data)):
            promo_flag = promotional_flags[i] if i < len(promotional_flags) else False
            baseline_val = baseline_demand[i] if i < len(baseline_demand) else 0.0
            actual_val = demand_data[i] if i < len(demand_data) else 0.0

            if baseline_val > 0:
                uplift_pct = ((actual_val - baseline_val) / baseline_val) * 100
            else:
                uplift_pct = 0.0 if actual_val == 0 else float('inf')

            promotional_uplift.append(uplift_pct)

        # Summary
        promotional_periods = sum(1 for i in range(len(promotional_flags)) if i < len(promotional_flags) and promotional_flags[i])
        total_periods = len(demand_data)

        return {
            'baseline_demand': baseline_demand,
            'promotional_uplift': promotional_uplift,
            'is_promotional': promotional_flags + [False] * max(0, len(demand_data) - len(promotional_flags)),
            'summary': {
                'total_periods': total_periods,
                'promotional_periods': promotional_periods,
                'non_promotional_periods': total_periods - promotional_periods,
                'average_uplift_pct': np.mean([x for x in promotional_uplift if x != float('inf')]) if promotional_periods > 0 else 0.0
            }
        }

    def _detect_promotional_periods(self, demand_data: List[float], **kwargs) -> List[bool]:
        """
        Attempt to detect promotional periods in demand data.
        This is a simplified implementation - real promotional detection is more complex.
        """
        if len(demand_data) < 4:
            return [False] * len(demand_data)

        # Simple method: detect spikes that are significantly above baseline
        threshold_multiplier = kwargs.get('threshold_multiplier', 2.0)
        min_promo_duration = kwargs.get('min_promo_duration', 2)

        # Calculate baseline using median of rolling window
        window_size = kwargs.get('baseline_window', 7)
        if window_size > len(demand_data):
            window_size = len(data) if len(data) % 2 == 1 else len(data) - 1
            if window_size < 3:
                window_size = 3

        baseline = self._moving_average_filter(demand_data, window_size)
        threshold = threshold_multiplier

        # Detect periods where demand is significantly above baseline
        potential_promo = []
        for i in range(len(demand_data)):
            baseline_val = baseline[i] if i < len(baseline) else 0.0
            actual_val = demand_data[i]
            if baseline_val > 0:
                ratio = actual_val / baseline_val
                potential_promo.append(ratio > threshold)
            else:
                potential_promo.append(False)

        # Apply minimum duration filter
        promo_flags = self._apply_min_duration_filter(potential_promo, min_promo_duration)

        return promo_flags

    def _apply_min_duration_filter(self, flags: List[bool], min_duration: int) -> List[bool]:
        """Apply minimum duration filter to flag sequences."""
        if len(flags) == 0 or min_duration <= 1:
            return flags

        result = flags.copy()
        i = 0
        while i < len(result):
            if result[i]:  # Start of a potential promo period
                # Find end of this period
                j = i
                while j < len(result) and result[j]:
                    j += 1
                period_length = j - i

                if period_length < min_duration:
                    # Too short - remove the flags
                    for k in range(i, j):
                        result[k] = False
                i = j  # Continue after this period
            else:
                i += 1

        return result


# Convenience functions
def process_demand_signal(demand_data: List[float],
                         filter_method: str = 'moving_average',
                         filter_window: int = 3,
                         outlier_method: str = 'iqr',
                         outlier_threshold: float = 1.5,
                         **kwargs) -> Dict[str, Any]:
    """
    Process demand signal through filtering and outlier detection.

    Args:
        demand_data: List of demand values
        filter_method: Noise filtering method
        filter_window: Window size for filtering
        outlier_method: Outlier detection method
        outlier_threshold: Threshold for outlier detection
        **kwargs: Additional parameters

    Returns:
        Dictionary containing processed data and metadata
    """
    processor = DemandSignalProcessor()

    # Step 1: Filter noise
    filtered_data = processor.filter_noise(demand_data, filter_method, filter_window, **kwargs)

    # Step 2: Detect outliers
    outliers = processor.detect_outliers(filtered_data, outlier_method, outlier_threshold, **kwargs)

    # Step 3: Handle outliers
    cleaned_data = processor.remove_outliers(filtered_data, outlier_method, outlier_threshold, **kwargs)

    return {
        'original_data': demand_data,
        'filtered_data': filtered_data,
        'cleaned_data': cleaned_data,
        'outliers_detected': outliers,
        'outlier_count': sum(outliers),
        'processing_steps': ['noise_filtering', 'outlier_detection', 'outlier_handling'],
        'parameters': {
            'filter_method': filter_method,
            'filter_window': filter_window,
            'outlier_method': outlier_method,
            'outlier_threshold': outlier_threshold
        }
    }

def segment_demand_xyz(demand_data: List[float], **kwargs) -> Dict[str, Any]:
    """Segment demand data using XYC analysis."""
    processor = DemandSignalProcessor()
    return processor.segment_demand(demand_data, method='xyz', **kwargs)

def isolate_promotional_effects(demand_data: List[float],
                               promotional_flags: Optional[List[bool]] = None,
                               **kwargs) -> Dict[str, Any]:
    """Isolate promotional effects from demand data."""
    processor = DemandSignalProcessor()
    return processor.isolate_promotional_effects(demand_data, promotional_flags, **kwargs)


if __name__ == "__main__":
    # Example usage
    np.random.seed(42)
    # Generate sample demand data with noise, trend, and outliers
    base_demand = 100
    trend = np.linspace(0, 20, 24)  # Upward trend
    seasonality = 10 * np.sin(np.arange(24) * np.pi / 6)  # Yearly seasonality
    noise = np.random.normal(0, 5, 24)  # Random noise
    outliers = [0, 0, 0, 0, 0, 0, 0, 0, 50, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -30]  # Some outliers
    demand_data = (base_demand + trend + seasonality + noise + outliers).tolist()

    print("Original demand data (first 10 values):")
    print([round(x, 1) for x in demand_data[:10]])

    # Process the demand signal
    result = process_demand_signal(
        demand_data,
        filter_method='exponential_smoothing',
        filter_window=3,
        outlier_method='modified_zscore',
        outlier_threshold=2.5,
        alpha=0.3
    )

    print("\nFiltered data (first 10 values):")
    print([round(x, 1) for x in result['filtered_data'][:10]])
    print("\nCleaned data (first 10 values):")
    print([round(x, 1) for x in result['cleaned_data'][:10]])
    print(f"\nOutliers detected: {result['outlier_count']}")
    print(f"Outlier positions: {[i for i, x in enumerate(result['outliers_detected']) if x]}")

    # Test XYZ segmentation
    xyz_result = segment_demand_xyz(demand_data)
    print(f"\nXYZ Segmentation: {xyz_result['summary']}")

    # Test promotional effect isolation (simulated)
    promo_flags = [False] * 12 + [True] * 4 + [False] * 8  # Simulate a promotion in months 13-16
    promo_result = isolate_promotional_effects(demand_data, promo_flags)
    print(f"\nPromotional effect analysis: {promo_result['summary']}")