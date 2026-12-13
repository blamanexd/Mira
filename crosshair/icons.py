"""Icono de la app: usa assets/mira.png si existe; si no, dibuja una mira."""

from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPen, QPixmap


def _asset(name: str) -> Path | None:
    base = getattr(sys, "_MEIPASS", None)
    if base:
        candidate = Path(base) / "assets" / name
    else:
        candidate = Path(__file__).resolve().parent.parent / "assets" / name
    return candidate if candidate.exists() else None


def make_icon(color: str = "#00FF00", size: int = 64) -> QIcon:
    asset = _asset("mira.png")
    if asset is not None:
        return QIcon(str(asset))

    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    pen = QPen(QColor(color), max(2.0, size / 14))
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    painter.setPen(pen)
    center = size / 2
    inner, outer = size * 0.18, size * 0.36
    painter.drawLine(QPointF(center, center - outer), QPointF(center, center - inner))
    painter.drawLine(QPointF(center, center + inner), QPointF(center, center + outer))
    painter.drawLine(QPointF(center - outer, center), QPointF(center - inner, center))
    painter.drawLine(QPointF(center + inner, center), QPointF(center + outer, center))
    painter.end()
    return QIcon(pixmap)
