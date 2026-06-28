"""
Supplier management for the inventory optimization system.
Implements supplier selection, performance tracking, and management as part of the Execution branch.
"""
import logging
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass, field
from enum import Enum
import math

from inventory_models import InventoryItem


class SupplierPerformanceMetric(Enum):
    """Supplier performance metrics."""
    ON_TIME_DELIVERY = "on_time_delivery"
    QUALITY = "quality"
    LEAD_TIME_CONSISTENCY = "lead_time_consistency"
    PRICE_COMPETITIVENESS = "price_competitiveness"


@dataclass
class SupplierPerformance:
    """Supplier performance metrics."""
    supplier_id: str
    on_time_delivery_rate: float = 1.0  # percentage as decimal (0-1)
    quality_rate: float = 1.0  # percentage of good units
    lead_time_variance: float = 0.0  # variance in lead time (days^2)
    avg_lead_time: float = 0.0  # average lead time in days
    price_rating: float = 1.0  # relative price score (1.0 = baseline, lower is better)
    overall_score: float = field(init=False)

    def __post_init__(self):
        """Calculate overall performance score."""
        # Weighted average of metrics (higher is better)
        # Price: invert and normalize so lower price gives higher score
        price_score = 2.0 - self.price_rating if self.price_rating <= 2.0 else 0.0
        price_score = max(0.0, min(1.0, price_score))

        self.overall_score = (
            0.4 * self.on_time_delivery_rate +
            0.3 * self.quality_rate +
            0.2 * (1.0 - min(self.lead_time_variance / 100.0, 1.0))  # normalize variance
            + 0.1 * price_score
        )
        self.overall_score = max(0.0, min(1.0, self.overall_score))


@dataclass
class Supplier:
    """Supplier information."""
    supplier_id: str
    name: str
    contact_info: Dict[str, str] = field(default_factory=dict)
    categories: List[str] = field(default_factory=list)  # e.g., ['electronics', 'hardware']
    performance: SupplierPerformance = field(default_factory=SupplierPerformance)
    is_active: bool = True
    lead_time: float = 0.0  # nominal lead time in days
    lead_time_std: float = 0.0  # standard deviation of lead time
    min_order_qty: float = 0.0
    max_order_qty: float = float('inf')
    price_per_unit: float = 0.0  # price per unit (may vary with quantity)


