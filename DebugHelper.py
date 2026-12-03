from sys import stdout
from settingsLoader import settingsInstance, SettingsMappings

def printD(text):
    if settingsInstance.grab(SettingsMappings.ENABLE_PRINTD):
        stdout.write(f"{text}\n")