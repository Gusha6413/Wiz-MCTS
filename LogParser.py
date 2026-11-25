from collections import deque
from json import load as jsonload
from re import compile
from settingsLoader import settingsInstance as settings
from settingsLoader import SettingsMappings
from LogReader import Reader


class EventHandler():
    def __init__(self, description, startCondition, callback):
        self.description = description
        self.startConditionRaw = startCondition
        self.startConditionCompiled = compile(startCondition)
        self.callback = callback

class LogParser:
    currentBatch = deque()
    eventHandlers : dict[str, EventHandler] = {
    }

    @staticmethod
    def setupEventHandler(description, startCondition, callbackInstance):
        LogParser.eventHandlers[startCondition] = EventHandler(
            description=description,
            startCondition=startCondition,
            callback=callbackInstance
        )

    @staticmethod
    def scanAndSortEvents(): 
        del LogParser.currentBatch
        LogParser.currentBatch = deque(next(Reader.pollLineBatch()))
        if len(LogParser.currentBatch) == 0:
            raise Exception("No new lines to parse, check log location and ensure log is being written to")
        
        for i, line in enumerate(LogParser.currentBatch): 
            if line in LogParser.eventHandlers: #Handle standard hashable event lines
                LogParser.eventHandlers[line].callback.callback(i)
            else:
                handler: EventHandler
                for handler in LogParser.eventHandlers.values(): #Handle regex event lines
                    REcapture = handler.startConditionCompiled.search(line)
                    if REcapture:
                        print(f"Event Found: {handler.description} at line {i}")
                        handler.callback.callback(LogParser.currentBatch.copy(), i, REcapture)
                        break

"""Procedure for sorting log line events
#Take each line and store as variable as it comes in, and check against predefined regex for start conditions

#Regex for begin event found: 
#    Create event register for that event and put into a registry
#Log all incoming lines in each event register
#Regex for end event found:
 #   Remove event register from registry (don't need to add end event as it's already been added to register)
  #  Take removed register and place into a queue for event subscriber access

#PURGE EVENT QUEUES at some value to prevent potential memory leakss
"""


"""Procedure for participant updates
Grab last --DEBUGDUMP tag update (updates at the very end of each decision turn, which is old data)
Grab all heal and damage updates, pip costs for spells, and update DEBUGDUMP tag info to get new data
Grab all new effects for rounds
FOR PLAYER:
    Grab available cards with OCR / possibly train an AI on card sets for quick identification LMFAO
    Transform cards into Spell objects
FOR ENEMY:
    Lookup table for enemy spells / maybe HTML request to wiki to scrape?
    Convert enemy spells to Spell objects
Return new pips, ppips, health, and effects
"""


"""Procedure for tree search
Tree simulations would score the highest given
- Maximize player health
- Minimize enemy health total
- Minimize rounds to enemy death
- value(tree)= (-(enemy health sum) + (player health)) / rounds
"""