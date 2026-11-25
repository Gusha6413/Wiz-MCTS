
from re import Match
from typing import Optional

from BattleState import BattleState
from LogParser import LogParser

class EventCallback():
    def callback(self, lineBatch, lineIndex, REcapture: Optional[Match] = None):
        pass
    
class CaptureRoundStart(EventCallback):
    def subscribe(self):
        LogParser.setupEventHandler(
            description="Round Start",
            startCondition=r"\[DBGM\] CORE_SEER\s+Entering Planning Phase, Duel: (?P<duel>\d+), Time: (?P<time>\d+(?:\.\d+)?)",
            callbackInstance=self
        )
    def callback(self, lineBatch, lineIndex, REcapture: Optional[Match] = None):
        if REcapture:
            print(f"Round Start, Duel: {REcapture.group('duel')}, Time: {REcapture.group('time')}")