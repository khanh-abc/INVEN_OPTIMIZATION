"""
Forecasting models for the inventory optimization system.
Implements various demand forecasting techniques as part of the Forecasting branch.
"""
import logging
import numpy as np
from typing import Dict, Any, List, Optional, Union, Tuple
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timedelta

from core.exceptions import InventoryOptimizationError


logger = logging.getLogger(__name__)


@dataclass
class ForecastResult:
    """Result of a forecasting operation."""
    forecast_values: List[float]
    forecast_dates: List[datetime]
    model_name: str
    parameters: Dict[str, Any]
    confidence_intervals: Optional[List[Tuple[float, float]]] = None
    accuracy_metrics: Optional[Dict[str, float]] = None


class ForecastingModel(ABC):
    """Abstract base class for forecasting models."""

    def __init__(self, model_name: str):
        self.model_name = model_name
        self.logger = logging.getLogger(self.__class__.__name__)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)

    @abstractmethod
    def fit(self, historical_data: List[float], timestamps: Optional[List[datetime]] = None) -> bool:
        """
        Fit the model to historical data.

        Args:
            historical_data: List of historical demand values
            timestamps: Optional list of timestamps corresponding to data points

        Returns:
            True if fitting was successful, False otherwise
        """
        pass

    @abstractmethod
    def predict(self, periods: int, confidence_level: float = 0.95) -> ForecastResult:
        """
        Generate forecasts for future periods.

        Args:
            periods: Number of periods to forecast
            confidence_level: Confidence level for prediction intervals (default: 0.95)

        Returns:
            ForecastResult containing forecast values and metadata
        """
        pass

    @abstractmethod
    def get_parameters(self) -> Dict[str, Any]:
        """
        Get the current model parameters.

        Returns:
            Dictionary of model parameters
        """
        pass


class MovingAverageModel(ForecastingModel):
    """Simple Moving Average forecasting model."""

    def __init__(self, window_size: int = 3):
        super().__init__("MovingAverage")
        self.window_size = window_size
        self.fitted_values = None
        self.last_average = None

    def fit(self, historical_data: List[float], timestamps: Optional[List[datetime]] = None) -> bool:
        """Fit the moving average model."""
        try:
            if len(historical_data) < self.window_size:
                self.logger.warning(f"Not enough data for window size {self.window_size}. Using all available data.")
                self.window_size = len(historical_data)

            if len(historical_data) == 0:
                raise ValueError("No historical data provided")

            self.fitted_values = historical_data.copy()
            self.last_average = np.mean(historical_data[-self.window_size:])
            self.logger.info(f"MovingAverage model fitted with window size {self.window_size}")
            return True
        except Exception as e:
            self.logger.error(f"Error fitting MovingAverage model: {e}")
            return False

    def predict(self, periods: int, confidence_level: float = 0.95) -> ForecastResult:
        """Generate moving average forecasts."""
        if self.last_average is None:
            raise RuntimeError("Model must be fitted before making predictions")

        try:
            # Simple moving average forecasts the same value for all future periods
            forecast_values = [self.last_average] * periods

            # Generate future timestamps if we had them
            forecast_dates = []
            # In a real implementation, we would use the last timestamp and increment

            # Simple confidence interval based on historical variance
            if self.fitted_values and len(self.fitted_values) > 1:
                historical_variance = np.var(self.fitted_values)
                std_error = np.sqrt(historical_variance)
                # For simplicity, using a fixed multiplier for confidence interval
                margin = 1.96 * std_error  # 95% confidence
                confidence_intervals = [(val - margin, val + margin) for val in forecast_values]
            else:
                confidence_intervals = None

            return ForecastResult(
                forecast_values=forecast_values,
                forecast_dates=forecast_dates,
                model_name=self.model_name,
                parameters=self.get_parameters(),
                confidence_intervals=confidence_intervals
            )
        except Exception as e:
            self.logger.error(f"Error making MovingAverage predictions: {e}")
            raise

    def get_parameters(self) -> Dict[str, Any]:
        """Get moving average model parameters."""
        return {
            'window_size': self.window_size,
            'last_average': self.last_average
        }


