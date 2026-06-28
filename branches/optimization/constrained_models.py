"""
Constrained Optimization Models for the inventory optimization system.
Implements constrained optimization methods as part of the Optimization branch.
"""
import logging
import math
from typing import Dict, Any, List, Optional, Tuple, Union
from dataclasses import dataclass

from inventory_models import InventoryItem
from .eoq_models import EOQModel
from .safety_stock_models import SafetyStockModelNormal
from .service_level_models import CycleServiceLevelModel


@dataclass
class ConstrainedOptimizationResult:
    """Result of constrained optimization calculation."""
    order_quantity: float
    total_annual_cost: float
    constraint_satisfied: bool
    constraint_value: float
    constraint_type: str
    lagrange_multiplier: Optional[float] = None
    method_used: str = ""


class BudgetConstrainedModel:
    """Budget Constrained Optimization Model"""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def optimize_order_quantity_budget(
        self,
        item: InventoryItem,
        max_budget: float
    ) -> Dict[str, Any]:
        """
        Optimize order quantity subject to budget constraint

        Maximizes service level or minimizes cost subject to:
        Annual Purchase Cost <= max_budget

        Annual Purchase Cost = D * C
        where D = annual demand, C = unit cost
        """
        annual_purchase_cost = item.annual_demand * item.unit_cost

        if annual_purchase_cost <= max_budget:
            # Budget constraint not binding, use EOQ
            eoq_model = EOQModel()
            eoq = eoq_model.calculate_eoq(item)
            total_cost = eoq_model.calculate_total_annual_cost(item, eoq)

            return {
                'order_quantity': eoq,
                'total_annual_cost': total_cost,
                'constraint_satisfied': True,
                'constraint_value': annual_purchase_cost,
                'constraint_type': 'budget',
                'lagrange_multiplier': 0.0,
                'method_used': 'EOQ (budget not binding)'
            }
        else:
            # Budget constraint binding, maximize quantity within budget
            max_quantity = max_budget / item.unit_cost

            # For simplicity, we use the maximum affordable quantity
            # In practice, might want to consider trade-offs with ordering/holding costs
            eoq_model = EOQModel()
            total_cost = eoq_model.calculate_total_annual_cost(item, max_quantity)

            return {
                'order_quantity': max_quantity,
                'total_annual_cost': total_cost,
                'constraint_satisfied': True,
                'constraint_value': max_budget,
                'constraint_type': 'budget',
                'lagrange_multiplier': self._calculate_lagrange_budget(item, max_budget),
                'method_used': 'Budget Constrained Maximum'
            }

    def _calculate_lagrange_budget(self, item: InventoryItem, max_budget: float) -> float:
        """Calculate Lagrange multiplier for budget constraint (simplified)."""
        # Simplified calculation - in practice would derive from KKT conditions
        eoq_model = EOQModel()
        eoq = eoq_model.calculate_eoq(item)
        unconstrained_cost = eoq_model.calculate_total_annual_cost(item, eoq)

        if unconstrained_cost > 0:
            return (item.annual_demand * item.unit_cost - max_budget) / unconstrained_cost
        return 0.0


