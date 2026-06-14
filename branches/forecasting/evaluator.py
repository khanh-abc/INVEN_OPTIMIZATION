"""
Forecast evaluator for the inventory optimization system.
Measures forecast accuracy and performance as part of the Forecasting branch.
"""
import logging
import numpy as np
from typing import Dict, Any, List, Optional, Tuple, Union
from dataclasses import dataclass

from core.exceptions import InventoryOptimizationError
from .models import ForecastResult


logger = logging.getLogger(__name__)


@dataclass
class AccuracyMetrics:
    """Container for forecast accuracy metrics."""
    mae: float = 0.0          # Mean Absolute Error
    mse: float = 0.0          # Mean Squared Error
    rmse: float = 0.0         # Root Mean Squared Error
    mape: float = 0.0         # Mean Absolute Percentage Error
    smape: float = 0.0        # Symmetric Mean Absolute Percentage Error
    mpe: float = 0.0          # Mean Percentage Error
    forecast_bias: float = 0.0 # Forecast Bias (Mean Error)
    theil_u: float = 0.0      # Theil's U statistic
    directional_accuracy: float = 0.0  # Directional Accuracy (Hit Rate)

    def to_dict(self) -> Dict[str, float]:
        """Convert metrics to dictionary."""
        return {
            'mae': self.mae,
            'mse': self.mse,
            'rmse': self.rmse,
            'mape': self.mape,
            'smape': self.smape,
            'mpe': self.mpe,
            'forecast_bias': self.forecast_bias,
            'theil_u': self.theil_u,
            'directional_accuracy': self.directional_accuracy
        }


