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
        self.availableSpells: list[Spell] = []
        self.sDamage: dict[Schools, float] = {school.value: 1 for school in Schools} #School damage
        self.sResist: dict[Schools, float] = {school.value: 1 for school in Schools} #School resist
        self.appliedTraps: dict[Schools, List[TrapSpell]] = {school.value: [] for school in Schools} # Self trap multipliers (debuff)
        self.appliedBlades: dict[Schools, List[BladeSpell]] = {school.value: [] for school in Schools} # Self blade multipliers (buff)
    
    @property.getter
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


class BattleState():
    def __init__(self):
        self.player = Player()
        self.enemies: list[Enemy] = [] #Index is sc number
        self.round = 0
        self.firstCastTeam = None

    def calculateValue(self, roundCap) -> float: #(Player health - enemy healths + bladeModifiers - trapModifiers) / round
        enemyHealthSum: int = sum([enemy.health for enemy in self.enemies])
        enemyMaxHealthSum: int = sum([enemy.maxHealth for enemy in self.enemies])
        playerHealth: int = self.player.health
        playerMaxHealth: int = self.player.maxHealth
        return (playerHealth / playerMaxHealth) - (enemyHealthSum / enemyMaxHealthSum) - (self.round / roundCap)

        