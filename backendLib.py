import numpy as np
from enum import Enum
from numba import njit
import tempStubs
from pathlib import Path
from collections import deque
from PySide6.QtCore import QObject, Signal, Property, Slot, QUrl

class volumeIconEnum(Enum):
    MUTE = "graphics/png_out/volumeMute_32.png"
    ZERO = "graphics/png_out/volume1_32.png"
    ONE = "graphics/png_out/volume2_32.png"
    TWO = "graphics/png_out/volume3_32.png"

class Backend(QObject):

    coverArtChanged = Signal()
    trackDurationChanged = Signal()
    trackTimeChanged = Signal()
    trackTitleChanged = Signal()
    trackArtistsChanged = Signal()
    playPauseButtonIconChanged = Signal()
    volumeButtonIconChanged = Signal()
    volumeChanged = Signal()

    def __init__(self):
        super().__init__()

        self._queue = deque()
        self._volumeIconEnum = volumeIconEnum
        # all fields
        self._coverArt: str = "graphics/coverNotFound.png" #
        self._trackDuration: int = 0 #
        self._trackTime: int = 0 #
        self._Ftracktime: str = "0:0" #
        self._FtrackDuration: str = "2:00" #
        self._trackTitle: str = "UNKNOWN" #
        self._trackArtists: str = "UNKNOWN" #
        self._previousButtonIcon: str = "graphics/png_out/previous_32.png"
        self._playPauseButtonIcon: str = "graphics/png_out/play_32.png" #
        self._nextButtonIcon: str = "graphics/png_out/next_32.png"
        self._audioSettingsButtonIcon: str = "graphics/png_out/settings_32.png"
        self._volumeButtonIcon: str = "graphics/png_out/volume0_32.png" #
        self._volume: int = 60 #
        
    def formatTime(self, seconds):
        total = int(seconds)

        minutes = total // 60
        seconds = total % 60

        return f"{minutes}:{seconds:02}"

    @Property(str, notify=coverArtChanged)
    def coverArt(self):
        return self._coverArt
    @coverArt.setter
    def coverArt(self, v):
        if v != self._coverArt:
            self._coverArt = v
            self.coverArtChanged.emit()

    @Property(int, notify=trackDurationChanged)
    def trackDuration(self):
        return self._trackDuration
    @trackDuration.setter
    def trackDuration(self, v):
        if v != self._trackDuration:
            self._trackDuration = v
            self.trackDurationChanged.emit()

    @Property(int, notify=trackTimeChanged)
    def trackTime(self):
        return self._trackTime
    @trackTime.setter
    def trackTime(self, v):
        if v != self._trackTime:
            self._trackTime = v
            self.trackTimeChanged.emit()
    @Property(str, notify=trackDurationChanged)
    def FtrackDuration(self):
        return self.formatTime(self._trackDuration)
    @Property(str, notify=trackTimeChanged)
    def FtrackTime(self):
        return self.formatTime(self._trackTime)

    
    @Property(str, notify=trackTitleChanged)
    def trackTitle(self):
        return self._trackTitle
    @trackTitle.setter
    def trackTitle(self, v):
        if v != self._trackTitle:
            self._trackTitle = v
            self.trackTitleChanged.emit()

    @Property(str, notify=trackArtistsChanged)
    def trackArtists(self):
        return self._trackArtists
    @trackArtists.setter
    def trackArtists(self, v):
        if v != self._trackArtists:
            self._trackArtists = v
            self.trackArtistsChanged.emit()

    @Property(str, notify=playPauseButtonIconChanged)
    def playPauseButtonIcon(self):
        return self._playPauseButtonIcon
    @playPauseButtonIcon.setter
    def playPauseButtonIcon(self, v):
        if v != self._playPauseButtonIcon:
            self._playPauseButtonIcon = v
            self.playPauseButtonIconChanged.emit()
    
    @Property(int, notify=volumeChanged)
    def volume(self):
        return self._volume
    @volume.setter
    def volume(self, v):
        cv = max(0, min(v, 100))
        if v != self._volume:
            if v <= 0:
                self._volumeButtonIcon = self._volumeIconEnum.MUTE.value
                self.volumeButtonIconChanged.emit()
            elif v <= 33:
                self._volumeButtonIcon = self._volumeIconEnum.ZERO.value
                self.volumeButtonIconChanged.emit()
            elif v <= 66:
                self._volumeButtonIcon = self._volumeIconEnum.ONE.value
                self.volumeButtonIconChanged.emit()
            elif v <= 100:
                self._volumeButtonIcon = self._volumeIconEnum.TWO.value
                self.volumeButtonIconChanged.emit()

            self.volumeChanged.emit()

            self._volume = v

    @Property(int, notify=volumeChanged)
    def UIvolume(self):
        return max(0, min(self._volume, 100))

    @Property(str, notify=volumeButtonIconChanged)
    def volumeButtonIcon(self):
        return self._volumeButtonIcon
    @volumeButtonIcon.setter
    def volumeButtonIcon(self, v):
        if v != self._volumeButtonIcon:
            self._volumeButtonIcon = v
            self.volumeButtonIconChanged.emit()

    @Property(str, constant=True)
    def previousButtonIcon(self):
        return self._previousButtonIcon

    @Property(str, constant=True)
    def nextButtonIcon(self):
        return self._nextButtonIcon

    @Property(str, constant=True)
    def audioSettingsButtonIcon(self):
        return self._audioSettingsButtonIcon

    @Slot(result=None)
    def previous(self):
        pass
    @Slot(result=None)
    def playToggle(self):
        pass
    @Slot(result=None)
    def next(self):
        self._load_next()
    @Slot(result=None)
    def audioSettingsOpen(self):
        pass
    @Slot(result=None)
    def setVolume(value: int):
        pass
    
    @Slot(str)
    def dragIn(self, pathURI: str):
        url = QUrl(pathURI)
        path = url.toLocalFile()
        self._enqueue(path)
        self._load_next()

    def _enqueue(self, path: str):
        rpath = Path(path).expanduser().resolve(strict=False)
        if rpath.exists() == False:
            raise FileExistsError(f"Song {path} ({rpath}) doesn't exist.")
        
        index = len(self._queue)
        self._queue.append(rpath)

        return index

    def _load_next(self):
        songPath = self._queue.popleft()
        metadata = tempStubs.get_metadata(songPath)
        
        self._trackTitle = metadata["title"]
        self._trackArtists = f"{metadata['artist']} ({metadata['albumartist']})"
        self._trackDuration = int(metadata["duration"])
        self._coverArt = metadata["cover_path"]
        self._trackTime = 0
        self.trackTitleChanged.emit()
        self.trackArtistsChanged.emit()
        self.trackDurationChanged.emit()
        self.trackTimeChanged.emit()
        self.coverArtChanged.emit()