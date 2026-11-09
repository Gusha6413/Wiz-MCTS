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

class BattleParticipant():
    def __init__(self):
        self.name = ""
        self.id = 0
        self.health = 0
        self.pips = 0
        self.powerPips = 0
        self.availableSpells = []
        self.sDamage = {school: 0 for school in Schools}
        self.sResist = {school: 0 for school in Schools}


class Player(BattleParticipant):
    def __init__(self):
        super().__init__()
        self.name = "Player"
        
class Enemy(BattleParticipant):
    def __init__(self, enemyName):
        super().__init__()
        self.name = enemyName
        
        
class Spell():
    def __init__(self, spellName, school: Schools, pipCost, accuracy):
        self.name = spellName
        self.school = school
        self.pipCost = pipCost
        self.accuracy = accuracy


class DamageSpell(Spell):
    def __init__(self, spellName, school: Schools, minDamage, maxDamage, pipCost, accuracy):
        super().__init__(spellName, school, pipCost, accuracy)
        self.minDamage = minDamage
        self.maxDamage = maxDamage
        
        #Value of spell as a damage card based on damage, accuracy, and pip cost.
        self.valueIndex = ((self.maxDamage + self.minDamage) / 2) * self.accuracy / self.pipCost
        

class HealingSpell(Spell):
    def __init__(self, spellName, school: Schools, minHealing, maxHealing, pipCost, accuracy):
        super().__init__(spellName, school, pipCost, accuracy)
        self.minHealing = minHealing
        self.maxHealing = maxHealing
        
        #Value of spell as a healing card based on healing, accuracy, and pip cost.
        self.valueIndex = ((self.maxHealing + self.minHealing) / 2) * self.accuracy / self.pipCost
        

class WardSpell(Spell): #Traps, blades
    def __init__(self, spellName, school: Schools, modifier, pipCost, accuracy):
        super().__init__(spellName, school, pipCost, accuracy)
        self.modifier = modifier

        #Value of spell as a blade/trap card based on modifier, accuracy, and pip cost.
        self.valueIndex = self.modifier * self.accuracy / self.pipCost if self.pipCost != 0 else self.modifier * self.accuracy