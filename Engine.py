from BattleState import BattleState
from Events import CaptureRoundStart
from LogParser import LogParser
from Simulator import Simulator

class Engine():
    def __init__(self):
        self.simulator = Simulator(20)
        
    def runRound(self):
        BattleState.reset()
        self.subscribeEvents()
        LogParser.scanAndSortEvents()
        
    def getLeafValue(self, state: BattleState):
        print(self.simulator.runSimulations(state))
        
    def subscribeEvents(self):
        CaptureRoundStart().subscribe()
        

Engine().runRound()