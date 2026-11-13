from Objects import Player, Enemy
from LogParser import LogParser

class BattleState:
    def __init__(self):
        self.player = Player()
        self.enemies = []
    def formulate(self):
        LogParser.scanAndSortEvents()
        

h = BattleState().formulate()
print(h)