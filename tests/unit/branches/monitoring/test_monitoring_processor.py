"""
Unit tests for the Monitoring Processor component
"""

import unittest
import sys
import os
from datetime import datetime

# Add the project root to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from branches.monitoring.processor import MonitoringProcessor

class TestMonitoringProcessor(unittest.TestCase):
    """Test cases for MonitoringProcessor class"""

    def setUp(self):
        """Set up test fixtures before each test method."""
        self.processor = MonitoringProcessor()

    def test_processor_initialization(self):
        """Test that MonitoringProcessor initializes correctly."""
        self.assertIsInstance(self.processor, MonitoringProcessor)
        self.assertIsNotNone(self.processor.performance_metrics)
        self.assertIsNotNone(self.processor.exception_handler)
        self.assertIsNotNone(self.processor.continuous_improvement)
        self.assertEqual(len(self.processor.monitoring_history), 0)

    def test_process_execution_results_empty(self):
        """Test processing empty execution results."""
        result = self.processor.process_execution_results([])

        # Should return a valid dictionary structure
        self.assertIsInstance(result, dict)
        self.assertIn('kpis', result)
        self.assertIn('exceptions', result)
        self.assertIn('recommendations', result)
        self.assertIn('timestamp', result)
        self.assertIn('monitoring_summary', result)

        # With empty data, should have minimal results
        self.assertEqual(len(result['kpis']), 0)
        self.assertEqual(len(result['exceptions']), 0)
        self.assertEqual(len(result['recommendations']), 0)

    def test_monitoring_history_tracking(self):
        """Test that monitoring results are tracked in history."""
        # Process some mock data
        mock_results = [{'item_id': 'TEST001', 'value': 100}]
        result = self.processor.process_execution_results(mock_results)

        # Should have added to history
        self.assertEqual(len(self.processor.monitoring_history), 1)
        history_item = self.processor.monitoring_history[0]
        self.assertIn('timestamp', history_item)
        self.assertIn('kpis', history_item)
        self.assertIn('execution_results_count', history_item)

    def test_monitoring_history_limit(self):
        """Test that monitoring history is limited to prevent memory issues."""
        # Process more than 100 items to test history limit
        for i in range(105):
            mock_results = [{'item_id': f'ITEM{i}', 'value': i}]
            self.processor.process_execution_results(mock_results)

        # History should be limited to 100 items
        self.assertEqual(len(self.processor.monitoring_history), 100)
        # Most recent item should be from the last iteration
        latest_item = self.processor.monitoring_history[-1]
        self.assertEqual(latest_item['execution_results_count'], 1)
        # Should contain data from item 104 (0-indexed, so 105th item)
        # This is harder to test directly since we're only storing counts,
        # but we can verify the structure is maintained

if __name__ == '__main__':
    unittest.main()