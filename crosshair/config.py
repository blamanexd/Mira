"""Persistencia de la configuracion de la mira."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path

APP_NAME = "MiraCrosshair"
CONFIG_DIR = Path(os.environ.get("APPDATA", Path.home())) / APP_NAME
CONFIG_FILE = CONFIG_DIR / "settings.json"

SHAPES = [
    "Cruz",
    "Cruz con punto",
    "Punto",
    "Círculo",
    "T",
    "Chevron",
    "Cuadrado",
    "Rombo",
]

NEON_COLORS = [
    ("Verde", "#00FF00"),
    ("Magenta", "#FF00FF"),
    ("Cian", "#00FFFF"),
    ("Amarillo", "#FFFF00"),
    ("Rojo", "#FF0000"),
    ("Naranja", "#FF8C00"),
    ("Blanco", "#FFFFFF"),
]

FPS_POSITIONS = [
    ("Superior derecha", "superior-derecha"),
    ("Superior izquierda", "superior-izquierda"),
    ("Inferior derecha", "inferior-derecha"),
    ("Inferior izquierda", "inferior-izquierda"),
    ("Junto a la mira", "centro"),
]


@dataclass
class Settings:
    shape: str = "Cruz"
    color: str = "#00FF00"
    size: int = 12
    thickness: int = 2
    gap: int = 4
    offset_x: int = 0
    offset_y: int = 0
    opacity: int = 100
    outline: bool = True
    visible: bool = True
    screen: int = 0
    theme: str = "opencode"
    show_fps: bool = True
    fps_position: str = "superior-derecha"

    @classmethod
    def load(cls) -> "Settings":
        try:
            raw = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return cls()
        settings = cls()
        for key, value in raw.items():
            if hasattr(settings, key):
                setattr(settings, key, value)
        return settings

    def save(self) -> None:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        CONFIG_FILE.write_text(
            json.dumps(asdict(self), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
