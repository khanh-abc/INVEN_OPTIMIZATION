"""
Continuous Improvement Module for Inventory Monitoring
Handles continuous improvement processes including model accuracy feedback loops,
policy effectiveness evaluation, optimization parameter tuning, and process improvement recommendations.
"""

import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import statistics
import math
from collections import defaultdict, Counter

# Import from other branches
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


class ContinuousImprovement:
    """
    Handles continuous improvement processes for inventory operations.
    Generates recommendations for improving forecasting models, optimization parameters,
    inventory policies, and operational processes.
    """

    def __init__(self):
        self.improvement_history = []  # Track implemented improvements
        self.model_performance_history = defaultdict(list)  # Track model performance over time
        self.policy_effectiveness_history = defaultdict(list)  # Track policy effectiveness
        self.parameter_tuning_history = defaultdict(list)  # Track parameter changes

    def generate_recommendations(self,
                               execution_results: List[ExecutionResult],
                               kpis: Dict[str, float],
                               exceptions: List[Dict[str, Any]],
                               monitoring_history: List[Dict]) -> List[Dict[str, Any]]:
        """
        Generate continuous improvement recommendations based on performance data.

        Args:
            execution_results: List of execution results from execution branch
            kpis: Dictionary of calculated KPIs
            exceptions: List of detected exceptions
            monitoring_history: Historical monitoring snapshots for trend analysis

        Returns:
            List of recommendation dictionaries prioritized by impact and urgency
        """
        recommendations = []

        if not execution_results:
            logger.warning("No execution results provided for improvement recommendations")
            return recommendations

        logger.info(f"Generating improvement recommendations based on {len(execution_results)} execution results")

        # Generate recommendations from various sources
        recommendations.extend(self._generate_forecasting_improvements(execution_results, kpis, exceptions))
        recommendations.extend(self._generate_optimization_tuning_recommendations(execution_results, kpis, exceptions))
        recommendations.extend(self._generate_policy_effectiveness_recommendations(execution_results, kpis, exceptions))
        recommendations.extend(self._generate_process_improvement_recommendations(execution_results, kpis, exceptions))
        recommendations.extend(self._generate_model_accuracy_feedback_recommendations(execution_results, kpis, exceptions, monitoring_history))
        recommendations.extend(self._generate_inventory_policy_recommendations(execution_results, kpis, exceptions))
        recommendations.extend(self._generate_supplier_management_recommendations(execution_results, kpis, exceptions))
        recommendations.extend(self._generate_cost_reduction_recommendations(execution_results, kpis, exceptions))

        # Remove duplicates and prioritize
        recommendations = self._deduplicate_and_prioritize_recommendations(recommendations)

        logger.info(f"Generated {len(recommendations)} improvement recommendations")
        return recommendations

    def _generate_forecasting_improvements(self,
                                         execution_results: List[ExecutionResult],
                                         kpis: Dict[str, float],
                                         exceptions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate recommendations for improving forecasting accuracy."""
        recommendations = []

        forecast_mape = kpis.get('forecast_accuracy_mape', 0)
        forecast_bias = kpis.get('forecast_accuracy_bias', 0)

        # High MAPE recommendations
        if forecast_mape > 20:
            recommendations.append({
                'type': 'forecast_accuracy_improvement',
                'category': 'forecasting',
                'priority': 'high',
                'title': 'Improve Forecast Accuracy',
                'description': f'Forecast MAPE is {forecast_mape:.1f}%, exceeding target of 20%.',
                'current_value': forecast_mape,
                'target_value': 15.0,
                'recommended_actions': [
                    'Review forecasting model selection for each item segment',
                    'Incorporate causal factors (promotions, seasonality, economic indicators)',
                    'Increase forecast frequency for high-variability items',
                    'Implement forecast error tracking and automatic model retraining',
                    'Consider ensemble forecasting methods'
                ],
                'expected_impact': f'Reduce MAPE to {max(10, forecast_mape - 8):.1f}%',
                'business_impact': 'Reduced stockouts and excess inventory, better working capital utilization',
                'implementation_effort': 'medium',
                'timeframe': '2-4 weeks',
                'timestamp': datetime.now().isoformat()
            })

        # Forecast bias recommendations
        if abs(forecast_bias) > 0.1:  # More than 10% bias
            bias_direction = 'over' if forecast_bias > 0 else 'under'
            recommendations.append({
                'type': 'forecast_bias_correction',
                'category': 'forecasting',
                'priority': 'medium',
                'title': 'Correct Forecast Bias',
                'description': f'Forecast shows {bias_direction}-bias of {abs(forecast_bias):.1%}.',
                'current_value': forecast_bias,
                'target_value': 0.0,
                'recommended_actions': [
                    'Investigate systematic causes of forecast bias',
                    'Adjust baseline demand calculations',
                    'Review promotions and event handling in forecasts',
                    'Consider adjusting safety stock calculations to compensate for bias'
                ],
                'expected_impact': 'Reduce forecast bias to less than 5%',
                'business_impact': 'More accurate inventory positioning and reduced systematic errors',
                'implementation_effort': 'low',
                'timeframe': '1-2 weeks',
                'timestamp': datetime.now().isoformat()
            })

        # Intermittent demand recommendations (based on exception analysis)
        intermittent_exceptions = [e for e in exceptions if e.get('type') == 'intermittent_demand_pattern']
        if len(intermittent_exceptions) > 5:
            recommendations.append({
                'type': 'intermittent_demand_modeling',
                'category': 'forecasting',
                'priority': 'medium',
                'title': 'Implement Intermittent Demand Forecasting',
                'description': f'{len(intermittent_exceptions)} items show intermittent demand patterns.',
                'recommended_actions': [
                    'Implement Croston or SBA (Synthetic Boyce-Approximation) methods for intermittent demand items',
                    'Segment inventory by demand patterns (smooth, intermittent, erratic, lumpy)',
                    'Apply appropriate forecasting methods to each demand pattern segment',
                    'Monitor forecast accuracy improvements for intermittent demand segments'
                ],
                'expected_impact': 'Improve forecast accuracy for intermittent demand items by 25-40%',
                'business_impact': 'Better service levels for slow-moving items with reduced excess inventory',
                'implementation_effort': 'medium',
                'timeframe': '3-5 weeks',
                'timestamp': datetime.now().isoformat()
            })

        return recommendations

    def _generate_optimization_tuning_recommendations(self,
                                                    execution_results: List[ExecutionResult],
                                                    kpis: Dict[str, float],
                                                    exceptions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate recommendations for tuning optimization parameters."""
        recommendations = []

        inventory_turnover = kpis.get('inventory_turnover', 0)
        fill_rate = kpis.get('fill_rate', 100)
        stockout_frequency = kpis.get('stockout_frequency', 0)
        cost_efficiency = kpis.get('cost_efficiency', 100)

        # Inventory turnover optimization
        if inventory_turnover < 2.0:
            recommendations.append({
                'type': 'inventory_turnover_optimization',
                'category': 'optimization',
                'priority': 'medium',
                'title': 'Increase Inventory Turnover',
                'description': f'Inventory turnover is {inventory_turnover:.1f}, below target of 3.0+.',
                'current_value': inventory_turnover,
                'target_value': 4.0,
                'recommended_actions': [
                    'Review EOQ parameters: ordering cost and holding cost assumptions',
                    'Implement ABC analysis to focus on high-value items',
                    'Consider vendor-managed inventory (VMI) for C-items',
                    'Review safety stock calculations for over-conservatism',
                    'Implement just-in-time (JIT) principles where applicable'
                ],
                'expected_impact': f'Increase inventory turnover to {min(6.0, inventory_turnover + 2.0):.1f}',
                'business_impact': 'Reduced carrying costs and improved cash flow',
                'implementation_effort': 'medium',
                'timeframe': '2-3 weeks',
                'timestamp': datetime.now().isoformat()
            })
        elif inventory_turnover > 12.0:  # Very high turnover might indicate under-stocking
            recommendations.append({
                'type': 'inventory_turnover_balance',
                'category': 'optimization',
                'priority': 'medium',
                'title': 'Balance Inventory Turnover to Avoid Stockouts',
                'description': f'Inventory turnover is {inventory_turnover:.1f}, potentially indicating insufficient stock.',
                'current_value': inventory_turnover,
                'target_value': '8.0-10.0',
                'recommended_actions': [
                    'Review for potential stockouts and customer service issues',
                    'Increase safety stock for critical items',
                    'Consider increasing order quantities for high-turnover A-items',
                    'Review lead time assumptions and supplier reliability'
                ],
                'expected_impact': 'Optimize turnover while maintaining service levels',
                'business_impact': 'Balanced approach to inventory investment and service level',
                'implementation_effort': 'low',
                'timeframe': '1-2 weeks',
                'timestamp': datetime.now().isoformat()
            })

        # Fill rate optimization
        if fill_rate < 90:
            recommendations.append({
                'type': 'fill_rate_improvement',
                'category': 'optimization',
                'priority': 'high',
                'title': 'Improve Fill Rate Service Level',
                'description': f'Fill rate is {fill_rate:.1f}%, below target of 95%+.',
                'current_value': fill_rate,
                'target_value': 96.0,
                'recommended_actions': [
                    'Increase safety stock calculations for B and C items',
                    'Improve demand forecasting accuracy',
                    'Reduce lead time variability through supplier management',
                    'Consider dual-sourcing for critical items',
                    'Implement expedited replenishment procedures for stockout situations'
                ],
                'expected_impact': f'Improve fill rate to {min(98, fill_rate + 8):.1f}%',
                'business_impact': 'Increased customer satisfaction and reduced lost sales',
                'implementation_effort': 'medium',
                'timeframe': '2-3 weeks',
                'timestamp': datetime.now().isoformat()
            })

        # Cost efficiency optimization
        if cost_efficiency < 80:
            recommendations.append({
                'type': 'cost_efficiency_improvement',
                'category': 'optimization',
                'priority': 'medium',
                'title': 'Improve Cost Efficiency vs Optimized Levels',
                'description': f'Cost efficiency is {cost_efficiency:.1f}%, indicating opportunity for cost reduction.',
                'current_value': cost_efficiency,
                'target_value': 90.0,
                'recommended_actions': [
                    'Compare actual order quantities to EOQ recommendations',
                    'Review ordering frequency and consolidation opportunities',
                    'Analyze purchase price variances and negotiate better terms',
                    'Implement vendor-managed inventory for appropriate items',
                    'Review and optimize safety stock levels'
                ],
                'expected_impact': f'Improve cost efficiency to {min(95, cost_efficiency + 15):.1f}%',
                'business_impact': 'Reduced inventory carrying and ordering costs',
                'implementation_effort': 'medium',
                'timeframe': '3-4 weeks',
                'timestamp': datetime.now().isoformat()
            })

        # Safety stock tuning based on stockout frequency
        if stockout_frequency > 5:
            recommendations.append({
                'type': 'safety_stock_adjustment',
                'category': 'optimization',
                'priority': 'high',
                'title': 'Adjust Safety Stock Levels to Reduce Stockouts',
                'description': f'Stockout frequency is {stockout_frequency:.1f}%, above target of 3%.',
                'current_value': stockout_frequency,
                'target_value': 2.0,
                'recommended_actions': [
                    'Review service level targets and safety stock calculations',
                    'Implement dynamic safety stock based on demand and lead time variability',
                    'Consider time-phased safety stock for seasonal items',
                    'Review supplier lead time performance and reliability',
                    'Implement safety stock segmentation by item criticality'
                ],
                'expected_impact': f'Reduce stockout frequency to {max(1, stockout_frequency - 3):.1f}%',
                'business_impact': 'Improved customer service and reduced expediting costs',
                'implementation_effort': 'medium',
                'timeframe': '2-3 weeks',
                'timestamp': datetime.now().isoformat()
            })

        return recommendations

    def _generate_policy_effectiveness_recommendations(self,
                                                     execution_results: List[ExecutionResult],
                                                     kpis: Dict[str, float],
                                                     exceptions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate recommendations for evaluating and improving inventory policies."""
        recommendations = []

        # Check for policy effectiveness based on classification results
        abc_exceptions = [e for e in exceptions if 'classification' in e.get('type', '')]

        if len(abc_exceptions) > 3:
            recommendations.append({
                'type': 'classification_policy_review',
                'category': 'policy',
                'priority': 'medium',
                'title': 'Review Classification-Based Inventory Policies',
                'description': f'{len(abc_exceptions)} classification-related exceptions detected.',
                'recommended_actions': [
                    'Review ABC classification thresholds and update if necessary',
                    'Evaluate effectiveness of XYZ and FSN classification schemes',
                    'Ensure inventory policies align with classification segments',
                    'Consider implementing ABC-XYZ matrix for more nuanced policy selection',
                    'Review policy exception rates and adjust classification criteria'
                ],
                'expected_impact': 'Better alignment of inventory policies with item characteristics',
                'business_impact': 'More appropriate inventory investment and service levels',
                'implementation_effort': 'low',
                'timeframe': '1-2 weeks',
                'timestamp': datetime.now().isoformat()
            })

        # Check for reorder point policy effectiveness
        stockout_exceptions = [e for e in exceptions if 'stockout' in e.get('type', '')]
        if len(stockout_exceptions) > len(execution_results) * 0.1:  # More than 10% of items have stockout issues
            recommendations.append({
                'type': 'reorder_point_policy_review',
                'category': 'policy',
                'priority': 'medium',
                'title': 'Review Reorder Point Policies',
                'description': f'High incidence of stockout-related exceptions: {len(stockout_exceptions)} items.',
                'recommended_actions': [
                    'Review lead time assumptions in reorder point calculations',
                    'Evaluate safety stock calculation methods',
                    'Consider (s,S) or min-max policies for items with variable demand',
                    'Implement periodic review of reorder points based on actual usage',
                    'Consider time-varying reorder points for seasonal items'
                ],
                'expected_impact': 'Reduced stockout incidents through better reorder point policies',
                'business_impact': 'Improved service levels and reduced emergency ordering costs',
                'implementation_effort': 'medium',
                'timeframe': '2-3 weeks',
                'timestamp': datetime.now().isoformat()
            })

        return recommendations

    def _generate_process_improvement_recommendations(self,
                                                    execution_results: List[ExecutionResult],
                                                    kpis: Dict[str, float],
                                                    exceptions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate recommendations for process improvements."""
        recommendations = []

        # Check for manual intervention needs
        manual_intervention_items = [
            r for r in execution_results
            if getattr(r, 'requires_manual_intervention', False)
        ]
        manual_intervention_pct = (len(manual_intervention_items) / len(execution_results)) * 100 if execution_results else 0

        if manual_intervention_pct > 15:  # More than 15% require manual intervention
            recommendations.append({
                'type': 'process_automation',
                'category': 'process',
                'priority': 'medium',
                'title': 'Reduce Manual Intervention in Inventory Processes',
                'description': f'{manual_intervention_pct:.1f}% of items require manual intervention.',
                'current_value': manual_intervention_pct,
                'target_value': 5.0,
                'recommended_actions': [
                    'Identify routine inventory decisions suitable for automation',
                    'Implement automated reorder triggers based on inventory levels',
                    'Create exception-based workflows for manual review items only',
                    'Implement barcode/RFID scanning for automated data collection',
                    'Establish clear policies for when manual intervention is required'
                ],
                'expected_impact': f'Reduce manual intervention to {max(5, manual_intervention_pct - 10):.1f}%',
                'business_impact': 'Reduced labor costs and fewer human errors',
                'implementation_effort': 'medium',
                'timeframe': '3-6 weeks',
                'timestamp': datetime.now().isoformat()
            })

        # Check for order accuracy issues
        order_accuracy = kpis.get('order_accuracy', 100)
        if order_accuracy < 95:
            recommendations.append({
                'type': 'order_accuracy_improvement',
                'category': 'process',
                'priority': 'medium',
                'title': 'Improve Order Accuracy',
                'description': f'Order accuracy is {order_accuracy:.1f}%, below target of 98%+.',
                'current_value': order_accuracy,
                'target_value': 98.0,
                'recommended_actions': [
                    'Implement pick-to-light or voice-directed picking systems',
                    'Implement barcode scanning for order verification',
                    'Improve inventory location accuracy and labeling',
                    'Implement double-check systems for high-value items',
                    'Provide additional training for warehouse staff'
                ],
                'expected_impact': f'Improve order accuracy to {min(99, order_accuracy + 5):.1f}%',
                'business_impact': 'Reduced shipping errors, returns, and customer dissatisfaction',
                'implementation_effort': 'medium',
                'timeframe': '2-4 weeks',
                'timestamp': datetime.now().isoformat()
            })

        return recommendations

    def _generate_model_accuracy_feedback_recommendations(self,
                                                        execution_results: List[ExecutionResult],
                                                        kpis: Dict[str, float],
                                                        exceptions: List[Dict[str, Any]],
                                                        monitoring_history: List[Dict]) -> List[Dict[str, Any]]:
        """Generate recommendations based on model accuracy feedback loops."""
        recommendations = []

        # Analyze forecast accuracy trends over time
        if len(monitoring_history) >= 5:
            forecast_accuracies = []
            for snapshot in monitoring_history[-5:]:  # Last 5 snapshots
                snapshot_kpis = snapshot.get('kpis', {})
                forecast_acc = snapshot_kpis.get('forecast_accuracy_mape', 0)
                if forecast_acc > 0:  # Only include if we have data
                    forecast_accuracies.append(forecast_acc)

            if len(forecast_accuracies) >= 3:
                # Check for deteriorating trend
                recent_avg = statistics.mean(forecast_accuracies[-2:])  # Last 2
                earlier_avg = statistics.mean(forecast_accuracies[:-2])  # Earlier ones

                if recent_avg > earlier_avg * 1.2:  # 20% deterioration
                    recommendations.append({
                        'type': 'forecast_model_retraining',
                        'category': 'model_feedback',
                        'priority': 'high',
                        'title': 'Initiate Forecast Model Retraining',
                        'description': f'Forecast accuracy deteriorating: {earlier_avg:.1f}% → {recent_avg:.1f}% MAPE.',
                        'metrics': {
                            'historical_mape': earlier_avg,
                            'recent_mape': recent_avg,
                            'deterioration_percentage': ((recent_avg - earlier_avg) / earlier_avg) * 100
                        },
                        'recommended_actions': [
                            'Retrain forecasting models with latest data',
                            'Review and update model parameters',
                            'Consider changing forecasting methodologies for poorly performing items',
                            'Implement automatic model performance monitoring',
                            'Validate models against holdout samples before deployment'
                        ],
                        'expected_impact': f'Restore forecast accuracy to {earlier_avg:.1f}% MAPE or better',
                        'business_impact': 'Prevent further degradation in inventory optimization performance',
                        'implementation_effort': 'medium',
                        'timeframe': '1-2 weeks',
                        'timestamp': datetime.now().isoformat()
                    })

        return recommendations

    def _generate_inventory_policy_recommendations(self,
                                                 execution_results: List[ExecutionResult],
                                                 kpis: Dict[str, float],
                                                 exceptions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate recommendations for inventory policy improvements."""
        recommendations = []

        # Days of inventory analysis
        days_of_inventory = kpis.get('days_of_inventory', 0)
        inventory_turnover = kpis.get('inventory_turnover', 0)

        if days_of_inventory > 120:  # More than 4 months of inventory
            recommendations.append({
                'type': 'inventory_level_reduction',
                'category': 'inventory_policy',
                'priority': 'medium',
                'title': 'Reduce Excess Inventory Levels',
                'description': f'Days of inventory is {days_of_inventory:.0f}, indicating potentially excessive inventory.',
                'current_value': days_of_inventory,
                'target_value': 90.0,
                'recommended_actions': [
                    'Review and adjust safety stock levels',
                    'Implement just-in-time delivery arrangements where feasible',
                    'Consider consignment inventory for high-value items',
                    'Implement liquidation or promotional strategies for slow-moving items',
                    'Review economic order quantities and order frequency'
                ],
                'expected_impact': f'Reduce days of inventory to {max(60, days_of_inventory - 30):.0f}',
                'business_impact': 'Improved cash flow and reduced carrying costs',
                'implementation_effort': 'medium',
                'timeframe': '3-4 weeks',
                'timestamp': datetime.now().isoformat()
            })

        return recommendations

    def _generate_supplier_management_recommendations(self,
                                                    execution_results: List[ExecutionResult],
                                                    kpis: Dict[str, float],
                                                    exceptions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate recommendations for supplier management improvements."""
        recommendations = []

        # Analyze supplier-related exceptions
        supplier_exceptions = [e for e in exceptions if e.get('type', '').startswith('supplier_')]

        if len(supplier_exceptions) > 3:
            # Group by exception type
            exception_types = Counter(e.get('type') for e in supplier_exceptions)
            most_common_type = exception_types.most_common(1)[0] if exception_types else None

            if most_common_type:
                type_name, count = most_common_type
                recommendations.append({
                    'type': 'supplier_performance_improvement',
                    'category': 'supplier_management',
                    'priority': 'medium',
                    'title': f'Improve Supplier Performance: {type_name.replace("_", " ").title()}',
                    'description': f'{count} supplier-related exceptions detected of type {type_name}.',
                    'recommended_actions': [
                        'Implement supplier scorecarding and performance tracking',
                        'Conduct supplier performance reviews and develop improvement plans',
                        'Consider supplier diversification for critical items',
                        'Implement supplier certification programs',
                        'Establish clear service level agreements (SLAs) with suppliers'
                    ],
                    'expected_impact': f'Reduce {type_name.replace("_", " ")} exceptions by 50%+',
                    'business_impact': 'More reliable supply chain and reduced inventory buffers',
                    'implementation_effort': 'medium',
                    'timeframe': '4-6 weeks',
                    'timestamp': datetime.now().isoformat()
                })

        return recommendations

    def _generate_cost_reduction_recommendations(self,
                                               execution_results: List[ExecutionResult],
                                               kpis: Dict[str, float],
                                               exceptions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate recommendations for cost reduction opportunities."""
        recommendations = []

        # Cost of carrying excess inventory
        excess_inventory_exceptions = [e for e in exceptions if e.get('type') == 'excess_inventory']
        total_excess_value = 0

        for exc in excess_inventory_exceptions:
            metrics = exc.get('metrics', {})
            excess_value = metrics.get('excess_value', 0)
            total_excess_value += excess_value

        if total_excess_value > 50000:  # More than $50k in excess inventory
            annual_holding_cost_rate = 0.25  # 25% annual holding cost
            annual_holding_cost = total_excess_value * annual_holding_cost_rate

            recommendations.append({
                'type': 'excess_inventory_reduction',
                'category': 'cost_reduction',
                'priority': 'medium',
                'title': 'Reduce Excess Inventory Carrying Costs',
                'description': f'Excess inventory valued at ${total_excess_value:,.2f} carries annual cost of ${annual_holding_cost:,.2f}.',
                'current_value': total_excess_value,
                'target_value': total_excess_value * 0.5,  # Target 50% reduction
                'recommended_actions': [
                    'Implement return-to-vendor agreements for excess inventory',
                    'Create promotional or discount programs for slow-moving items',
                    'Consider liquidation channels for obsolete inventory',
                    'Review forecast accuracy and adjust future purchasing',
                    'Implement just-in-time purchasing for appropriate items'
                ],
                'expected_impact': f'Reduce excess inventory by 50%, saving ${annual_holding_cost * 0.5:,.2f} annually in carrying costs',
                'business_impact': 'Improved cash flow and reduced warehouse storage needs',
                'implementation_effort': 'medium',
                'timeframe': '4-8 weeks',
                'timestamp': datetime.now().isoformat()
            })

        # Stockout cost analysis
        stockout_exceptions = [e for e in exceptions if 'stockout' in e.get('type', '')]
        if len(stockout_exceptions) > 10:
            avg_stockout_cost = 1000  # Estimated average cost per stockout (lost sales, expediting, etc.)
            estimated_stockout_cost = len(stockout_exceptions) * avg_stockout_cost

            recommendations.append({
                'type': 'stockout_cost_reduction',
                'category': 'cost_reduction',
                'priority': 'medium',
                'title': 'Reduce Stockout-Related Costs',
                'description': f'Estimated {len(stockout_exceptions)} stockout incidents with potential cost of ${estimated_stockout_cost:,.2f}.',
                'current_value': len(stockout_exceptions),
                'target_value': max(1, len(stockout_exceptions) // 2),  # Target 50% reduction
                'recommended_actions': [
                    'Improve safety stock calculations and maintenance',
                    'Enhance supplier lead time reliability',
                    'Improve demand forecasting accuracy',
                    'Implement expedited replenishment procedures',
                    'Consider increasing safety stock for critical items'
                ],
                'expected_impact': f'Reduce stockout incidents by 50%, saving ${estimated_stockout_cost * 0.5:,.2f}',
                'business_impact': 'Improved customer service and reduced emergency costs',
                'implementation_effort': 'medium',
                'timeframe': '3-4 weeks',
                'timestamp': datetime.now().isoformat()
            })

        return recommendations

    def _deduplicate_and_prioritize_recommendations(self,
                                                  recommendations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate recommendations and prioritize by impact and urgency."""
        if not recommendations:
            return recommendations

        # Simple deduplication based on title (in practice would be more sophisticated)
        seen_titles = set()
        unique_recommendations = []

        for rec in recommendations:
            title = rec.get('title', '')
            if title not in seen_titles:
                seen_titles.add(title)
                unique_recommendations.append(rec)

        # Prioritize: high > medium > low, then by expected impact
        priority_weights = {'high': 3, 'medium': 2, 'low': 1}

        def priority_score(rec):
            priority = rec.get('priority', 'low')
            weight = priority_weights.get(priority, 0)

            # Try to extract numeric impact from expected_impact for secondary sorting
            impact_str = rec.get('expected_impact', '')
            impact_score = 0

            # Simple extraction of numbers from impact string (e.g., "Reduce by 50%" -> 50)
            import re
            numbers = re.findall(r'\d+\.?\d*', impact_str)
            if numbers:
                try:
                    impact_score = float(numbers[0])
                except ValueError:
                    impact_score = 0

            return (weight, impact_score)

        unique_recommendations.sort(key=priority_score, reverse=True)
        return unique_recommendations

    def record_implemented_improvement(self, recommendation: Dict[str, Any],
                                     implementation_date: Optional[datetime] = None) -> None:
        """
        Record an implemented improvement for tracking purposes.

        Args:
            recommendation: The recommendation that was implemented
            implementation_date: Date of implementation (defaults to now)
        """
        if implementation_date is None:
            implementation_date = datetime.now()

        record = {
            'recommendation': recommendation,
            'implementation_date': implementation_date,
            'status': 'implemented'
        }

        self.improvement_history.append(record)
        logger.info(f"Recorded implemented improvement: {recommendation.get('title', 'Unknown')}")

    def get_improvement_history(self, days: int = 30) -> List[Dict[str, Any]]:
        """
        Get history of implemented improvements.

        Args:
            days: Number of days to look back

        Returns:
            List of improvement records
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        return [
            record for record in self.improvement_history
            if record.get('implementation_date', datetime.min) >= cutoff_date
        ]

# Export class
__all__ = ['ContinuousImprovement']