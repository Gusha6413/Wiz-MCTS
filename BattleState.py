from re import Match
from LogParser import LogParser
from typing import Optional, List
from BattleObjects import *
from math import exp, log
    

class EvaluationFunctions():
    @staticmethod
    def helper_sigmoid(val: float) -> float:
        return 1 / (1 + exp(-val))

    @staticmethod
    def helper_iSigmoid(val: float) -> float:
        if not (0 < val < 1):
            raise ValueError("Inverse sigmoid requires 0 < x < 1")
        return log(val / (1 - val))
    
    @staticmethod
    def healthSum(state: BattleState):
        playerHealthScaled = state.player.health / state.player.maxHealth
        enemyHealthSumScaled = state.enemyHealthSum / state.enemyMaxHealthSum
        return EvaluationFunctions.helper_sigmoid(
            playerHealthScaled - enemyHealthSumScaled
        )

    @staticmethod
    def healthSumPreferLowRound(state: BattleState, roundCap: int, roundWeight: int = 1):
        playerHealthScaled = state.player.health / state.player.maxHealth
        enemyHealthSumScaled = state.enemyHealthSum / state.enemyMaxHealthSum
        roundScaled = (state.round / roundCap) * roundWeight
        return EvaluationFunctions.helper_sigmoid(
            playerHealthScaled - enemyHealthSumScaled - roundScaled
        )

class BattleState():
    def __init__(self, player: Player, enemies: List[Enemy], round: int, firstCastTeam: int):
        self.player = player
        self.enemies = enemies #Index is sc number
        self.round = round
        self.firstCastTeam = firstCastTeam
        self.calculateValue = EvaluationFunctions.healthSumPreferLowRound

    @property
    def enemyHealthSum(self):
        return sum([enemy.health for enemy in self.enemies])
    
    @property
    def enemyMaxHealthSum(self):
        return sum([enemy.maxHealth for enemy in self.enemies])

    def getBattleOver(self) -> bool: #Returns if either team health sum is 0 or less
        return (self.enemyHealthSum <= 0) or (self.player.health <= 0)