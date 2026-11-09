import time
from json import load as jsonload

class Reader():
    def __init__(self):
        self.log = jsonload(open("settings.json"))["log"]

    def readLines(self):
        with open(self.log, "r") as self.log:
            while True:
                line = self.log.readline()
                if not line:
                    time.sleep(0.1)
                    continue
                yield line


for line in Reader().readLines():
    if "CombatResolver" in line:
        print(line)