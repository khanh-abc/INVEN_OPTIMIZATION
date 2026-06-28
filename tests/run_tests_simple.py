"""
Simple test runner for Inventory Optimization System
"""

import unittest
import sys
import os

def test_monitoring_processor():
    """Test the monitoring processor."""
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
        from tests.unit.test_monitoring_processor import TestMonitoringProcessor

        # Create a test suite
        suite = unittest.TestLoader().loadTestsFromTestCase(TestMonitoringProcessor)
        runner = unittest.TextTestRunner(verbosity=2)
        result = runner.run(suite)
        return result.wasSuccessful()
    except Exception as e:
        print(f"Error running monitoring processor tests: {e}")
        return False

def test_performance_metrics():
    """Test the performance metrics."""
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
        from tests.unit.test_performance_metrics import TestPerformanceMetrics

        # Create a test suite
        suite = unittest.TestLoader().loadTestsFromTestCase(TestPerformanceMetrics)
        runner = unittest.TextTestRunner(verbosity=2)
        result = runner.run(suite)
        return result.wasSuccessful()
    except Exception as e:
        print(f"Error running performance metrics tests: {e}")
        return False

def main():
    """Run the tests."""
    print("Running Inventory Optimization System Tests")
    print("=" * 50)

    results = []

    print("\n1. Testing Monitoring Processor...")
    results.append(test_monitoring_processor())

    print("\n2. Testing Performance Metrics...")
    results.append(test_performance_metrics())

    passed = sum(results)
    total = len(results)

    print(f"\n{'='*50}")
    print(f"Results: {passed}/{total} test suites passed")

    if passed == total:
        print("🎉 All tests passed!")
        return 0
    else:
        print("❌ Some tests failed")
        return 1

if __name__ == '__main__':
    sys.exit(main())