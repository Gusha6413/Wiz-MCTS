import time
from json import load as jsonload
from asyncio import sleep as asyncsleep
from aiofiles import open as asyncopen

class Reader():
    def __init__(self):
        with open("settings.json") as settings:
            self.logLocation = jsonload(settings)["log"]

    async def readLines(self):
        async with asyncopen(self.logLocation, "r") as logFile:
            while True:
                line = await logFile.readline()
                if not line:
                    await asyncsleep(0.1)
                    continue
                yield line

readerInstance = Reader()