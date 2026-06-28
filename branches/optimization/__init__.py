"""
Optimization branch for the inventory optimization system.
Implements inventory optimization models and techniques as part of the Optimization branch.
"""
from .processor import OptimizationProcessor, create_optimization_processor
from .eoq_models import EOQModel, EOQWithQuantityDiscounts, EOQWithPlannedShortages
from .safety_stock_models import (
    SafetyStockModelNormal, SafetyStockModelPoisson, SafetyStockModelEmpirical,
    SafetyStockModelStatDemand, SafetyStockModelStatLeadTime,
    FixedSafetyStockModel
)
from .reorder_point_models import (
    ReorderPointModelBasic, ReorderPointModelDemandVar,
    ReorderPointModelLeadTimeVar, ReorderPointModelCombinedVar
)
from .lot_sizing_models import POQModel, EPQModel, WagnerWhitinModel
from .service_level_models import (
    CycleServiceLevelModel, FillRateModel, StockoutProbabilityModel
)
from .constrained_models import (
    BudgetConstrainedModel, StorageConstrainedModel, ServiceLevelConstrainedModel
)

__all__ = [
    # Main processor
    'OptimizationProcessor',
    'create_optimization_processor',

    # EOQ Models
    'EOQModel',
    'EOQWithQuantityDiscounts',
    'EOQWithPlannedShortages',

    # Safety Stock Models
    'SafetyStockModelNormal',
    'SafetyStockModelPoisson',
    'SafetyStockModelEmpirical',
    'SafetyStockModelStatDemand',
    'SafetyStockModelStatLeadTime',
    'FixedSafetyStockModel',

    # Reorder Point Models
    'ReorderPointModelBasic',
    'ReorderPointModelDemandVar',
    'ReorderPointModelLeadTimeVar',
    'ReorderPointModelCombinedVar',

    # Lot Sizing Models
    'POQModel',
    'EPQModel',
    'WagnerWhitinModel',

    # Service Level Models
    'CycleServiceLevelModel',
    'FillRateModel',
    'StockoutProbabilityModel',

    # Constrained Models
    'BudgetConstrainedModel',
    'StorageConstrainedModel',
    'ServiceLevelConstrainedModel'
]