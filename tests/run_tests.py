"""
Test runner for Inventory Optimization System
Runs unit tests for various components.
"""

import unittest
import sys
import os

def run_all_tests():
    """Run all unit tests."""
    # Discover and run tests
    loader = unittest.TestLoader()
    start_dir = os.path.join(os.path.dirname(__file__), 'tests')
    suite = loader.discover(start_dir, pattern='test_*.py')

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Return exit code based on test results
    return 0 if result.wasSuccessful() else 1

def run_specific_test_module(module_name):
    """Run a specific test module."""
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromName(f'tests.unit.{module_name}')
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return 0 if result.wasSuccessful() else 1

if __name__ == '__main__':
    if len(sys.argv) > 1:
        # Run specific test module
        module_name = sys.argv[1]
        print(f"Running test module: tests.unit.{module_name}")
        exit_code = run_specific_test_module(module_name)
    else:
        # Run all tests
        print("Running all unit tests...")
        exit_code = run_all_tests()

    sys.exit(exit_code)