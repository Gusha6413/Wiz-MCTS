from Objects import Player, Enemy
from LogParser import 
import asyncio

class BattleState:
    def __init__(self):
        self.player = Player()
        self.enemies = []
    async def formulateAsync(self):
        enemiesFlag = False
        playerFlag = False
        availableCardsFlag = False
        while not (playerFlag and enemiesFlag and availableCardsFlag):
            l