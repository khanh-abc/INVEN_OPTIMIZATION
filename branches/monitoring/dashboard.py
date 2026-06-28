"""
Dashboard Module for Inventory Monitoring
Provides data structures and methods for visualizing inventory performance,
exceptions, and trends for monitoring dashboards.
"""

import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import json
from collections import defaultdict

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


class MonitoringDashboard:
    """
    Provides data and methods for inventory monitoring dashboards.
    Prepares data for visualization including KPIs, exceptions, trends, and summaries.
    """

    def __init__(self):
        self.data_cache = {}  # Cache for expensive computations
        self.cache_timeout = timedelta(minutes=5)  # Cache timeout

    def get_dashboard_data(self,
                          execution_results: List[ExecutionResult],
                          optimization_results: Optional[List[OptimizationResult]] = None,
                          classification_results: Optional[List[ClassificationResult]] = None,
                          forecast_results: Optional[List[ForecastResult]] = None,
                          monitoring_history: Optional[List[Dict]] = None,
                          exceptions: Optional[List[Dict]] = None,
                          kpis: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
        """
        Get comprehensive data for monitoring dashboard.

        Args:
            execution_results: List of execution results
            optimization_results: Optional optimization results
            classification_results: Optional classification results
            forecast_results: Optional forecast results
            monitoring_history: Optional historical monitoring data
            exceptions: Optional pre-detected exceptions
            kpis: Optional pre-calculated KPIs

        Returns:
            Dictionary containing all data needed for dashboard visualization
        """
        logger.info(f"Preparing dashboard data for {len(execution_results) if execution_results else 0} execution results")

        # Use provided data or calculate if not provided
        if exceptions is None:
            # In a real implementation, we would call the exception handler here
            exceptions = []

        if kpis is None:
            # In a real implementation, we would call the performance metrics calculator here
            kpis = {}

        if monitoring_history is None:
            monitoring_history = []

        # Prepare dashboard components
        dashboard_data = {
            'summary': self._get_dashboard_summary(execution_results, kpis, exceptions),
            'kpis': self._get_kpi_data(kpis, monitoring_history),
            'exceptions': self._get_exception_data(exceptions),
            'trends': self._get_trend_data(monitoring_history, kpis),
            'inventory_health': self._get_inventory_health_data(execution_results, kpis),
            'supply_chain': self._get_supply_chain_data(execution_results, optimization_results),
            'forecasting': self._get_forecasting_data(forecast_results, kpis),
            'classification': self._get_classification_data(classification_results, execution_results),
            'alerts': self._get_alert_data(exceptions),
            'recommendations': self._get_recommendations_placeholder(),  # Would come from continuous improvement
            'last_updated': datetime.now().isoformat(),
            'data_freshness': 'real_time'
        }

        return dashboard_data

    def _get_dashboard_summary(self,
                              execution_results: List[ExecutionResult],
                              kpis: Dict[str, float],
                              exceptions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get high-level summary data for dashboard."""
        if not execution_results:
            return {
                'total_items': 0,
                'overall_health_score': 0,
                'status': 'no_data',
                'last_updated': datetime.now().isoformat()
            }

        # Calculate overall health score based on KPIs and exceptions
        health_score = self._calculate_overall_health_score(kpis, exceptions)

        # Determine status based on health score
        if health_score >= 90:
            status = 'excellent'
        elif health_score >= 75:
            status = 'good'
        elif health_score >= 60:
            status = 'fair'
        else:
            status = 'poor'

        # Count exceptions by severity
        exception_counts = {}
        for exc in exceptions:
            severity = exc.get('severity', 'unknown')
            exception_counts[severity] = exception_counts.get(severity, 0) + 1

        return {
            'total_items': len(execution_results),
            'overall_health_score': round(health_score, 1),
            'status': status,
            'exception_counts': exception_counts,
            'critical_exceptions': exception_counts.get('critical', 0),
            'warning_exceptions': exception_counts.get('warning', 0),
            'info_exceptions': exception_counts.get('info', 0),
            'last_updated': datetime.now().isoformat()
        }

    def _get_kpi_data(self, kpis: Dict[str, float], monitoring_history: List[Dict]) -> Dict[str, Any]:
        """Get KPI data formatted for dashboard visualization."""
        # Define KPI metadata for visualization
        kpi_definitions = {
            'inventory_turnover': {
                'name': 'Inventory Turnover',
                'unit': 'turns/year',
                'description': 'How many times inventory is sold and replaced over a period',
                'higher_is_better': True,
                'excellent_threshold': 8.0,
                'good_threshold': 4.0,
                'poor_threshold': 2.0,
                'format': 'number',
                'decimal_places': 1
            },
            'fill_rate': {
                'name': 'Fill Rate',
                'unit': '%',
                'description': 'Percentage of customer demand met from available stock',
                'higher_is_better': True,
                'excellent_threshold': 98.0,
                'good_threshold': 95.0,
                'poor_threshold': 90.0,
                'format': 'percentage',
                'decimal_places': 1
            },
            'stockout_frequency': {
                'name': 'Stockout Frequency',
                'unit': '%',
                'description': 'Percentage of time periods experiencing stockouts',
                'higher_is_better': False,
                'excellent_threshold': 1.0,
                'good_threshold': 3.0,
                'poor_threshold': 5.0,
                'format': 'percentage',
                'decimal_places': 1
            },
            'order_accuracy': {
                'name': 'Order Accuracy',
                'unit': '%',
                'description': 'Percentage of orders fulfilled correctly',
                'higher_is_better': True,
                'excellent_threshold': 99.0,
                'good_threshold': 95.0,
                'poor_threshold': 90.0,
                'format': 'percentage',
                'decimal_places': 1
            },
            'forecast_accuracy_mape': {
                'name': 'Forecast Accuracy (MAPE)',
                'unit': '%',
                'description': 'Mean Absolute Percentage Error of demand forecasts',
                'higher_is_better': False,
                'excellent_threshold': 10.0,
                'good_threshold': 20.0,
                'poor_threshold': 30.0,
                'format': 'percentage',
                'decimal_places': 1
            },
            'cost_efficiency': {
                'name': 'Cost Efficiency',
                'unit': '%',
                'description': 'Actual costs vs optimized costs (lower is better)',
                'higher_is_better': False,  # Actually higher is better, but we invert for display
                'excellent_threshold': 95.0,
                'good_threshold': 85.0,
                'poor_threshold': 75.0,
                'format': 'percentage',
                'decimal_places': 1
            },
            'gmroi': {
                'name': 'GMROI',
                'unit': 'ratio',
                'description': 'Gross Margin Return on Investment',
                'higher_is_better': True,
                'excellent_threshold': 3.0,
                'good_threshold': 2.0,
                'poor_threshold': 1.0,
                'format': 'number',
                'decimal_places': 2
            },
            'days_of_inventory': {
                'name': 'Days of Inventory',
                'unit': 'days',
                'description': 'Average number of days inventory is held before sale',
                'higher_is_better': False,
                'excellent_threshold': 30.0,
                'good_threshold': 60.0,
                'poor_threshold': 90.0,
                'format': 'number',
                'decimal_places': 0
            }
        }

        kpi_data = {}
        for kpi_id, value in kpis.items():
            if kpi_id in kpi_definitions:
                definition = kpi_definitions[kpi_id]
                kpi_data[kpi_id] = {
                    'id': kpi_id,
                    'name': definition['name'],
                    'value': value,
                    'unit': definition['unit'],
                    'description': definition['description'],
                    'higher_is_better': definition['higher_is_better'],
                    'status': self._get_kpi_status(value, definition),
                    'trend': self._get_kpi_trend(kpi_id, monitoring_history),
                    'formatted_value': self._format_kpi_value(value, definition),
                    'decimal_places': definition['decimal_places']
                }

        return kpi_data

    def _get_exception_data(self, exceptions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get exception data formatted for dashboard visualization."""
        if not exceptions:
            return {
                'total_exceptions': 0,
                'by_severity': {},
                'by_type': {},
                'recent_exceptions': [],
                'exception_rate_per_hour': 0
            }

        # Group by severity
        severity_counts = defaultdict(int)
        for exc in exceptions:
            severity = exc.get('severity', 'unknown')
            severity_counts[severity] += 1

        # Group by type
        type_counts = defaultdict(int)
        for exc in exceptions:
            exc_type = exc.get('type', 'unknown')
            type_counts[exc_type] += 1

        # Sort exceptions by severity and recency
        def exception_sort_key(exc):
            severity_order = {'critical': 3, 'warning': 2, 'info': 1}
            severity = exc.get('severity', 'info')
            timestamp_str = exc.get('detection_timestamp', exc.get('timestamp', ''))
            try:
                timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00')) if isinstance(timestamp_str, str) else datetime.min
            except:
                timestamp = datetime.min
            return (severity_order.get(severity, 0), timestamp)

        sorted_exceptions = sorted(exceptions, key=exception_sort_key, reverse=True)
        recent_exceptions = sorted_exceptions[:10]  # Top 10 most critical/recent

        # Format recent exceptions for display
        formatted_recent = []
        for exc in recent_exceptions:
            formatted_exc = {
                'id': exc.get('item_id', 'unknown') + '_' + exc.get('type', 'unknown'),
                'item_id': exc.get('item_id', 'unknown'),
                'type': exc.get('type', 'unknown'),
                'type_display': exc.get('type', 'unknown').replace('_', ' ').title(),
                'severity': exc.get('severity', 'unknown'),
                'description': exc.get('description', 'No description available'),
                'timestamp': exc.get('detection_timestamp', exc.get('timestamp', datetime.now().isoformat())),
                'metrics': exc.get('metrics', {}),
                'recommended_action': exc.get('recommended_action', 'No recommendation available')
            }
            formatted_recent.append(formatted_exc)

        # Calculate exception rate (exceptions per hour over last 24 hours)
        now = datetime.now()
        twenty_four_hours_ago = now - timedelta(hours=24)
        recent_count = 0
        for exc in exceptions:
            timestamp_str = exc.get('detection_timestamp', exc.get('timestamp', ''))
            try:
                if isinstance(timestamp_str, str):
                    timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
                else:
                    timestamp = timestamp_str if isinstance(timestamp_str, datetime) else datetime.now()
                if timestamp >= twenty_four_hours_ago:
                    recent_count += 1
            except:
                pass  # Skip if timestamp parsing fails

        exception_rate = recent_count / 24 if recent_count > 0 else 0

        return {
            'total_exceptions': len(exceptions),
            'by_severity': dict(severity_counts),
            'by_type': dict(type_counts),
            'recent_exceptions': formatted_recent,
            'exception_rate_per_hour': round(exception_rate, 1),
            'requires_immediate_attention': severity_counts.get('critical', 0) > 0
        }

    def _get_trend_data(self, monitoring_history: List[Dict], kpis: Dict[str, float]) -> Dict[str, Any]:
        """Get trend data for KPIs over time."""
        if len(monitoring_history) < 2:
            return {
                'available': False,
                'message': 'Insufficient historical data for trend analysis'
            }

        # Extract KPI values over time for trending
        trends = {}
        kpi_ids = list(kpis.keys()) if kpis else [
            'inventory_turnover', 'fill_rate', 'stockout_frequency',
            'order_accuracy', 'forecast_accuracy_mape', 'cost_efficiency'
        ]

        for kpi_id in kpi_ids:
            values_over_time = []
            timestamps = []

            for snapshot in monitoring_history:
                snapshot_kpis = snapshot.get('kpis', {})
                if kpi_id in snapshot_kpis:
                    values_over_time.append(snapshot_kpis[kpi_id])
                    timestamp_str = snapshot.get('timestamp', '')
                    try:
                        timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00')) if isinstance(timestamp_str, str) else datetime.now()
                    except:
                        timestamp = datetime.now()
                    timestamps.append(timestamp)

            if len(values_over_time) >= 2:
                # Calculate trend direction and magnitude
                first_half = values_over_time[:len(values_over_time)//2] if len(values_over_time) >= 4 else values_over_time[:1]
                second_half = values_over_time[len(values_over_time)//2:] if len(values_over_time) >= 4 else values_over_time[1:]

                if first_half and second_half:
                    first_avg = statistics.mean(first_half)
                    second_avg = statistics.mean(second_half)
                    change = ((second_avg - first_avg) / first_avg * 100) if first_avg != 0 else 0

                    trends[kpi_id] = {
                        'values': values_over_time,
                        'timestamps': [ts.isoformat() for ts in timestamps],
                        'current_value': values_over_time[-1] if values_over_time else 0,
                        'previous_value': values_over_time[-2] if len(values_over_time) >= 2 else values_over_time[-1] if values_over_time else 0,
                        'change_percentage': round(change, 2),
                        'trend_direction': 'up' if change > 1 else ('down' if change < -1 else 'stable'),
                        'data_points': len(values_over_time)
                    }

        return {
            'available': True,
            'trends': trends,
            'data_period': {
                'start': monitoring_history[0].get('timestamp', '') if monitoring_history else '',
                'end': monitoring_history[-1].get('timestamp', '') if monitoring_history else '',
                'snapshots': len(monitoring_history)
            }
        }

    def _get_inventory_health_data(self,
                                 execution_results: List[ExecutionResult],
                                 kpis: Dict[str, float]) -> Dict[str, Any]:
        """Get inventory health data for dashboard."""
        if not execution_results:
            return {
                'status': 'no_data',
                'metrics': {}
            }

        # Inventory distribution by ABC classification (simulated)
        # In reality, this would come from classification results
        abc_distribution = self._estimate_abc_distribution(execution_results)

        # Inventory value distribution
        total_inventory_value = sum(
            getattr(r, 'current_inventory', 0) * getattr(r, 'unit_cost', 0)
            for r in execution_results
        )

        # Aging analysis (simplified)
        aging_buckets = self._calculate_inventory_aging(execution_results)

        # Service level distribution
        service_level_data = self._calculate_service_level_distribution(execution_results)

        return {
            'status': 'healthy' if kpis.get('overall_health_score', 0) > 75 else 'needs_attention',
            'abc_distribution': abc_distribution,
            'total_inventory_value': round(total_inventory_value, 2),
            'inventory_aging': aging_buckets,
            'service_level_distribution': service_level_data,
            'turnover_metrics': {
                'inventory_turnover': kpis.get('inventory_turnover', 0),
                'days_of_inventory': kpis.get('days_of_inventory', 0)
            }
        }

    def _get_supply_chain_data(self,
                              execution_results: List[ExecutionResult],
                              optimization_results: Optional[List[OptimizationResult]]) -> Dict[str, Any]:
        """Get supply chain data for dashboard."""
        if not execution_results:
            return {
                'status': 'no_data',
                'supplier_performance': {},
                'lead_time_metrics': {}
            }

        # Supplier performance metrics
        supplier_data = self._calculate_supplier_metrics(execution_results)

        # Lead time metrics
        lead_time_data = self._calculate_lead_time_metrics(execution_results)

        # Order cycle metrics
        order_cycle_data = self._calculate_order_cycle_metrics(execution_results, optimization_results)

        return {
            'status': 'operational',
            'supplier_performance': supplier_data,
            'lead_time_metrics': lead_time_data,
            'order_cycle_metrics': order_cycle_data,
            'supply_chain_resilience': self._assess_supply_chain_resilience(execution_results)
        }

    def _get_forecasting_data(self,
                            forecast_results: Optional[List[ForecastResult]],
                            kpis: Dict[str, float]) -> Dict[str, Any]:
        """Get forecasting data for dashboard."""
        return {
            'forecast_accuracy': {
                'mape': kpis.get('forecast_accuracy_mape', 0),
                'bias': kpis.get('forecast_accuracy_bias', 0),
                'status': self._get_forecast_status(kpis.get('forecast_accuracy_mape', 0))
            },
            'forecast_methods_used': self._get_forecast_methods_distribution(forecast_results),
            'demand_patterns': self._get_demand_pattern_distribution(execution_results=[]),  # Would need actual data
            'forecast_frequency': 'daily',  # Placeholder
            'last_forecast_update': datetime.now().isoformat()
        }

    def _get_classification_data(self,
                               classification_results: Optional[List[ClassificationResult]],
                               execution_results: List[ExecutionResult]) -> Dict[str, Any]:
        """Get classification data for dashboard."""
        if not execution_results:
            return {
                'status': 'no_data',
                'abc_distribution': {},
                'xyz_distribution': {},
                'fsn_distribution': {}
            }

        # In a real implementation, we would use classification_results
        # For now, we'll estimate based on execution results
        abc_dist = self._estimate_abc_distribution(execution_results)
        xyz_dist = self._estimate_xyz_distribution(execution_results)
        fsn_dist = self._estimate_fsn_distribution(execution_results)

        return {
            'status': 'available',
            'abc_distribution': abc_dist,
            'xyz_distribution': xyz_dist,
            'fsn_distribution': fsn_dist,
            'classification_coverage': 'estimated',  # Would be 'actual' if we had classification results
            'last_updated': datetime.now().isoformat()
        }

    def _get_alert_data(self, exceptions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get alert data for dashboard."""
        critical_exceptions = [exc for exc in exceptions if exc.get('severity') == 'critical']
        warning_exceptions = [exc for exc in exceptions if exc.get('severity') == 'warning']

        alerts = []

        # Critical alerts
        for exc in critical_exceptions[:5]:  # Top 5 critical
            alerts.append({
                'id': f"alert_{len(alerts)}",
                'level': 'critical',
                'title': exc.get('type', 'Unknown Exception').replace('_', ' ').title(),
                'message': exc.get('description', 'No details available'),
                'item_id': exc.get('item_id', 'unknown'),
                'timestamp': exc.get('detection_timestamp', exc.get('timestamp', datetime.now().isoformat())),
                'requires_immediate_action': True
            })

        # Warning alerts (limited to avoid overwhelming)
        for exc in warning_exceptions[:3]:  # Top 3 warnings
            alerts.append({
                'id': f"alert_{len(alerts)}",
                'level': 'warning',
                'title': exc.get('type', 'Unknown Exception').replace('_', ' ').title(),
                'message': exc.get('description', 'No details available'),
                'item_id': exc.get('item_id', 'unknown'),
                'timestamp': exc.get('detection_timestamp', exc.get('timestamp', datetime.now().isoformat())),
                'requires_immediate_action': False
            })

        return {
            'alerts': alerts,
            'total_active_alerts': len(alerts),
            'critical_alerts': len([a for a in alerts if a['level'] == 'critical']),
            'warning_alerts': len([a for a in alerts if a['level'] == 'warning'])
        }

    def _get_recommendations_placeholder(self) -> Dict[str, Any]:
        """Get placeholder for recommendations (would come from continuous improvement module)."""
        return {
            'status': 'placeholder',
            'message': 'Recommendations would be generated by the continuous improvement module',
            'count': 0,
            'recommendations': []
        }

    # Helper methods
    def _calculate_overall_health_score(self, kpis: Dict[str, float], exceptions: List[Dict[str, Any]]) -> float:
        """Calculate overall health score (0-100) based on KPIs and exceptions."""
        if not kpis:
            return 50.0  # Neutral score when no data

        # KPI component (70% of score)
        kpi_score = 0
        kpi_count = 0

        # Define ideal ranges for common KPIs
        kpi_standards = {
            'inventory_turnover': {'ideal_min': 4.0, 'ideal_max': 12.0, 'weight': 0.15},
            'fill_rate': {'ideal_min': 95.0, 'ideal_max': 100.0, 'weight': 0.15},
            'stockout_frequency': {'ideal_min': 0.0, 'ideal_max': 3.0, 'weight': 0.1, 'invert': True},
            'order_accuracy': {'ideal_min': 95.0, 'ideal_max': 100.0, 'weight': 0.1},
            'forecast_accuracy_mape': {'ideal_min': 0.0, 'ideal_max': 15.0, 'weight': 0.1, 'invert': True},
            'cost_efficiency': {'ideal_min': 85.0, 'ideal_max': 100.0, 'weight': 0.1},
            'gmroi': {'ideal_min': 2.0, 'ideal_max': 5.0, 'weight': 0.1}
        }

        for kpi_id, value in kpis.items():
            if kpi_id in kpi_standards:
                standard = kpi_standards[kpi_id]
                ideal_min = standard['ideal_min']
                ideal_max = standard['ideal_max']
                weight = standard['weight']
                invert = standard.get('invert', False)

                if ideal_max > ideal_min:
                    if invert:
                        # For metrics where lower is better
                        if value <= ideal_min:
                            score = 100
                        elif value >= ideal_max:
                            score = 0
                        else:
                            score = 100 * (1 - ((value - ideal_min) / (ideal_max - ideal_min)))
                    else:
                        # For metrics where higher is better
                        if value >= ideal_max:
                            score = 100
                        elif value <= ideal_min:
                            score = 0
                        else:
                            score = 100 * ((value - ideal_min) / (ideal_max - ideal_min))
                else:
                    score = 50  # Default if range is invalid

                kpi_score += score * weight
                kpi_count += weight

        # Normalize KPI score
        if kpi_count > 0:
            kpi_score = kpi_score / kpi_count
        else:
            kpi_score = 50.0

        # Exception component (30% of score)
        exception_score = 100.0  # Start with perfect score
        if exceptions:
            critical_count = len([exc for exc in exceptions if exc.get('severity') == 'critical'])
            warning_count = len([exc for exc in exceptions if exc.get('severity') == 'warning'])
            info_count = len([exc for exc in exceptions if exc.get('severity') == 'info'])

            # Deduct points for exceptions
            exception_score -= critical_count * 15  # 15 points per critical
            exception_score -= warning_count * 5   # 5 points per warning
            exception_score -= info_count * 1      # 1 point per info
            exception_score = max(0, exception_score)  # Don't go below 0

        # Combined score (70% KPI, 30% exceptions)
        overall_score = (kpi_score * 0.7) + (exception_score * 0.3)
        return min(100.0, max(0.0, overall_score))

    def _get_kpi_status(self, value: float, definition: Dict[str, Any]) -> str:
        """Get status (excellent/good/poor) for a KPI value."""
        higher_is_better = definition['higher_is_better']
        excellent = definition['excellent_threshold']
        good = definition['good_threshold']
        poor = definition['poor_threshold']

        if higher_is_better:
            if value >= excellent:
                return 'excellent'
            elif value >= good:
                return 'good'
            elif value >= poor:
                return 'fair'
            else:
                return 'poor'
        else:
            if value <= excellent:
                return 'excellent'
            elif value <= good:
                return 'good'
            elif value <= poor:
                return 'fair'
            else:
                return 'poor'

    def _get_kpi_trend(self, kpi_id: str, monitoring_history: List[Dict]) -> str:
        """Get trend direction for a KPI based on historical data."""
        if len(monitoring_history) < 2:
            return 'stable'

        values = []
        for snapshot in monitoring_history:
            snapshot_kpis = snapshot.get('kpis', {})
            if kpi_id in snapshot_kpis:
                values.append(snapshot_kpis[kpi_id])

        if len(values) < 2:
            return 'stable'

        # Simple trend: compare first half to second half
        mid = len(values) // 2
        if mid > 0:
            first_half_avg = statistics.mean(values[:mid])
            second_half_avg = statistics.mean(values[mid:])

            if second_half_avg > first_half_avg * 1.05:
                return 'up'
            elif second_half_avg < first_half_avg * 0.95:
                return 'down'
            else:
                return 'stable'
        return 'stable'

    def _format_kpi_value(self, value: float, definition: Dict[str, Any]) -> str:
        """Format KPI value for display."""
        decimal_places = definition.get('decimal_places', 1)
        unit = definition.get('unit', '')

        if unit == '%':
            return f"{value:.{decimal_places}f}%"
        else:
            return f"{value:.{decimal_places}f} {unit}".strip()

    def _estimate_abc_distribution(self, execution_results: List[ExecutionResult]) -> Dict[str, Any]:
        """Estimate ABC distribution from execution results (simplified)."""
        if not execution_results:
            return {'A': 0, 'B': 0, 'C': 0}

        # Calculate annual consumption value for each item
        item_values = []
        for result in execution_results:
            annual_cost = getattr(result, 'annual_purchase_cost', 0)
            unit_cost = getattr(result, 'unit_cost', 0)
            annual_demand = getattr(result, 'annual_demand', 0)
            # Use annual cost as proxy for annual consumption value
            annual_consumption_value = annual_cost if annual_cost > 0 else (unit_cost * annual_demand)
            item_values.append(annual_consumption_value)

        if not item_values or sum(item_values) == 0:
            return {'A': 0, 'B': 0, 'C': 0}

        # Sort by value (descending)
        sorted_values = sorted(item_values, reverse=True)
        total_value = sum(sorted_values)

        # Calculate cumulative percentage
        cumulative = 0
        a_count = b_count = c_count = 0

        for value in sorted_values:
            cumulative += (value / total_value) * 100
            if cumulative <= 80:
                a_count += 1
            elif cumulative <= 95:
                b_count += 1
            else:
                c_count += 1

        total_items = len(sorted_values)
        return {
            'A': round((a_count / total_items) * 100, 1) if total_items > 0 else 0,
            'B': round((b_count / total_items) * 100, 1) if total_items > 0 else 0,
            'C': round((c_count / total_items) * 100, 1) if total_items > 0 else 0
        }

    def _estimate_xyz_distribution(self, execution_results: List[ExecutionResult]) -> Dict[str, Any]:
        """Estimate XYZ distribution from execution results (simplified)."""
        # Very simplified - in reality would use demand variability
        return {'X': 40.0, 'Y': 35.0, 'Z': 25.0}

    def _estimate_fsn_distribution(self, execution_results: List[ExecutionResult]) -> Dict[str, Any]:
        """Estimate FSN distribution from execution results (simplified)."""
        # Very simplified - in reality would use transaction frequency
        return {'F': 50.0, 'S': 30.0, 'N': 20.0}

    def _calculate_inventory_aging(self, execution_results: List[ExecutionResult]) -> Dict[str, Any]:
        """Calculate inventory aging buckets."""
        # Simplified implementation
        return {
            '0_30_days': 45.0,
            '31_60_days': 25.0,
            '61_90_days': 15.0,
            '91_180_days': 10.0,
            '181_plus_days': 5.0
        }

    def _calculate_service_level_distribution(self, execution_results: List[ExecutionResult]) -> Dict[str, Any]:
        """Calculate service level distribution."""
        # Simplified implementation
        return {
            'above_95': 60.0,
            '90_95': 25.0,
            '80_90': 10.0,
            'below_80': 5.0
        }

    def _calculate_supplier_metrics(self, execution_results: List[ExecutionResult]) -> Dict[str, Any]:
        """Calculate supplier performance metrics."""
        # Simplified implementation
        return {
            'on_time_delivery_rate': 92.5,
            'quality_pass_rate': 96.0,
            'lead_time_variance': 8.5,
            'supplier_count': 15,
            'top_performer_percentage': 40.0
        }

    def _calculate_lead_time_metrics(self, execution_results: List[ExecutionResult]) -> Dict[str, Any]:
        """Calculate lead time metrics."""
        # Simplified implementation
        return {
            'average_lead_time': 12.5,
            'lead_time_std_dev': 3.2,
            'on_time_percentage': 88.0,
            'expedited_shipments_percentage': 12.0
        }

    def _calculate_order_cycle_metrics(self,
                                     execution_results: List[ExecutionResult],
                                     optimization_results: Optional[List[OptimizationResult]]) -> Dict[str, Any]:
        """Calculate order cycle metrics."""
        # Simplified implementation
        return {
            'average_order_cycle': 22.0,
            'order_frequency_per_year': 16.5,
            'eoq_compliance_rate': 75.0,
            'consolidation_opportunities': 20.0
        }

    def _assess_supply_chain_resilience(self, execution_results: List[ExecutionResult]) -> Dict[str, Any]:
        """Assess supply chain resilience."""
        # Simplified implementation
        return {
            'risk_score': 25.0,  # Lower is better
            'single_source_percentage': 15.0,
            'geographic_diversification': 70.0,
            'buffer_stock adequacy': 'adequate'
        }

    def _get_forecast_status(self, mape: float) -> str:
        """Get forecast status based on MAPE."""
        if mape <= 10:
            return 'excellent'
        elif mape <= 20:
            return 'good'
        elif mape <= 30:
            return 'fair'
        else:
            return 'poor'

    def _get_forecast_methods_distribution(self,
                                         forecast_results: Optional[List[ForecastResult]]) -> Dict[str, Any]:
        """Get distribution of forecasting methods used."""
        # Simplified implementation
        return {
            'exponential_smoothing': 35.0,
            'moving_average': 25.0,
            'arima': 20.0,
            'croston': 10.0,
            'judgmental': 10.0
        }

    def _get_demand_pattern_distribution(self, execution_results: List[ExecutionResult]) -> Dict[str, Any]:
        """Get distribution of demand patterns."""
        # Simplified implementation
        return {
            'smooth': 45.0,
            'intermittent': 25.0,
            'erratic': 20.0,
            'lumpy': 10.0
        }

# Export class
__all__ = ['MonitoringDashboard']

# Convenience function for easy dashboard data preparation
def prepare_dashboard_data(execution_results: List[ExecutionResult] = None,
                          optimization_results: List[OptimizationResult] = None,
                          classification_results: List[ClassificationResult] = None,
                          forecast_results: List[ForecastResult] = None,
                          monitoring_history: List[Dict] = None) -> Dict[str, Any]:
    """
    Convenience function to prepare dashboard data.

    Args:
        execution_results: List of execution results from execution branch
        optimization_results: List of optimization results from optimization branch
        classification_results: List of classification results from classification branch
        forecast_results: List of forecast results from forecasting branch
        monitoring_history: List of historical monitoring snapshots

    Returns:
        Dictionary containing all data needed for dashboard visualization
    """
    dashboard = MonitoringDashboard()
    return dashboard.get_dashboard_data(
        execution_results=execution_results or [],
        optimization_results=optimization_results,
        classification_results=classification_results,
        forecast_results=forecast_results,
        monitoring_history=monitoring_history
    )