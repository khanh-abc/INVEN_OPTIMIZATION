"""
Forecasting engine for the inventory optimization system.
Orchestrates forecasting operations and model selection as part of the Forecasting branch.
"""
import logging
import numpy as np
from typing import Dict, Any, List, Optional, Tuple, Union
from datetime import datetime
from enum import Enum

from core.exceptions import InventoryOptimizationError
from .models import ForecastingModel, ForecastResult, create_forecasting_model


class ForecastingEngine:
    """
    Engine for generating demand forecasts using various forecasting models.
    Handles model training, prediction, and orchestration.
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

        self.models: Dict[str, ForecastingModel] = {}
        self.trained_models: Dict[str, bool] = {}

    def add_model(self, model_id: str, model: ForecastingModel) -> None:
        """
        Add a forecasting model to the engine.

        Args:
            model_id: Unique identifier for the model
            model: ForecastingModel instance
        """
        self.models[model_id] = model
        self.trained_models[model_id] = False
        self.logger.info(f"Added model '{model_id}' of type {model.__class__.__name__}")

    def remove_model(self, model_id: str) -> None:
        """
        Remove a forecasting model from the engine.

        Args:
            model_id: Unique identifier for the model to remove
        """
        if model_id in self.models:
            del self.models[model_id]
            del self.trained_models[model_id]
            self.logger.info(f"Removed model '{model_id}'")
        else:
            self.logger.warning(f"Model '{model_id}' not found")

    def train_model(self, model_id: str, historical_data: List[float],
                    timestamps: Optional[List[datetime]] = None,
                    **kwargs) -> bool:
        """
        Train a specific model with historical data.

        Args:
            model_id: Unique identifier for the model to train
            historical_data: List of historical demand values
            timestamps: Optional list of timestamps corresponding to data points
            **kwargs: Additional parameters for model training

        Returns:
            True if training was successful, False otherwise
        """
        if model_id not in self.models:
            self.logger.error(f"Model '{model_id}' not found")
            return False

        try:
            model = self.models[model_id]
            success = model.fit(historical_data, timestamps, **kwargs)
            self.trained_models[model_id] = success
            if success:
                self.logger.info(f"Model '{model_id}' trained successfully")
            else:
                self.logger.error(f"Failed to train model '{model_id}'")
            return success
        except Exception as e:
            self.logger.error(f"Error training model '{model_id}': {e}")
            self.trained_models[model_id] = False
            return False

    def train_all_models(self, historical_data: List[float],
                         timestamps: Optional[List[datetime]] = None,
                         **kwargs) -> Dict[str, bool]:
        """
        Train all models in the engine with historical data.

        Args:
            historical_data: List of historical demand values
            timestamps: Optional list of timestamps corresponding to data points
            **kwargs: Additional parameters for model training

        Returns:
            Dictionary mapping model_id to training success status
        """
        results = {}
        for model_id in self.models:
            results[model_id] = self.train_model(model_id, historical_data, timestamps, **kwargs)
        return results

    def predict(self, model_id: str, periods: int,
                confidence_level: float = 0.95) -> Optional[ForecastResult]:
        """
        Generate forecasts using a specific model.

        Args:
            model_id: Unique identifier for the model to use
            periods: Number of periods to forecast
            confidence_level: Confidence level for prediction intervals (default: 0.95)

        Returns:
            ForecastResult containing forecast values and metadata, or None if model not found/not trained
        """
        if model_id not in self.models:
            self.logger.error(f"Model '{model_id}' not found")
            return None

        if not self.trained_models.get(model_id, False):
            self.logger.error(f"Model '{model_id}' has not been trained")
            return None

        try:
            model = self.models[model_id]
            forecast = model.predict(periods, confidence_level)
            self.logger.info(f"Generated forecast using model '{model_id}' for {periods} periods")
            return forecast
        except Exception as e:
            self.logger.error(f"Error generating forecast with model '{model_id}': {e}")
            return None

    def predict_all(self, periods: int,
                    confidence_level: float = 0.95) -> Dict[str, Optional[ForecastResult]]:
        """
        Generate forecasts using all trained models.

        Args:
            periods: Number of periods to forecast
            confidence_level: Confidence level for prediction intervals (default: 0.95)

        Returns:
            Dictionary mapping model_id to ForecastResult (or None if not trained/failed)
        """
        results = {}
        for model_id in self.models:
            if self.trained_models.get(model_id, False):
                results[model_id] = self.predict(model_id, periods, confidence_level)
            else:
                results[model_id] = None
                self.logger.warning(f"Model '{model_id}' not trained, skipping prediction")
        return results

    def get_model_status(self) -> Dict[str, Dict[str, Any]]:
        """
        Get status information for all models.

        Returns:
            Dictionary containing model status information
        """
        status = {}
        for model_id, model in self.models.items():
            status[model_id] = {
                'model_type': model.__class__.__name__,
                'trained': self.trained_models.get(model_id, False),
                'parameters': model.get_parameters() if hasattr(model, 'get_parameters') else {}
            }
        return status

    def clear_models(self) -> None:
        """Remove all models from the engine."""
        self.models.clear()
        self.trained_models.clear()
        self.logger.info("Cleared all models from the engine")


class ModelSelectionStrategy(Enum):
    """Strategies for selecting the best forecasting model."""
    ACCURACY = "accuracy"      # Select based on historical accuracy
    SIMPLICITY = "simplicity"  # Select based on model complexity
    ENSEMBLE = "ensemble"      # Combine multiple models
    CUSTOM = "custom"          # Use custom selection criteria


class ForecastingOrchestrator:
    """
    Orchestrates forecasting operations including model selection and ensemble methods.
    """

    def __init__(self, engine: ForecastingEngine):
        self.engine = engine
        self.logger = logging.getLogger(self.__class__.__name__)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)

    def select_best_model(self, historical_data: List[float],
                          validation_periods: int = 3,
                          strategy: ModelSelectionStrategy = ModelSelectionStrategy.ACCURACY) -> Optional[str]:
        """
        Select the best model based on historical performance.

        Args:
            historical_data: List of historical demand values
            validation_periods: Number of periods to use for validation
            strategy: Strategy for model selection

        Returns:
            ID of the best model, or None if no models available
        """
        if len(self.engine.models) == 0:
            self.logger.warning("No models available for selection")
            return None

        if strategy == ModelSelectionStrategy.ACCURACY:
            return self._select_by_accuracy(historical_data, validation_periods)
        elif strategy == ModelSelectionStrategy.SIMPLICITY:
            return self._select_by_simplicity()
        elif strategy == ModelSelectionStrategy.ENSEMBLE:
            # For ensemble, we don't select a single model
            return None
        else:
            # Custom strategy - placeholder
            return list(self.engine.models.keys())[0] if self.engine.models else None

    def _select_by_accuracy(self, historical_data: List[float],
                            validation_periods: int) -> Optional[str]:
        """
        Select model based on accuracy using historical validation.

        Args:
            historical_data: List of historical demand values
            validation_periods: Number of periods to use for validation

        Returns:
            ID of the most accurate model
        """
        if len(historical_data) < validation_periods + 1:
            self.logger.warning("Not enough data for accuracy-based selection")
            return list(self.engine.models.keys())[0] if self.engine.models else None

        best_model_id = None
        best_accuracy = float('inf')  # Lower error is better

        # Use temporal validation: train on earlier data, validate on later data
        split_point = len(historical_data) - validation_periods
        train_data = historical_data[:split_point]
        validation_data = historical_data[split_point:]

        for model_id in self.engine.models:
            # Skip if model not trained
            if not self.engine.trained_models.get(model_id, False):
                # Train on training data
                success = self.engine.train_model(model_id, train_data)
                if not success:
                    continue

            try:
                # Validate on validation data
                model = self.engine.models[model_id]
                forecast = model.predict(len(validation_data))
                if forecast:
                    # Calculate error (using MAPE - Mean Absolute Percentage Error)
                    errors = []
                    for i, actual in enumerate(validation_data):
                        if actual != 0:
                            error = abs((actual - forecast.forecast_values[i]) / actual)
                            errors.append(error)
                        else:
                            # If actual is zero, use absolute error
                            errors.append(abs(actual - forecast.forecast_values[i]))

                    if errors:
                        mape = np.mean(errors) * 100  # Convert to percentage
                        if mape < best_accuracy:
                            best_accuracy = mape
                            best_model_id = model_id

                        self.logger.debug(f"Model {model_id} validation MAPE: {mape:.2f}%")
            except Exception as e:
                self.logger.warning(f"Error validating model {model_id}: {e}")
                continue

        if best_model_id:
            self.logger.info(f"Selected best model: {best_model_id} (MAPE: {best_accuracy:.2f}%)")
        else:
            self.logger.warning("Could not select best model, using first available")
            best_model_id = list(self.engine.models.keys())[0] if self.engine.models else None

        return best_model_id

    def _select_by_simplicity(self) -> Optional[str]:
        """
        Select model based on simplicity (fewest parameters).

        Returns:
            ID of the simplest model
        """
        if not self.engine.models:
            return None

        simplest_model_id = None
        min_complexity = float('inf')

        for model_id, model in self.engine.models.items():
            # Simple complexity measure: number of parameters
            try:
                params = model.get_parameters()
                complexity = len(params)
                if complexity < min_complexity:
                    min_complexity = complexity
                    simplest_model_id = model_id
            except:
                # If we can't get parameters, assume moderate complexity
                pass

        if simplest_model_id:
            self.logger.info(f"Selected simplest model: {simplest_model_id}")
        else:
            simplest_model_id = list(self.engine.models.keys())[0] if self.engine.models else None

        return simplest_model_id

    def create_ensemble_forecast(self, periods: int,
                                 confidence_level: float = 0.95,
                                 weights: Optional[Dict[str, float]] = None) -> Optional[ForecastResult]:
        """
        Create an ensemble forecast by combining multiple models.

        Args:
            periods: Number of periods to forecast
            confidence_level: Confidence level for prediction intervals
            weights: Optional dictionary mapping model_id to weight (if None, equal weights)

        Returns:
            Ensemble ForecastResult, or None if no trained models
        """
        # Get predictions from all trained models
        forecasts = {}
        for model_id in self.engine.models:
            if self.engine.trained_models.get(model_id, False):
                forecast = self.engine.predict(model_id, periods, confidence_level)
                if forecast:
                    forecasts[model_id] = forecast

        if not forecasts:
            self.logger.warning("No trained models available for ensemble forecast")
            return None

        # Set weights (equal if not provided)
        if weights is None:
            weight = 1.0 / len(forecasts)
            weights = {model_id: weight for model_id in forecasts}
        else:
            # Normalize weights to sum to 1.0
            total_weight = sum(weights.values())
            if total_weight > 0:
                weights = {model_id: weight / total_weight for model_id, weight in weights.items()}
            else:
                # Equal weights if all weights are zero or negative
                weight = 1.0 / len(forecasts)
                weights = {model_id: weight for model_id in forecasts}

        # Combine forecasts
        try:
            # Initialize arrays for ensemble values
            ensemble_values = [0.0] * periods
            ensemble_confidence_lower = [0.0] * periods
            ensemble_confidence_upper = [0.0] * periods
            has_confidence = False

            # Weighted sum of forecasts
            for model_id, forecast in forecasts.items():
                weight = weights.get(model_id, 0.0)
                for i in range(periods):
                    ensemble_values[i] += weight * forecast.forecast_values[i]

                # Combine confidence intervals if available
                if forecast.confidence_intervals:
                    has_confidence = True
                    for i in range(periods):
                        lower, upper = forecast.confidence_intervals[i]
                        ensemble_confidence_lower[i] += weight * lower
                        ensemble_confidence_upper[i] += weight * upper

            # Create confidence intervals if we have them
            confidence_intervals = None
            if has_confidence:
                confidence_intervals = list(zip(ensemble_confidence_lower, ensemble_confidence_upper))

            # Create ensemble forecast result
            ensemble_forecast = ForecastResult(
                forecast_values=ensemble_values,
                forecast_dates=[],  # Placeholder
                model_name="Ensemble",
                parameters={
                    'method': 'weighted_average',
                    'num_models': len(forecasts),
                    'weights': weights
                },
                confidence_intervals=confidence_intervals
            )

            self.logger.info(f"Created ensemble forecast from {len(forecasts)} models")
            return ensemble_forecast

        except Exception as e:
            self.logger.error(f"Error creating ensemble forecast: {e}")
            return None


# Convenience functions
def create_forecasting_engine() -> ForecastingEngine:
    """Create and return a new ForecastingEngine instance."""
    return ForecastingEngine()


def create_forecasting_orchestrator(engine: ForecastingEngine) \
        -> ForecastingOrchestrator:
    """
    Create and return a new ForecastingOrchestrator instance.

    Args:
        engine: ForecastingEngine instance to orchestrate

    Returns:
        ForecastingOrchestrator instance
    """
    return ForecastingOrchestrator(engine)


if __name__ == "__main__":
    # Example usage
    engine = create_forecasting_engine()
    orchestrator = create_forecasting_orchestrator(engine)

    # Add some models
    engine.add_model("ma_3", create_forecasting_model('moving_average', window_size=3))
    engine.add_model("es_03", create_forecasting_model('exponential_smoothing', alpha=0.3))
    engine.add_model("wma", create_forecasting_model('weighted_moving_average', weights=[0.5, 0.3, 0.2]))

    # Sample data
    sample_data = [100, 120, 130, 110, 140, 150, 130, 160, 140, 155, 165, 145]

    # Train all models
    training_results = engine.train_all_models(sample_data)
    print(f"Training results: {training_results}")

    # Select best model
    best_model_id = orchestrator.select_best_model(sample_data, validation_periods=3)
    print(f"Best model: {best_model_id}")

    # Generate forecast with best model
    if best_model_id:
        forecast = engine.predict(best_model_id, periods=3)
        if forecast:
            print(f"Forecast from {best_model_id}: {forecast.forecast_values}")

    # Generate ensemble forecast
    ensemble_forecast = orchestrator.create_ensemble_forecast(periods=3)
    if ensemble_forecast:
        print(f"Ensemble forecast: {ensemble_forecast.forecast_values}")