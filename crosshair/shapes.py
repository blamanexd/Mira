"""Dibujo de las formas de la mira con QPainter."""

from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPen, QPolygonF

# Formas hechas solo con rectángulos: se dibujan sin suavizado y alineadas a la
# rejilla de píxeles para que un trazo de 1 px salga con su color pleno.
RECTANGULARES = ("Cruz", "Cruz con punto", "T", "Cuadrado")


def _snap(valor: float) -> float:
    """Redondea a píxel entero (mitad hacia arriba) sin errores de coma flotante."""
    return float(math.floor(valor + 0.5))


def _arm_rects(cx: float, cy: float, size: float, thickness: float, gap: float) -> list[QRectF]:
    t = max(1.0, _snap(thickness))
    s = max(0.0, _snap(size))
    g = max(0.0, _snap(gap))
    x = _snap(cx - t / 2.0)
    y = _snap(cy - t / 2.0)
    return [
        QRectF(x, y - g - s, t, s),  # arriba
        QRectF(x, y + t + g, t, s),  # abajo
        QRectF(x - g - s, y, s, t),  # izquierda
        QRectF(x + t + g, y, s, t),  # derecha
    ]


def draw_crosshair(painter: QPainter, cx: float, cy: float, settings, color: QColor) -> None:
    """Dibuja la mira centrada en (cx, cy)."""
    painter.save()
    painter.setRenderHint(
        QPainter.RenderHint.Antialiasing,
        settings.shape not in RECTANGULARES,
    )

    passes: list[tuple[QColor, float]] = []
    if settings.outline:
        passes.append((QColor(0, 0, 0, color.alpha()), float(settings.thickness) + 2.0))
    passes.append((color, float(settings.thickness)))

    for pass_color, pass_thickness in passes:
        _draw_shape(painter, cx, cy, settings, pass_color, pass_thickness)

    painter.restore()


def _draw_shape(painter: QPainter, cx: float, cy: float, settings, color: QColor, thickness: float) -> None:
    shape = settings.shape
    size = float(settings.size)
    gap = float(settings.gap)

    if shape in ("Cruz", "Cruz con punto"):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(color))
        for rect in _arm_rects(cx, cy, size, thickness, gap):
            painter.drawRect(rect)
        if shape == "Cruz con punto":
            radius = max(1.5, thickness * 0.75)
            painter.drawEllipse(QPointF(_snap(cx), _snap(cy)), radius, radius)

    elif shape == "Punto":
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(color))
        radius = max(1.5, size / 3)
        painter.drawEllipse(QPointF(_snap(cx), _snap(cy)), radius, radius)

    elif shape == "Círculo":
        _outline_pen(painter, color, thickness)
        painter.drawEllipse(QPointF(cx, cy), size, size)

    elif shape == "T":
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(color))
        t = max(1.0, _snap(thickness))
        s = max(0.0, _snap(size))
        g = max(0.0, _snap(gap))
        x = _snap(cx)
        y = _snap(cy)
        painter.drawRect(QRectF(_snap(x - s), _snap(y - g - t), 2.0 * s, t))
        painter.drawRect(QRectF(_snap(x - t / 2.0), _snap(y - g), t, s + g))

    elif shape == "Chevron":
        _outline_pen(painter, color, thickness)
        painter.drawLine(QPointF(cx - size, cy + size / 2), QPointF(cx, cy - size / 2))
        painter.drawLine(QPointF(cx, cy - size / 2), QPointF(cx + size, cy + size / 2))

    elif shape == "Cuadrado":
        _outline_pen(painter, color, thickness)
        s = max(1.0, _snap(size))
        painter.drawRect(QRectF(_snap(cx - s), _snap(cy - s), 2.0 * s, 2.0 * s))

    elif shape == "Rombo":
        _outline_pen(painter, color, thickness)
        points = [
            QPointF(cx, cy - size),
            QPointF(cx + size, cy),
            QPointF(cx, cy + size),
            QPointF(cx - size, cy),
        ]
        painter.drawPolygon(QPolygonF(points))


def _outline_pen(painter: QPainter, color: QColor, thickness: float) -> None:
    pen = QPen(color, thickness)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    painter.setPen(pen)
    painter.setBrush(Qt.BrushStyle.NoBrush)
