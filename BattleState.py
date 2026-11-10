from Objects import Player, Enemy
import asyncio
from LogParser import logParserInstance as Parser

class BattleState:
    def __init__(self):
        self.player = Player()
        self.enemies = []
    async def formulateAsync(self):
        print("Formulating battle state...")
        asyncio.create_task(Parser.scanAndSortEvents())
        while True:
            if (Parser.eventHandlers["DEBUGDUMPDUEL"].capturedEventsQueue and 
                Parser.eventHandlers["Planning phase start"].capturedEventsQueue):
                break
            await asyncio.sleep(2)
        return (Parser.eventHandlers["DEBUGDUMPDUEL"].capturedEventsQueue, Parser.eventHandlers["HealthModified"].capturedEventsQueue)

h = asyncio.run(BattleState().formulateAsync())
print(h)