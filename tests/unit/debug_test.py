#!/usr/bin/env python3
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

from branches.monitoring.processor import MonitoringProcessor
from branches.monitoring.performance_metrics import PerformanceMetrics

print("Testing PerformanceMetrics.calculate_kpis method...")

# Create instances
pm = PerformanceMetrics()
monitor = MonitoringProcessor()

print(f"PerformanceMetrics instance: {pm}")
print(f"MonitoringProcessor performance_metrics: {monitor.performance_metrics}")
print(f"Are they the same? {pm is monitor.performance_metrics}")

# Check what methods are available
methods = [method for method in dir(pm) if not method.startswith('_')]
print(f"Available public methods in PerformanceMetrics: {sorted(methods)}")
print(f"PerformanceMetrics MRO: {PerformanceMetrics.__mro__}")

# Try to call calculate_kpis with various arguments
print("\nTrying to call calculate_kpis...")

try:
    # Try with no arguments (except self)
    result = pm.calculate_kpis()
    print(f"calculate_kpis() succeeded: {result}")
except Exception as e:
    print(f"calculate_kpis() failed: {e}")

try:
    # Try with 4 None arguments like the unit test might pass
    result = pm.calculate_kpis(None, None, None, None)
    print(f"calculate_kpis(None, None, None, None) succeeded: {result}")
except Exception as e:
    print(f"calculate_kpis(None, None, None, None) failed: {e}")

try:
    # Try with 4 empty lists
    result = pm.calculate_kpis([], [], [], [])
    print(f"calculate_kpis([], [], [], []) succeeded: {result}")
except Exception as e:
    print(f"calculate_kpis([], [], [], []) failed: {e}")

# Try calling it with the correct signature - first arg is execution_results (can be empty list)
print("\nTrying calculate_kpis with correct signature...")
try:
    # Pass empty list for execution_results (required), None for others (optional)
    result = pm.calculate_kpis([], None, None, None)
    print(f"calculate_kpis([], None, None, None) succeeded: {result}")
except Exception as e:
    print(f"calculate_kpis([], None, None, None) failed: {e}")
    import traceback
    traceback.print_exc()

# Try the standalone function
print("\nTrying calculate_kpis_for_item_set...")
try:
    from branches.monitoring.performance_metrics import calculate_kpis_for_item_set
    result = calculate_kpis_for_item_set([])
    print(f"calculate_kpis_for_item_set([]) succeeded: {result}")
except Exception as e:
    print(f"calculate_kpis_for_item_set([]) failed: {e}")

# Test the actual monitoring processor call like the unit test does
print("\nTesting MonitoringProcessor.process_execution_results...")
try:
    result = monitor.process_execution_results([])
    print(f"process_execution_results([]) succeeded!")
    print(f"  Result keys: {list(result.keys())}")
    print(f"  KPIs: {result.get('kpis', {})}")
    print(f"  Exceptions count: {len(result.get('exceptions', []))}")
    print(f"  Recommendations count: {len(result.get('recommendations', []))}")
except Exception as e:
    print(f"process_execution_results([]) failed: {e}")
    import traceback
    traceback.print_exc()

# Check if calculate_kpis exists via getattr
print("\nChecking for calculate_kpis method via getattr...")
calc_kpis_method = getattr(monitor.performance_metrics, 'calculate_kpis', None)
if calc_kpis_method is None:
    print("  calculate_kpis method NOT found via getattr")
else:
    print(f"  calculate_kpis method FOUND via getattr: {calc_kpis_method}")
    # Try to get the source
    try:
        import inspect
        source = inspect.getsource(calc_kpis_method)
        print(f"  Method source: {source}")
    except Exception as e:
        print(f"  Could not get source: {e}")
    # Try to call it
    try:
        result = calc_kpis_method([], None, None, None)
        print(f"  Calling it succeeded: {result}")
    except Exception as e:
        print(f"  Calling it failed: {e}")