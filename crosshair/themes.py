"""Temas de color del panel (estilo OpenCode y otras paletas)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Theme:
    key: str
    name: str
    bg: str
    card: str
    field: str
    border: str
    text: str
    muted: str
    accent: str
    on_accent: str


THEMES: list[Theme] = [
    Theme(
        key="opencode",
        name="OpenCode",
        bg="#0a0a0a",
        card="#141414",
        field="#1e1e1e",
        border="#323232",
        text="#eeeeee",
        muted="#8a8a8a",
        accent="#fab283",
        on_accent="#1a1a1a",
    ),
    Theme(
        key="medianoche",
        name="Medianoche",
        bg="#0a0f1c",
        card="#111a2b",
        field="#18243a",
        border="#24344f",
        text="#e8eefc",
        muted="#8fa3c4",
        accent="#5c9cf5",
        on_accent="#0a1424",
    ),
    Theme(
        key="bosque",
        name="Bosque",
        bg="#0b1210",
        card="#12201a",
        field="#182b23",
        border="#244034",
        text="#e6f2ea",
        muted="#8fae9d",
        accent="#7fd88f",
        on_accent="#0d1a13",
    ),
    Theme(
        key="ciruela",
        name="Ciruela",
        bg="#120e18",
        card="#1b1524",
        field="#241b30",
        border="#362a46",
        text="#f0eaf8",
        muted="#a596b8",
        accent="#b18cf0",
        on_accent="#1a1024",
    ),
    Theme(
        key="claro",
        name="Claro",
        bg="#f2f2f2",
        card="#ffffff",
        field="#f0f0f0",
        border="#dcdcdc",
        text="#1a1a1a",
        muted="#6b6b6b",
        accent="#d68c27",
        on_accent="#ffffff",
    ),
]

DEFAULT_THEME = "opencode"


def get_theme(key: str | None) -> Theme:
    for theme in THEMES:
        if theme.key == key:
            return theme
    return THEMES[0]


def stylesheet(theme: Theme) -> str:
    """Hoja de estilos completa del panel para un tema."""
    return f"""
    QWidget {{
        background: {theme.bg};
        color: {theme.text};
        font-family: 'Segoe UI', 'Inter', sans-serif;
        font-size: 10pt;
    }}

    QGroupBox {{
        background: {theme.card};
        border: 1px solid {theme.border};
        border-radius: 12px;
        margin-top: 18px;
        padding: 14px 12px 10px 12px;
    }}
    QGroupBox::title {{
        subcontrol-origin: margin;
        subcontrol-position: top left;
        left: 14px;
        padding: 0 6px;
        color: {theme.muted};
        font-size: 8.5pt;
        font-weight: 600;
    }}

    QLabel {{
        background: transparent;
        color: {theme.text};
    }}
    QLabel#muted {{ color: {theme.muted}; }}
    QLabel#title {{
        font-size: 21pt;
        font-weight: 700;
        color: {theme.text};
    }}
    QLabel#subtitle {{ color: {theme.muted}; }}
    QLabel#fpsValue {{
        font-size: 26pt;
        font-weight: 700;
        color: {theme.accent};
    }}

    QPushButton {{
        background: {theme.field};
        color: {theme.text};
        border: 1px solid {theme.border};
        border-radius: 8px;
        padding: 7px 13px;
    }}
    QPushButton:hover {{ border-color: {theme.accent}; }}
    QPushButton:pressed {{ background: {theme.border}; }}
    QPushButton#primary {{
        background: {theme.accent};
        color: {theme.on_accent};
        border: 1px solid {theme.accent};
        font-weight: 600;
    }}
    QPushButton#primary:hover {{ border-color: {theme.text}; }}

    QComboBox {{
        background: {theme.field};
        border: 1px solid {theme.border};
        border-radius: 8px;
        padding: 6px 30px 6px 10px;
        min-height: 18px;
    }}
    QComboBox:hover {{ border-color: {theme.accent}; }}
    QComboBox::drop-down {{
        subcontrol-origin: padding;
        subcontrol-position: center right;
        width: 24px;
        border: none;
    }}
    QComboBox::down-arrow {{
        width: 0;
        height: 0;
        border-left: 4px solid transparent;
        border-right: 4px solid transparent;
        border-top: 5px solid {theme.muted};
    }}
    QComboBox QAbstractItemView {{
        background: {theme.card};
        border: 1px solid {theme.border};
        border-radius: 8px;
        padding: 4px;
        selection-background-color: {theme.accent};
        selection-color: {theme.on_accent};
        outline: none;
    }}

    QCheckBox {{ spacing: 9px; background: transparent; }}
    QCheckBox::indicator {{
        width: 17px;
        height: 17px;
        border-radius: 5px;
        border: 1px solid {theme.border};
        background: {theme.field};
    }}
    QCheckBox::indicator:hover {{ border-color: {theme.accent}; }}
    QCheckBox::indicator:checked {{
        background: {theme.accent};
        border-color: {theme.accent};
    }}

    QSlider {{ background: transparent; }}
    QSlider::groove:horizontal {{
        height: 4px;
        border-radius: 2px;
        background: {theme.field};
    }}
    QSlider::sub-page:horizontal {{
        height: 4px;
        border-radius: 2px;
        background: {theme.accent};
    }}
    QSlider::handle:horizontal {{
        width: 15px;
        height: 15px;
        margin: -6px 0;
        border-radius: 7px;
        background: {theme.text};
        border: 2px solid {theme.bg};
    }}
    QSlider::handle:horizontal:hover {{ background: {theme.accent}; }}

    QScrollArea {{ border: none; background: transparent; }}
    QScrollArea > QWidget > QWidget {{ background: transparent; }}

    QScrollBar:vertical {{
        background: transparent;
        width: 8px;
        margin: 2px;
    }}
    QScrollBar::handle:vertical {{
        background: {theme.border};
        border-radius: 4px;
        min-height: 30px;
    }}
    QScrollBar::handle:vertical:hover {{ background: {theme.muted}; }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: none; }}

    QToolTip {{
        background: {theme.card};
        color: {theme.text};
        border: 1px solid {theme.border};
        padding: 5px;
    }}
    """
