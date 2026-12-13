"""Atajos de teclado globales usando RegisterHotKey de Windows."""

from __future__ import annotations

import ctypes
import ctypes.wintypes as wintypes

from PySide6.QtCore import QAbstractNativeEventFilter

WM_HOTKEY = 0x0312
MOD_NOREPEAT = 0x4000

VK_CODES = {f"F{i}": 0x6F + i for i in range(1, 13)}  # F1 = 0x70 ... F12 = 0x7B


class _HotkeyFilter(QAbstractNativeEventFilter):
    def __init__(self, acciones: dict[int, object]):
        super().__init__()
        self._acciones = acciones

    def nativeEventFilter(self, event_type, message):  # noqa: N802 (API de Qt)
        if event_type not in (b"windows_generic_MSG", b"windows_dispatcher_MSG"):
            return False, 0
        try:
            msg = wintypes.MSG.from_address(int(message))
        except (TypeError, ValueError):
            return False, 0
        if msg.message == WM_HOTKEY:
            accion = self._acciones.get(int(msg.wParam))
            if accion is not None:
                accion()
                return True, 0
        return False, 0


class HotkeyManager:
    _next_id = 0xB000

    def __init__(self, app):
        self._app = app
        self._acciones: dict[int, object] = {}
        self._teclas: list[tuple[int, str]] = []
        self._filter = _HotkeyFilter(self._acciones)
        app.installNativeEventFilter(self._filter)

    def register(self, key_name: str, callback) -> bool:
        """Registra una tecla para una accion; devuelve si Windows la concedio."""
        vk = VK_CODES.get(key_name.upper())
        if vk is None:
            return False
        self.unregister(key_name)
        HotkeyManager._next_id += 1
        hotkey_id = HotkeyManager._next_id
        if ctypes.windll.user32.RegisterHotKey(None, hotkey_id, MOD_NOREPEAT, vk):
            self._acciones[hotkey_id] = callback
            self._teclas.append((hotkey_id, key_name.upper()))
            return True
        return False

    def unregister(self, key_name: str | None = None) -> None:
        for hotkey_id, tecla in list(self._teclas):
            if key_name is not None and tecla != key_name.upper():
                continue
            ctypes.windll.user32.UnregisterHotKey(None, hotkey_id)
            self._acciones.pop(hotkey_id, None)
            self._teclas.remove((hotkey_id, tecla))

    def unregister_all(self) -> None:
        self.unregister()
