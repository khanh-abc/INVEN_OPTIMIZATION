"""
Demonstration script for the Monitoring Branch
Shows how the monitoring components work together
"""

import sys
import os
from datetime import datetime, timedelta

# Add the project root to the path so we can import modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from branches.monitoring import (
    MonitoringProcessor,
    PerformanceMetrics,
    ExceptionHandler,
    ContinuousImprovement,
    MonitoringDashboard,
    prepare_dashboard_data
)

def create_sample_data():
    """Create sample execution results for demonstration."""
    # Mock execution result objects
    class MockExecutionResult:
        def __init__(self, item_id, current_inventory, unit_cost, annual_demand,
                     annual_purchase_cost, safety_stock, reorder_point,
                     actual_lead_time, promised_lead_time, forecasted_demand, actual_demand,
                     requires_manual_intervention=False):
            self.item_id = item_id
            self.current_inventory = current_inventory
            self.unit_cost = unit_cost
            self.annual_demand = annual_demand
            self.annual_purchase_cost = annual_purchase_cost
            self.safety_stock = safety_stock
            self.reorder_point = reorder_point
            self.actual_lead_time = actual_lead_time
            self.promised_lead_time = promised_lead_time
            self.forecasted_demand = forecasted_demand
            self.actual_demand = actual_demand
            self.requires_manual_intervention = requires_manual_intervention
            # Additional attributes for KPI calculations
            self.cogs = annual_purchase_cost * 0.7  # Assuming 70% of purchase cost is COGS
            self.inventory_value = current_inventory * unit_cost
            self.total_demand = annual_demand
            self.fulfilled_demand = actual_demand * 0.95  # Assume 95% fill rate
            self.order_placed = current_inventory < reorder_point
            self.order_correct = not requires_manual_intervention
            self.had_stockout = current_inventory <= 0 and annual_demand > 0
            self.stockout_risk = max(0, (reorder_point - current_inventory) / reorder_point) if reorder_point > 0 else 0
            self.lead_time_standard_deviation = 2.0
            self.lead_time_trend = 'stable'
            self.supplier_id = f'SUP-{hash(item_id) % 10:02d}'
            self.supplier_quality_score = 0.95
            self.quoted_price = unit_cost * 0.9
            self.actual_price = unit_cost
            self.annual_consumption_value = annual_purchase_cost
            self.demand_coefficient_of_variation = 0.3
            self.transaction_frequency = 24
            self.inventory_turnover = 4.0
            self.days_of_inventory_on_hand = 90
            self.annual_holding_cost_rate = 0.25
            self.demand_history = [100, 120, 80, 110, 90, 130]  # Sample history

    # Create sample data
    sample_data = [
        MockExecutionResult(
            item_id='ITEM-001',
            current_inventory=50,
            unit_cost=25.0,
            annual_demand=1200,
            annual_purchase_cost=30000,
            safety_stock=20,
            reorder_point=100,
            actual_lead_time=7,
            promised_lead_time=7,
            forecasted_demand=100,
            actual_demand=95
        ),
        MockExecutionResult(
            item_id='ITEM-002',
            current_inventory=0,  # Stockout condition
            unit_cost=15.0,
            annual_demand=800,
            annual_purchase_cost=12000,
            safety_stock=15,
            reorder_point=50,
            actual_lead_time=10,
            promised_lead_time=5,
            forecasted_demand=65,
            actual_demand=0,
            requires_manual_intervention=True  # Requires manual intervention due to stockout
        ),
        MockExecutionResult(
            item_id='ITEM-003',
            current_inventory=500,  # High inventory
            unit_cost=10.0,
            annual_demand=600,
            annual_purchase_cost=6000,
            safety_stock=25,
            reorder_point=100,
            actual_lead_time=5,
            promised_lead_time=5,
            forecasted_demand=50,
            actual_demand=55
        ),
        MockExecutionResult(
            item_id='ITEM-004',
            current_inventory=25,
            unit_cost=50.0,
            annual_demand=2400,
            annual_purchase_cost=120000,
            safety_stock=10,
            reorder_point=75,
            actual_lead_time=14,
            promised_lead_time=7,
            forecasted_demand=200,
            actual_demand=180,
            requires_manual_intervention=False
        )
    ]

    return sample_data