class ExponentialSmoothingModel(ForecastingModel):
    """Exponential Smoothing forecasting model."""

    def __init__(self, alpha: float = 0.3):
        super().__init__("ExponentialSmoothing")
        if not 0 <= alpha <= 1:
            raise ValueError("Alpha must be between 0 and 1")
        self.alpha = alpha
        self.fitted_values = None
        self.last_smoothed = None

    def fit(self, historical_data: List[float], timestamps: Optional[List[datetime]] = None) -> bool:
        """Fit the exponential smoothing model."""
        try:
            if len(historical_data) == 0:
                raise ValueError("No historical data provided")

            self.fitted_values = historical_data.copy()
            # Simple exponential smoothing
            smoothed_values = []
            smoothed_values.append(historical_data[0])  # First value is the same

            for i in range(1, len(historical_data)):
                smoothed = self.alpha * historical_data[i] + (1 - self.alpha) * smoothed_values[i-1]
                smoothed_values.append(smoothed)

            self.last_smoothed = smoothed_values[-1]
            self.logger.info(f"ExponentialSmoothing model fitted with alpha {self.alpha}")
            return True
        except Exception as e:
            self.logger.error(f"Error fitting ExponentialSmoothing model: {e}")
            return False

    def predict(self, periods: int, confidence_level: float = 0.95) -> ForecastResult:
        """Generate exponential smoothing forecasts."""
        if self.last_smoothed is None:
            raise RuntimeError("Model must be fitted before making predictions")

        try:
            # Simple exponential smoothing forecasts the same value for all future periods
            forecast_values = [self.last_smoothed] * periods

            # Generate forecast dates (placeholder)
            forecast_dates = []

            # Simple confidence interval based on residuals
            if self.fitted_values and len(self.fitted_values) > 1:
                # Calculate residuals (simplified)
                residuals = []
                smoothed_values = []
                smoothed_values.append(self.fitted_values[0])
                for i in range(1, len(self.fitted_values)):
                    smoothed = self.alpha * self.fitted_values[i] + (1 - self.alpha) * smoothed_values[i-1]
                    smoothed_values.append(smoothed)
                    residuals.append(self.fitted_values[i] - smoothed)

                if len(residuals) > 0:
                    residual_std = np.std(residuals)
                    # For exponential smoothing, forecast error variance increases with steps ahead
                    # Simplified: constant variance for now
                    margin = 1.96 * residual_std * np.sqrt(np.arange(1, periods + 1))
                    confidence_intervals = []
                    for i, val in enumerate(forecast_values):
                        confidence_intervals.append((val - margin[i], val + margin[i]))
                else:
                    confidence_intervals = None
            else:
                confidence_intervals = None

            return ForecastResult(
                forecast_values=forecast_values,
                forecast_dates=forecast_dates,
                model_name=self.model_name,
                parameters=self.get_parameters(),
                confidence_intervals=confidence_intervals
            )
        except Exception as e:
            self.logger.error(f"Error making ExponentialSmoothing predictions: {e}")
            raise

    def get_parameters(self) -> Dict[str, Any]:
        """Get exponential smoothing model parameters."""
        return {
            'alpha': self.alpha,
            'last_smoothed': self.last_smoothed
        }


