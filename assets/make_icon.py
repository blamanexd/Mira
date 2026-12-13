"""Genera el icono de la app: avatar estilizado inspirado en Chamber (Valorant).

Salida:
  assets/mira.png  (256px)
  assets/mira.ico  (16, 24, 32, 48, 64, 128, 256)
"""

from __future__ import annotations

import struct
from pathlib import Path

from PySide6.QtCore import QBuffer, QByteArray, QPointF, QRectF, Qt
from PySide6.QtGui import (
    QColor,
    QGuiApplication,
    QImage,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)

ASSETS = Path(__file__).resolve().parent
CANVAS = 256

SKIN = QColor("#E3AE81")
SKIN_SHADE = QColor("#C98F63")
HAIR = QColor("#241B16")
BEARD = QColor("#33241B")
SUIT = QColor("#23262D")
SUIT_DARK = QColor("#191B20")
SHIRT = QColor("#EDE8DE")
GOLD = QColor("#C9A14A")
BG_TOP = QColor("#1B2733")
BG_BOTTOM = QColor("#0E141B")
EYE = QColor("#191919")
MOUTH = QColor("#8C5A45")


def draw_icon(painter: QPainter) -> None:
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

    # Fondo redondeado con degradado
    bg = QRadialGradient(QPointF(96, 72), 260)
    bg.setColorAt(0.0, BG_TOP)
    bg.setColorAt(1.0, BG_BOTTOM)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(bg)
    painter.drawRoundedRect(QRectF(8, 8, 240, 240), 52, 52)

    # Hombros / traje
    suit = QPainterPath()
    suit.moveTo(24, 256)
    suit.cubicTo(48, 216, 92, 200, 128, 200)
    suit.cubicTo(164, 200, 208, 216, 232, 256)
    suit.closeSubpath()
    painter.setBrush(SUIT)
    painter.drawPath(suit)

    # Camisa
    shirt = QPainterPath()
    shirt.moveTo(112, 202)
    shirt.lineTo(144, 202)
    shirt.lineTo(128, 240)
    shirt.closeSubpath()
    painter.setBrush(SHIRT)
    painter.drawPath(shirt)

    # Corbata dorada
    tie = QPainterPath()
    tie.moveTo(126, 206)
    tie.lineTo(130, 206)
    tie.lineTo(133, 228)
    tie.lineTo(128, 238)
    tie.lineTo(123, 228)
    tie.closeSubpath()
    painter.setBrush(GOLD)
    painter.drawPath(tie)

    # Solapa con filo dorado
    pen = QPen(GOLD, 2.4)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    painter.setPen(pen)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawLine(QPointF(113, 204), QPointF(101, 232))
    painter.drawLine(QPointF(143, 204), QPointF(155, 232))

    # Cuello
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(SKIN_SHADE)
    painter.drawRoundedRect(QRectF(116, 172, 24, 36), 8, 8)

    # Orejas
    painter.setBrush(SKIN)
    painter.drawEllipse(QPointF(83, 124), 7, 11)
    painter.drawEllipse(QPointF(173, 124), 7, 11)

    # Pelo (base)
    painter.setBrush(HAIR)
    painter.drawEllipse(QPointF(128, 98), 48, 42)

    # Cara
    painter.setBrush(SKIN)
    painter.drawEllipse(QPointF(128, 120), 44, 52)

    # Barba (media luna sobre la mandíbula)
    beard = QPainterPath()
    beard.moveTo(90, 132)
    beard.quadTo(95, 170, 128, 172)
    beard.quadTo(161, 170, 166, 132)
    beard.quadTo(154, 152, 128, 156)
    beard.quadTo(102, 152, 90, 132)
    beard.closeSubpath()
    painter.setBrush(BEARD)
    painter.drawPath(beard)

    # Flequillo lateral (mechón)
    swoosh = QPainterPath()
    swoosh.moveTo(84, 112)
    swoosh.quadTo(86, 62, 128, 58)
    swoosh.quadTo(168, 58, 172, 106)
    swoosh.quadTo(164, 76, 132, 74)
    swoosh.quadTo(100, 74, 84, 112)
    swoosh.closeSubpath()
    painter.setBrush(HAIR)
    painter.drawPath(swoosh)

    # Cejas
    brow = QPen(HAIR, 4.2)
    brow.setCapStyle(Qt.PenCapStyle.RoundCap)
    painter.setPen(brow)
    painter.drawLine(QPointF(100, 103), QPointF(118, 100))
    painter.drawLine(QPointF(138, 100), QPointF(156, 103))

    # Ojos
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(EYE)
    painter.drawEllipse(QPointF(110, 116), 4.6, 5.6)
    painter.drawEllipse(QPointF(146, 116), 4.6, 5.6)

    # Nariz
    nose = QPen(SKIN_SHADE, 3)
    nose.setCapStyle(Qt.PenCapStyle.RoundCap)
    painter.setPen(nose)
    painter.drawPolyline([QPointF(128, 118), QPointF(125, 132), QPointF(131, 134)])

    # Boca
    mouth = QPen(MOUTH, 3)
    mouth.setCapStyle(Qt.PenCapStyle.RoundCap)
    painter.setPen(mouth)
    painter.drawLine(QPointF(121, 147), QPointF(136, 147))


def render() -> None:
    QGuiApplication([])
    image = QImage(CANVAS, CANVAS, QImage.Format.Format_ARGB32)
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    draw_icon(painter)
    painter.end()

    image.save(str(ASSETS / "mira.png"), "PNG")

    sizes = [16, 24, 32, 48, 64, 128, 256]
    pngs = []
    for size in sizes:
        scaled = image.scaled(
            size,
            size,
            Qt.AspectRatioMode.IgnoreAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        buffer = QBuffer()
        buffer.open(QBuffer.OpenModeFlag.WriteOnly)
        scaled.save(buffer, "PNG")
        pngs.append((size, bytes(buffer.data())))
        buffer.close()

    _write_ico(ASSETS / "mira.ico", pngs)
    print("Iconos generados:", ASSETS / "mira.png", "y", ASSETS / "mira.ico")


def _write_ico(path: Path, pngs: list[tuple[int, bytes]]) -> None:
    header = struct.pack("<HHH", 0, 1, len(pngs))
    entries = b""
    data = b""
    offset = 6 + 16 * len(pngs)
    for size, png in pngs:
        dimension = 0 if size >= 256 else size
        entries += struct.pack(
            "<BBBBHHII", dimension, dimension, 0, 0, 1, 32, len(png), offset
        )
        offset += len(png)
        data += png
    path.write_bytes(header + entries + data)


if __name__ == "__main__":
    render()
