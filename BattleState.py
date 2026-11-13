from Objects import Player, Enemy
import asyncio
from LogParser import LogParser

class BattleState:
    def __init__(self):
        self.player = Player()
        self.enemies = []
    def formulateAsync(self):
        LogParser.scanAndSortEvents()
        print("done")

BattleState()
print(h)