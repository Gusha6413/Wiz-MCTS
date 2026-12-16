from typing import TYPE_CHECKING
if TYPE_CHECKING:
   from BattleState import BattleState
from math import exp, log

class ValueFunctions():
    @staticmethod
    def helper_sigmoid(val: float) -> float:
        return 1 / (1 + exp(-val))

    @staticmethod
    def helper_iSigmoid(val: float) -> float:
        if not (0 < val < 1):
            raise ValueError("Inverse sigmoid requires 0 < x < 1")
        return log(val / (1 - val))
    
    @staticmethod
    def healthSum(state: BattleState, *args):
        playerHealthScaled = state.player.health / state.player.maxHealth
        enemyHealthSumScaled = state.enemyHealthSum / state.enemyMaxHealthSum
        return (
            (playerHealthScaled - enemyHealthSumScaled + 1) / 2
        )

    @staticmethod
    def healthSumPreferLowRound(state: BattleState, roundCap: int, roundWeight: int = 1):
        playerHealthScaled = state.player.health / state.player.maxHealth
        enemyHealthSumScaled = state.enemyHealthSum / state.enemyMaxHealthSum
        roundScaled = (state.round / roundCap) * roundWeight
        return ValueFunctions.helper_sigmoid(
            playerHealthScaled - enemyHealthSumScaled - roundScaled
        )

    @staticmethod
    def rawHealthSum(state: BattleState):
        return ValueFunctions.helper_sigmoid(
            state.player.health - state.enemyHealthSum
        )

    @staticmethod
    def manualHeuristicValues(state: BattleState, roundCap: int):
        normalizedPlayerHealth = state.player.health / state.player.maxHealth
        normalizedEnemyHealthSum = state.enemyHealthSum / state.enemyMaxHealthSum
        normalizedPipCount = min(state.player.totalPips, 14) / 14
        healthScore = normalizedPlayerHealth - normalizedEnemyHealthSum
        normalizedRoundCount = state.round / roundCap
        weightTuples = (
            (healthScore, 0.7),
            (normalizedPipCount, 0.2),
            (normalizedRoundCount, -0.1)
        )
        return ValueFunctions.helper_sigmoid(
            sum([node * weight for node, weight in weightTuples])
        )

    @staticmethod
    def strictWinLoss(state: BattleState, roundCap, *args):
        if state.round == roundCap:
            return 0.5
        return 1 if (state.enemyHealthSum <= 0 and state.player.health > 0) else 0

    @staticmethod
    def softWinLoss(state: BattleState, roundCap, *args):
        if state.round == roundCap:
            return 0.5
        normalizedPlayerHealth = state.player.health / state.player.maxHealth
        normalizedEnemyHealthSum = state.enemyHealthSum / state.enemyMaxHealthSum
        return 1 if normalizedEnemyHealthSum < normalizedPlayerHealth else 0

    @staticmethod
    def default(state: BattleState, roundCap, *args):
        if state.player.health <= 0:    return ValueFunctions.helper_sigmoid(-10)
        bladeWeight = 0.5
        enemyHealthWeight = -2
        playerHealthWeight = 0
        
        baseLine = 0 if state.ranOutOfCards else ((roundCap - state.round + 1) / roundCap)
        bladeScore = 0
        for school, bladeList in state.player.appliedBlades.items():
            bladeScore += sum((blade.modifier - 1) for blade in bladeList)
        bladeScore *= bladeWeight
        enemyHealthScore = (state.enemyHealthSum / state.enemyMaxHealthSum) * enemyHealthWeight
        playerHealthScore = (state.player.health / state.player.maxHealth) * playerHealthWeight
        score = baseLine + enemyHealthScore + playerHealthScore
        return ValueFunctions.helper_sigmoid(score)