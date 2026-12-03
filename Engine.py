import copy
from BattleState import BattleState
from Events import CaptureRoundStart
from LogParser import LogParser
from Simulator import Simulator
from BattleObjects import Player, Enemy, TrapSpell, BladeSpell, DamageSpell, HealingSpell, PassOption, Schools

class Engine():
    def __init__(self):
        self.simulator = Simulator(7)
        
    def runRound(self):
        BattleState.reset()
        self.subscribeEvents()
        LogParser.scanAndSortEvents()
        
    def getNodeValue(self, state: BattleState, forceSpellIndex):
        return self.simulator.runSimulations(state, forceSpellIndex)
        
    def subscribeEvents(self):
        CaptureRoundStart().subscribe()

player = Player()
player.health = 1
player.school = Schools.DEATH
player.maxHealth = 1171
player.pPipChance = 1
player.availableSpells = [
    BladeSpell("Death Blade", Schools.DEATH, 1.35, 0, 1),
    DamageSpell("Banshee", Schools.DEATH, 245, 305, 3, 0.85),
    DamageSpell("Vampire", Schools.DEATH, 335, 335, 4, 0.85),
    HealingSpell("Random Fake Healing Spell Name Here", Schools.LIFE, 335, 400, 0, 0.9),
    TrapSpell("Death Trap", Schools.DEATH, 1.3, 0, 1),
    DamageSpell("Vampire", Schools.DEATH, 335, 335, 4, 0.85),
    DamageSpell("Vampire", Schools.DEATH, 335, 335, 4, 0.85),
    PassOption()
    ] 
player.powerPips = 3
player.normalPips = 3
enemy = Enemy("Baron Greebly")
enemy.health = enemy.maxHealth = 550
enemy.availableSpells = [
    DamageSpell("RandomBullshit", Schools.ICE, 245, 305, 1, 0.85),
    PassOption()
    ]
enemy.normalPips = 10
enemy.school = Schools.ICE

for i in range(3):
    iterations = 1500
    choiceSum = 0
    bestChoice: tuple[float, str] = None
    worstChoice: tuple[float, str] = None
    for spellIndex, spell in enumerate(player.castableSpells):
        av = 0
        for i in range(iterations):
            av += Engine().getNodeValue(copy.deepcopy(BattleState(player, [enemy], 0, 0)), spellIndex) #Weird bug here... need to figure out.
        
        score = av/iterations
        choiceSum += score
        if bestChoice is None or bestChoice[0] < score:
            bestChoice = (score, spell.name)
        if worstChoice is None or worstChoice[0] > score:
            worstChoice = (score, spell.name)
        
    
    print(f"Choice is {bestChoice[1]}")
    print(f"\tScore domination over hypothetical average +{round((bestChoice[0]/choiceSum*100)-(1/len(player.castableSpells)*100), 2)}% ({round(bestChoice[0]/choiceSum*100, 2)}% - {1/len(player.castableSpells)*100}%)")
    print(f"\tScore domination over worst +{round((bestChoice[0]/choiceSum*100)-(worstChoice[0]/choiceSum*100), 2)}% ({round(bestChoice[0]/choiceSum*100, 2)}% - {round(worstChoice[0]/choiceSum*100, 2)}%)")
    print(f"\tBest is {round(bestChoice[0]/worstChoice[0],4)}x score of the worst")