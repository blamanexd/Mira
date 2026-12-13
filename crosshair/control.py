"""Panel de control de la mira."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QGuiApplication
from PySide6.QtWidgets import (
    QCheckBox,
    QColorDialog,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from .config import NEON_COLORS, SHAPES, Settings


def _slider_row(minimum: int, maximum: int) -> tuple[QWidget, QSlider, QLabel]:
    """Fila: slider + etiqueta con el valor actual."""
    container = QWidget()
    row = QHBoxLayout(container)
    row.setContentsMargins(0, 0, 0, 0)
    slider = QSlider(Qt.Orientation.Horizontal)
    slider.setRange(minimum, maximum)
    value_label = QLabel("0")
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
        self._loading = True

        self.setWindowTitle("Mira · Panel de control")
        self.setMinimumWidth(360)
        self._build()
        self._sync_from_settings()
        self._loading = False
        self._connect()

    # ------------------------------------------------------------------ UI
    def _build(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        # Forma y color -----------------------------------------------------
        shape_group = QGroupBox("Aspecto")
        shape_form = QFormLayout(shape_group)

        self.shape_box = QComboBox()
        self.shape_box.addItems(SHAPES)

        self.color_box = QComboBox()
        for name, hex_value in NEON_COLORS:
            self.color_box.addItem(name, hex_value)
        color_row = QWidget()
        color_layout = QHBoxLayout(color_row)
        color_layout.setContentsMargins(0, 0, 0, 0)
        self.custom_color_btn = QPushButton("Más colores…")
        color_layout.addWidget(self.color_box, 1)
        color_layout.addWidget(self.custom_color_btn)

        shape_form.addRow("Forma", self.shape_box)
        shape_form.addRow("Color", color_row)
        layout.addWidget(shape_group)

        # Geometría ----------------------------------------------------------
        geometry_group = QGroupBox("Geometría")
        geometry_form = QFormLayout(geometry_group)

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

        self.outline_check = QCheckBox("Contorno oscuro (mejor visibilidad)")
        self.visible_check = QCheckBox("Mostrar mira")
        self.screen_box = QComboBox()
        for index, screen in enumerate(QGuiApplication.screens()):
            geometry = screen.geometry()
            self.screen_box.addItem(
                f"Pantalla {index + 1} ({geometry.width()}×{geometry.height()})", index
            )

        options_form.addRow(self.outline_check)
        options_form.addRow(self.visible_check)
        options_form.addRow("Monitor", self.screen_box)
        layout.addWidget(options_group)

        # Botones ------------------------------------------------------------
        buttons = QHBoxLayout()
        self.reset_btn = QPushButton("Restablecer")
        self.hide_btn = QPushButton("Ocultar panel")
        self.quit_btn = QPushButton("Salir")
        buttons.addWidget(self.reset_btn)
        buttons.addStretch(1)
        buttons.addWidget(self.hide_btn)
        buttons.addWidget(self.quit_btn)
        layout.addLayout(buttons)

    def _connect(self) -> None:
        self.shape_box.currentIndexChanged.connect(self._changed)
        self.color_box.currentIndexChanged.connect(self._changed)
        self.custom_color_btn.clicked.connect(self._pick_color)
        self.size_slider.valueChanged.connect(self._changed)
        self.thick_slider.valueChanged.connect(self._changed)
        self.gap_slider.valueChanged.connect(self._changed)
        self.opacity_slider.valueChanged.connect(self._changed)
        self.offsetx_slider.valueChanged.connect(self._changed)
        self.offsety_slider.valueChanged.connect(self._changed)
        self.outline_check.toggled.connect(self._changed)
        self.visible_check.toggled.connect(self._changed)
        self.screen_box.currentIndexChanged.connect(self._changed)
        self.reset_btn.clicked.connect(self._reset)
        self.hide_btn.clicked.connect(self.hide)
        self.quit_btn.clicked.connect(self._quit)

    # ------------------------------------------------------------ interacción
    def _pick_color(self) -> None:
        color = QColorDialog.getColor(QColor(self.settings.color), self, "Elige el color de la mira")
        if not color.isValid():
            return
        hex_value = color.name().upper()
        index = self.color_box.findData(hex_value)
        if index < 0:
            self.color_box.addItem("Personalizado", hex_value)
            index = self.color_box.count() - 1
        self.color_box.setCurrentIndex(index)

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

    # ------------------------------------------------------------- sincronía
    def _sync_from_settings(self, settings: Settings | None = None) -> None:
        s = settings or self.settings

        index = self.shape_box.findText(s.shape)
        self.shape_box.setCurrentIndex(max(0, index))

        color_index = self.color_box.findData(s.color)
        if color_index < 0:
            self.color_box.addItem("Personalizado", s.color)
            color_index = self.color_box.count() - 1
        self.color_box.setCurrentIndex(color_index)

        self.size_slider.setValue(s.size)
        self.thick_slider.setValue(s.thickness)
        self.gap_slider.setValue(s.gap)
        self.opacity_slider.setValue(s.opacity)
        self.offsetx_slider.setValue(s.offset_x)
        self.offsety_slider.setValue(s.offset_y)
        self.outline_check.setChecked(s.outline)
        self.visible_check.setChecked(s.visible)
        screen_index = self.screen_box.findData(s.screen)
        self.screen_box.setCurrentIndex(max(0, screen_index))

        self._update_labels()

    def _update_labels(self) -> None:
        self.size_label.setText(str(self.size_slider.value()))
        self.thick_label.setText(str(self.thick_slider.value()))
        self.gap_label.setText(str(self.gap_slider.value()))
        self.opacity_label.setText(str(self.opacity_slider.value()))
        self.offsetx_label.setText(str(self.offsetx_slider.value()))
        self.offsety_label.setText(str(self.offsety_slider.value()))

    def _changed(self) -> None:
        if self._loading:
            return
        s = self.settings
        s.shape = self.shape_box.currentText()
        s.color = self.color_box.currentData() or s.color
        s.size = self.size_slider.value()
        s.thickness = self.thick_slider.value()
        s.gap = self.gap_slider.value()
        s.opacity = self.opacity_slider.value()
        s.offset_x = self.offsetx_slider.value()
        s.offset_y = self.offsety_slider.value()
        s.outline = self.outline_check.isChecked()
        s.visible = self.visible_check.isChecked()
        screen_data = self.screen_box.currentData()
        s.screen = 0 if screen_data is None else int(screen_data)
        s.save()
        self.overlay.refresh()
        self._update_labels()

    # --------------------------------------------------------------- ventana
    def closeEvent(self, event) -> None:  # noqa: N802 (API de Qt)
        event.ignore()
        self.hide()
