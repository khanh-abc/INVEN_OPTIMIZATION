"""
Test file for monitoring branch components
"""

def test_imports():
    """Test that all monitoring components can be imported."""
    try:
        from branches.monitoring import (
            MonitoringProcessor,
            PerformanceMetrics,
            ExceptionHandler,
            ContinuousImprovement,
            MonitoringDashboard,
            prepare_dashboard_data,
            calculate_kpis_for_item_set
        )
        print("✓ All monitoring components imported successfully")
        return True
    except ImportError as e:
        print(f"✗ Import error: {e}")
        return False

def test_class_instantiation():
    """Test that monitoring classes can be instantiated."""
    try:
        from branches.monitoring.processor import MonitoringProcessor
        from branches.monitoring.performance_metrics import PerformanceMetrics
        from branches.monitoring.exception_handling import ExceptionHandler
        from branches.monitoring.continuous_improvement import ContinuousImprovement
        from branches.monitoring.dashboard import MonitoringDashboard

        processor = MonitoringProcessor()
        metrics = PerformanceMetrics()
        exception_handler = ExceptionHandler()
        improvement = ContinuousImprovement()
        dashboard = MonitoringDashboard()

        print("✓ All monitoring classes instantiated successfully")
        return True
    except Exception as e:
        print(f"✗ Instantiation error: {e}")
        return False

if __name__ == "__main__":
    print("Testing monitoring branch components...")
    import_success = test_imports()
    instantiation_success = test_class_instantiation()

    if import_success and instantiation_success:
        print("\n✓ All tests passed!")
    else:
        print("\n✗ Some tests failed!")