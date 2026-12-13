"""Punto de entrada de la app Mira (crosshair overlay)."""

from __future__ import annotations

import sys

from PySide6.QtCore import QTimer
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

from crosshair.config import Settings
from crosshair.control import ControlPanel
from crosshair.hotkeys import HotkeyManager
from crosshair.icons import make_icon
from crosshair.overlay import Overlay


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Mira")
    app.setQuitOnLastWindowClosed(False)

    settings = Settings.load()
    overlay = Overlay(settings)
    panel = ControlPanel(settings, overlay)

    icon = make_icon()
    app.setWindowIcon(icon)

    tray = QSystemTrayIcon(icon, app)
    tray.setToolTip("Mira · Crosshair")
    menu = QMenu()

    show_action = QAction("Mostrar panel", menu)
    toggle_action = QAction("Mostrar/ocultar mira  (F8)", menu)
    quit_action = QAction("Salir", menu)
    menu.addAction(show_action)
    menu.addAction(toggle_action)
    menu.addSeparator()
    menu.addAction(quit_action)
    tray.setContextMenu(menu)

    def show_panel() -> None:
        panel.show()
        panel.raise_()
        panel.activateWindow()

    show_action.triggered.connect(show_panel)
    toggle_action.triggered.connect(panel.toggle_visible)
    quit_action.triggered.connect(lambda: app.exit(0))

    tray.activated.connect(
        lambda reason: show_panel() if reason == QSystemTrayIcon.ActivationReason.DoubleClick else None
    )
    tray.show()

    hotkeys = HotkeyManager(app, panel.toggle_visible)
    hotkeys.register("F8")

    overlay.show()
    panel.show()

    if "--smoke-test" in sys.argv:
        smoke_timer = QTimer(app)
        smoke_timer.setSingleShot(True)
        smoke_timer.setInterval(2500)
        smoke_timer.timeout.connect(lambda: app.exit(0))
        smoke_timer.start()

    code = app.exec()
    hotkeys.unregister()
    settings.save()
    return code


if __name__ == "__main__":
    sys.exit(main())