class WeightedMovingAverageModel(ForecastingModel):
    """Weighted Moving Average forecasting model."""

    def __init__(self, weights: List[float]):
        super().__init__("WeightedMovingAverage")
        if len(weights) == 0:
            raise ValueError("Weights list cannot be empty")
        if abs(sum(weights) - 1.0) > 1e-10:
            raise ValueError("Weights must sum to 1.0")
        self.weights = weights
        self.fitted_values = None

    def fit(self, historical_data: List[float], timestamps: Optional[List[datetime]] = None) -> bool:
        """Fit the weighted moving average model."""
        try:
            if len(historical_data) < len(self.weights):
                self.logger.warning(f"Not enough data for {len(self.weights)} weights. Using all available data with equal weights.")
                # Adjust weights to fit available data
                actual_window = len(historical_data)
                self.weights = [1.0 / actual_window] * actual_window

            self.fitted_values = historical_data.copy()
            self.logger.info(f"WeightedMovingAverage model fitted with weights {self.weights}")
            return True
        except Exception as e:
            self.logger.error(f"Error fitting WeightedMovingAverage model: {e}")
            return False

    def predict(self, periods: int, confidence_level: float = 0.95) -> ForecastResult:
        """Generate weighted moving average forecasts."""
        if self.fitted_values is None or len(self.fitted_values) < len(self.weights):
            raise RuntimeError("Model must be fitted with sufficient data before making predictions")

        try:
            # Calculate the weighted average of the most recent periods
            window_size = len(self.weights)
            recent_values = self.fitted_values[-window_size:]
            weighted_avg = np.dot(recent_values, self.weights)

            # Weighted moving average forecasts the same value for all future periods
            forecast_values = [weighted_avg] * periods

            # Generate forecast dates (placeholder)
            forecast_dates = []

            # Simple confidence interval based on historical variance
            if self.fitted_values and len(self.fitted_values) > 1:
                historical_variance = np.var(self.fitted_values)
                std_error = np.sqrt(historical_variance)
                margin = 1.96 * std_error  # 95% confidence
                confidence_intervals = [(val - margin, val + margin) for val in forecast_values]
            else:
                confidence_intervals = None

            return ForecastResult(
                forecast_values=forecast_values,
                forecast_dates=forecast_dates,
                model_name=self.model_name,
                parameters=self.get_parameters(),
                confidence_intervals=confidence_intervals
            )
        except Exception as e:
            self.logger.error(f"Error making WeightedMovingAverage predictions: {e}")
            raise

    def get_parameters(self) -> Dict[str, Any]:
        """Get weighted moving average model parameters."""
        return {
            'weights': self.weights.copy()
        }


class SimpleExponentialSmoothingModel(ForecastingModel):
    """Simple Exponential Smoothing (SES) model with trend and seasonality components."""

    def __init__(self, alpha: float = 0.3, beta: float = 0.1, gamma: float = 0.1):
        super().__init__("SimpleExponentialSmoothing")
        if not 0 <= alpha <= 1:
            raise ValueError("Alpha must be between 0 and 1")
        if not 0 <= beta <= 1:
            raise ValueError("Beta must be between 0 and 1")
        if not 0 <= gamma <= 1:
            raise ValueError("Gamma must be between 0 and 1")
        self.alpha = alpha
        self.beta = beta
        self.gamma = gamma
        self.level = None
        self.trend = None
        self.seasonal = None
        self.seasonal_periods = None
        self.fitted_values = None

    def fit(self, historical_data: List[float], timestamps: Optional[List[datetime]] = None,
            seasonal_periods: Optional[int] = None) -> bool:
        """Fit the exponential smoothing model with trend and seasonality."""
        try:
            if len(historical_data) == 0:
                raise ValueError("No historical data provided")

            self.fitted_values = historical_data.copy()
            self.seasonal_periods = seasonal_periods

            # Initialize components
            n = len(historical_data)

            # Initialize level
            if self.seasonal_periods and n >= self.seasonal_periods:
                # Use first season to initialize level
                self.level = np.mean(historical_data[:self.seasonal_periods])
            else:
                self.level = historical_data[0]

            # Initialize trend
            if self.seasonal_periods and n >= 2 * self.seasonal_periods:
                # Use first two seasons to initialize trend
                season1_avg = np.mean(historical_data[:self.seasonal_periods])
                season2_avg = np.mean(historical_data[self.seasonal_periods:2*self.seasonal_periods])
                self.trend = (season2_avg - season1_avg) / self.seasonal_periods
            else:
                self.trend = 0.0

            # Initialize seasonal components
            if self.seasonal_periods and n >= self.seasonal_periods:
                self.seasonal = []
                for i in range(self.seasonal_periods):
                    # Average of ratios for each seasonal position
                    ratios = []
                    for j in range(i, n, self.seasonal_periods):
                        if historical_data[j] != 0:
                            ratios.append(historical_data[j] / self.level)
                    if ratios:
                        self.seasonal.append(np.mean(ratios))
                    else:
                        self.seasonal.append(1.0)
            else:
                self.seasonal = [1.0]

            # Apply exponential smoothing with trend and seasonality
            # This is a simplified implementation
            self.logger.info(f"SimpleExponentialSmoothing model fitted with alpha={self.alpha}, beta={self.beta}, gamma={self.gamma}")
            return True
        except Exception as e:
            self.logger.error(f"Error fitting SimpleExponentialSmoothing model: {e}")
            return False

    def predict(self, periods: int, confidence_level: float = 0.95) -> ForecastResult:
        """Generate exponential smoothing with trend and seasonality forecasts."""
        if self.level is None or self.trend is None or self.seasonal is None:
            raise RuntimeError("Model must be fitted before making predictions")

        try:
            forecast_values = []
            forecast_dates = []

            for i in range(periods):
                # Calculate component values
                level_component = self.level + (i + 1) * self.trend

                # Seasonal component
                if self.seasonal_periods and len(self.seasonal) > 0:
                    seasonal_index = i % len(self.seasonal)
                    seasonal_component = self.seasonal[seasonal_index]
                else:
                    seasonal_component = 1.0

                # Forecast value
                forecast_value = level_component * seasonal_component
                forecast_values.append(forecast_value)

            # Simple confidence interval (placeholder)
            confidence_intervals = None

            return ForecastResult(
                forecast_values=forecast_values,
                forecast_dates=forecast_dates,
                model_name=self.model_name,
                parameters=self.get_parameters(),
                confidence_intervals=confidence_intervals
            )
        except Exception as e:
            self.logger.error(f"Error making SimpleExponentialSmoothing predictions: {e}")
            raise

    def get_parameters(self) -> Dict[str, Any]:
        """Get simple exponential smoothing model parameters."""
        return {
            'alpha': self.alpha,
            'beta': self.beta,
            'gamma': self.gamma,
            'level': self.level,
            'trend': self.trend,
            'seasonal': self.seasonal,
            'seasonal_periods': self.seasonal_periods
        }


