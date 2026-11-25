from BattleState import BattleState
from Events import CaptureRoundStart
from LogParser import LogParser

class Engine():
    def __init__(self):
        pass
        
    def runRound(self):
        BattleState.reset()
        self.subscribeEvents()
        LogParser.scanAndSortEvents()
        
    def subscribeEvents(self):
        CaptureRoundStart().subscribe()
        

Engine().runRound()