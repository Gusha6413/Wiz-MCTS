from re import Match
from LogParser import LogParser
from typing import Optional, List
from enum import Enum


class Schools(Enum):
    FIRE = "Fire"
    ICE = "Ice"
    STORM = "Storm"
    MYTH = "Myth"
    LIFE = "Life"
    DEATH = "Death"
    BALANCE = "Balance"
    SHADOW = "Shadow"
    UNIVERSAL = "Universal" # Specifically for wards


class BattleParticipant():
    def __init__(self):
        self.name: str = ""
        self.id: int = 0
        self.maxHealth: int = 0
        self.health: int = 0
        self.normalPips: int = 0
        self.powerPips: int = 0
        self.subcircleNum: int = -1
        self.pPipChance = 0
        self.availableSpells: list[Spell] = []
        self.sDamage: dict[Schools, float] = {school.value: 1 for school in Schools} #School damage
        self.sResist: dict[Schools, float] = {school.value: 1 for school in Schools} #School resist
        self.appliedTraps: dict[Schools, List[TrapSpell]] = {school.value: [] for school in Schools} # Self trap multipliers (debuff)
        self.appliedBlades: dict[Schools, List[BladeSpell]] = {school.value: [] for school in Schools} # Self blade multipliers (buff)
    
    @property
    def totalPips(self):
        return self.powerPips * 2 + self.normalPips


class Player(BattleParticipant):
    def __init__(self):
        super().__init__()
        self.name = "Player"
        

class Enemy(BattleParticipant):
    def __init__(self, enemyName):
        super().__init__()
        self.name = enemyName
        
        
class Spell():
    def __init__(self, spellName, school: Schools, pipCost, accuracy, AOE=False, forcedSelfCast=False):
        self.name: str = spellName
        self.school: Schools = school
        self.pipCost: int = pipCost
        self.accuracy: float = accuracy
        self.isAOE: bool = AOE
        self.forcedSelfCast: bool = forcedSelfCast

class HealingSpell(Spell):
    def __init__(self, spellName, school: Schools, minHealing, maxHealing, pipCost, accuracy, AOE=False, forcedSelfCast=False):
        super().__init__(spellName, school, pipCost, accuracy, AOE, forcedSelfCast)
        self.minValue = minHealing
        self.maxValue = maxHealing


class BladeSpell(Spell):
    def __init__(self, spellName, school: Schools, modifier, pipCost, accuracy, AOE=False, forcedSelfCast=False):
        super().__init__(spellName, school, pipCost, accuracy, AOE, forcedSelfCast)
        self.modifier = modifier


class DamageSpell(Spell):
    def __init__(self, spellName, school: Schools, minDamage, maxDamage, pipCost, accuracy, AOE=False):
        super().__init__(spellName, school, pipCost, accuracy, AOE)
        self.minValue = minDamage
        self.maxValue = maxDamage
        

class TrapSpell(Spell):
    def __init__(self, spellName, school: Schools, modifier, pipCost, accuracy, AOE=False):
        super().__init__(spellName, school, pipCost, accuracy, AOE)
        self.modifier = modifier

class PassOption(Spell):
    def __init__(self, spellName="Pass", school: Schools=Schools.UNIVERSAL, pipCost=0, accuracy=100, AOE=False):
        super().__init__(spellName, school, pipCost, accuracy, AOE)
    

class BattleState():
    def __init__(self, player: Player, enemies: List[Enemy], round: int, firstCastTeam: int):
        self.player = player
        self.enemies = enemies #Index is sc number
        self.round = round
        self.firstCastTeam = firstCastTeam

    @property
    def enemyHealthSum(self):
        return sum([enemy.health for enemy in self.enemies])
    
    @property
    def enemyMaxHealthSum(self):
        return sum([enemy.maxHealth for enemy in self.enemies])

    def getBattleOver(self) -> bool: #Returns if either team health sum is 0 or less
        return (self.enemyHealthSum <= 0) or (self.player.health <= 0)

    def calculateValue(self, roundCap) -> float: #(Player health - enemy healths + bladeModifiers - trapModifiers) / round
        return (self.player.health / self.player.maxHealth) - (self.enemyHealthSum / self.enemyMaxHealthSum) - (self.round / roundCap)

        