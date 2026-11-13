from settingsLoader import settingsInstance
from settingsLoader import SettingsMappings
import os

class Reader():
    logLocation = \
        settingsInstance.grab(SettingsMappings.DEV_LOG_LOC) \
        if settingsInstance.grab(SettingsMappings.DEV_MODE) \
        else settingsInstance.grab(SettingsMappings.LOG_LOC)
    pntrOffset = 0

    @staticmethod
    def initialRead():
        with open(Reader.logLocation, "rb") as fileObj:
            lineBytes = fileObj.readlines()
            Reader.pntrOffset = fileObj.tell()

        lines = [line.decode("utf-8", errors="replace") for line in lineBytes]
        return lines

    @staticmethod
    def pollLineBatch():
        while True:
            with open(Reader.logLocation, "rb") as fileObj:
                fileObj.seek(Reader.pntrOffset)
                lineBytes = fileObj.readlines()
                Reader.pntrOffset = fileObj.tell()

            yield [line.decode("utf-8", errors="replace") for line in lineBytes]