class ForecastEvaluator:
    """
    Evaluates forecast accuracy using various error metrics and statistical tests.
    """

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)

    def evaluate_forecast(self, forecast: ForecastResult,
                          actual_values: List[float],
                          timestamps: Optional[List[Any]] = None) -> AccuracyMetrics:
        """
        Evaluate forecast accuracy against actual values.

        Args:
            forecast: ForecastResult object containing predicted values
            actual_values: List of actual observed values
            timestamps: Optional list of timestamps (for time-series specific metrics)

        Returns:
            AccuracyMetrics object containing various accuracy measures
        """
        try:
            # Validate inputs
            if len(forecast.forecast_values) != len(actual_values):
                raise ValueError(
                    f"Forecast length ({len(forecast.forecast_values)}) "
                    f"does not match actual length ({len(actual_values)})"
                )

            if len(actual_values) == 0:
                raise ValueError("Actual values list cannot be empty")

            # Convert to numpy arrays for calculations
            forecast_arr = np.array(forecast.forecast_values, dtype=float)
            actual_arr = np.array(actual_values, dtype=float)

            # Calculate basic error metrics
            errors = forecast_arr - actual_arr
            abs_errors = np.abs(errors)
            squared_errors = errors ** 2

            # Mean Absolute Error (MAE)
            mae = np.mean(abs_errors)

            # Mean Squared Error (MSE)
            mse = np.mean(squared_errors)

            # Root Mean Squared Error (RMSE)
            rmse = np.sqrt(mse)

            # Mean Absolute Percentage Error (MAPE)
            # Avoid division by zero
            non_zero_actuals = actual_arr != 0
            if np.any(non_zero_actuals):
                ape = np.where(non_zero_actuals, np.abs(errors[non_zero_actuals] / actual_arr[non_zero_actuals]), 0)
                mape = np.mean(ape) * 100  # Convert to percentage
            else:
                # If all actuals are zero, use MAE as percentage of mean forecast (if mean forecast > 0)
                mean_forecast = np.mean(forecast_arr)
                if mean_forecast > 0:
                    mape = (mae / mean_forecast) * 100
                else:
                    mape = 0.0

            # Symmetric Mean Absolute Percentage Error (SMAPE)
            denominator = np.abs(actual_arr) + np.abs(forecast_arr)
            # Avoid division by zero
            non_zero_denom = denominator != 0
            if np.any(non_zero_denom):
                smape_vals = np.where(non_zero_denom, 2 * abs_errors[non_zero_denom] / denominator[non_zero_denom], 0)
                smape = np.mean(smape_vals) * 100  # Convert to percentage
            else:
                smape = 0.0

            # Mean Percentage Error (MPE)
            if np.any(non_zero_actuals):
                pe = np.where(non_zero_actuals, errors[non_zero_actuals] / actual_arr[non_zero_actuals], 0)
                mpe = np.mean(pe) * 100  # Convert to percentage
            else:
                mpe = 0.0

            # Forecast Bias (Mean Error)
            forecast_bias = np.mean(errors)

            # Theil's U statistic
            # Compares forecast error to a naive forecast (no change)
            if len(actual_arr) > 1:
                naive_errors = np.diff(actual_arr)  # Actual_t - Actual_{t-1}
                if len(naive_errors) > 0:
                    # For multi-step ahead, we need to adjust - using simplified version
                    actual_changes = np.diff(actual_arr[:-1]) if len(actual_arr) > 1 else np.array([0])
                    forecast_changes = np.diff(forecast_arr[:-1]) if len(forecast_arr) > 1 else np.array([0])

                    if len(actual_changes) > 0 and len(forecast_changes) > 0:
                        mse_forecast_changes = np.mean((forecast_changes - actual_changes) ** 2)
                        mse_naive_changes = np.mean(naive_errors ** 2) if len(naive_errors) > 0 else 1e-10

                        if mse_naive_changes > 0:
                            theil_u = np.sqrt(mse_forecast_changes / mse_naive_changes)
                        else:
                            theil_u = 0.0
                    else:
                        theil_u = 0.0
                else:
                    theil_u = 0.0
            else:
                theil_u = 0.0

            # Directional Accuracy (Hit Rate)
            # Percentage of correct directional predictions
            if len(actual_arr) > 1 and len(forecast_arr) > 1:
                actual_directions = np.diff(actual_arr) > 0  # True if increasing
                forecast_directions = np.diff(forecast_arr) > 0  # True if increasing

                if len(actual_directions) > 0:
                    directional_accuracy = np.mean(actual_directions == forecast_directions) * 100
                else:
                    directional_accuracy = 0.0
            else:
                directional_accuracy = 0.0

            metrics = AccuracyMetrics(
                mae=float(mae),
                mse=float(mse),
                rmse=float(rmse),
                mape=float(mape),
                smape=float(smape),
                mpe=float(mpe),
                forecast_bias=float(forecast_bias),
                theil_u=float(theil_u),
                directional_accuracy=float(directional_accuracy)
            )

            self.logger.debug(f"Forecast evaluation completed: MAPE={mape:.2f}%, RMSE={rmse:.2f}")
            return metrics

        except Exception as e:
            self.logger.error(f"Error evaluating forecast: {e}")
            # Return zero metrics on error
            return AccuracyMetrics()

    def evaluate_multiple_forecasts(self, forecasts: List[ForecastResult],
                                    actual_values_list: List[List[float]]) -> List[AccuracyMetrics]:
        """
        Evaluate multiple forecasts against corresponding actual values.

        Args:
            forecasts: List of ForecastResult objects
            actual_values_list: List of lists containing actual values for each forecast

        Returns:
            List of AccuracyMetrics objects corresponding to each forecast
        """
        if len(forecasts) != len(actual_values_list):
            raise ValueError(
                f"Number of forecasts ({len(forecasts)}) "
                f"does not match number of actual values lists ({len(actual_values_list)})"
            )

        metrics_list = []
        for i, (forecast, actual_values) in enumerate(zip(forecasts, actual_values_list)):
            try:
                metrics = self.evaluate_forecast(forecast, actual_values)
                metrics_list.append(metrics)
            except Exception as e:
                self.logger.warning(f"Error evaluating forecast {i}: {e}")
                metrics_list.append(AccuracyMetrics())  # Add zero metrics for failed evaluation

        return metrics_list

    def compare_models(self, forecast_results: Dict[str, ForecastResult],
                       actual_values: List[float]) -> Dict[str, AccuracyMetrics]:
        """
        Compare multiple models' forecasts against the same actual values.

        Args:
            forecast_results: Dictionary mapping model_name to ForecastResult
            actual_values: List of actual observed values

        Returns:
            Dictionary mapping model_name to AccuracyMetrics
        """
        comparison = {}
        for model_name, forecast in forecast_results.items():
            try:
                metrics = self.evaluate_forecast(forecast, actual_values)
                comparison[model_name] = metrics
                self.logger.debug(f"Model {model_name} evaluation: MAPE={metrics.mape:.2f}%")
            except Exception as e:
                self.logger.error(f"Error evaluating model {model_name}: {e}")
                comparison[model_name] = AccuracyMetrics()  # Add zero metrics for failed evaluation

        return comparison

    def get_best_model(self, forecast_results: Dict[str, ForecastResult],
                       actual_values: List[float],
                       metric: str = 'mape') -> Tuple[Optional[str], float]:
        """
        Identify the best performing model based on a specific metric.

        Args:
            forecast_results: Dictionary mapping model_name to ForecastResult
            actual_values: List of actual observed values
            metric: Metric to use for comparison ('mape', 'mae', 'rmse', etc.)

        Returns:
            Tuple of (best_model_name, best_metric_value)
        """
        if not forecast_results:
            return None, float('inf')

        comparison = self.compare_models(forecast_results, actual_values)

        best_model = None
        best_value = float('inf')

        # For error metrics, lower is better
        error_metrics = ['mae', 'mse', 'rmse', 'mape', 'smape', 'theil_u']

        for model_name, metrics in comparison.items():
            metric_value = getattr(metrics, metric, float('inf'))

            # For directional accuracy, higher is better
            if metric == 'directional_accuracy':
                if metric_value > best_value:
                    best_value = metric_value
                    best_model = model_name
            else:
                # For error metrics, lower is better
                if metric_value < best_value:
                    best_value = metric_value
                    best_model = model_name

        if best_model:
            self.logger.info(f"Best model: {best_model} ({metric}: {best_value:.4f})")

        return best_model, best_value

    def generate_evaluation_report(self, metrics: AccuracyMetrics,
                                   model_name: str = "Model") -> str:
        """
        Generate a formatted evaluation report.

        Args:
            metrics: AccuracyMetrics object
            model_name: Name of the model being evaluated

        Returns:
            Formatted string report
        """
        report = f"\n=== Forecast Evaluation Report for {model_name} ===\n"
        report += f"Mean Absolute Error (MAE):     {metrics.mae:.4f}\n"
        report += f"Mean Squared Error (MSE):      {metrics.mse:.4f}\n"
        report += f"Root Mean Squared Error (RMSE): {metrics.rmse:.4f}\n"
        report += f"Mean Absolute Percentage Error (MAPE): {metrics.mape:.2f}%\n"
        report += f"Symmetric MAPE (SMAPE):        {metrics.smape:.2f}%\n"
        report += f"Mean Percentage Error (MPE):   {metrics.mpe:.2f}%\n"
        report += f"Forecast Bias (ME):            {metrics.forecast_bias:.4f}\n"
        report += f"Theil's U Statistic:           {metrics.theil_u:.4f}\n"
        report += f"Directional Accuracy:          {metrics.directional_accuracy:.2f}%\n"
        report += "=" * (50 + len(model_name)) + "\n"

        return report


