from PySide6.QtWidgets import QApplication
from PySide6.QtQml import QQmlApplicationEngine
from backendLib import Backend
from theming import Theme
from PySide6.QtQuickControls2 import QQuickStyle
from PySide6.QtCore import QObject, Signal
from strontium import DevServer 

QQuickStyle.setStyle("Basic")

app = QApplication([])
engine = QQmlApplicationEngine()

backend = Backend()
theme = Theme()

engine.rootContext().setContextProperty("backend", backend)
engine.rootContext().setContextProperty("Theme", theme)

from PySide6.QtCore import QUrl
engine.load(QUrl.fromLocalFile("ui.qml"))

# wait until QML is loaded
root_objects = engine.rootObjects()
root = root_objects[0] if root_objects else None

context = {
    "app": app,
    "engine": engine,
    "root": root,
    "backend": backend,
    "theme": theme,
}

server = DevServer(context=context)
server.attach_stdout()
server.start_background()

# =========================
# DEV CONSOLE END
# =========================

app.exec()