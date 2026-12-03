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
player.health = player.maxHealth = 5001
player.availableSpells = [
    DamageSpell("Dragon fella", Schools.FIRE, 1500, 2000, 0, 1, False),
    BladeSpell("Blade fire", Schools.FIRE, 4, 0, 1),
    BladeSpell("Blade balance", Schools.BALANCE, 40, 0, 1),
    DamageSpell("TestSpell3", Schools.FIRE, 3, 7, 2, 1, False), 
    DamageSpell("TestSpell4", Schools.FIRE, 1, 2, 3, 1, False),
    DamageSpell("TestSpell4", Schools.FIRE, 1, 2, 3, 1, False), 
    PassOption()
    ] 
player.normalPips = 3
enemy = Enemy("Idk")
enemy.health = enemy.maxHealth = 5000
enemy.availableSpells = [DamageSpell("TestSpell1", Schools.DEATH, 1000, 1000, 3, 1, False), PassOption()]

for i in range(10):
    iterations = 750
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
    print(f"\tMakeup score of {round(bestChoice[0]/choiceSum*100, 2)}% over {1/len(player.castableSpells)*100}%")
    print(f"\tScore makeup average stray {round(bestChoice[0]/choiceSum / (1/len(player.castableSpells)), 4)}x")
    print(f"\tBest is {round(bestChoice[0]/worstChoice[0],4)}x score of the worst")