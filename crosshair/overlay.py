"""Ventana de overlay: transparente, sin bordes, siempre encima y click-through."""

from __future__ import annotations

import ctypes

from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QColor, QGuiApplication, QPainter
from PySide6.QtWidgets import QWidget

from . import shapes

_HWND_TOPMOST = -1
_SWP_NOMOVE = 0x0002
_SWP_NOSIZE = 0x0001
_SWP_NOACTIVATE = 0x0010
_user32 = ctypes.windll.user32


class Overlay(QWidget):
    def __init__(self, settings):
        super().__init__(None)
        self.settings = settings

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowTransparentForInput
            | Qt.WindowType.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self._apply_screen()

        # Reafirma la prioridad para que ninguna otra ventana la tape.
        self._top_timer = QTimer(self)
        self._top_timer.setInterval(800)
        self._top_timer.timeout.connect(self._keep_on_top)
        self._top_timer.start()

    def _apply_screen(self) -> None:
        screens = QGuiApplication.screens()
        index = min(max(int(self.settings.screen), 0), len(screens) - 1)
        self.setGeometry(screens[index].geometry())

    def _keep_on_top(self) -> None:
        if not self.isVisible():
            return
        _user32.SetWindowPos(
            int(self.winId()),
            _HWND_TOPMOST,
            0,
            0,
            0,
            0,
            _SWP_NOMOVE | _SWP_NOSIZE | _SWP_NOACTIVATE,
        )

    def paintEvent(self, event) -> None:  # noqa: N802 (API de Qt)
        if not self.settings.visible:
            return
        painter = QPainter(self)
        color = QColor(self.settings.color)
        color.setAlphaF(max(0.05, min(1.0, self.settings.opacity / 100.0)))
        cx = self.width() / 2 + self.settings.offset_x
        cy = self.height() / 2 + self.settings.offset_y
        shapes.draw_crosshair(painter, cx, cy, self.settings, color)

    def refresh(self) -> None:
        self._apply_screen()
        self.update()
