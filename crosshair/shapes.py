"""Dibujo de las formas de la mira con QPainter."""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPen, QPolygonF


def _arm_rects(cx: float, cy: float, size: float, thickness: float, gap: float) -> list[QRectF]:
    half = thickness / 2
    return [
        QRectF(cx - half, cy - gap - size, thickness, size),  # arriba
        QRectF(cx - half, cy + gap, thickness, size),  # abajo
        QRectF(cx - gap - size, cy - half, size, thickness),  # izquierda
        QRectF(cx + gap, cy - half, size, thickness),  # derecha
    ]


def draw_crosshair(painter: QPainter, cx: float, cy: float, settings, color: QColor) -> None:
    """Dibuja la mira centrada en (cx, cy)."""
    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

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
            painter.drawEllipse(QPointF(cx, cy), radius, radius)

    elif shape == "Punto":
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(color))
        radius = max(1.5, size / 3)
        painter.drawEllipse(QPointF(cx, cy), radius, radius)

    elif shape == "Círculo":
        _outline_pen(painter, color, thickness)
        painter.drawEllipse(QPointF(cx, cy), size, size)

    elif shape == "T":
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(color))
        painter.drawRect(QRectF(cx - size, cy - gap - thickness, 2 * size, thickness))
        painter.drawRect(QRectF(cx - thickness / 2, cy, thickness, size + gap))

    elif shape == "Chevron":
        _outline_pen(painter, color, thickness)
        painter.drawLine(QPointF(cx - size, cy + size / 2), QPointF(cx, cy - size / 2))
        painter.drawLine(QPointF(cx, cy - size / 2), QPointF(cx + size, cy + size / 2))

    elif shape == "Cuadrado":
        _outline_pen(painter, color, thickness)
        painter.drawRect(QRectF(cx - size, cy - size, 2 * size, 2 * size))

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
