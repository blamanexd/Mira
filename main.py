"""Punto de entrada de la app Mira (crosshair overlay)."""

from __future__ import annotations

import sys

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

from crosshair.config import Settings
from crosshair.control import ControlPanel
from crosshair.fps import FpsSampler
from crosshair.hotkeys import HotkeyManager
from crosshair.icons import make_icon
from crosshair.overlay import Overlay
from crosshair.ventana import traer_al_frente


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Mira")
    app.setQuitOnLastWindowClosed(False)

    settings = Settings.load()
    overlay = Overlay(settings)
    panel = ControlPanel(settings, overlay)

    sampler = FpsSampler(settings.screen)
    overlay.attach_sampler(sampler)
    panel.attach_sampler(sampler)

    icon = make_icon()
    app.setWindowIcon(icon)

    tray = QSystemTrayIcon(icon, app)
    tray.setToolTip("Mira · Crosshair")
    menu = QMenu()

    show_action = QAction("Mostrar panel", menu)
    toggle_action = QAction("Mostrar/ocultar mira  (F8)", menu)
    fps_action = QAction("Mostrar/ocultar FPS  (F7)", menu)
    quit_action = QAction("Salir", menu)
    menu.addAction(show_action)
    menu.addAction(toggle_action)
    menu.addAction(fps_action)
    menu.addSeparator()
    menu.addAction(quit_action)
    tray.setContextMenu(menu)

    def show_panel() -> None:
        # Si quedo minimizado o escondido, devolverlo a su estado normal antes
        # de traerlo al frente; si no, Windows lo deja detras de la otra ventana.
        panel.setWindowState(panel.windowState() & ~Qt.WindowState.WindowMinimized)
        panel.show()
        panel.raise_()
        panel.activateWindow()
        traer_al_frente(panel)

    show_action.triggered.connect(show_panel)
    toggle_action.triggered.connect(panel.toggle_visible)
    fps_action.triggered.connect(panel.toggle_fps)
    quit_action.triggered.connect(lambda: app.exit(0))

    tray.activated.connect(
        lambda reason: (
            show_panel()
            if reason
            in (
                QSystemTrayIcon.ActivationReason.Trigger,
                QSystemTrayIcon.ActivationReason.DoubleClick,
            )
            else None
        )
    )
    tray.show()

    hotkeys = HotkeyManager(app)
    hotkeys.register("F8", panel.toggle_visible)
    hotkeys.register("F7", panel.toggle_fps)

    overlay.show()
    panel.show()
    sampler.start()

    if "--smoke-test" in sys.argv:
        smoke_timer = QTimer(app)
        smoke_timer.setSingleShot(True)
        smoke_timer.setInterval(2500)
        smoke_timer.timeout.connect(lambda: app.exit(0))
        smoke_timer.start()

    code = app.exec()
    sampler.detener()
    hotkeys.unregister_all()
    settings.save()
    return code


if __name__ == "__main__":
    sys.exit(main())
