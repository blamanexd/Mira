"""Ventana de overlay: transparente, sin bordes, siempre encima y click-through."""

from __future__ import annotations

import ctypes

from PySide6.QtCore import QRectF, QTimer, Qt
from PySide6.QtGui import QColor, QFont, QGuiApplication, QPainter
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
        self.sampler = None
        self._fps = 0.0
        self._app = ""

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

    def attach_sampler(self, sampler) -> None:
        self.sampler = sampler
        sampler.muestra.connect(self._on_fps)
        self._apply_screen()

    def _on_fps(self, fps: float, app: str, valido: bool) -> None:
        self._fps = fps if valido else 0.0
        self._app = app
        if self.settings.show_fps:
            self.update()

    def _apply_screen(self) -> None:
        screens = QGuiApplication.screens()
        index = min(max(int(self.settings.screen), 0), len(screens) - 1)
        self.setGeometry(screens[index].geometry())
        if self.sampler is not None:
            self.sampler.set_salida(index)
            self.sampler.set_hz(screens[index].refreshRate())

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
        self._draw_fps(painter, cx, cy, color)

    def _draw_fps(self, painter: QPainter, cx: float, cy: float, color: QColor) -> None:
        if not self.settings.show_fps or self._fps < 1.0:
            return
        if self._app.strip().lower() in (
            "mira",
            "python",
            "pythonw",
            "explorer",
            "searchhost",
            "startmenuexperiencehost",
        ):
            return

        texto = f"{self._fps:.0f} FPS"
        posicion = getattr(self.settings, "fps_position", "superior-derecha")
        esquina = posicion != "centro"
        fuente = QFont("Segoe UI", 11 if esquina else 10)
        fuente.setWeight(QFont.Weight.DemiBold)
        painter.setFont(fuente)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        if esquina:
            margen = 28
            caja = QRectF(self.rect()).adjusted(margen, 22, -margen, -22)
            horizontal = (
                Qt.AlignmentFlag.AlignLeft
                if "izquierda" in posicion
                else Qt.AlignmentFlag.AlignRight
            )
            vertical = (
                Qt.AlignmentFlag.AlignTop
                if "superior" in posicion
                else Qt.AlignmentFlag.AlignBottom
            )
            alineacion = int(horizontal | vertical)
        else:
            caja = QRectF(cx - 90, cy + max(float(self.settings.size), 12.0) + 20.0, 180, 26)
            alineacion = int(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)

        if self.settings.outline:
            sombra = QColor(0, 0, 0, color.alpha())
            painter.setPen(sombra)
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1)):
                painter.drawText(caja.translated(dx, dy), alineacion, texto)

        painter.setPen(color)
        painter.drawText(caja, alineacion, texto)

    def refresh(self) -> None:
        self._apply_screen()
        self.update()
