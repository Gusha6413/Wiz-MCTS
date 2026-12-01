from BattleState import BattleState, Player, Enemy, TrapSpell, BladeSpell, DamageSpell, HealingSpell, PassOption, Schools
from Events import CaptureRoundStart
from LogParser import LogParser
from Simulator import Simulator

class Engine():
    def __init__(self):
        self.simulator = Simulator(14)
        
    def runRound(self):
        BattleState.reset()
        self.subscribeEvents()
        LogParser.scanAndSortEvents()
        
    def getLeafValue(self, state: BattleState):
        return self.simulator.runSimulations(state)
        
    def subscribeEvents(self):
        CaptureRoundStart().subscribe()




av = 0
for i in range(500):
    player = Player()
    player.health = player.maxHealth = 5001
    player.availableSpells = [
        DamageSpell("TestSpell1", Schools.FIRE, 500, 700, 0, 0.5, False), 
        DamageSpell("TestSpell1", Schools.FIRE, 1000, 1000, 0, 1, False), 
        DamageSpell("TestSpell1", Schools.FIRE, 1000, 1000, 0, 1, False), 
        DamageSpell("TestSpell1", Schools.FIRE, 1000, 1000, 0, 1, False), 
        PassOption()
        ]
    enemy = Enemy("Idk")
    enemy.health = enemy.maxHealth = 5000
    enemy.availableSpells = [DamageSpell("TestSpell1", Schools.DEATH, 1000, 1000, 3, 1, False), PassOption()]
    av += Engine().getLeafValue(BattleState(player, [enemy], 0, 0))
print(av / 5000)