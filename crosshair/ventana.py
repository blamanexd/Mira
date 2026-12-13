"""Utilidades de ventana para Windows (traer el panel al frente)."""

from __future__ import annotations

import ctypes
from ctypes import wintypes

_user32 = ctypes.WinDLL("user32", use_last_error=True)
_kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

SW_RESTORE = 9
VK_MENU = 0x12
KEYEVENTF_KEYUP = 0x0002

_user32.GetForegroundWindow.restype = wintypes.HWND
_user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
_user32.GetWindowThreadProcessId.restype = wintypes.DWORD
_user32.SetForegroundWindow.argtypes = [wintypes.HWND]
_user32.SetForegroundWindow.restype = wintypes.BOOL
_user32.BringWindowToTop.argtypes = [wintypes.HWND]
_user32.BringWindowToTop.restype = wintypes.BOOL
_user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
_user32.ShowWindow.restype = wintypes.BOOL
_user32.AttachThreadInput.argtypes = [wintypes.DWORD, wintypes.DWORD, wintypes.BOOL]
_user32.AttachThreadInput.restype = wintypes.BOOL
_user32.keybd_event.argtypes = [wintypes.BYTE, wintypes.BYTE, wintypes.DWORD, ctypes.c_size_t]
_user32.keybd_event.restype = None

_kernel32.GetCurrentThreadId.restype = wintypes.DWORD

try:
    _user32.SwitchToThisWindow.argtypes = [wintypes.HWND, wintypes.BOOL]
    _user32.SwitchToThisWindow.restype = None
    _HAY_SWITCH = True
except AttributeError:  # Windows muy antiguo
    _HAY_SWITCH = False


def traer_al_frente(widget) -> bool:
    """Muestra y activa una ventana aunque otra app tenga el primer plano.

    Windows bloquea SetForegroundWindow si el proceso no recibio la ultima
    entrada del usuario. Se prueban tres caminos, del menos al mas intrusivo:
    1. compartir la cola de entrada con el hilo que tiene el primer plano;
    2. simular una pulsacion de ALT para desbloquear el cambio;
    3. SwitchToThisWindow, el mismo mecanismo de Alt+Tab.
    """
    hwnd = wintypes.HWND(int(widget.winId()))
    _user32.ShowWindow(hwnd, SW_RESTORE)
    _user32.BringWindowToTop(hwnd)
    if _user32.SetForegroundWindow(hwnd):
        return True

    # 1) Compartir la cola de entrada con el hilo en primer plano.
    hilo_actual = _kernel32.GetCurrentThreadId()
    primer_plano = _user32.GetForegroundWindow()
    if primer_plano:
        hilo_frente = _user32.GetWindowThreadProcessId(primer_plano, None)
        if hilo_frente and hilo_frente != hilo_actual:
            if _user32.AttachThreadInput(hilo_actual, hilo_frente, True):
                try:
                    if _user32.SetForegroundWindow(hwnd):
                        return True
                finally:
                    _user32.AttachThreadInput(hilo_actual, hilo_frente, False)

    # 2) Truco de ALT: una pulsacion desbloquea el primer plano.
    _user32.keybd_event(VK_MENU, 0, 0, 0)
    try:
        if _user32.SetForegroundWindow(hwnd):
            return True
    finally:
        _user32.keybd_event(VK_MENU, 0, KEYEVENTF_KEYUP, 0)

    # 3) Mismo mecanismo que Alt+Tab.
    if _HAY_SWITCH:
        _user32.SwitchToThisWindow(hwnd, True)
        return _user32.GetForegroundWindow() == hwnd
    return False
