import Events
from LogParser import LogParser
Events.CaptureRoundStart().subscribe()
LogParser.scanAndSortEvents()