"""
Ordering policies engine for the inventory optimization system.
Implements policy selection and execution logic as part of the Execution branch.
"""
import logging
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass
from enum import Enum

from inventory_models import InventoryItem, ItemClassification, XYZClassification, FSNClassification
from .procurement_strategies import ProcurementStrategy, FixedOrderQuantityPolicy, FixedOrderPeriodPolicy, MinMaxPolicy, StrategyType


class PolicySelectionCriteria(Enum):
    """Criteria for selecting ordering policies."""
    ABC_BASED = "abc_based"
    XYZ_BASED = "xyz_based"
    FSN_BASED = "fsn_based"
    HYBRID = "hybrid"
    CUSTOM = "custom"


@dataclass
class PolicyDecision:
    """Result of policy selection process."""
    selected_strategy: ProcurementStrategy
    strategy_type: StrategyType
    selection_criteria: PolicySelectionCriteria
    confidence: float  # 0.0 to 1.0
    reasoning: List[str] = None

    def __post_init__(self):
        if self.reasoning is None:
            self.reasoning = []


class OrderingPolicyEngine:
    """Engine for selecting and applying ordering policies based on item characteristics."""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
        # Initialize default strategies
        self.strategies = {
            StrategyType.FIXED_ORDER_QUANTITY: FixedOrderQuantityPolicy(),
            StrategyType.FIXED_ORDER_PERIOD: FixedOrderPeriodPolicy(),
            StrategyType.MIN_MAX: MinMaxPolicy()
        }
        self.logger.info("OrderingPolicyEngine initialized")

    def select_policy(self, item: InventoryItem,
                     abc_class: Optional[ItemClassification] = None,
                     xyz_class: Optional[XYZClassification] = None,
                     fsn_class: Optional[FSNClassification] = None,
                     criteria: PolicySelectionCriteria = PolicySelectionCriteria.HYBRID) -> PolicyDecision:
        """
        Select an ordering policy based on item classification and characteristics.

        Args:
            item: Inventory item
            abc_class: ABC classification (optional)
            xyz_class: XYZ classification (optional)
            fsn_class: FSN classification (optional)
            criteria: Selection criteria to use

        Returns:
            PolicyDecision with selected strategy and reasoning
        """
        self.logger.debug(f"Selecting policy for item {item.item_id}")

        reasoning = []
        scores = {}

        if criteria == PolicySelectionCriteria.ABC_BASED or criteria == PolicySelectionCriteria.HYBRID:
            abc_score, abc_reason = self._score_by_abc(item, abc_class)
            scores[PolicySelectionCriteria.ABC_BASED] = abc_score
            reasoning.extend(abc_reason)

        if criteria == PolicySelectionCriteria.XYZ_BASED or criteria == PolicySelectionCriteria.HYBRID:
            xyz_score, xyz_reason = self._score_by_xyz(item, xyz_class)
            scores[PolicySelectionCriteria.XYZ_BASED] = xyz_score
            reasoning.extend(xyz_reason)

        if criteria == PolicySelectionCriteria.FSN_BASED or criteria == PolicySelectionCriteria.HYBRID:
            fsn_score, fsn_reason = self._score_by_fsn(item, fsn_class)
            scores[PolicySelectionCriteria.FSN_BASED] = fsn_score
            reasoning.extend(fsn_reason)

        # Determine final strategy based on scores
        if criteria == PolicySelectionCriteria.ABC_BASED:
            final_strategy_type = self._abc_to_strategy(abc_class)
            confidence = abc_score if abc_class else 0.5
        elif criteria == PolicySelectionCriteria.XYZ_BASED:
            final_strategy_type = self._xyz_to_strategy(xyz_class)
            confidence = xyz_score if xyz_class else 0.5
        elif criteria == PolicySelectionCriteria.FSN_BASED:
            final_strategy_type = self._fsn_to_strategy(fsn_class)
            confidence = fsn_score if fsn_class else 0.5
        else:  # HYBRID or CUSTOM
            # Combine scores - weighted average
            weights = {
                PolicySelectionCriteria.ABC_BASED: 0.4,
                PolicySelectionCriteria.XYZ_BASED: 0.3,
                PolicySelectionCriteria.FSN_BASED: 0.3
            }
            total_score = 0.0
            total_weight = 0.0
            for crit, score in scores.items():
                weight = weights.get(crit, 0.0)
                total_score += weight * score
                total_weight += weight

            confidence = total_score / total_weight if total_weight > 0 else 0.5

            # Determine strategy from combined reasoning
            final_strategy_type = self._determine_hybrid_strategy(
                abc_class, xyz_class, fsn_class, scores
            )

        # Get the selected strategy
        selected_strategy = self.strategies.get(final_strategy_type, self.strategies[StrategyType.FIXED_ORDER_QUANTITY])

        decision = PolicyDecision(
            selected_strategy=selected_strategy,
            strategy_type=final_strategy_type,
            selection_criteria=criteria,
            confidence=confidence,
            reasoning=reasoning
        )

        self.logger.debug(f"Selected {final_strategy_type.value} policy with confidence {confidence:.2f}")
        return decision

    def _score_by_abc(self, item: InventoryItem, abc_class: Optional[ItemClassification]) -> Tuple[float, List[str]]:
        """Score policies based on ABC classification."""
        reasoning = []
        if not abc_class:
            return 0.5, ["No ABC classification available"]

        score = 0.5  # default
        if abc_class == ItemClassification.A:
            # A items: high value, consider both Q and P policies
            # Prefer P policy for better control of high-value items
            score = 0.7  # P policy preference
            reasoning.append("A item: preferring fixed-order period for better control")
        elif abc_class == ItemClassification.B:
            # B items: medium value, flexible
            score = 0.5
            reasoning.append("B item: using default Q policy")
        else:  # C items
            # C items: low value, prefer simple Q policy
            score = 0.6  # Q policy preference
            reasoning.append("C item: preferring fixed-order quantity for simplicity")

        return score, reasoning

    def _score_by_xyz(self, item: InventoryItem, xyz_class: Optional[XYZClassification]) -> Tuple[float, List[str]]:
        """Score policies based on XYZ classification."""
        reasoning = []
        if not xyz_class:
            return 0.5, ["No XYZ classification available"]

        score = 0.5
        if xyz_class == XYZClassification.X:
            # X items: steady demand, Q policy works well
            score = 0.6
            reasoning.append("X item: steady demand favors fixed-order quantity")
        elif xyz_class == XYZClassification.Y:
            # Y items: some variability, consider safety stock
            score = 0.5
            reasoning.append("Y item: moderate variability, standard Q policy")
        else:  # Z items
            # Z items: irregular demand, (s,S) policy may be better
            score = 0.7
            reasoning.append("Z item: irregular demand favors min-max (s,S) policy")

        return score, reasoning

    def _score_by_fsn(self, item: InventoryItem, fsn_class: Optional[FSNClassification]) -> Tuple[float, List[str]]:
        """Score policies based on FSN classification."""
        reasoning = []
        if not fsn_class:
            return 0.5, ["No FSN classification available"]

        score = 0.5
        if fsn_class == FSNClassification.F:
            # F items: fast moving, Q policy for efficiency
            score = 0.6
            reasoning.append("F item: fast moving favors fixed-order quantity")
        elif fsn_class == FSNClassification.S:
            # S items: slow moving, P policy to reduce review frequency
            score = 0.7
            reasoning.append("S item: slow moving favors fixed-order period")
        else:  # N items
            # N items: normal moving, standard Q policy
            score = 0.5
            reasoning.append("N item: normal moving, standard Q policy")

        return score, reasoning

    def _abc_to_strategy(self, abc_class: Optional[ItemClassification]) -> StrategyType:
        """Convert ABC classification to strategy type."""
        if not abc_class:
            return StrategyType.FIXED_ORDER_QUANTITY
        if abc_class == ItemClassification.A:
            return StrategyType.FIXED_ORDER_PERIOD
        else:
            return StrategyType.FIXED_ORDER_QUANTITY

    def _xyz_to_strategy(self, xyz_class: Optional[XYZClassification]) -> StrategyType:
        """Convert XYZ classification to strategy type."""
        if not xyz_class:
            return StrategyType.FIXED_ORDER_QUANTITY
        if xyz_class == XYZClassification.Z:
            return StrategyType.MIN_MAX
        else:
            return StrategyType.FIXED_ORDER_QUANTITY

    def _fsn_to_strategy(self, fsn_class: Optional[FSNClassification]) -> StrategyType:
        """Convert FSN classification to strategy type."""
        if not fsn_class:
            return StrategyType.FIXED_ORDER_QUANTITY
        if fsn_class == FSNClassification.S:
            return StrategyType.FIXED_ORDER_PERIOD
        else:
            return StrategyType.FIXED_ORDER_QUANTITY

    def _determine_hybrid_strategy(self, abc_class: Optional[ItemClassification],
                                 xyz_class: Optional[XYZClassification],
                                 fsn_class: Optional[FSNClassification],
                                 scores: Dict[Any, float]) -> StrategyType:
        """Determine strategy from hybrid scoring."""
        # Count votes for each strategy type
        votes = {
            StrategyType.FIXED_ORDER_QUANTITY: 0,
            StrategyType.FIXED_ORDER_PERIOD: 0,
            StrategyType.MIN_MAX: 0
        }

        # ABC voting
        if abc_class:
            if abc_class == ItemClassification.A:
                votes[StrategyType.FIXED_ORDER_PERIOD] += 1
            else:
                votes[StrategyType.FIXED_ORDER_QUANTITY] += 1

        # XYZ voting
        if xyz_class:
            if xyz_class == XYZClassification.Z:
                votes[StrategyType.MIN_MAX] += 1
            else:
                votes[StrategyType.FIXED_ORDER_QUANTITY] += 1

        # FSN voting
        if fsn_class:
            if fsn_class == FSNClassification.S:
                votes[StrategyType.FIXED_ORDER_PERIOD] += 1
            else:
                votes[StrategyType.FIXED_ORDER_QUANTITY] += 1

        # Determine winner
        max_votes = max(votes.values())
        winners = [st for st, vote in votes.items() if vote == max_votes]

        # If tie, prefer Q policy as default
        if StrategyType.FIXED_ORDER_QUANTITY in winners:
            return StrategyType.FIXED_ORDER_QUANTITY
        elif StrategyType.FIXED_ORDER_PERIOD in winners:
            return StrategyType.FIXED_ORDER_PERIOD
        else:
            return StrategyType.MIN_MAX

    def get_available_strategies(self) -> List[StrategyType]:
        """Get list of available strategies."""
        return list(self.strategies.keys())

    def add_strategy(self, strategy_type: StrategyType, strategy: ProcurementStrategy) -> None:
        """Add a custom strategy."""
        self.strategies[strategy_type] = strategy
        self.logger.info(f"Added strategy {strategy_type.value}")


def create_ordering_policy_engine() -> OrderingPolicyEngine:
    """Factory function to create an OrderingPolicyEngine instance."""
    return OrderingPolicyEngine()