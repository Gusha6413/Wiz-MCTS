from re import Match
from Objects import Player, Enemy
from LogParser import LogParser
from typing import Optional

class BattleState:
    player = Player()
    enemies : list[Enemy] = []
    round = 0

    @staticmethod
    def reset():
        BattleState.player = Player()
        BattleState.enemies = []
        round = 0