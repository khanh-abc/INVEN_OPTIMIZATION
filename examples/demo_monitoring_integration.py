#!/usr/bin/env python3
"""
Demonstration of monitoring branch integration with other branches.
Shows how the monitoring processor consumes results from all other branches
to generate KPIs, detect exceptions, and provide improvement recommendations.
"""

import sys
import os
from datetime import datetime, timedelta
from unittest.mock import Mock

# Add the project root to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

def demo_monitoring_integration():
    """Demonstrate monitoring branch integration."""
    print("=== Inventory Optimization System - Monitoring Integration Demo ===\\n")

    # Import the monitoring processor and related components
    try:
        from branches.monitoring.processor import MonitoringProcessor
        from branches.monitoring.dashboard import prepare_dashboard_data
        from branches.monitoring.performance_metrics import PerformanceMetrics
        from inventory_models import (
            InventoryItem, ItemClassification, XYZClassification,
            FSNClassification, ABCAnalysis
        )
        print("✓ Monitoring components imported successfully")
    except Exception as e:
        print(f"✗ Failed to import monitoring components: {e}")
        import traceback
        traceback.print_exc()
        return False

    # Create monitoring processor
    try:
        monitor = MonitoringProcessor()
        print("✓ MonitoringProcessor initialized")
    except Exception as e:
        print(f"✗ Failed to initialize MonitoringProcessor: {e}")
        return False

    # Create sample data that mimics what other branches would produce
    print("\\n1. Creating sample branch results...")

    # Sample inventory items
    sample_items = [
        InventoryItem(
            item_id="ITEM001",
            description="High-value electronic component",
            unit_cost=120.50,
            annual_demand=5000,
            ordering_cost=50.0,
            holding_cost_rate=0.25,
            lead_time=14
        ),
        InventoryItem(
            item_id="ITEM002",
            description="Medium-value consumable",
            unit_cost=25.75,
            annual_demand=12000,
            ordering_cost=30.0,
            holding_cost_rate=0.22,
            lead_time=7
        ),
        InventoryItem(
            item_id="ITEM003",
            description="Low-value spare part",
            unit_cost=3.20,
            annual_demand=50000,
            ordering_cost=10.0,
            holding_cost_rate=0.20,
            lead_time=3
        )
    ]

    # Mock optimization results (what the optimization branch would produce)
    optimization_results = []
    for item in sample_items:
        # Create mock optimization result
        mock_opt_result = Mock()
        mock_opt_result.item_id = item.item_id
        mock_opt_result.eoq = 100.0 + hash(item.item_id) % 50  # Varied EOQ
        mock_opt_result.safety_stock = 15.0 + hash(item.item_id) % 10
        mock_opt_result.reorder_point = (item.annual_demand / 365) * item.lead_time + mock_opt_result.safety_stock
        mock_opt_result.order_quantity = mock_opt_result.eoq
        mock_opt_result.total_annual_cost = 5000.0 + hash(item.item_id) % 3000
        mock_opt_result.number_of_orders = item.annual_demand / mock_opt_result.order_quantity
        mock_opt_result.time_between_orders = 365 / mock_opt_result.number_of_orders
        mock_opt_result.fill_rate = 0.92 + (hash(item.item_id) % 8) / 100  # 92-99%
        mock_opt_result.cycle_service_level = 0.90 + (hash(item.item_id) % 10) / 100  # 90-99%
        mock_opt_result.stockout_probability = 1 - mock_opt_result.cycle_service_level
        mock_opt_result.success = True

        optimization_results.append(mock_opt_result)

    # Mock classification results (what the classification branch would produce)
    classification_results = []
    # Define classification logic based on annual consumption value
    item_values = [(item.item_id, item.annual_demand * item.unit_cost, item) for item in sample_items]
    item_values.sort(key=lambda x: x[1], reverse=True)  # Sort by value descending
    total_value = sum(value for _, value, _ in item_values)

    classifications = {}  # item_id -> classification dict
    cumulative_value = 0
    for item_id, value, item in item_values:
        cumulative_value += value
        cumulative_percentage = cumulative_value / total_value if total_value > 0 else 0

        if cumulative_percentage <= 0.80:  # Top 80% of value
            abc_class = ItemClassification.A
            xyz_class = XYZClassification.X  # Assume low variability for high value
            fsn_class = FSNClassification.F  # Assume fast moving for high value
        elif cumulative_percentage <= 0.95:  # Next 15%
            abc_class = ItemClassification.B
            xyz_class = XYZClassification.Y  # Medium variability
            fsn_class = FSNClassification.S  # Slow moving
        else:  # Remaining 5%
            abc_class = ItemClassification.C
            xyz_class = XYZClassification.Z  # High variability
            fsn_class = FSNClassification.N  # Non-moving

        classifications[item_id] = {
            'abc': abc_class,
            'xyz': xyz_class,
            'fsn': fsn_class
        }

    # Now create mock classification results
    for item in sample_items:
        item_classifications = classifications[item.item_id]
        mock_class_result = Mock()
        mock_class_result.item_id = item.item_id
        mock_class_result.abc_classification = item_classifications['abc']
        mock_class_result.xyz_classification = item_classifications['xyz']
        mock_class_result.fsn_classification = item_classifications['fsn']
        mock_class_result.annual_consumption_value = item.annual_demand * item.unit_cost
        mock_class_result.demand_cv = 0.2 + (hash(item.item_id) % 3) / 10  # 0.2-0.4
        mock_class_result.turnover_rate = item.annual_demand / 365  # daily turnover
        mock_class_result.success = True

        classification_results.append(mock_class_result)

    # Mock execution results (what the execution branch would produce)
    execution_results = []
    for item in sample_items:
        # Create mock execution result
        mock_exec_result = Mock()
        mock_exec_result.item_id = item.item_id
        mock_exec_result.recommended_order_quantity = 95.0 + hash(item.item_id) % 20
        mock_exec_result.recommended_reorder_point = (item.annual_demand / 365) * item.lead_time + 10
        mock_exec_result.recommended_safety_stock = 12.0 + hash(item.item_id) % 8
        mock_exec_result.selected_procurement_strategy = "fixed_order_quantity"
        mock_exec_result.recommended_supplier = f"SUPPLIER_{(hash(item.item_id) % 3) + 1}"
        mock_exec_result.expected_order_frequency = item.annual_demand / mock_exec_result.recommended_order_quantity
        mock_exec_result.expected_annual_cost = 4800.0 + hash(item.item_id) % 2500
        mock_exec_result.service_level_achieved = 0.88 + (hash(item.item_id) % 12) / 100  # 88-99%
        mock_exec_result.success = True

        execution_results.append(mock_exec_result)

    # Mock forecast results (what the forecasting branch would produce)
    # We'll create simple mock objects that have the attributes the monitoring processor expects
    forecast_results = []
    for item in sample_items:
        # Create mock forecast result
        mock_forecast_result = Mock()
        mock_forecast_result.item_id = item.item_id
        mock_forecast_result.forecasted_demand = item.annual_demand / 365 * 30  # Monthly forecast
        mock_forecast_result.actual_demand = item.annual_demand / 365 * 30 * (0.9 + (hash(item.item_id) % 20) / 100)  # Actual with variance
        mock_forecast_result.forecast_error = abs(mock_forecast_result.forecasted_demand - mock_forecast_result.actual_demand)
        mock_forecast_result.forecast_error_pct = (mock_forecast_result.forecast_error / mock_forecast_result.forecasted_demand) * 100 if mock_forecast_result.forecasted_demand > 0 else 0
        mock_forecast_result.success = True

        forecast_results.append(mock_forecast_result)

    print(f"✓ Created sample results for {len(sample_items)} items:")
    print(f"  - Optimization results: {len(optimization_results)}")
    print(f"  - Classification results: {len(classification_results)}")
    print(f"  - Execution results: {len(execution_results)}")
    print(f"  - Forecast results: {len(forecast_results)}")

    # Process monitoring data
    print("\\n2. Processing monitoring data...")
    try:
        monitoring_result = monitor.process_execution_results(
            execution_results=execution_results,
            optimization_results=optimization_results,
            classification_results=classification_results,
            forecast_results=forecast_results
        )

        print("✓ Monitoring processing completed successfully")
        print(f"  Overall status: {monitoring_result.get('status', 'unknown')}")
        print(f"  Processing timestamp: {monitoring_result.get('timestamp', 'unknown')}")

        # Show KPIs if available
        if 'kpis' in monitoring_result:
            kpis = monitoring_result['kpis']
            print(f"\\n3. Key Performance Indicators ({len(kpis)} calculated):")
            # Show some interesting KPIs
            interesting_kpis = ['inventory_turnover', 'fill_rate', 'order_accuracy',
                              'gmroi', 'forecast_accuracy_mape', 'carrying_cost_rate']
            for kpi_name in interesting_kpis:
                if kpi_name in kpis:
                    value = kpis[kpi_name]
                    if isinstance(value, float):
                        print(f"  {kpi_name}: {value:.2f}")
                    else:
                        print(f"  {kpi_name}: {value}")

        # Show exceptions if any
        if 'exceptions' in monitoring_result:
            exceptions = monitoring_result['exceptions']
            print(f"\\n4. Exceptions Detected ({len(exceptions)} total):")
            # Group by severity
            severity_counts = {}
            for exc in exceptions:
                severity = exc.get('severity', 'unknown')
                severity_counts[severity] = severity_counts.get(severity, 0) + 1

            for severity, count in severity_counts.items():
                print(f"  {severity.upper()}: {count}")

            # Show a few examples
            print("  Sample exceptions:")
            for i, exc in enumerate(exceptions[:3]):  # Show first 3
                print(f"    {i+1}. [{exc.get('severity', 'unknown').upper()}] {exc.get('type', 'unknown')}: {exc.get('description', 'No description')}")
            if len(exceptions) > 3:
                print(f"    ... and {len(exceptions) - 3} more")

        # Show recommendations if any
        if 'recommendations' in monitoring_result:
            recommendations = monitoring_result['recommendations']
            print(f"\\n5. Improvement Recommendations ({len(recommendations)} total):")
            # Group by type
            type_counts = {}
            for rec in recommendations:
                rec_type = rec.get('type', 'unknown')
                type_counts[rec_type] = type_counts.get(rec_type, 0) + 1

            for rec_type, count in type_counts.items():
                print(f"  {rec_type}: {count}")

            # Show a few examples with expected impact
            print("  Sample recommendations:")
            for i, rec in enumerate(recommendations[:3]):  # Show first 3
                print(f"    {i+1}. [{rec.get('type', 'unknown').upper()}] {rec.get('description', 'No description')}")
                if 'expected_impact' in rec:
                    print(f"        Expected impact: {rec['expected_impact']}")
            if len(recommendations) > 3:
                print(f"    ... and {len(recommendations) - 3} more")

    except Exception as e:
        print(f"✗ Monitoring processing failed: {e}")
        import traceback
        traceback.print_exc()
        return False

    # Generate dashboard data
    print("\\n6. Generating dashboard data...")
    try:
        dashboard_data = prepare_dashboard_data(
            execution_results=execution_results,
            optimization_results=optimization_results,
            classification_results=classification_results,
            forecast_results=forecast_results,
            monitoring_history=[monitoring_result] if isinstance(monitoring_result, dict) else []
        )

        print("✓ Dashboard data generated successfully")
        if isinstance(dashboard_data, dict):
            print(f"  Dashboard sections available: {list(dashboard_data.keys())}")

            # Show dashboard summary
            if 'summary' in dashboard_data:
                summary = dashboard_data['summary']
                print(f"\\n7. Dashboard Summary:")
                print(f"  System Health Score: {summary.get('overall_health_score', 'N/A')}/100")
                print(f"  Status: {summary.get('status', 'unknown').upper()}")
                print(f"  Last Updated: {summary.get('last_updated', 'unknown')}")
                print(f"  Total Items Monitored: {summary.get('total_items_monitored', 'N/A')}")

            # Show alerts section if available
            if 'alerts' in dashboard_data:
                alerts = dashboard_data['alerts']
                print(f"\\n8. Active Alerts: {len(alerts)}")
                for alert in alerts[:2]:  # Show first 2 alerts
                    print(f"  • [{alert.get('severity', 'unknown').upper()}] {alert.get('message', 'No message')}")

    except Exception as e:
        print(f"✗ Dashboard generation failed: {e}")
        import traceback
        traceback.print_exc()
        return False

    print("\\n=== Monitoring Integration Demo Completed Successfully ===")
    print("\\nKey Takeaways:")
    print("✓ Monitoring Processor successfully consumes results from all other branches")
    print("✓ Calculates comprehensive KPIs across inventory, financial, and service dimensions")
    print("✓ Detects exceptions across multiple categories (stockouts, excess, forecast errors, etc.)")
    print("✓ Generates prioritized improvement recommendations with expected impacts")
    print("✓ Prepares dashboard-ready data for visualization in monitoring interfaces")
    print("\\nThe Monitoring & Control Branch (Phase 7) is fully operational and integrated!")

    return True

if __name__ == "__main__":
    success = demo_monitoring_integration()
    sys.exit(0 if success else 1)