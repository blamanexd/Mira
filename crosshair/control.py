"""Panel de control de la mira."""

from __future__ import annotations

import ctypes

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QGuiApplication
from PySide6.QtWidgets import (
    QCheckBox,
    QColorDialog,
    QComboBox,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from .config import FPS_POSITIONS, NEON_COLORS, SHAPES, Settings
from .themes import THEMES, get_theme, stylesheet

VERSION = "1.1"


def _slider_row(minimum: int, maximum: int) -> tuple[QWidget, QSlider, QLabel]:
    """Fila: slider + etiqueta con el valor actual."""
    container = QWidget()
    row = QHBoxLayout(container)
    row.setContentsMargins(0, 0, 0, 0)
    row.setSpacing(10)
    slider = QSlider(Qt.Orientation.Horizontal)
    slider.setRange(minimum, maximum)
    value_label = QLabel("0")
    value_label.setObjectName("muted")
    value_label.setMinimumWidth(34)
    value_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
    row.addWidget(slider, 1)
    row.addWidget(value_label)
    return container, slider, value_label


class ControlPanel(QWidget):
    def __init__(self, settings: Settings, overlay):
        super().__init__()
        self.settings = settings
        self.overlay = overlay
        self.sampler = None
        self._loading = True
        self._color_buttons: dict[str, QPushButton] = {}

        self.setWindowTitle("Mira · Panel de control")
        self.setMinimumWidth(440)
        self.resize(470, 980)
        self._build()
        self._sync_from_settings()
        self._loading = False
        self._connect()

    # ------------------------------------------------------------------ UI
    def _build(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(18, 12, 18, 14)
        layout.setSpacing(10)
        scroll.setWidget(content)
        outer.addWidget(scroll)

        # Encabezado ---------------------------------------------------------
        header = QHBoxLayout()
        header.setSpacing(12)
        titles = QVBoxLayout()
        titles.setSpacing(0)
        title = QLabel("Mira")
        title.setObjectName("title")
        subtitle = QLabel("Mira para juegos · Windows")
        subtitle.setObjectName("subtitle")
        titles.addWidget(title)
        titles.addWidget(subtitle)
        header.addLayout(titles)
        header.addStretch(1)
        version = QLabel(f"v{VERSION}")
        version.setObjectName("muted")
        header.addWidget(version, 0, Qt.AlignmentFlag.AlignTop)
        layout.addLayout(header)

        # Aspecto ------------------------------------------------------------
        aspect_group = QGroupBox("Aspecto")
        aspect_form = QFormLayout(aspect_group)
        aspect_form.setSpacing(10)
        aspect_form.setVerticalSpacing(8)

        self.theme_box = QComboBox()
        for theme in THEMES:
            self.theme_box.addItem(theme.name, theme.key)

        self.shape_box = QComboBox()
        self.shape_box.addItems(SHAPES)

        picker = QWidget()
        picker_layout = QVBoxLayout(picker)
        picker_layout.setContentsMargins(0, 0, 0, 0)
        picker_layout.setSpacing(8)
        self.color_grid = QGridLayout()
        self.color_grid.setContentsMargins(0, 0, 0, 0)
        self.color_grid.setSpacing(6)
        picker_layout.addLayout(self.color_grid)

        aspect_form.addRow("Tema", self.theme_box)
        aspect_form.addRow("Forma", self.shape_box)
        aspect_form.addRow("Color", picker)

        self.outline_check = QCheckBox("Contorno oscuro (mejor visibilidad)")
        aspect_form.addRow(self.outline_check)
        layout.addWidget(aspect_group)

        # Geometría ----------------------------------------------------------
        geometry_group = QGroupBox("Geometría")
        geometry_form = QFormLayout(geometry_group)
        geometry_form.setSpacing(10)
        geometry_form.setVerticalSpacing(6)

        size_row, self.size_slider, self.size_label = _slider_row(4, 40)
        thick_row, self.thick_slider, self.thick_label = _slider_row(1, 8)
        gap_row, self.gap_slider, self.gap_label = _slider_row(0, 20)
        opacity_row, self.opacity_slider, self.opacity_label = _slider_row(10, 100)
        offsetx_row, self.offsetx_slider, self.offsetx_label = _slider_row(-300, 300)
        offsety_row, self.offsety_slider, self.offsety_label = _slider_row(-300, 300)

        geometry_form.addRow("Tamaño", size_row)
        geometry_form.addRow("Grosor", thick_row)
        geometry_form.addRow("Separación", gap_row)
        geometry_form.addRow("Opacidad %", opacity_row)
        geometry_form.addRow("Desplaz. X", offsetx_row)
        geometry_form.addRow("Desplaz. Y", offsety_row)
        layout.addWidget(geometry_group)

        # Opciones -----------------------------------------------------------
        options_group = QGroupBox("Opciones")
        options_form = QFormLayout(options_group)
        options_form.setSpacing(10)
        options_form.setVerticalSpacing(8)

        self.visible_check = QCheckBox("Mostrar mira")
        self.screen_box = QComboBox()
        for index, screen in enumerate(QGuiApplication.screens()):
            geometry = screen.geometry()
            self.screen_box.addItem(
                f"Pantalla {index + 1} · {geometry.width()}×{geometry.height()}", index
            )

        options_form.addRow(self.visible_check)
        options_form.addRow("Monitor", self.screen_box)
        layout.addWidget(options_group)

        # Rendimiento --------------------------------------------------------
        fps_group = QGroupBox("Rendimiento")
        fps_layout = QVBoxLayout(fps_group)
        fps_layout.setSpacing(8)

        self.fps_check = QCheckBox("Mostrar FPS en pantalla  (F7)")
        fps_layout.addWidget(self.fps_check)

        self.fps_pos_box = QComboBox()
        for etiqueta, clave in FPS_POSITIONS:
            self.fps_pos_box.addItem(etiqueta, clave)
        pos_row = QHBoxLayout()
        pos_row.setSpacing(10)
        pos_label = QLabel("Posición")
        pos_label.setObjectName("muted")
        pos_row.addWidget(pos_label)
        pos_row.addWidget(self.fps_pos_box, 1)
        fps_layout.addLayout(pos_row)

        readout = QHBoxLayout()
        readout.setSpacing(10)
        self.fps_value = QLabel("—")
        self.fps_value.setObjectName("fpsValue")
        self.fps_value.setMinimumWidth(84)
        column = QVBoxLayout()
        column.setSpacing(0)
        self.fps_app = QLabel("Sin medición todavía")
        self.fps_app.setObjectName("muted")
        unit = QLabel("FPS mostrados en pantalla")
        unit.setObjectName("muted")
        column.addWidget(self.fps_app)
        column.addWidget(unit)
        readout.addWidget(self.fps_value, 0, Qt.AlignmentFlag.AlignVCenter)
        readout.addLayout(column, 1)
        fps_layout.addLayout(readout)

        note = QLabel(
            "El juego debe ir en ventana sin bordes o en ventana completa. "
            "Mira solo cuenta los cuadros que el escritorio muestra: no inyecta "
            "nada en el juego ni pide permisos de administrador."
        )
        note.setObjectName("muted")
        note.setWordWrap(True)
        fps_layout.addWidget(note)
        layout.addWidget(fps_group)

        # Botones ------------------------------------------------------------
        buttons = QHBoxLayout()
        self.reset_btn = QPushButton("Restablecer")
        self.hide_btn = QPushButton("Ocultar panel")
        self.hide_btn.setObjectName("primary")
        self.quit_btn = QPushButton("Salir")
        buttons.addWidget(self.reset_btn)
        buttons.addStretch(1)
        buttons.addWidget(self.hide_btn)
        buttons.addWidget(self.quit_btn)
        layout.addLayout(buttons)

        self._rebuild_swatches()

    def _connect(self) -> None:
        self.theme_box.currentIndexChanged.connect(self._theme_changed)
        self.shape_box.currentIndexChanged.connect(self._changed)
        self.size_slider.valueChanged.connect(self._changed)
        self.thick_slider.valueChanged.connect(self._changed)
        self.gap_slider.valueChanged.connect(self._changed)
        self.opacity_slider.valueChanged.connect(self._changed)
        self.offsetx_slider.valueChanged.connect(self._changed)
        self.offsety_slider.valueChanged.connect(self._changed)
        self.outline_check.toggled.connect(self._changed)
        self.visible_check.toggled.connect(self._changed)
        self.fps_check.toggled.connect(self._changed)
        self.fps_pos_box.currentIndexChanged.connect(self._changed)
        self.screen_box.currentIndexChanged.connect(self._changed)
        self.reset_btn.clicked.connect(self._reset)
        self.hide_btn.clicked.connect(self.hide)
        self.quit_btn.clicked.connect(self._quit)

    # --------------------------------------------------------------- colores
    def _rebuild_swatches(self) -> None:
        while self.color_grid.count():
            item = self.color_grid.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        self._color_buttons.clear()

        colores = [(nombre, hexv.upper()) for nombre, hexv in NEON_COLORS]
        actual = self.settings.color.upper()
        if actual not in {hexv for _, hexv in colores}:
            colores.append(("Personalizado", actual))

        for indice, (nombre, hexv) in enumerate(colores):
            boton = QPushButton()
            boton.setFixedSize(26, 26)
            boton.setCursor(Qt.CursorShape.PointingHandCursor)
            boton.setToolTip(nombre)
            boton.clicked.connect(lambda _=False, valor=hexv: self._apply_color(valor))
            self._color_buttons[hexv] = boton
            self.color_grid.addWidget(boton, indice // 5, indice % 5)

        self.custom_btn = QPushButton("+")
        self.custom_btn.setFixedSize(26, 26)
        self.custom_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.custom_btn.setToolTip("Elegir otro color")
        self.custom_btn.clicked.connect(self._pick_color)
        self.color_grid.addWidget(self.custom_btn, len(colores) // 5, len(colores) % 5)
        self._update_swatches()

    def _update_swatches(self) -> None:
        theme = get_theme(self.settings.theme)
        actual = self.settings.color.upper()
        for hexv, boton in self._color_buttons.items():
            borde = theme.text if hexv == actual else "transparent"
            boton.setStyleSheet(
                "QPushButton {"
                f"background: {hexv};"
                f"border: 2px solid {borde};"
                "border-radius: 13px;"
                "}"
                f"QPushButton:hover {{ border: 2px solid {theme.muted}; }}"
            )
        self.custom_btn.setStyleSheet(
            "QPushButton {"
            f"background: {theme.field}; color: {theme.text};"
            f"border: 1px solid {theme.border}; border-radius: 13px;"
            "font-size: 18px; font-weight: 600; padding: 0;"
            "}"
            f"QPushButton:hover {{ border: 1px solid {theme.accent}; }}"
        )

    def _apply_color(self, valor: str) -> None:
        self.settings.color = valor
        self._save_and_refresh()
        self._rebuild_swatches()

    def _pick_color(self) -> None:
        color = QColorDialog.getColor(QColor(self.settings.color), self, "Elige el color de la mira")
        if not color.isValid():
            return
        self._apply_color(color.name().upper())

    # ------------------------------------------------------------------ temas
    def _theme_changed(self) -> None:
        if self._loading:
            return
        self.settings.theme = self.theme_box.currentData() or self.settings.theme
        self._save_and_refresh(reload_theme=True)

    def _apply_theme(self) -> None:
        self.setStyleSheet(stylesheet(get_theme(self.settings.theme)))
        if self._color_buttons:
            self._update_swatches()
        self._apply_titlebar()

    def _apply_titlebar(self) -> None:
        """Barra de titulo de Windows en oscuro o claro segun el tema."""
        theme = get_theme(self.settings.theme)
        try:
            rgb = int(theme.bg[1:], 16)
            brillo = (
                ((rgb >> 16) & 0xFF) * 0.299
                + ((rgb >> 8) & 0xFF) * 0.587
                + (rgb & 0xFF) * 0.114
            )
            oscuro = ctypes.c_int(1 if brillo < 128 else 0)
            hwnd = int(self.winId())
            for atributo in (20, 19):  # Windows 11/10 2004+ y Windows 10 1809+
                ctypes.windll.dwmapi.DwmSetWindowAttribute(
                    hwnd, atributo, ctypes.byref(oscuro), ctypes.sizeof(oscuro)
                )
        except (OSError, ValueError):
            pass

    # ------------------------------------------------------------ interacción
    def _reset(self) -> None:
        self._loading = True
        self._sync_from_settings(Settings())
        self._loading = False
        self._changed()

    def _quit(self) -> None:
        from PySide6.QtWidgets import QApplication

        QApplication.exit(0)

    def toggle_visible(self) -> None:
        """Mostrar/ocultar la mira (checkbox y atajo global)."""
        self.visible_check.setChecked(not self.visible_check.isChecked())

    def toggle_fps(self) -> None:
        """Mostrar/ocultar el contador de FPS (atajo global F7)."""
        self.fps_check.setChecked(not self.fps_check.isChecked())

    def attach_sampler(self, sampler) -> None:
        self.sampler = sampler
        sampler.muestra.connect(self._on_fps)

    def _on_fps(self, fps: float, app: str, valido: bool) -> None:
        if valido and fps >= 1.0:
            self.fps_value.setText(f"{fps:.0f}")
            self.fps_app.setText(app or "Escritorio")
        else:
            self.fps_value.setText("—")
            self.fps_app.setText("No disponible (pantalla completa exclusiva)")

    # ------------------------------------------------------------- sincronía
    def _sync_from_settings(self, settings: Settings | None = None) -> None:
        s = settings or self.settings

        theme_index = self.theme_box.findData(s.theme)
        self.theme_box.setCurrentIndex(max(0, theme_index))

        index = self.shape_box.findText(s.shape)
        self.shape_box.setCurrentIndex(max(0, index))

        self.size_slider.setValue(s.size)
        self.thick_slider.setValue(s.thickness)
        self.gap_slider.setValue(s.gap)
        self.opacity_slider.setValue(s.opacity)
        self.offsetx_slider.setValue(s.offset_x)
        self.offsety_slider.setValue(s.offset_y)
        self.outline_check.setChecked(s.outline)
        self.visible_check.setChecked(s.visible)
        self.fps_check.setChecked(s.show_fps)
        pos_index = self.fps_pos_box.findData(s.fps_position)
        self.fps_pos_box.setCurrentIndex(max(0, pos_index))
        screen_index = self.screen_box.findData(s.screen)
        self.screen_box.setCurrentIndex(max(0, screen_index))

        self._update_labels()
        self._apply_theme()
        self._rebuild_swatches()

    def _update_labels(self) -> None:
        self.size_label.setText(str(self.size_slider.value()))
        self.thick_label.setText(str(self.thick_slider.value()))
        self.gap_label.setText(str(self.gap_slider.value()))
        self.opacity_label.setText(str(self.opacity_slider.value()))
        self.offsetx_label.setText(str(self.offsetx_slider.value()))
        self.offsety_label.setText(str(self.offsety_slider.value()))

    def _save_and_refresh(self, reload_theme: bool = False) -> None:
        self.settings.save()
        if reload_theme:
            self._apply_theme()
        self.overlay.refresh()

    def _changed(self) -> None:
        if self._loading:
            return
        s = self.settings
        s.shape = self.shape_box.currentText()
        s.size = self.size_slider.value()
        s.thickness = self.thick_slider.value()
        s.gap = self.gap_slider.value()
        s.opacity = self.opacity_slider.value()
        s.offset_x = self.offsetx_slider.value()
        s.offset_y = self.offsety_slider.value()
        s.outline = self.outline_check.isChecked()
        s.visible = self.visible_check.isChecked()
        s.show_fps = self.fps_check.isChecked()
        s.fps_position = self.fps_pos_box.currentData() or s.fps_position
        screen_data = self.screen_box.currentData()
        s.screen = 0 if screen_data is None else int(screen_data)
        self._save_and_refresh()
        self._update_labels()

    # --------------------------------------------------------------- ventana
    def closeEvent(self, event) -> None:  # noqa: N802 (API de Qt)
        event.ignore()
        self.hide()