# Convenience functions
def create_forecast_evaluator() -> ForecastEvaluator:
    """Create and return a new ForecastEvaluator instance."""
    return ForecastEvaluator()


def evaluate_forecast_accuracy(forecast: ForecastResult,
                               actual_values: List[float]) -> AccuracyMetrics:
    """
    Convenience function to evaluate a single forecast's accuracy.

    Args:
        forecast: ForecastResult object containing predicted values
        actual_values: List of actual observed values

    Returns:
        AccuracyMetrics object containing various accuracy measures
    """
    evaluator = ForecastEvaluator()
    return evaluator.evaluate_forecast(forecast, actual_values)


if __name__ == "__main__":
    # Example usage
    evaluator = create_forecast_evaluator()

    # Sample forecast and actual values
    forecast_values = [105, 115, 125, 115, 135]
    actual_values = [100, 120, 130, 110, 140]

    # Create a mock ForecastResult
    from .models import ForecastResult
    forecast_result = ForecastResult(
        forecast_values=forecast_values,
        forecast_dates=[],  # Placeholder
        model_name="TestModel",
        parameters={'test_param': 1.0}
    )

    # Evaluate forecast
    metrics = evaluator.evaluate_forecast(forecast_result, actual_values)
    print(evaluator.generate_evaluation_report(metrics, "TestModel"))

    # Compare multiple models
    forecast_values_2 = [102, 118, 128, 112, 138]  # Slightly different forecast
    forecast_result_2 = ForecastResult(
        forecast_values=forecast_values_2,
        forecast_dates=[],
        model_name="TestModel2",
        parameters={'test_param': 2.0}
    )

    forecasts = {
        "Model1": forecast_result,
        "Model2": forecast_result_2
    }

    comparison = evaluator.compare_models(forecasts, actual_values)
    print("\nModel Comparison:")
    for model_name, metrics in comparison.items():
        print(f"{model_name}: MAPE={metrics.mape:.2f}%, RMSE={metrics.rmse:.2f}")

    # Get best model
    best_model, best_mape = evaluator.get_best_model(forecasts, actual_values, metric='mape')
    print(f"\nBest model (MAPE): {best_model} ({best_mape:.2f}%)")