from enum import Enum
from json import load as jsonload

class SettingsMappings(Enum):
    ENABLE_PRINTD = "enable-debug-prints"

class Settings(): #Make singleton
    _jsonSettings = {}

    def __init__(self):
        self.reload()

    def reload(self):
        with open("settings.json") as settings:
            self._jsonSettings = jsonload(settings)

    def grab(self, mapping: SettingsMappings, reload = False):
        if reload:  self.reload()
        return self._jsonSettings[mapping.value]

    def createTemporaryEntry(self, mapping: SettingsMappings, val):
        self._jsonSettings[mapping] = val
    
settingsInstance = Settings()