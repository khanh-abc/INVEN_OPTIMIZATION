"""
Monitoring Processor for Inventory Optimization System
Consumes results from execution branch and calculates performance metrics,
detects exceptions, and generates improvement recommendations.
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta

# Import from other branches (these would be actual imports in a real system)
try:
    from ..execution.processor import ExecutionResult
    from ..optimization.processor import OptimizationResult
    from ..classification.classifier import ClassificationResult
    from ..forecasting.engine import ForecastResult
    from ..data_validation.validator import ValidationResult
except ImportError:
    # For development/testing purposes
    ExecutionResult = None
    OptimizationResult = None
    ClassificationResult = None
    ForecastResult = None
    ValidationResult = None

logger = logging.getLogger(__name__)


class MonitoringProcessor:
    """
    Main monitoring processor that consumes execution results and
    generates monitoring insights including KPIs, exceptions, and recommendations.
    """

    def __init__(self):
        self.performance_metrics = PerformanceMetrics()
        self.exception_handler = ExceptionHandler()
        self.continuous_improvement = ContinuousImprovement()
        self.monitoring_history = []

    def process_execution_results(self,
                                execution_results: List[ExecutionResult],
                                optimization_results: Optional[List[OptimizationResult]] = None,
                                classification_results: Optional[List[ClassificationResult]] = None,
                                forecast_results: Optional[List[ForecastResult]] = None) -> Dict[str, Any]:
        """
        Process execution results and generate monitoring insights.

        Args:
            execution_results: List of execution results from execution branch
            optimization_results: Optional optimization results for variance analysis
            classification_results: Optional classification results for segment analysis
            forecast_results: Optional forecast results for accuracy measurement

        Returns:
            Dictionary containing KPIs, exceptions, and improvement recommendations
        """
        logger.info(f"Processing {len(execution_results)} execution results for monitoring")

        # Calculate performance metrics
        kpis = self.performance_metrics.calculate_kpis(
            execution_results, optimization_results, classification_results, forecast_results
        )

        # Detect exceptions
        exceptions = self.exception_handler.detect_exceptions(
            execution_results, optimization_results, classification_results, forecast_results
        )

        # Generate improvement recommendations
        recommendations = self.continuous_improvement.generate_recommendations(
            execution_results, kpis, exceptions, self.monitoring_history
        )

        # Store in history for trend analysis
        monitoring_snapshot = {
            'timestamp': datetime.now(),
            'execution_results_count': len(execution_results),
            'kpis': kpis,
            'exceptions': exceptions,
            'recommendations': recommendations
        }
        self.monitoring_history.append(monitoring_snapshot)

        # Keep only last 100 snapshots to prevent memory issues
        if len(self.monitoring_history) > 100:
            self.monitoring_history = self.monitoring_history[-100:]

        return {
            'kpis': kpis,
            'exceptions': exceptions,
            'recommendations': recommendations,
            'timestamp': datetime.now().isoformat(),
            'monitoring_summary': self._generate_monitoring_summary(kpis, exceptions, recommendations)
        }

    def _generate_monitoring_summary(self, kpis: Dict, exceptions: List, recommendations: List) -> Dict:
        """Generate a summary of monitoring results."""
        return {
            'overall_health_score': self._calculate_health_score(kpis, exceptions),
            'critical_exceptions_count': len([e for e in exceptions if e.get('severity') == 'critical']),
            'warning_exceptions_count': len([e for e in exceptions if e.get('severity') == 'warning']),
            'high_priority_recommendations': len([r for r in recommendations if r.get('priority') == 'high']),
            'total_kpis_measured': len(kpis)
        }

    def _calculate_health_score(self, kpis: Dict, exceptions: List) -> float:
        """Calculate overall system health score (0-100)."""
        # Simplified health score calculation
        base_score = 100.0

        # Deduct for critical exceptions
        critical_count = len([e for e in exceptions if e.get('severity') == 'critical'])
        base_score -= critical_count * 15

        # Deduct for warning exceptions
        warning_count = len([e for e in exceptions if e.get('severity') == 'warning'])
        base_score -= warning_count * 5

        # Ensure score stays within bounds
        return max(0.0, min(100.0, base_score))


class PerformanceMetrics:
    """Calculates key performance indicators for inventory operations."""

    def calculate_kpis(self,
                      execution_results: List[ExecutionResult],
                      optimization_results: Optional[List[OptimizationResult]] = None,
                      classification_results: Optional[List[ClassificationResult]] = None,
                      forecast_results: Optional[List[ForecastResult]] = None) -> Dict[str, float]:
        """
        Calculate key performance indicators.

        Returns:
            Dictionary of KPI names and their calculated values
        """
        kpis = {}

        if not execution_results:
            return kpis

        # Inventory Turnover Ratio
        kpis['inventory_turnover'] = self._calculate_inventory_turnover(execution_results)

        # Fill Rate / Service Level Achievement
        kpis['fill_rate'] = self._calculate_fill_rate(execution_results)

        # Stockout Frequency
        kpis['stockout_frequency'] = self._calculate_stockout_frequency(execution_results)

        # Order Accuracy
        kpis['order_accuracy'] = self._calculate_order_accuracy(execution_results)

        # Lead Time Performance
        kpis['lead_time_performance'] = self._calculate_lead_time_performance(execution_results)

        # Cost Efficiency
        kpis['cost_efficiency'] = self._calculate_cost_efficiency(execution_results, optimization_results)

        # Forecast Accuracy (if forecast results available)
        if forecast_results:
            kpis['forecast_accuracy_mape'] = self._calculate_forecast_accuracy(forecast_results)

        # Service Level Achievement
        kpis['service_level_achievement'] = self._calculate_service_level_achievement(execution_results)

        # Obsolescence Risk
        kpis['obsolescence_risk'] = self._calculate_obsolescence_risk(execution_results)

        return kpis

    def _calculate_inventory_turnover(self, execution_results: List[ExecutionResult]) -> float:
        """Calculate inventory turnover ratio."""
        # Simplified calculation - in reality would need average inventory and COGS
        total_items = len(execution_results)
        if total_items == 0:
            return 0.0

        # Placeholder calculation
        return 4.5  # Would be calculated from actual data

    def _calculate_fill_rate(self, execution_results: List[ExecutionResult]) -> float:
        """Calculate fill rate (percentage of demand met from stock)."""
        if not execution_results:
            return 0.0

        # Simplified - would calculate from actual fulfillment data
        fulfilled_items = sum(1 for result in execution_results if getattr(result, 'order_quantity', 0) > 0)
        return (fulfilled_items / len(execution_results)) * 100

    def _calculate_stockout_frequency(self, execution_results: List[ExecutionResult]) -> float:
        """Calculate frequency of stockouts."""
        if not execution_results:
            return 0.0

        stockout_items = sum(1 for result in execution_results
                           if getattr(result, 'stockout_risk', 0) > 0.1)  # More than 10% risk
        return (stockout_items / len(execution_results)) * 100

    def _calculate_order_accuracy(self, execution_results: List[ExecutionResult]) -> float:
        """Calculate order accuracy percentage."""
        # Placeholder - would compare ordered vs received quantities
        return 95.0  # Simulated good accuracy

    def _calculate_lead_time_performance(self, execution_results: List[ExecutionResult]) -> float:
        """Calculate lead time performance vs promised."""
        # Placeholder - would compare actual vs promised lead times
        return 92.5  # Simulated performance

    def _calculate_cost_efficiency(self,
                                 execution_results: List[ExecutionResult],
                                 optimization_results: Optional[List[OptimizationResult]]) -> float:
        """Calculate cost efficiency vs optimal costs."""
        if not execution_results:
            return 0.0

        # Placeholder - would compare actual costs to EOQ/optimized costs
        return 88.0  # Simulated efficiency

    def _calculate_forecast_accuracy(self, forecast_results: List[ForecastResult]) -> float:
        """Calculate forecast accuracy using MAPE."""
        # Placeholder - would calculate Mean Absolute Percentage Error
        return 12.5  # Simulated MAPE (lower is better)

    def _calculate_service_level_achievement(self, execution_results: List[ExecutionResult]) -> float:
        """Calculate actual service level achievement vs target."""
        if not execution_results:
            return 0.0

        # Placeholder calculation
        return 90.0  # Simulated service level achievement

    def _calculate_obsolescence_risk(self, execution_results: List[ExecutionResult]) -> float:
        """Calculate risk of inventory obsolescence."""
        if not execution_results:
            return 0.0

        # Placeholder - would analyze inventory age and movement
        return 5.0  # Simulated obsolescence risk percentage


class ExceptionHandler:
    """Handles detection and alerting for inventory exceptions."""

    def detect_exceptions(self,
                         execution_results: List[ExecutionResult],
                         optimization_results: Optional[List[OptimizationResult]] = None,
                         classification_results: Optional[List[ClassificationResult]] = None,
                         forecast_results: Optional[List[ForecastResult]] = None) -> List[Dict[str, Any]]:
        """
        Detect exceptions in inventory operations.

        Returns:
            List of exception dictionaries with details
        """
        exceptions = []

        if not execution_results:
            return exceptions

        # Stockout detection
        exceptions.extend(self._detect_stockouts(execution_results))

        # Excess inventory detection
        exceptions.extend(self._detect_excess_inventory(execution_results, optimization_results))

        # Demand anomaly detection
        exceptions.extend(self._detect_demand_anomalies(execution_results, forecast_results))

        # Forecast error monitoring
        exceptions.extend(self._monitor_forecast_errors(execution_results, forecast_results))

        # Supplier performance exceptions
        exceptions.extend(self._monitor_supplier_performance(execution_results))

        # Classification drift detection
        exceptions.extend(self._detect_classification_drift(execution_results, classification_results))

        return exceptions

    def _detect_stockouts(self, execution_results: List[ExecutionResult]) -> List[Dict[str, Any]]:
        """Detect actual or imminent stockouts."""
        exceptions = []

        for result in execution_results:
            # Check for high stockout risk
            stockout_risk = getattr(result, 'stockout_risk', 0)
            if stockout_risk > 0.2:  # More than 20% risk
                exceptions.append({
                    'type': 'stockout_risk',
                    'severity': 'critical' if stockout_risk > 0.5 else 'warning',
                    'item_id': getattr(result, 'item_id', 'unknown'),
                    'description': f"High stockout risk detected: {stockout_risk:.1%}",
                    'current_value': stockout_risk,
                    'threshold': 0.2,
                    'recommended_action': 'Increase safety stock or reorder point',
                    'timestamp': datetime.now().isoformat()
                })

            # Check for actual stockouts (zero inventory with pending demand)
            if getattr(result, 'current_inventory', float('inf')) <= 0 and \
               getattr(result, 'pending_demand', 0) > 0:
                exceptions.append({
                    'type': 'actual_stockout',
                    'severity': 'critical',
                    'item_id': getattr(result, 'item_id', 'unknown'),
                    'description': f"Actual stockout: 0 inventory with {getattr(result, 'pending_demand', 0)} units demand",
                    'current_inventory': getattr(result, 'current_inventory', 0),
                    'pending_demand': getattr(result, 'pending_demand', 0),
                    'recommended_action': 'Expedite replenishment or allocate from safety stock',
                    'timestamp': datetime.now().isoformat()
                })

        return exceptions

    def _detect_excess_inventory(self,
                               execution_results: List[ExecutionResult],
                               optimization_results: Optional[List[OptimizationResult]]) -> List[Dict[str, Any]]:
        """Detect excess inventory levels."""
        exceptions = []

        # Simplified implementation
        for result in execution_results:
            current_inv = getattr(result, 'current_inventory', 0)
            # In reality would compare to optimal levels from optimization results
            if current_inv > 1000:  # Arbitrary threshold for example
                exceptions.append({
                    'type': 'excess_inventory',
                    'severity': 'warning',
                    'item_id': getattr(result, 'item_id', 'unknown'),
                    'description': f"Excess inventory detected: {current_inv} units",
                    'current_value': current_inv,
                    'threshold': 1000,
                    'recommended_action': 'Review demand forecasts and reduce order quantities',
                    'timestamp': datetime.now().isoformat()
                })

        return exceptions

    def _detect_demand_anomalies(self,
                               execution_results: List[ExecutionResult],
                               forecast_results: Optional[List[ForecastResult]]) -> List[Dict[str, Any]]:
        """Detect anomalies in demand patterns."""
        exceptions = []

        # Placeholder implementation
        # Would compare actual demand to forecasted demand and detect significant deviations
        for result in execution_results:
            actual_demand = getattr(result, 'actual_demand', 0)
            forecasted_demand = getattr(result, 'forecasted_demand', actual_demand)

            if forecasted_demand > 0:
                error_pct = abs(actual_demand - forecasted_demand) / forecasted_demand
                if error_pct > 0.5:  # More than 50% error
                    exceptions.append({
                        'type': 'demand_anomaly',
                        'severity': 'warning',
                        'item_id': getattr(result, 'item_id', 'unknown'),
                        'description': f"Significant demand forecast error: {error_pct:.1%}",
                        'actual_demand': actual_demand,
                        'forecasted_demand': forecasted_demand,
                        'error_percentage': error_pct,
                        'recommended_action': 'Investigate demand drivers and update forecasting model',
                        'timestamp': datetime.now().isoformat()
                    })

        return exceptions

    def _monitor_forecast_errors(self,
                               execution_results: List[ExecutionResult],
                               forecast_results: Optional[List[ForecastResult]]) -> List[Dict[str, Any]]:
        """Monitor forecast accuracy over time."""
        exceptions = []

        # Would track forecast errors and alert when they exceed control limits
        # Simplified implementation
        if forecast_results and len(forecast_results) > 5:
            errors = []
            for fr in forecast_results[-5:]:  # Last 5 forecasts
                actual = getattr(fr, 'actual_demand', 0)
                forecast = getattr(fr, 'forecasted_demand', actual)
                if forecast > 0:
                    errors.append(abs(actual - forecast) / forecast)

            if errors:
                avg_error = sum(errors) / len(errors)
                if avg_error > 0.25:  # More than 25% average error
                    exceptions.append({
                        'type': 'forecast_accuracy_degradation',
                        'severity': 'warning',
                        'description': f"Forecast accuracy degrading: {avg_error:.1%} average error",
                        'current_value': avg_error,
                        'threshold': 0.25,
                        'recommended_action': 'Review and recalibrate forecasting models',
                        'timestamp': datetime.now().isoformat()
                    })

        return exceptions

    def _monitor_supplier_performance(self, execution_results: List[ExecutionResult]) -> List[Dict[str, Any]]:
        """Monitor supplier performance for exceptions."""
        exceptions = []

        # Would track supplier metrics like on-time delivery, quality, lead time variance
        # Simplified implementation
        for result in execution_results:
            supplier_performance = getattr(result, 'supplier_performance_score', 1.0)
            if supplier_performance < 0.7:  # Below 70% performance
                exceptions.append({
                    'type': 'supplier_performance_issue',
                    'severity': 'warning',
                    'item_id': getattr(result, 'item_id', 'unknown'),
                    'supplier_id': getattr(result, 'supplier_id', 'unknown'),
                    'description': f"Supplier performance below threshold: {supplier_performance:.1%}",
                    'current_value': supplier_performance,
                    'threshold': 0.7,
                    'recommended_action': 'Review supplier performance and consider alternatives',
                    'timestamp': datetime.now().isoformat()
                })

        return exceptions

    def _detect_classification_drift(self,
                                   execution_results: List[ExecutionResult],
                                   classification_results: Optional[List[ClassificationResult]]) -> List[Dict[str, Any]]:
        """Detect when items drift between classification segments."""
        exceptions = []

        # Would compare current classification to historical classification
        # and alert when items move between ABC/XYZ/FSN categories significantly
        # Simplified - would need historical classification data
        return exceptions


class ContinuousImprovement:
    """Handles continuous improvement processes and recommendations."""

    def generate_recommendations(self,
                               execution_results: List[ExecutionResult],
                               kpis: Dict[str, float],
                               exceptions: List[Dict[str, Any]],
                               monitoring_history: List[Dict]) -> List[Dict[str, Any]]:
        """
        Generate continuous improvement recommendations based on performance data.

        Returns:
            List of recommendation dictionaries
        """
        recommendations = []

        if not execution_results:
            return recommendations

        # KPI-based recommendations
        recommendations.extend(self._generate_kpi_recommendations(kpis))

        # Exception-based recommendations
        recommendations.extend(self._generate_exception_recommendations(exceptions))

        # Trend-based recommendations
        recommendations.extend(self._generate_trend_recommendations(monitoring_history))

        # Optimization parameter tuning recommendations
        recommendations.extend(self._generate_optimization_tuning_recommendations(execution_results, kpis))

        # Process improvement recommendations
        recommendations.extend(self._generate_process_improvement_recommendations(execution_results, exceptions))

        # Sort by priority (high first)
        recommendations.sort(key=lambda x: {'high': 3, 'medium': 2, 'low': 1}.get(x.get('priority', 'low'), 0), reverse=True)

        return recommendations

    def _generate_kpi_recommendations(self, kpis: Dict[str, float]) -> List[Dict[str, Any]]:
        """Generate recommendations based on KPI performance."""
        recommendations = []

        # Inventory turnover recommendations
        turnover = kpis.get('inventory_turnover', 0)
        if turnover < 2.0:  # Low turnover
            recommendations.append({
                'type': 'inventory_turnover_improvement',
                'priority': 'medium',
                'description': f"Inventory turnover is low ({turnover:.1f}). Consider reducing order quantities or improving demand forecasting.",
                'kpi_affected': 'inventory_turnover',
                'current_value': turnover,
                'target_range': '3.0-6.0',
                'recommended_action': 'Review EOQ calculations and demand forecasts',
                'expected_impact': 'Reduce carrying costs by 10-15%',
                'timestamp': datetime.now().isoformat()
            })
        elif turnover > 12.0:  # Very high turnover might indicate stockouts
            recommendations.append({
                'type': 'inventory_turnover_review',
                'priority': 'medium',
                'description': f"Inventory turnover is very high ({turnover:.1f}). Check for stockouts or insufficient safety stock.",
                'kpi_affected': 'inventory_turnover',
                'current_value': turnover,
                'target_range': '3.0-8.0',
                'recommended_action': 'Increase safety stock levels and reorder points',
                'expected_impact': 'Improve service level by 5-10%',
                'timestamp': datetime.now().isoformat()
            })

        # Fill rate recommendations
        fill_rate = kpis.get('fill_rate', 100)
        if fill_rate < 95:
            recommendations.append({
                'type': 'fill_rate_improvement',
                'priority': 'high' if fill_rate < 90 else 'medium',
                'description': f"Fill rate is below target ({fill_rate:.1f}%).",
                'kpi_affected': 'fill_rate',
                'current_value': fill_rate,
                'target': 98.0,
                'recommended_action': 'Increase safety stock and improve demand forecasting accuracy',
                'expected_impact': f'Improve fill rate to {min(99, fill_rate + 5):.1f}%',
                'timestamp': datetime.now().isoformat()
            })

        # Stockout frequency recommendations
        stockout_freq = kpis.get('stockout_frequency', 0)
        if stockout_freq > 5:  # More than 5% stockout frequency
            recommendations.append({
                'type': 'stockout_reduction',
                'priority': 'high',
                'description': f"Stockout frequency is high ({stockout_freq:.1f}%).",
                'kpi_affected': 'stockout_frequency',
                'current_value': stockout_freq,
                'target': 2.0,
                'recommended_action': 'Increase safety stock for high-variability items and improve supplier lead time reliability',
                'expected_impact': f'Reduce stockouts to {max(1, stockout_freq - 3):.1f}%',
                'timestamp': datetime.now().isoformat()
            })

        # Cost efficiency recommendations
        cost_efficiency = kpis.get('cost_efficiency', 100)
        if cost_efficiency < 85:
            recommendations.append({
                'type': 'cost_efficiency_improvement',
                'priority': 'medium',
                'description': f"Cost efficiency is below target ({cost_efficiency:.1f}%).",
                'kpi_affected': 'cost_efficiency',
                'current_value': cost_efficiency,
                'target': 95.0,
                'recommended_action': 'Optimize order quantities using EOQ models and consolidate orders',
                'expected_impact': f'Improve cost efficiency to {min(95, cost_efficiency + 10):.1f}%',
                'timestamp': datetime.now().isoformat()
            })

        # Forecast accuracy recommendations
        forecast_mape = kpis.get('forecast_accuracy_mape', 0)
        if forecast_mape > 20:  # High MAPE
            recommendations.append({
                'type': 'forecast_accuracy_improvement',
                'priority': 'high',
                'description': f"Forecast accuracy needs improvement (MAPE: {forecast_mape:.1f}%).",
                'kpi_affected': 'forecast_accuracy_mape',
                'current_value': forecast_mape,
                'target': 15.0,
                'recommended_action': 'Review forecasting models, incorporate more explanatory variables, and increase forecast frequency',
                'expected_impact': f'Reduce MAPE to {max(10, forecast_mape - 5):.1f}%',
                'timestamp': datetime.now().isoformat()
            })

        return recommendations

    def _generate_exception_recommendations(self, exceptions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate recommendations based on detected exceptions."""
        recommendations = []

        # Group exceptions by type to avoid duplicate recommendations
        exception_types = {}
        for exc in exceptions:
            exc_type = exc.get('type', 'unknown')
            if exc_type not in exception_types:
                exception_types[exc_type] = []
            exception_types[exc_type].append(exc)

        # Generate recommendations for frequent exception types
        for exc_type, exc_list in exception_types.items():
            if len(exc_list) >= 3:  # Same exception type occurred 3+ times
                if exc_type == 'stockout_risk':
                    recommendations.append({
                        'type': 'systemic_stockout_prevention',
                        'priority': 'high',
                        'description': f"Systemic stockout risk detected ({len(exc_list)} items affected).",
                        'exception_type': exc_type,
                        'occurrence_count': len(exc_list),
                        'recommended_action': 'Conduct comprehensive safety stock review and consider implementing dynamic safety stock models',
                        'expected_impact': 'Reduce stockout incidents by 30-50%',
                        'timestamp': datetime.now().isoformat()
                    })
                elif exc_type == 'forecast_accuracy_degradation':
                    recommendations.append({
                        'type': 'forecast_model_overhaul',
                        'priority': 'high',
                        'description': f"Forecast model degradation detected ({len(exc_list)} items affected).",
                        'exception_type': exc_type,
                        'occurrence_count': len(exc_list),
                        'recommended_action': 'Perform forecasting model benchmarking and consider ensemble methods',
                        'expected_impact': 'Improve forecast accuracy by 20-30%',
                        'timestamp': datetime.now().isoformat()
                    })

        return recommendations

    def _generate_trend_recommendations(self, monitoring_history: List[Dict]) -> List[Dict[str, Any]]:
        """Generate recommendations based on performance trends."""
        recommendations = []

        if len(monitoring_history) < 3:
            return recommendations  # Need sufficient history for trend analysis

        # Analyze KPI trends over time
        # This would involve more sophisticated time series analysis in practice
        recent_history = monitoring_history[-5:]  # Last 5 snapshots

        # Example: Check if fill rate is declining
        fill_rates = []
        for snapshot in recent_history:
            kpis = snapshot.get('kpis', {})
            fill_rates.append(kpis.get('fill_rate', 100))

        if len(fill_rates) >= 3 and fill_rates[-1] < fill_rates[0] - 5:  # Declining by 5%+
            recommendations.append({
                'type': 'fill_rate_decline_trend',
                'priority': 'medium',
                'description': f"Fill rate showing declining trend: {fill_rates[0]:.1f}% → {fill_rates[-1]:.1f}%.",
                'trend_analysis': 'fill_rate_decline',
                'recommended_action': 'Investigate root causes: supplier performance, demand variability, or inventory accuracy issues',
                'expected_impact': 'Stop fill rate decline and recover to previous levels',
                'timestamp': datetime.now().isoformat()
            })

        return recommendations

    def _generate_optimization_tuning_recommendations(self,
                                                    execution_results: List[ExecutionResult],
                                                    kpis: Dict[str, float]) -> List[Dict[str, Any]]:
        """Generate recommendations for tuning optimization parameters."""
        recommendations = []

        # Would analyze if current EOQ, safety stock, or reorder point parameters are optimal
        # based on actual vs predicted performance

        # Placeholder - would contain more sophisticated analysis
        if execution_results:
            high_cost_items = [r for r in execution_results
                             if getattr(r, 'annual_cost', 0) > 10000]  # Expensive items
            if len(high_cost_items) > len(execution_results) * 0.2:  # More than 20% are high cost
                recommendations.append({
                    'type': 'optimization_parameter_review',
                    'priority': 'medium',
                    'description': f"High proportion of items ({len(high_cost_items)}/{len(execution_results)}) have high annual costs.",
                    'recommended_action': 'Review EOQ parameters (ordering cost, holding cost) and demand forecasts for high-value items',
                    'expected_impact': 'Reduce annual costs for high-value items by 10-20%',
                    'timestamp': datetime.now().isoformat()
                })

        return recommendations

    def _generate_process_improvement_recommendations(self,
                                                    execution_results: List[ExecutionResult],
                                                    exceptions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate recommendations for process improvements."""
        recommendations = []

        # Check for process-related issues
        manual_intervention_count = sum(1 for r in execution_results
                                      if getattr(r, 'required_manual_intervention', False))

        if manual_intervention_count > len(execution_results) * 0.1:  # More than 10% need manual intervention
            recommendations.append({
                'type': 'process_automation_opportunity',
                'priority': 'medium',
                'description': f"High manual intervention rate: {manual_intervention_count}/{len(execution_results)} items.",
                'recommended_action': 'Review and automate routine inventory decisions where possible',
                'expected_impact': 'Reduce manual intervention by 50%',
                'timestamp': datetime.now().isoformat()
            })

        return recommendations


# Export classes for use by other modules
__all__ = ['MonitoringProcessor', 'PerformanceMetrics', 'ExceptionHandler', 'ContinuousImprovement']