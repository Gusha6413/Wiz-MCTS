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
        self.school: Schools = Schools.UNIVERSAL
        self.maxHealth: int = 0
        self.health: int = 0
        self.normalPips: int = 0
        self.powerPips: int = 0
        self.subcircleNum: int = -1
        self.pPipChance = 0
        self.availableSpells: list[Spell] = []
        self.sDamage: dict[Schools, float] = {school.value: 1 for school in Schools} #School damage
        self.sResist: dict[Schools, float] = {school.value: 1 for school in Schools} #School resist
        self.appliedTraps: dict[Schools, list[TrapSpell]] = {school.value: [] for school in Schools} # Self trap multipliers (debuff)
        self.appliedBlades: dict[Schools, list[BladeSpell]] = {school.value: [] for school in Schools} # Self blade multipliers (buff)
    
    @property
    def castableSpells(self):
        return [
            spell for spell in self.availableSpells
            if spell.pipCost <= (
                self.normalPips +
                self.powerPips * (
                    2 if spell.school == self.school else 1
                )
            )
        ]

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