from sys import stdout
from settingsLoader import settingsInstance, SettingsMappings
from time import time

def getDebugSetting():
    return settingsInstance.grab(SettingsMappings.ENABLE_PRINTD)

def printD(text):
    stdout.write(f"{time()}:\t{text}\n")