class StorageConstrainedModel:
    """Storage Constrained Optimization Model"""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def optimize_order_quantity_storage(
        self,
        item: InventoryItem,
        max_storage: float
    ) -> Dict[str, Any]:
        """
        Optimize order quantity subject to storage constraint

        Constrains maximum inventory level:
        Max Inventory = Q * (1 - d/p) for EPQ, or Q/2 for EOQ <= max_storage
        """
        # For EOQ model, max inventory = Q/2
        max_qty_by_storage = 2 * max_storage

        eoq_model = EOQModel()
        eoq = eoq_model.calculate_eoq(item)

        if eoq <= max_qty_by_storage:
            # Storage constraint not binding
            total_cost = eoq_model.calculate_total_annual_cost(item, eoq)

            return {
                'order_quantity': eoq,
                'total_annual_cost': total_cost,
                'constraint_satisfied': True,
                'constraint_value': eoq / 2,  # Average inventory
                'constraint_type': 'storage',
                'lagrange_multiplier': 0.0,
                'method_used': 'EOQ (storage not binding)'
            }
        else:
            # Storage constraint binding
            constrained_qty = max_qty_by_storage
            total_cost = eoq_model.calculate_total_annual_cost(item, constrained_qty)

            return {
                'order_quantity': constrained_qty,
                'total_annual_cost': total_cost,
                'constraint_satisfied': True,
                'constraint_value': constrained_qty / 2,  # Average inventory
                'constraint_type': 'storage',
                'lagrange_multiplier': self._calculate_lagrange_storage(item, max_storage),
                'method_used': 'Storage Constrained'
            }

    def _calculate_lagrange_storage(self, item: InventoryItem, max_storage: float) -> float:
        """Calculate Lagrange multiplier for storage constraint (simplified)."""
        eoq_model = EOQModel()
        eoq = eoq_model.calculate_eoq(item)

        if eoq > 0:
            return max(0, (eoq - 2 * max_storage) / eoq)
        return 0.0


class ServiceLevelConstrainedModel:
    """Service Level Constrained Optimization Model"""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def optimize_safety_stock_service_level(
        self,
        item: InventoryItem,
        min_service_level: float
    ) -> Dict[str, Any]:
        """
        Optimize safety stock to achieve minimum service level

        Finds minimum safety stock that satisfies service level constraint
        """
        safety_model = SafetyStockModelNormal()

        # Calculate required safety stock for target service level
        required_ss = safety_model.calculate_safety_stock_service_level(item, min_service_level)

        # Calculate resulting costs
        eoq_model = EOQModel()
        eoq = eoq_model.calculate_eoq(item)
        holding_cost = (required_ss / 2 + eoq / 2) * item.annual_holding_cost
        ordering_cost = (item.annual_demand / eoq) * item.ordering_cost
        purchase_cost = item.annual_demand * item.unit_cost
        total_cost = purchase_cost + ordering_cost + holding_cost

        # Verify service level achieved
        csl_model = CycleServiceLevelModel()
        achieved_csl = csl_model.calculate_cycle_service_level(item, required_ss)

        return {
            'safety_stock': required_ss,
            'service_level': min_service_level,
            'achieved_service_level': achieved_csl,
            'order_quantity': eoq,
            'total_annual_cost': total_cost,
            'constraint_satisfied': achieved_csl >= min_service_level,
            'constraint_value': achieved_csl,
            'constraint_type': 'service_level',
            'lagrange_multiplier': self._calculate_lagrange_service_level(item, min_service_level),
            'method_used': 'Service Level Constrained Optimization'
        }

    def _calculate_lagrange_service_level(self, item: InventoryItem, target_sl: float) -> float:
        """Calculate Lagrange multiplier for service level constraint (simplified)."""
        # Simplified - in practice would involve derivative of cost function
        safety_model = SafetyStockModelNormal()
        ss_95 = safety_model.calculate_safety_stock_service_level(item, 0.95)
        ss_90 = safety_model.calculate_safety_stock_service_level(item, 0.90)

        if ss_95 != ss_90:
            return (target_sl - 0.90) * (ss_95 - ss_90) / (0.95 - 0.90)
        return 0.0


def create_budget_constrained_model() -> BudgetConstrainedModel:
    """Factory function to create a BudgetConstrainedModel instance."""
    return BudgetConstrainedModel()


def create_storage_constrained_model() -> StorageConstrainedModel:
    """Factory function to create a StorageConstrainedModel instance."""
    return StorageConstrainedModel()


def create_service_level_constrained_model() -> ServiceLevelConstrainedModel:
    """Factory function to create a ServiceLevelConstrainedModel instance."""
    return ServiceLevelConstrainedModel()