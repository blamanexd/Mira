"""Atajos de teclado globales usando RegisterHotKey de Windows."""

from __future__ import annotations

import ctypes
import ctypes.wintypes as wintypes

from PySide6.QtCore import QAbstractNativeEventFilter

WM_HOTKEY = 0x0312
MOD_NOREPEAT = 0x4000

VK_CODES = {f"F{i}": 0x6F + i for i in range(1, 13)}  # F1 = 0x70 ... F12 = 0x7B


class _HotkeyFilter(QAbstractNativeEventFilter):
    def __init__(self, hotkey_id: int, callback):
        super().__init__()
        self._id = hotkey_id
        self._callback = callback

    def nativeEventFilter(self, event_type, message):  # noqa: N802 (API de Qt)
        if event_type not in (b"windows_generic_MSG", b"windows_dispatcher_MSG"):
            return False, 0
        try:
            msg = wintypes.MSG.from_address(int(message))
        except (TypeError, ValueError):
            return False, 0
        if msg.message == WM_HOTKEY and msg.wParam == self._id:
            self._callback()
            return True, 0
        return False, 0


class HotkeyManager:
    _next_id = 0xB000

    def __init__(self, app, callback):
        self._app = app
        self._callback = callback
        HotkeyManager._next_id += 1
        self._id = HotkeyManager._next_id
        self._registered: list[int] = []
        self._filter = _HotkeyFilter(self._id, self._callback)
        app.installNativeEventFilter(self._filter)

    def register(self, key_name: str) -> bool:
        vk = VK_CODES.get(key_name.upper())
        if vk is None:
            return False
        self.unregister()
        if ctypes.windll.user32.RegisterHotKey(None, self._id, MOD_NOREPEAT, vk):
            self._registered.append(self._id)
            return True
        return False

    def unregister(self) -> None:
        for hotkey_id in self._registered:
            ctypes.windll.user32.UnregisterHotKey(None, hotkey_id)
        self._registered.clear()
