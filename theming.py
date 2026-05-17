from PySide6.QtCore import QObject, Property, Signal

class Theme(QObject):
    def __init__(self):
        super().__init__()
        self._bg = "#f9f9f9"
        self._panel = "#f0f0f0"
        self._overlayBg = "#dbdbdb"
        self._accent = "#629eff"
        self._coverArtColor = "#FF0000"
        self._text = "black"

    bgChanged = Signal()
    panelChanged = Signal()
    accentChanged = Signal()
    textChanged = Signal()
    coverArtColorChanged = Signal()
    overlayBgChanged = Signal()

    @Property(str, notify=bgChanged)
    def bg(self):
        return self._bg

    @bg.setter
    def bg(self, v):
        self._bg = v
        self.bgChanged.emit()

    @Property(str, notify=overlayBgChanged)
    def overlayBg(self):
        return self._overlayBg

    @bg.setter
    def overlayBg(self, v):
        self._overlayBg = v
        self.overlayBgChanged.emit()

    @Property(str, notify=accentChanged)
    def accent(self):
        return self._accent

    @accent.setter
    def accent(self, v):
        self._accent = v
        self.accentChanged.emit()

    @Property(str, notify=textChanged)
    def text(self):
        return self._accent

    @text.setter
    def text(self, v):
        self._text = v
        self.textChanged.emit()

    @Property(str, notify=panelChanged)
    def panel(self):
        return self._panel

    @panel.setter
    def panel(self, v):
        self._panel = v
        self.panelChanged.emit()
        
    @Property(str, notify=coverArtColorChanged)
    def coverArtColor(self):
        return self._coverArtColor

    @coverArtColor.setter
    def coverArtColor(self, v):
        self._coverArtColor = v
        self.coverArtColorChanged.emit()