# Factory function for creating forecasting models
def create_forecasting_model(model_type: str, **kwargs) -> ForecastingModel:
    """
    Create a forecasting model based on type.

    Args:
        model_type: Type of model ('moving_average', 'exponential_smoothing',
                   'weighted_moving_average', 'simple_exponential_smoothing')
        **kwargs: Model-specific parameters

    Returns:
        ForecastingModel instance
    """
    model_type = model_type.lower()

    if model_type == 'moving_average':
        window_size = kwargs.get('window_size', 3)
        return MovingAverageModel(window_size=window_size)

    elif model_type == 'exponential_smoothing':
        alpha = kwargs.get('alpha', 0.3)
        return ExponentialSmoothingModel(alpha=alpha)

    elif model_type == 'weighted_moving_average':
        weights = kwargs.get('weights', [0.5, 0.3, 0.2])
        return WeightedMovingAverageModel(weights=weights)

    elif model_type == 'simple_exponential_smoothing':
        alpha = kwargs.get('alpha', 0.3)
        beta = kwargs.get('beta', 0.1)
        gamma = kwargs.get('gamma', 0.1)
        return SimpleExponentialSmoothingModel(alpha=alpha, beta=beta, gamma=gamma)

    else:
        raise ValueError(f"Unsupported forecasting model type: {model_type}")


if __name__ == "__main__":
    # Example usage
    sample_data = [100, 120, 130, 110, 140, 150, 130, 160, 140, 155]

    # Test Moving Average
    ma_model = create_forecasting_model('moving_average', window_size=3)
    ma_model.fit(sample_data)
    ma_forecast = ma_model.predict(periods=3)
    print(f"Moving Average forecast: {ma_forecast.forecast_values}")

    # Test Exponential Smoothing
    es_model = create_forecasting_model('exponential_smoothing', alpha=0.3)
    es_model.fit(sample_data)
    es_forecast = es_model.predict(periods=3)
    print(f"Exponential Smoothing forecast: {es_forecast.forecast_values}")

    # Test Weighted Moving Average
    wma_model = create_forecasting_model('weighted_moving_average', weights=[0.5, 0.3, 0.2])
    wma_model.fit(sample_data)
    wma_forecast = wma_model.predict(periods=3)
    print(f"Weighted Moving Average forecast: {wma_forecast.forecast_values}")

    # Test Simple Exponential Smoothing
    ses_model = create_forecasting_model('simple_exponential_smoothing', alpha=0.3, beta=0.1, gamma=0.1)
    ses_model.fit(sample_data, seasonal_periods=4)
    ses_forecast = ses_model.predict(periods=3)
    print(f"Simple Exponential Smoothing forecast: {ses_forecast.forecast_values}")