from collections import deque
from LogReader import readerInstance as Reader
from json import load as jsonload
from re import compile
from time import time


class EventHandler():
    def __init__(self, description, startCondition, endCondition): #An endCondition of None means the event is a single line event
        self.description = description
        self.startCondition = compile(startCondition)
        self.endCondition = compile(endCondition) if endCondition else None
        self.capturedEventsQueue: deque = deque() # A queue that will contain queues of captures frames. 1 internal queue per captured event.
        self.ongoing = False

class LogParser():
    eventCounter = 0 #For debugging info, if never strays from {0, 1} we can optimize scanEvents drastically
    with open("settings.json") as settingsFile:
        settings = jsonload(settingsFile)
    eventHandlers = { #We do this as a dict so it can be accessed by on-demand queries
        "DEBUGDUMPDUEL": EventHandler(
            description="Capture DEBUGDUMPDUEL for end of last round participant info",
            startCondition=r"---BEGIN DEBUGDUMPDUEL---",
            endCondition=r"MSG_CombatActions are for a duel this player is involved in."
        ),
        "HealthModified": EventHandler(
            description="Capture all health modifier events with the ID of the caster and their health change",
            startCondition=r"ModifyHealth called OwnerID:(-?\d+), m_playerHealth:(-?\d+), a_deltaHealth:(-?\d+)",
            endCondition=None
        ),
        "Planning phase start": EventHandler(
            description="Capture planning phase start and duel ID",
            startCondition=r"Entering Planning Phase, Duel: (\d+)",
            endCondition=None
        )
    }
    async def scanAndSortEvents(self): #NEEDS TO BE A THREAD OR ITS LOCKING, can probably make this more efficient if no events end up overlapping
        async for line in Reader.readLines():
            for handlerKey, handlerValue in self.eventHandlers.items():
                #Check for start flag and ignore duplicates
                if handlerValue.startCondition.search(line) and not self.eventHandlers[handlerKey].ongoing:
                    self.eventCounter += 1
                    self.eventHandlers[handlerKey].ongoing = True
                    self.eventHandlers[handlerKey].capturedEventsQueue.append(deque())

                if handlerValue.ongoing:
                    currentEventQueue = self.eventHandlers[handlerKey].capturedEventsQueue[-1]
                    currentEventQueue.append(line)
                    #Purge check
                    if len(self.eventHandlers[handlerKey].capturedEventsQueue) > self.settings["eventhandler-event-queue-limit"]:
                        self.eventHandlers[handlerKey].capturedEventsQueue.popleft()
                        
                #Check for end flag and ignore end flags that didn't have a correlating start flag
                if (handlerValue.endCondition is None) or (handlerValue.endCondition.search(line) and self.eventHandlers[handlerKey].ongoing):
                    self.eventCounter -= 1
                    self.eventHandlers[handlerKey].ongoing = False
        return
        
logParserInstance = LogParser()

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