def demo_monitoring_processor():
    """Demonstrate the monitoring processor."""
    print("=" * 60)
    print("MONITORING PROCESSOR DEMONSTRATION")
    print("=" * 60)

    # Create sample data
    execution_results = create_sample_data()
    print(f"Created {len(execution_results)} sample execution results")

    # Create monitoring processor
    processor = MonitoringProcessor()

    # Process execution results
    print("\nProcessing execution results...")
    monitoring_results = processor.process_execution_results(execution_results)

    # Display results
    print(f"\nMonitoring Results:")
    print(f"- Timestamp: {monitoring_results['timestamp']}")
    print(f"- Overall Health Score: {monitoring_results['monitoring_summary']['overall_health_score']:.1f}")
    print(f"- Critical Exceptions: {monitoring_results['monitoring_summary']['critical_exceptions_count']}")
    print(f"- Warning Exceptions: {monitoring_results['monitoring_summary']['warning_exceptions_count']}")
    print(f"- High Priority Recommendations: {monitoring_results['monitoring_summary']['high_priority_recommendations']}")

    print(f"\nKey Performance Indicators:")
    for kpi_name, kpi_value in monitoring_results['kpis'].items():
        print(f"- {kpi_name}: {kpi_value:.2f}")

    print(f"\nExceptions Detected ({len(monitoring_results['exceptions'])} total):")
    for exc in monitoring_results['exceptions'][:3]:  # Show first 3 exceptions
        print(f"- [{exc['severity'].upper()}] {exc['type']}: {exc['description']}")

    print(f"\nRecommendations ({len(monitoring_results['recommendations'])} total):")
    for rec in monitoring_results['recommendations'][:3]:  # Show first 3 recommendations
        priority = rec.get('priority', 'unknown').upper()
        title = rec.get('title', 'No Title')
        description = rec.get('description', 'No Description')
        print(f"- [{priority}] {title}: {description}")

    return monitoring_results

def demo_performance_metrics():
    """Demonstrate the performance metrics calculator."""
    print("\n" + "=" * 60)
    print("PERFORMANCE METRICS DEMONSTRATION")
    print("=" * 60)

    # Import the function we need
    from branches.monitoring.performance_metrics import calculate_kpis_for_item_set

    # Create performance metrics calculator
    pm = PerformanceMetrics()

    # Sample data for KPI calculation
    execution_results = create_sample_data()

    # Calculate KPIs for item set
    kpis = calculate_kpis_for_item_set(execution_results)

    print("Calculated KPIs for item set:")
    for kpi_name, kpi_value in kpis.items():
        print(f"- {kpi_name}: {kpi_value:.2f}")

    # Example individual metric calculations
    print("\nIndividual Metric Calculations:")
    print(f"- Inventory Turnover (COGS=$50000, Avg Inventory=$10000): {pm.calculate_inventory_turnover(50000, 10000):.2f}")
    print(f"- Fill Rate (Total Demand=1000, Fulfilled=950): {pm.calculate_fill_rate(1000, 950):.1f}%")
    print(f"- Order Accuracy (Correct=95, Total=100): {pm.calculate_order_accuracy(95, 100):.1f}%")

    return kpis

def demo_exception_handler():
    """Demonstrate the exception handler."""
    print("\n" + "=" * 60)
    print("EXCEPTION HANDLER DEMONSTRATION")
    print("=" * 60)

    # Create exception handler
    eh = ExceptionHandler()

    # Create sample data
    execution_results = create_sample_data()

    # Detect exceptions
    print("Detecting exceptions...")
    exceptions = eh.detect_exceptions(execution_results)

    print(f"Detected {len(exceptions)} exceptions:")

    # Show exception summary
    summary = eh.get_exception_summary(exceptions)
    print(f"\nException Summary:")
    print(f"- Total Exceptions: {summary['total_exceptions']}")
    print(f"- By Severity: {summary['by_severity']}")
    print(f"- Requires Immediate Attention: {summary['requires_immediate_attention']}")

    # Show exception trends (last 24 hours)
    trends = eh.get_exception_trends(hours=24)
    print(f"\nException Trends (Last 24 Hours):")
    print(f"- Exception Count: {trends['exception_count']}")
    print(f"- Trend Direction: {trends['trend']}")
    print(f"- Most Common Type: {trends['most_common_type']}")

    return exceptions