class SupplierManager:
    """Manages supplier selection and performance."""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
        self.suppliers: Dict[str, Supplier] = {}
        self._initialize_default_suppliers()

    def _initialize_default_suppliers(self):
        """Initialize with some default suppliers for demonstration."""
        # Create a few default suppliers
        default_suppliers = [
            Supplier(
                supplier_id="SUP-001",
                name="Primary Supplier",
                performance=SupplierPerformance(
                    supplier_id="SUP-001",
                    on_time_delivery_rate=0.95,
                    quality_rate=0.98,
                    lead_time_variance=4.0,
                    avg_lead_time=5.0,
                    price_rating=1.0
                ),
                lead_time=5.0,
                lead_time_std=2.0,
                price_per_unit=10.0
            ),
            Supplier(
                supplier_id="SUP-002",
                name="Secondary Supplier",
                performance=SupplierPerformance(
                    supplier_id="SUP-002",
                    on_time_delivery_rate=0.85,
                    quality_rate=0.95,
                    lead_time_variance=16.0,
                    avg_lead_time=7.0,
                    price_rating=0.9  # cheaper but less reliable
                ),
                lead_time=7.0,
                lead_time_std=4.0,
                price_per_unit=9.0
            ),
            Supplier(
                supplier_id="SUP-003",
                name="Premium Supplier",
                performance=SupplierPerformance(
                    supplier_id="SUP-003",
                    on_time_delivery_rate=0.99,
                    quality_rate=0.99,
                    lead_time_variance=1.0,
                    avg_lead_time=3.0,
                    price_rating=1.5  # more expensive but reliable
                ),
                lead_time=3.0,
                lead_time_std=1.0,
                price_per_unit=15.0
            )
        ]

        for supplier in default_suppliers:
            self.suppliers[supplier.supplier_id] = supplier

    def add_supplier(self, supplier: Supplier) -> None:
        """Add a supplier to the manager."""
        self.suppliers[supplier.supplier_id] = supplier
        self.logger.info(f"Added supplier {supplier.supplier_id}")

    def remove_supplier(self, supplier_id: str) -> bool:
        """Remove a supplier from the manager."""
        if supplier_id in self.suppliers:
            del self.suppliers[supplier_id]
            self.logger.info(f"Removed supplier {supplier_id}")
            return True
        return False

    def select_supplier(self, item: InventoryItem,
                       abc_class: Optional[Any] = None,
                       xyz_class: Optional[Any] = None,
                       fsn_class: Optional[Any] = None) -> Optional[Supplier]:
        """
        Select the best supplier for an item based on item characteristics and supplier performance.

        Args:
            item: Inventory item
            abc_class: ABC classification (optional)
            xyz_class: XYZ classification (optional)
            fsn_class: FSN classification (optional)

        Returns:
            Selected Supplier or None if no suitable supplier
        """
        if not self.suppliers:
            self.logger.warning("No suppliers available")
            return None

        # Filter active suppliers
        active_suppliers = [s for s in self.suppliers.values() if s.is_active]
        if not active_suppliers:
            self.logger.warning("No active suppliers available")
            return None

        # Score each supplier based on item and supplier characteristics
        scored_suppliers = []
        for supplier in active_suppliers:
            score = self._score_supplier_for_item(supplier, item, abc_class, xyz_class, fsn_class)
            scored_suppliers.append((score, supplier))

        # Sort by score descending (higher is better)
        scored_suppliers.sort(key=lambda x: x[0], reverse=True)

        best_score, best_supplier = scored_suppliers[0]
        self.logger.debug(f"Selected supplier {best_supplier.supplier_id} with score {best_score:.3f}")

        return best_supplier

    def _score_supplier_for_item(self, supplier: Supplier, item: InventoryItem,
                               abc_class: Optional[Any],
                               xyz_class: Optional[Any],
                               fsn_class: Optional[Any]) -> float:
        """
        Score a supplier for a specific item.
        Higher score is better.
        """
        score = supplier.performance.overall_score

        # Adjust based on item classification
        if abc_class:
            # A items: prefer reliable suppliers (high on-time delivery)
            if abc_class == "A" or (hasattr(abc_class, 'value') and abc_class.value == "A"):
                score *= (0.5 + 0.5 * supplier.performance.on_time_delivery_rate)
            # C items: can tolerate less reliable suppliers for cost savings
            elif abc_class == "C" or (hasattr(abc_class, 'value') and abc_class.value == "C"):
                # Favor lower price
                price_score = 2.0 - supplier.performance.price_rating if supplier.performance.price_rating <= 2.0 else 0.0
                price_score = max(0.0, min(1.0, price_score))
                score = 0.5 * score + 0.5 * price_score

        if xyz_class:
            # Z items (irregular demand): prefer consistent lead time
            if xyz_class == "Z" or (hasattr(xyz_class, 'value') and xyz_class.value == "Z"):
                # Penalize high lead time variance
                variance_penalty = min(supplier.performance.lead_time_variance / 50.0, 1.0)
                score *= (1.0 - 0.3 * variance_penalty)

        if fsn_class:
            # S items (slow moving): may prefer lower cost even if slower
            if fsn_class == "S" or (hasattr(fsn_class, 'value') and fsn_class.value == "S"):
                # Favor lower price
                price_score = 2.0 - supplier.performance.price_rating if supplier.performance.price_rating <= 2.0 else 0.0
                price_score = max(0.0, min(1.0, price_score))
                score = 0.7 * score + 0.3 * price_score
            # F items (fast moving): prefer reliability and speed
            elif fsn_class == "F" or (hasattr(fsn_class, 'value') and fsn_class.value == "F"):
                score *= (0.5 + 0.5 * supplier.performance.on_time_delivery_rate)
                # Favor lower lead time
                if supplier.lead_time > 0:
                    max_lead_time = 30.0  # assume 30 days max reasonable
                    lead_time_score = max(0.0, 1.0 - (supplier.lead_time / max_lead_time))
                    score = 0.7 * score + 0.3 * lead_time_score

        # Consider lead time compatibility with item requirements
        if item.lead_time > 0:
            # Prefer suppliers with lead time close to item's expected lead time
            lead_time_diff = abs(supplier.lead_time - item.lead_time)
            max_diff = item.lead_time * 2.0  # allow up to 100% deviation
            lead_time_score = max(0.0, 1.0 - (lead_time_diff / max_diff))
            score = 0.7 * score + 0.3 * lead_time_score

        # Consider order quantity constraints
        annual_demand = item.annual_demand
        if supplier.min_order_qty > annual_demand:
            # Supplier minimum is higher than annual demand - not suitable
            score *= 0.5
        elif supplier.max_order_qty < annual_demand / 12:  # monthly order
            # Supplier maximum too low for regular replenishment
            score *= 0.7

        return max(0.0, min(1.0, score))

    def get_supplier_performance(self, supplier_id: str) -> Optional[SupplierPerformance]:
        """Get performance metrics for a supplier."""
        supplier = self.suppliers.get(supplier_id)
        return supplier.performance if supplier else None

    def update_supplier_performance(self, supplier_id: str,
                                  on_time_delivery_rate: Optional[float] = None,
                                  quality_rate: Optional[float] = None,
                                  lead_time_variance: Optional[float] = None,
                                  avg_lead_time: Optional[float] = None,
                                  price_rating: Optional[float] = None) -> bool:
        """Update performance metrics for a supplier."""
        supplier = self.suppliers.get(supplier_id)
        if not supplier:
            return False

        if on_time_delivery_rate is not None:
            supplier.performance.on_time_delivery_rate = max(0.0, min(1.0, on_time_delivery_rate))
        if quality_rate is not None:
            supplier.performance.quality_rate = max(0.0, min(1.0, quality_rate))
        if lead_time_variance is not None:
            supplier.performance.lead_time_variance = max(0.0, lead_time_variance)
        if avg_lead_time is not None:
            supplier.performance.avg_lead_time = max(0.0, avg_lead_time)
        if price_rating is not None:
            supplier.performance.price_rating = max(0.0, price_rating)

        # Recalculate overall score
        supplier.performance.__post_init__()
        return True