"""
Exception Handling Module for Inventory Monitoring
Detects and manages inventory exceptions including stockouts, excess inventory,
demand anomalies, and supplier performance issues.
"""

import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import statistics
from collections import defaultdict, Counter

# Import from other branches
try:
    from ..execution.processor import ExecutionResult
    from ..optimization.processor import OptimizationResult
    from ..classification.classifier import ClassificationResult
    from ..forecasting.engine import ForecastResult
except ImportError:
    # For development/testing purposes
    ExecutionResult = None
    OptimizationResult = None
    ClassificationResult = None
    ForecastResult = None

logger = logging.getLogger(__name__)


class ExceptionHandler:
    """
    Handles detection and alerting for inventory exceptions.
    Provides methods for detecting various types of inventory exceptions.
    """

    def __init__(self):
        self.exception_history = []  # Track exceptions over time
        self.supplier_performance_history = defaultdict(list)  # Track supplier performance
        self.demand_pattern_history = defaultdict(list)  # Track demand patterns

    def detect_exceptions(self,
                         execution_results: List[ExecutionResult],
                         optimization_results: Optional[List[OptimizationResult]] = None,
                         classification_results: Optional[List[ClassificationResult]] = None,
                         forecast_results: Optional[List[ForecastResult]] = None) -> List[Dict[str, Any]]:
        """
        Detect exceptions in inventory operations.

        Args:
            execution_results: List of execution results from execution branch
            optimization_results: Optional optimization results for variance analysis
            classification_results: Optional classification results for segment analysis
            forecast_results: Optional forecast results for accuracy measurement

        Returns:
            List of exception dictionaries with details
        """
        exceptions = []

        if not execution_results:
            logger.warning("No execution results provided for exception detection")
            return exceptions

        logger.info(f"Detecting exceptions for {len(execution_results)} execution results")

        # Detect various types of exceptions
        exceptions.extend(self._detect_stockout_exceptions(execution_results))
        exceptions.extend(self._detect_excess_inventory_exceptions(execution_results, optimization_results))
        exceptions.extend(self._detect_demand_anomaly_exceptions(execution_results, forecast_results))
        exceptions.extend(self._detect_forecast_error_exceptions(execution_results, forecast_results))
        exceptions.extend(self._detect_supplier_performance_exceptions(execution_results))
        exceptions.extend(self._detect_classification_drift_exceptions(execution_results, classification_results))
        exceptions.extend(self._detect_lead_time_exceptions(execution_results))
        exceptions.extend(self._detect_cost_variance_exceptions(execution_results, optimization_results))

        # Store exceptions in history for trend analysis
        for exc in exceptions:
            exc['detection_timestamp'] = datetime.now()
            self.exception_history.append(exc)

        # Keep only last 1000 exceptions to prevent memory issues
        if len(self.exception_history) > 1000:
            self.exception_history = self.exception_history[-1000:]

        logger.info(f"Detected {len(exceptions)} exceptions")
        return exceptions

    def _detect_stockout_exceptions(self, execution_results: List[ExecutionResult]) -> List[Dict[str, Any]]:
        """Detect stockout and stockout risk exceptions."""
        exceptions = []

        for result in execution_results:
            item_id = getattr(result, 'item_id', 'unknown')
            current_inventory = getattr(result, 'current_inventory', 0)
            pending_demand = getattr(result, 'pending_demand', 0)
            forecast_demand_during_lead_time = getattr(result, 'forecast_demand_during_lead_time', 0)
            safety_stock = getattr(result, 'safety_stock', 0)
            reorder_point = getattr(result, 'reorder_point', 0)

            # Actual stockout: zero inventory with pending demand
            if current_inventory <= 0 and pending_demand > 0:
                exceptions.append({
                    'type': 'actual_stockout',
                    'severity': 'critical',
                    'item_id': item_id,
                    'description': f"Actual stockout: {current_inventory} units inventory with {pending_demand} units pending demand",
                    'metrics': {
                        'current_inventory': current_inventory,
                        'pending_demand': pending_demand,
                        'stockout_quantity': pending_demand
                    },
                    'recommended_action': 'Expedite replenishment or allocate from safety stock immediately',
                    'business_impact': 'Lost sales and customer dissatisfaction',
                    'detection_method': 'inventory_balance_check'
                })

            # Imminent stockout: inventory below reorder point with demand during lead time
            elif current_inventory <= reorder_point and forecast_demand_during_lead_time > (current_inventory + safety_stock):
                stockout_risk = max(0, (forecast_demand_during_lead_time - (current_inventory + safety_stock)) / forecast_demand_during_lead_time)
                severity = 'critical' if stockout_risk > 0.5 else 'warning'

                exceptions.append({
                    'type': 'imminent_stockout',
                    'severity': severity,
                    'item_id': item_id,
                    'description': f"Imminent stockout risk: {current_inventory} units inventory vs {forecast_demand_during_lead_time} units expected demand during lead time",
                    'metrics': {
                        'current_inventory': current_inventory,
                        'reorder_point': reorder_point,
                        'safety_stock': safety_stock,
                        'forecast_demand_lt': forecast_demand_during_lead_time,
                        'stockout_risk_percentage': stockout_risk * 100
                    },
                    'recommended_action': 'Expedite order or increase safety stock',
                    'business_impact': 'Potential lost sales and rush order costs',
                    'detection_method': 'reorder_point_analysis'
                })

            # Low inventory alert (approaching reorder point)
            elif current_inventory <= (reorder_point * 1.5) and current_inventory > reorder_point:
                exceptions.append({
                    'type': 'low_inventory_alert',
                    'severity': 'info',
                    'item_id': item_id,
                    'description': f"Inventory approaching reorder point: {current_inventory} units (ROP: {reorder_point})",
                    'metrics': {
                        'current_inventory': current_inventory,
                        'reorder_point': reorder_point,
                        'percentage_of_rop': (current_inventory / reorder_point * 100) if reorder_point > 0 else 0
                    },
                    'recommended_action': 'Monitor closely and prepare for reorder',
                    'business_impact': 'Planning awareness',
                    'detection_method': 'inventory_level_monitoring'
                })

        return exceptions

    def _detect_excess_inventory_exceptions(self,
                                          execution_results: List[ExecutionResult],
                                          optimization_results: Optional[List[OptimizationResult]]) -> List[Dict[str, Any]]:
        """Detect excess and obsolete inventory exceptions."""
        exceptions = []

        # Create mapping of optimization results for quick lookup
        opt_map = {}
        if optimization_results:
            for opt_result in optimization_results:
                item_id = getattr(opt_result, 'item_id', 'unknown')
                opt_map[item_id] = opt_result

        for result in execution_results:
            item_id = getattr(result, 'item_id', 'unknown')
            current_inventory = getattr(result, 'current_inventory', 0)
            annual_holding_cost_rate = getattr(result, 'annual_holding_cost_rate', 0.25)
            unit_cost = getattr(result, 'unit_cost', 0)
            days_of_inventory_on_hand = getattr(result, 'days_of_inventory_on_hand', 0)
            inventory_turnover = getattr(result, 'inventory_turnover', 0)
            eoq = getattr(opt_map.get(item_id, None), 'eoq', 0) if item_id in opt_map else 0
            max_stock_level = getattr(opt_map.get(item_id, None), 'max_stock_level', 0) if item_id in opt_map else 0

            # Excess inventory: significantly above EOQ or max stock level
            excess_quantity = 0
            excess_reason = []

            if eoq > 0 and current_inventory > (eoq * 2):  # More than 2x EOQ
                excess_quantity = max(0, current_inventory - eoq)
                excess_reason.append(f"exceeds EOQ by {((current_inventory/eoq - 1)*100):.1f}%")

            if max_stock_level > 0 and current_inventory > max_stock_level:
                excess_quantity = max(excess_quantity, current_inventory - max_stock_level)
                excess_reason.append(f"exceeds max stock level by {((current_inventory/max_stock_level - 1)*100):.1f}%")

            # Obsolete/aged inventory: high days of inventory with low turnover
            is_obsolete_risk = (
                days_of_inventory_on_hand > 365 and  # More than year's supply
                inventory_turnover < 1.0 and          # Less than 1 turn per year
                current_inventory > 0
            )

            if excess_quantity > 0:
                excess_value = excess_quantity * unit_cost
                annual_holding_cost = excess_value * annual_holding_cost_rate

                exceptions.append({
                    'type': 'excess_inventory',
                    'severity': 'warning',
                    'item_id': item_id,
                    'description': f"Excess inventory detected: {excess_quantity} units (value: ${excess_value:.2f})",
                    'metrics': {
                        'excess_quantity': excess_quantity,
                        'excess_value': excess_value,
                        'annual_holding_cost': annual_holding_cost,
                        'current_inventory': current_inventory,
                        'eoq': eoq,
                        'max_stock_level': max_stock_level,
                        'excess_reasons': excess_reason
                    },
                    'recommended_action': 'Review demand forecasts, reduce order quantities, consider promotion or discontinuation',
                    'business_impact': f'Increased carrying costs: ${annual_holding_cost:.2f} annually',
                    'detection_method': 'inventory_level_vs_optimal'
                })

            if is_obsolete_risk:
                obsolete_value = current_inventory * unit_cost
                annual_holding_cost = obsolete_value * annual_holding_cost_rate

                exceptions.append({
                    'type': 'obsolete_inventory_risk',
                    'severity': 'warning',
                    'item_id': item_id,
                    'description': f"Obsolete inventory risk: {current_inventory} units aged {days_of_inventory_on_hand:.0f} days with {inventory_turnover:.1f} turns/year",
                    'metrics': {
                        'current_inventory': current_inventory,
                        'obsolete_value': obsolete_value,
                        'days_of_inventory': days_of_inventory_on_hand,
                        'inventory_turnover': inventory_turnover,
                        'annual_holding_cost': annual_holding_cost
                    },
                    'recommended_action': 'Review for discontinuation, return to supplier, or liquidation',
                    'business_impact': f'High carrying costs and potential write-off: ${obsolete_value:.2f} at risk',
                    'detection_method': 'inventory_aging_analysis'
                })

        return exceptions

    def _detect_demand_anomaly_exceptions(self,
                                        execution_results: List[ExecutionResult],
                                        forecast_results: Optional[List[ForecastResult]]) -> List[Dict[str, Any]]:
        """Detect anomalies in demand patterns."""
        exceptions = []

        # Create mapping of forecast results for quick lookup
        forecast_map = {}
        if forecast_results:
            for fr in forecast_results:
                item_id = getattr(fr, 'item_id', 'unknown')
                if item_id not in forecast_map:
                    forecast_map[item_id] = []
                forecast_map[item_id].append(fr)

        for result in execution_results:
            item_id = getattr(result, 'item_id', 'unknown')
            actual_demand = getattr(result, 'actual_demand', 0)
            forecasted_demand = getattr(result, 'forecasted_demand', 0)
            demand_history = getattr(result, 'demand_history', [])  # List of historical demand

            # Skip if no meaningful data
            if actual_demand == 0 and forecasted_demand == 0:
                continue

            # Current period demand anomaly
            if forecasted_demand > 0:
                error_pct = abs(actual_demand - forecasted_demand) / forecasted_demand
                if error_pct > 0.5:  # More than 50% error
                    severity = 'critical' if error_pct > 1.0 else 'warning'

                    exceptions.append({
                        'type': 'demand_forecast_variance',
                        'severity': severity,
                        'item_id': item_id,
                        'description': f"Significant demand forecast variance: {error_pct:.1%} error",
                        'metrics': {
                            'actual_demand': actual_demand,
                            'forecasted_demand': forecasted_demand,
                            'error_percentage': error_pct * 100,
                            'absolute_error': abs(actual_demand - forecasted_demand)
                        },
                        'recommended_action': 'Investigate demand drivers and update forecasting model parameters',
                        'business_impact': 'Poor inventory optimization and potential stockouts/excess inventory',
                        'detection_method': 'forecast_accuracy_monitoring'
                    })

            # Demand trend anomaly (using historical data)
            if len(demand_history) >= 4:
                recent_demand = demand_history[-3:]  # Last 3 periods
                historical_avg = statistics.mean(demand_history[:-3]) if len(demand_history) > 3 else statistics.mean(demand_history)
                recent_avg = statistics.mean(recent_demand)

                if historical_avg > 0:
                    change_pct = abs(recent_avg - historical_avg) / historical_avg
                    if change_pct > 0.4:  # More than 40% change in demand pattern
                        exceptions.append({
                            'type': 'demand_trend_change',
                            'severity': 'info',
                            'item_id': item_id,
                            'description': f"Significant demand trend change: {change_pct:.1%} change from historical average",
                            'metrics': {
                                'historical_average_demand': historical_avg,
                                'recent_average_demand': recent_avg,
                                'change_percentage': change_pct * 100,
                                'trend_direction': 'increasing' if recent_avg > historical_avg else 'decreasing'
                            },
                            'recommended_action': 'Review market conditions and update demand forecasting approach',
                            'business_impact': 'Forecast accuracy degradation and inventory misalignment',
                            'detection_method': 'demand_trend_analysis'
                        })

            # Intermittent/sporadic demand detection
            if len(demand_history) >= 5:
                zero_demand_periods = sum(1 for d in demand_history if d == 0)
                intermittent_ratio = zero_demand_periods / len(demand_history)

                if intermittent_ratio > 0.6:  # More than 60% zero demand periods
                    exceptions.append({
                        'type': 'intermittent_demand_pattern',
                        'severity': 'info',
                        'item_id': item_id,
                        'description': f"Intermittent demand pattern detected: {zero_demand_periods}/{len(demand_history)} zero demand periods",
                        'metrics': {
                            'total_periods': len(demand_history),
                            'zero_demand_periods': zero_demand_periods,
                            'intermittency_ratio': intermittent_ratio * 100,
                            'average_demand_when_nonzero': statistics.mean([d for d in demand_history if d > 0]) if any(d > 0 for d in demand_history) else 0
                        },
                        'recommended_action': 'Consider using intermittent demand forecasting methods (Croston, SBA)',
                        'business_impact': 'Standard forecasting methods may be inaccurate',
                        'detection_method': 'demand_pattern_analysis'
                    })

        return exceptions

    def _detect_forecast_error_exceptions(self,
                                        execution_results: List[ExecutionResult],
                                        forecast_results: Optional[List[ForecastResult]]) -> List[Dict[str, Any]]:
        """Monitor forecast accuracy over time and detect degradation."""
        exceptions = []

        if not forecast_results or len(forecast_results) < 3:
            return exceptions  # Need sufficient history

        # Group forecast results by item
        item_forecasts = defaultdict(list)
        for fr in forecast_results:
            item_id = getattr(fr, 'item_id', 'unknown')
            item_forecasts[item_id].append(fr)

        for item_id, forecasts in item_forecasts.items():
            if len(forecasts) < 3:
                continue

            # Sort by timestamp (oldest first)
            forecasts_sorted = sorted(forecasts, key=lambda x: getattr(x, 'forecast_timestamp', datetime.min))

            # Calculate recent forecast errors
            recent_forecasts = forecasts_sorted[-3:]  # Last 3 forecasts
            errors = []

            for fr in recent_forecasts:
                actual = getattr(fr, 'actual_demand', 0)
                forecast = getattr(fr, 'forecasted_demand', actual)
                if forecast != 0:
                    error_pct = abs(actual - forecast) / forecast
                    errors.append(error_pct)

            if errors:
                avg_recent_error = statistics.mean(errors)

                # Compare to historical performance (if available)
                if len(forecasts_sorted) > 3:
                    historical_forecasts = forecasts_sorted[:-3]  # All but last 3
                    historical_errors = []
                    for fr in historical_forecasts:
                        actual = getattr(fr, 'actual_demand', 0)
                        forecast = getattr(fr, 'forecasted_demand', actual)
                        if forecast != 0:
                            error_pct = abs(actual - forecast) / forecast
                            historical_errors.append(error_pct)

                    if historical_errors:
                        avg_historical_error = statistics.mean(historical_errors)
                        error_increase = avg_recent_error - avg_historical_error

                        # Significant degradation in forecast accuracy
                        if error_increase > 0.15:  # 15% increase in error
                            exceptions.append({
                                'type': 'forecast_accuracy_degradation',
                                'severity': 'warning',
                                'item_id': item_id,
                                'description': f"Forecast accuracy degrading: error increased from {avg_historical_error:.1%} to {avg_recent_error:.1%}",
                                'metrics': {
                                    'historical_avg_error': avg_historical_error * 100,
                                    'recent_avg_error': avg_recent_error * 100,
                                    'error_increase_percentage': error_increase * 100
                                },
                                'recommended_action': 'Review and recalibrate forecasting models, consider external factors',
                                'business_impact': 'Degrading inventory optimization performance',
                                'detection_method': 'forecast_error_trend_analysis'
                            })

                # Absolute poor performance
                if avg_recent_error > 0.3:  # More than 30% average error
                    exceptions.append({
                        'type': 'poor_forecast_accuracy',
                        'severity': 'warning',
                        'item_id': item_id,
                        'description': f"Poor forecast accuracy: {avg_recent_error:.1%} average error",
                        'metrics': {
                            'average_error_percentage': avg_recent_error * 100,
                            'forecast_count': len(recent_forecasts)
                        },
                        'recommended_action': 'Evaluate forecasting methodology and data quality',
                        'business_impact': 'High risk of stockouts or excess inventory',
                        'detection_method': 'forecast_performance_threshold'
                    })

        return exceptions

    def _detect_supplier_performance_exceptions(self,
                                              execution_results: List[ExecutionResult]) -> List[Dict[str, Any]]:
        """Monitor supplier performance for exceptions."""
        exceptions = []

        # Group execution results by supplier
        supplier_results = defaultdict(list)
        for result in execution_results:
            supplier_id = getattr(result, 'supplier_id', 'unknown')
            supplier_results[supplier_id].append(result)

        for supplier_id, results in supplier_results.items():
            if not results:
                continue

            # Calculate supplier performance metrics
            on_time_deliveries = []
            quality_scores = []
            lead_time_variances = []
            cost_variances = []

            for result in results:
                # On-time delivery
                actual_lead_time = getattr(result, 'actual_lead_time', 0)
                promised_lead_time = getattr(result, 'promised_lead_time', actual_lead_time)
                if promised_lead_time > 0:
                    otif = 1.0 if actual_lead_time <= promised_lead_time else 0.0
                    on_time_deliveries.append(otif)

                # Quality
                quality_score = getattr(result, 'supplier_quality_score', 1.0)
                quality_scores.append(quality_score)

                # Lead time variance
                if promised_lead_time > 0:
                    lt_variance = abs(actual_lead_time - promised_lead_time) / promised_lead_time
                    lead_time_variances.append(lt_variance)

                # Cost variance
                quoted_price = getattr(result, 'quoted_price', 0)
                actual_price = getattr(result, 'actual_price', quoted_price)
                if quoted_price > 0:
                    cost_variance = abs(actual_price - quoted_price) / quoted_price
                    cost_variances.append(cost_variance)

            # Check for performance issues
            if on_time_deliveries:
                avg_otif = statistics.mean(on_time_deliveries)
                if avg_otif < 0.85:  # Less than 85% on-time delivery
                    exceptions.append({
                        'type': 'supplier_poor_on_time_delivery',
                        'severity': 'warning',
                        'supplier_id': supplier_id,
                        'description': f"Supplier on-time delivery below threshold: {avg_otif:.1%}",
                        'metrics': {
                            'on_time_delivery_rate': avg_otif * 100,
                            'delivery_count': len(on_time_deliveries),
                            'threshold': 85.0
                        },
                        'recommended_action': 'Review supplier performance and consider alternatives or performance improvement plan',
                        'business_impact': 'Increased stockout risk and expedited shipping costs',
                        'detection_method': 'supplier_performance_monitoring'
                    })

            if quality_scores:
                avg_quality = statistics.mean(quality_scores)
                if avg_quality < 0.90:  # Less than 90% quality
                    exceptions.append({
                        'type': 'supplier_poor_quality',
                        'severity': 'warning',
                        'supplier_id': supplier_id,
                        'description': f"Supplier quality below threshold: {avg_quality:.1%}",
                        'metrics': {
                            'quality_score': avg_quality * 100,
                            'quality_sample_size': len(quality_scores),
                            'threshold': 90.0
                        },
                        'recommended_action': 'Initiate supplier quality improvement program or consider alternative suppliers',
                        'business_impact': 'Increased inspection costs, rework, and potential production delays',
                        'detection_method': 'supplier_performance_monitoring'
                    })

            if lead_time_variances:
                avg_lt_variance = statistics.mean(lead_time_variances)
                if avg_lt_variance > 0.25:  # More than 25% lead time variance
                    exceptions.append({
                        'type': 'supplier_lead_time_inconsistency',
                        'severity': 'warning',
                        'supplier_id': supplier_id,
                        'description': f"Supplier lead time highly variable: {avg_lt_variance:.1%} average variance",
                        'metrics': {
                            'lead_time_variance_percentage': avg_lt_variance * 100,
                            'sample_size': len(lead_time_variances),
                            'threshold': 25.0
                        },
                        'recommended_action': 'Work with supplier to improve lead time reliability or increase safety stock',
                        'business_impact': 'Increased safety stock requirements and planning uncertainty',
                        'detection_method': 'supplier_performance_monitoring'
                    })

        return exceptions

    def _detect_classification_drift_exceptions(self,
                                              execution_results: List[ExecutionResult],
                                              classification_results: Optional[List[ClassificationResult]]) -> List[Dict[str, Any]]:
        """Detect when items drift between classification segments (ABC/XYZ/FSN)."""
        exceptions = []

        # This would require historical classification data to compare against
        # For now, we'll implement a simplified version that flags items with
        # characteristics suggesting potential classification drift

        for result in execution_results:
            item_id = getattr(result, 'item_id', 'unknown')
            annual_consumption_value = getattr(result, 'annual_consumption_value', 0)
            demand_cv = getattr(result, 'demand_coefficient_of_variation', 0)
            transaction_frequency = getattr(result, 'transaction_frequency', 0)
            inventory_turnover = getattr(result, 'inventory_turnover', 0)

            # Flag items with extreme values that might indicate drift
            drift_indicators = []

            # ABC drift indicators: significant change in annual consumption value
            if annual_consumption_value > 0:
                # In a real system, we'd compare to historical ABC classification
                # For now, flag very high or very low values that might need review
                if annual_consumption_value > 1000000:  # Very high value item
                    drift_indicators.append("Very high annual consumption value")
                elif annual_consumption_value < 100:  # Very low value item
                    drift_indicators.append("Very low annual consumption value")

            # XYZ drift indicators: significant change in demand variability
            if demand_cv > 2.0:  # Extremely variable demand
                drift_indicators.append("Extremely high demand variability (CV > 2.0)")
            elif demand_cv < 0.05 and transaction_frequency > 10:  # Very stable but frequent demand
                drift_indicators.append("Very low demand variability with high frequency")

            # FSN drift indicators: significant change in movement frequency
            if transaction_frequency == 0 and inventory_turnover > 0:
                drift_indicators.append("Zero transaction frequency but positive turnover (data inconsistency)")
            elif transaction_frequency > 365 and inventory_turnover < 0.5:  # Very frequent movement but low turnover
                drift_indicators.append("Very high transaction frequency with low turnover")

            if drift_indicators:
                exceptions.append({
                    'type': 'potential_classification_drift',
                    'severity': 'info',
                    'item_id': item_id,
                    'description': f"Potential classification drift detected: {'; '.join(drift_indicators)}",
                    'metrics': {
                        'annual_consumption_value': annual_consumption_value,
                        'demand_cv': demand_cv,
                        'transaction_frequency': transaction_frequency,
                        'inventory_turnover': inventory_turnover,
                        'drift_indicators': drift_indicators
                    },
                    'recommended_action': 'Review classification criteria and consider reclassifying item',
                    'business_impact': 'Potential misapplication of inventory policies',
                    'detection_method': 'classification_characteristics_analysis'
                })

        return exceptions

    def _detect_lead_time_exceptions(self, execution_results: List[ExecutionResult]) -> List[Dict[str, Any]]:
        """Detect lead time exceptions and anomalies."""
        exceptions = []

        for result in execution_results:
            item_id = getattr(result, 'item_id', 'unknown')
            actual_lead_time = getattr(result, 'actual_lead_time', 0)
            promised_lead_time = getattr(result, 'promised_lead_time', actual_lead_time)
            lead_time_std_dev = getattr(result, 'lead_time_standard_deviation', 0)
            lead_time_trend = getattr(result, 'lead_time_trend', 'stable')  # increasing, decreasing, stable

            # Excessive lead time
            if promised_lead_time > 0 and actual_lead_time > (promised_lead_time * 1.5):  # 50% over promised
                exceptions.append({
                    'type': 'excessive_lead_time',
                    'severity': 'warning',
                    'item_id': item_id,
                    'description': f"Actual lead time exceeds promised by 50%+: {actual_lead_time} vs {promised_lead_time} days",
                    'metrics': {
                        'actual_lead_time': actual_lead_time,
                        'promised_lead_time': promised_lead_time,
                        'excess_percentage': ((actual_lead_time - promised_lead_time) / promised_lead_time) * 100
                    },
                    'recommended_action': 'Investigate supplier capacity issues or shipping delays',
                    'business_impact': 'Increased safety stock requirements and potential stockouts',
                    'detection_method': 'lead_time_performance_monitoring'
                })

            # High lead time variability
            if promised_lead_time > 0 and lead_time_std_dev > (promised_lead_time * 0.3):  # Std dev > 30% of mean
                exceptions.append({
                    'type': 'high_lead_time_variability',
                    'severity': 'warning',
                    'item_id': item_id,
                    'description': f"High lead time variability: std dev {lead_time_std_dev:.1f} days (mean: {promised_lead_time:.1f})",
                    'metrics': {
                        'lead_time_std_dev': lead_time_std_dev,
                        'lead_time_mean': promised_lead_time,
                        'variability_coefficient': lead_time_std_dev / promised_lead_time if promised_lead_time > 0 else 0
                    },
                    'recommended_action': 'Work with supplier to improve lead time consistency or increase safety stock',
                    'business_impact': 'Unpredictable replenishment and increased safety stock needs',
                    'detection_method': 'lead_time_variability_analysis'
                })

            # Increasing lead time trend
            if lead_time_trend == 'increasing' and actual_lead_time > 0:
                # Would need historical data to quantify, but flag for investigation
                exceptions.append({
                    'type': 'increasing_lead_time_trend',
                    'severity': 'info',
                    'item_id': item_id,
                    'description': f"Lead time showing increasing trend: current {actual_lead_time} days",
                    'metrics': {
                        'current_lead_time': actual_lead_time,
                        'trend': lead_time_trend
                    },
                    'recommended_action': 'Monitor supplier performance and investigate root causes',
                    'business_impact': 'Gradually increasing inventory requirements',
                    'detection_method': 'lead_time_trend_analysis'
                })

        return exceptions

    def _detect_cost_variance_exceptions(self,
                                       execution_results: List[ExecutionResult],
                                       optimization_results: Optional[List[OptimizationResult]]) -> List[Dict[str, Any]]:
        """Detect significant cost variances from optimized values."""
        exceptions = []

        # Create mapping of optimization results
        opt_map = {}
        if optimization_results:
            for opt_result in optimization_results:
                item_id = getattr(opt_result, 'item_id', 'unknown')
                opt_map[item_id] = opt_result

        for result in execution_results:
            item_id = getattr(result, 'item_id', 'unknown')
            actual_unit_cost = getattr(result, 'actual_unit_cost', 0)
            optimized_unit_cost = getattr(opt_map.get(item_id, None), 'unit_cost', actual_unit_cost) if item_id in opt_map else actual_unit_cost
            annual_purchase_cost = getattr(result, 'annual_purchase_cost', 0)
            optimized_annual_cost = getattr(opt_map.get(item_id, None), 'annual_cost', annual_purchase_cost) if item_id in opt_map else annual_purchase_cost

            # Unit cost variance
            if optimized_unit_cost > 0:
                cost_variance_pct = abs(actual_unit_cost - optimized_unit_cost) / optimized_unit_cost
                if cost_variance_pct > 0.2:  # More than 20% variance
                    exceptions.append({
                        'type': 'unit_cost_variance',
                        'severity': 'warning',
                        'item_id': item_id,
                        'description': f"Unit cost variance from optimized: {cost_variance_pct:.1%}",
                        'metrics': {
                            'actual_unit_cost': actual_unit_cost,
                            'optimized_unit_cost': optimized_unit_cost,
                            'variance_percentage': cost_variance_pct * 100
                        },
                        'recommended_action': 'Review purchasing practices and supplier pricing',
                        'business_impact': f'Increased annual cost: ${abs(annual_purchase_cost - optimized_annual_cost):.2f}',
                        'detection_method': 'cost_optimization_comparison'
                    })

            # Annual cost variance from EOQ optimization
            if optimized_annual_cost > 0 and annual_purchase_cost > 0:
                annual_cost_variance_pct = abs(annual_purchase_cost - optimized_annual_cost) / optimized_annual_cost
                if annual_cost_variance_pct > 0.15:  # More than 15% variance
                    exceptions.append({
                        'type': 'annual_cost_inefficiency',
                        'severity': 'warning',
                        'item_id': item_id,
                        'description': f"Annual cost above optimized level: {annual_cost_variance_pct:.1%} excess",
                        'metrics': {
                            'actual_annual_cost': annual_purchase_cost,
                            'optimized_annual_cost': optimized_annual_cost,
                            'variance_percentage': annual_cost_variance_pct * 100,
                            'excess_cost': annual_purchase_cost - optimized_annual_cost
                        },
                        'recommended_action': 'Review order quantities and frequency against EOQ recommendations',
                        'business_impact': f'Unnecessary excess cost: ${abs(annual_purchase_cost - optimized_annual_cost):.2f} annually',
                        'detection_method': 'eoq_optimization_comparison'
                    })

        return exceptions

    def get_exception_summary(self, exceptions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate a summary of detected exceptions.

        Args:
            exceptions: List of exception dictionaries

        Returns:
            Summary dictionary with counts and categorization
        """
        if not exceptions:
            return {
                'total_exceptions': 0,
                'by_severity': {'critical': 0, 'warning': 0, 'info': 0},
                'by_type': {},
                'top_affected_items': [],
                'requires_immediate_attention': False
            }

        # Count by severity
        severity_counts = Counter(exc.get('severity', 'unknown') for exc in exceptions)

        # Count by type
        type_counts = Counter(exc.get('type', 'unknown') for exc in exceptions)

        # Count affected items
        item_counts = Counter(exc.get('item_id', 'unknown') for exc in exceptions if exc.get('item_id') != 'unknown')
        top_affected_items = [{'item_id': item, 'count': count} for item, count in item_counts.most_common(10)]

        # Check if any critical exceptions require immediate attention
        requires_immediate_attention = severity_counts.get('critical', 0) > 0

        return {
            'total_exceptions': len(exceptions),
            'by_severity': dict(severity_counts),
            'by_type': dict(type_counts),
            'top_affected_items': top_affected_items,
            'requires_immediate_attention': requires_immediate_attention,
            'critical_exception_list': [
                exc for exc in exceptions if exc.get('severity') == 'critical'
            ]
        }

    def get_exception_trends(self, hours: int = 24) -> Dict[str, Any]:
        """
        Get exception trends over the specified time period.

        Args:
            hours: Number of hours to look back

        Returns:
            Trend analysis dictionary
        """
        cutoff_time = datetime.now() - timedelta(hours=hours)
        recent_exceptions = [
            exc for exc in self.exception_history
            if exc.get('detection_timestamp', datetime.min) >= cutoff_time
        ]

        if not recent_exceptions:
            return {
                'period_hours': hours,
                'exception_count': 0,
                'trend': 'no_data',
                'most_common_type': None,
                'severity_trend': 'stable'
            }

        # Count exceptions by hour for trend detection
        hourly_counts = defaultdict(int)
        for exc in recent_exceptions:
            dt = exc.get('detection_timestamp')
            if isinstance(dt, datetime):
                hour_key = dt.replace(minute=0, second=0, microsecond=0)
                hourly_counts[hour_key] += 1

        # Determine trend (simplified)
        if len(hourly_counts) >= 2:
            counts = list(hourly_counts.values())
            if len(counts) >= 3:
                # Compare first half to second half
                mid_point = len(counts) // 2
                first_half_avg = sum(counts[:mid_point]) / len(counts[:mid_point]) if mid_point > 0 else 0
                second_half_avg = sum(counts[mid_point:]) / len(counts[mid_point:]) if len(counts[mid_point:]) > 0 else 0

                if second_half_avg > first_half_avg * 1.2:
                    trend = 'increasing'
                elif second_half_avg < first_half_avg * 0.8:
                    trend = 'decreasing'
                else:
                    trend = 'stable'
            else:
                trend = 'insufficient_data'
        else:
            trend = 'insufficient_data'

        # Most common exception type
        type_counts = Counter(exc.get('type', 'unknown') for exc in recent_exceptions)
        most_common_type = type_counts.most_common(1)[0] if type_counts else ('none', 0)

        # Severity distribution
        severity_counts = Counter(exc.get('severity', 'unknown') for exc in recent_exceptions)

        return {
            'period_hours': hours,
            'exception_count': len(recent_exceptions),
            'trend': trend,
            'most_common_type': most_common_type[0],
            'most_common_type_count': most_common_type[1],
            'severity_distribution': dict(severity_counts),
            'exceptions_per_hour': len(recent_exceptions) / hours if hours > 0 else 0
        }

# Export class
__all__ = ['ExceptionHandler']