def demo_continuous_improvement():
    """Demonstrate the continuous improvement module."""
    print("\n" + "=" * 60)
    print("CONTINUOUS IMPROVEMENT DEMONSTRATION")
    print("=" * 60)

    # Import the function we need
    from branches.monitoring.performance_metrics import calculate_kpis_for_item_set

    # Create continuous improvement module
    ci = ContinuousImprovement()

    # Create sample data
    execution_results = create_sample_data()
    pm = PerformanceMetrics()
    kpis = calculate_kpis_for_item_set(execution_results)
    eh = ExceptionHandler()
    exceptions = eh.detect_exceptions(execution_results)
    monitoring_history = []  # Empty for demo

    # Generate recommendations
    print("Generating improvement recommendations...")
    recommendations = ci.generate_recommendations(
        execution_results, kpis, exceptions, monitoring_history
    )

    print(f"Generated {len(recommendations)} recommendations:")

    # Group by category
    by_category = {}
    for rec in recommendations:
        category = rec.get('category', 'unknown')
        if category not in by_category:
            by_category[category] = []
        by_category[category].append(rec)

    for category, recs in by_category.items():
        print(f"\n{category.upper()} ({len(recs)} recommendations):")
        for rec in recs[:2]:  # Show first 2 in each category
            print(f"  - [{rec.get('priority', 'unknown').upper()}] {rec.get('title', 'No Title')}")
            print(f"    {rec['description']}")

    return recommendations

def demo_dashboard():
    """Demonstrate the dashboard module."""
    print("\n" + "=" * 60)
    print("DASHBOARD DEMONSTRATION")
    print("=" * 60)

    # Create sample data
    execution_results = create_sample_data()

    # Prepare dashboard data
    print("Preparing dashboard data...")
    dashboard_data = prepare_dashboard_data(execution_results=execution_results)

    print("Dashboard Sections:")
    print(f"- Summary: {dashboard_data['summary']['total_items']} items, Health Score: {dashboard_data['summary']['overall_health_score']:.1f}")
    print(f"- KPIs: {len(dashboard_data['kpis'])} metrics available")
    print(f"- Exceptions: {dashboard_data['exceptions']['total_exceptions']} total ({dashboard_data['exceptions']['by_severity'].get('critical', 0)} critical)")
    print(f"- Trends: {'Available' if dashboard_data['trends']['available'] else 'Not Available'}")
    print(f"- Inventory Health: {dashboard_data['inventory_health']['status']}")
    print(f"- Supply Chain: {dashboard_data['supply_chain']['status']}")
    print(f"- Forecasting: {dashboard_data['forecasting']['forecast_accuracy']['status']} accuracy")
    print(f"- Classification: {dashboard_data['classification']['status']}")
    print(f"- Alerts: {dashboard_data['alerts']['total_active_alerts']} active ({dashboard_data['alerts']['critical_alerts']} critical)")

    return dashboard_data

def main():
    """Main demonstration function."""
    print("INVENTORY OPTIMIZATION SYSTEM - MONITORING BRANCH DEMONSTRATION")
    print("=" * 70)
    print("This demonstration shows how the monitoring branch components work together")
    print("to provide comprehensive inventory monitoring and improvement capabilities.")
    print()

    try:
        # Run all demonstrations
        monitoring_results = demo_monitoring_processor()
        kpis = demo_performance_metrics()
        exceptions = demo_exception_handler()
        recommendations = demo_continuous_improvement()
        dashboard_data = demo_dashboard()

        print("\n" + "=" * 70)
        print("DEMONSTRATION COMPLETE")
        print("=" * 70)
        print("All monitoring branch components are working correctly!")
        print("The monitoring branch provides:")
        print("  - Real-time processing of execution results")
        print("  - Comprehensive KPI calculation and tracking")
        print("  - Intelligent exception detection and alerting")
        print("  - Continuous improvement recommendations")
        print("  - Dashboard-ready data for visualization")
        print()
        print("The monitoring branch is ready for integration with the")
        print("execution branch (Phase 6) and prepares the system for")
        print("Phase 8: Integration and Testing.")

    except Exception as e:
        print(f"\nError during demonstration: {e}")
        import traceback
        traceback.print_exc()
        return False

    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)