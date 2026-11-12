import time
from asyncio import sleep as asyncsleep
from aiofiles import open as asyncopen
from settingsLoader import settingsInstance
from settingsLoader import SettingsMappings

class Reader():
    def __init__(self):
        self.logLocation = settingsInstance.grab(SettingsMappings.DEV_LOG_LOC) if settingsInstance.grab(SettingsMappings.DEV_MODE) else settingsInstance.grab(SettingsMappings.LOG_LOC)

    async def readLines(self):
        async with asyncopen(self.logLocation, "r") as logFile:
            while True:
                line = await logFile.readline()
                if not line:
                    await asyncsleep(0.1)
                    continue
                yield line

readerInstance = Reader()