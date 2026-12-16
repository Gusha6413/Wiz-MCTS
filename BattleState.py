from BattleObjects import *
from ValueFunctions import ValueFunctions
from copy import copy

class BattleState():
    def __init__(self, player: Player, enemies: list[Enemy], round: int, firstCastTeam: int, evaluationFunc: ValueFunctions = ValueFunctions.default):
        self.player = player
        self.enemies = enemies #Index is sc number
        self.round = round
        self.firstCastTeam = firstCastTeam
        self.ranOutOfCards = False
        self.calculateValue = evaluationFunc

    @property
    def enemyHealthSum(self):
        return sum([enemy.health for enemy in self.enemies])
    
    @property
    def enemyMaxHealthSum(self):
        return sum([enemy.maxHealth for enemy in self.enemies])

    def getBattleOver(self) -> bool: #Returns if either team health sum is 0 or less
        return (self.enemyHealthSum <= 0) or (self.player.health <= 0)

    @staticmethod
    def _cloneParticipant(participant):
        """Copy mutable battle data while sharing unchanged spell objects."""
        cloned = copy(participant)
        cloned.availableSpells = list(participant.availableSpells)
        cloned.sDamage = participant.sDamage.copy()
        cloned.sResist = participant.sResist.copy()
        cloned.appliedBlades = {
            school: list(blades)
            for school, blades in participant.appliedBlades.items()
        }
        cloned.appliedTraps = {
            school: list(traps)
            for school, traps in participant.appliedTraps.items()
        }

        return cloned

    def clone(self):
        cloned = copy(self)
        cloned.player = self._cloneParticipant(self.player)
        cloned.enemies = [self._cloneParticipant(enemy) for enemy in self.enemies]

        return cloned