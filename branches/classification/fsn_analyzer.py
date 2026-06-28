"""
FSN Analysis implementation for the inventory optimization system.
Provides movement-based classification functionality.
"""
import logging
import numpy as np
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta

from inventory_models import FSNClassification


@dataclass
class FSNAnalysisResult:
    """Result of FSN analysis."""
    item_id: str
    classification: FSNClassification
    movement_score: float
    total_quantity: float
    transaction_count: int
    days_analyzed: int
    turnover_rate: float


class FSNAnalyzer:
    """
    FSN Analysis calculator based on movement/consumption frequency.
    Classifies items based on their movement velocity.
    """

    def __init__(self, fast_threshold: float = 1000.0, slow_threshold: float = 100.0):
        """
        Initialize FSN Analyzer with customizable thresholds.

        Args:
            fast_threshold: Minimum movement score for F classification
            slow_threshold: Minimum movement score for S classification
        """
        self.logger = logging.getLogger(self.__class__.__name__)
        self.fast_threshold = fast_threshold
        self.slow_threshold = slow_threshold

    def classify_item(self, data: Dict[str, Any]) -> FSNClassification:
        """
        Classify item using FSN analysis based on movement frequency.

        Args:
            data: Inventory data dictionary containing transaction_history

        Returns:
            FSNClassification (F, S, or N)
        """
        if 'transaction_history' not in data or len(data['transaction_history']) == 0:
            # No transaction history = non-moving
            return FSNClassification.N

        transactions = data['transaction_history']

        # Calculate movement metrics
        total_quantity = sum(t.get('quantity', 0) for t in transactions)
        # Count only transactions with positive quantity (actual movements)
        movement_transactions = [t for t in transactions if t.get('quantity', 0) > 0]
        transaction_count = len(movement_transactions)

        # Avoid division by zero
        if transaction_count == 0:
            return FSNClassification.N

        # Average quantity per movement transaction
        avg_quantity_per_transaction = total_quantity / transaction_count if transaction_count > 0 else 0

        # Calculate time span of transactions
        days_analyzed = self._calculate_time_span(transactions)
        if days_analyzed == 0:
            days_analyzed = 365  # Default to 1 year if can't determine

        # Turnover rate (quantity per day)
        turnover_rate = total_quantity / days_analyzed if days_analyzed > 0 else 0

        # Movement score combines volume and frequency
        # Higher score = faster moving
        movement_score = avg_quantity_per_transaction * transaction_count

        # FSN thresholds
        # F: Fast moving (movement_score >= fast_threshold)
        # S: Slow moving (slow_threshold <= movement_score < fast_threshold)
        # N: Non-moving (movement_score < slow_threshold)

        if movement_score >= self.fast_threshold:
            return FSNClassification.F
        elif movement_score >= self.slow_threshold:
            return FSNClassification.S
        else:
            return FSNClassification.N

    def analyze_movement(self, data: Dict[str, Any]) -> FSNAnalysisResult:
        """
        Perform detailed FSN analysis on transaction data.

        Args:
            data: Inventory data dictionary containing transaction_history and item_id

        Returns:
            FSNAnalysisResult with detailed analysis
        """
        item_id = data.get('item_id', 'UNKNOWN')

        if 'transaction_history' not in data or len(data['transaction_history']) == 0:
            # Return default result for no transactions
            return FSNAnalysisResult(
                item_id=item_id,
                classification=FSNClassification.N,
                movement_score=0.0,
                total_quantity=0.0,
                transaction_count=0,
                days_analyzed=0,
                turnover_rate=0.0
            )

        transactions = data['transaction_history']

        # Calculate movement metrics
        total_quantity = sum(t.get('quantity', 0) for t in transactions)
        movement_transactions = [t for t in transactions if t.get('quantity', 0) > 0]
        transaction_count = len(movement_transactions)

        # Calculate time span
        days_analyzed = self._calculate_time_span(transactions)
        if days_analyzed == 0:
            days_analyzed = 365  # Default to 1 year

        # Average quantity per movement transaction
        avg_quantity_per_transaction = total_quantity / transaction_count if transaction_count > 0 else 0

        # Turnover rate (quantity per day)
        turnover_rate = total_quantity / days_analyzed if days_analyzed > 0 else 0

        # Movement score
        movement_score = avg_quantity_per_transaction * transaction_count

        # Classification
        classification = self.classify_item(data)

        return FSNAnalysisResult(
            item_id=item_id,
            classification=classification,
            movement_score=movement_score,
            total_quantity=total_quantity,
            transaction_count=transaction_count,
            days_analyzed=days_analyzed,
            turnover_rate=turnover_rate
        )

    def analyze_multiple_items(self, items_data: List[Dict[str, Any]]) -> Dict[str, FSNAnalysisResult]:
        """
        Perform FSN analysis on multiple items.

        Args:
            items_data: List of inventory data dictionaries

        Returns:
            Dictionary mapping item_id to FSNAnalysisResult
        """
        results = {}
        for data in items_data:
            result = self.analyze_movement(data)
            results[data.get('item_id', 'UNKNOWN')] = result
        return results

    def get_fsn_summary(self, items_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Get summary statistics of FSN analysis.

        Args:
            items_data: List of inventory data dictionaries

        Returns:
            Dictionary with FSN analysis summary
        """
        if not items_data:
            return {
                'total_items': 0,
                'classifications': {},
                'summary': {}
            }

        results = self.analyze_multiple_items(items_data)

        # Count classifications
        f_count = s_count = n_count = 0
        total_items = len(results)

        for result in results.values():
            if result.classification == FSNClassification.F:
                f_count += 1
            elif result.classification == FSNClassification.S:
                s_count += 1
            else:  # N
                n_count += 1

        summary = {
            'total_items': total_items,
            'F': {
                'count': f_count,
                'percentage': (f_count / total_items) * 100 if total_items > 0 else 0
            },
            'S': {
                'count': s_count,
                'percentage': (s_count / total_items) * 100 if total_items > 0 else 0
            },
            'N': {
                'count': n_count,
                'percentage': (n_count / total_items) * 100 if total_items > 0 else 0
            }
        }

        return {
            'total_items': total_items,
            'results': results,
            'summary': summary
        }

    def _calculate_time_span(self, transactions: List[Dict[str, Any]]) -> int:
        """
        Calculate the time span covered by transactions in days.

        Args:
            transactions: List of transaction dictionaries

        Returns:
            Number of days between earliest and latest transaction
        """
        if not transactions or len(transactions) < 2:
            return 0

        dates = []
        for t in transactions:
            # Try to extract date from transaction
            date_str = t.get('date') or t.get('transaction_date') or t.get('timestamp')
            if date_str:
                try:
                    # Handle various date formats
                    if isinstance(date_str, str):
                        # Try ISO format first
                        date_obj = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                    elif isinstance(date_str, (int, float)):
                        # Assume Unix timestamp
                        date_obj = datetime.fromtimestamp(date_str)
                    else:
                        continue
                    dates.append(date_obj)
                except (ValueError, TypeError):
                    continue

        if len(dates) < 2:
            return 0

        earliest = min(dates)
        latest = max(dates)
        span = (latest - earliest).days
        return max(span, 1)  # Ensure at least 1 day


def create_fsn_analyzer(fast_threshold: float = 1000.0, slow_threshold: float = 100.0) -> FSNAnalyzer:
    """Factory function to create an FSNAnalyzer instance."""
    return FSNAnalyzer(fast_threshold=fast_threshold, slow_threshold=slow_threshold)