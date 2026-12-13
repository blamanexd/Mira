"""Medidor de FPS por duplicacion de escritorio (DXGI), sin tocar el juego.

Solo cuenta los cuadros que el escritorio presenta en pantalla; no copia
pixeles, no inyecta codigo y no pide permisos de administrador.
"""

from __future__ import annotations

import ctypes
import threading
import time
from ctypes import wintypes
from pathlib import Path

from PySide6.QtCore import QThread, Signal

_d3d11 = ctypes.WinDLL("d3d11")
_user32 = ctypes.WinDLL("user32", use_last_error=True)
_kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
_ole32 = ctypes.WinDLL("ole32")

D3D_DRIVER_TYPE_HARDWARE = 1
D3D11_SDK_VERSION = 7
FEATURE_LEVELS = (ctypes.c_int * 1)(0xB000)  # 11_0

DXGI_ERROR_WAIT_TIMEOUT = 0x887A0027
DXGI_ERROR_ACCESS_LOST = 0x887A0026
DXGI_ERROR_INVALID_CALL = 0x887A0001
_ERRORES_RECREAR = {DXGI_ERROR_ACCESS_LOST, DXGI_ERROR_INVALID_CALL}

_PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
_COINIT_MULTITHREADED = 0x2

_user32.GetForegroundWindow.restype = wintypes.HWND
_user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
_user32.GetWindowThreadProcessId.restype = wintypes.DWORD
_kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
_kernel32.OpenProcess.restype = wintypes.HANDLE
_kernel32.QueryFullProcessImageNameW.argtypes = [
    wintypes.HANDLE,
    wintypes.DWORD,
    wintypes.LPWSTR,
    ctypes.POINTER(wintypes.DWORD),
]
_kernel32.QueryFullProcessImageNameW.restype = wintypes.BOOL
_kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
_kernel32.CloseHandle.restype = wintypes.BOOL


class _GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", wintypes.DWORD),
        ("Data2", wintypes.WORD),
        ("Data3", wintypes.WORD),
        ("Data4", ctypes.c_ubyte * 8),
    ]


def _guid(texto: str) -> _GUID:
    p = texto.strip("{}").split("-")
    return _GUID(
        int(p[0], 16),
        int(p[1], 16),
        int(p[2], 16),
        (ctypes.c_ubyte * 8)(*bytes.fromhex(p[3] + p[4])),
    )


_IID_IDXGIDEVICE = _guid("54ec77fa-1377-44e6-8c32-88fd5f44c84c")
_IID_IDXGIOUTPUT1 = _guid("00cddea8-939b-4b83-a340-a685226666cc")


class _FrameInfo(ctypes.Structure):
    _fields_ = [
        ("LastPresentTime", ctypes.c_longlong),
        ("LastMouseUpdateTime", ctypes.c_longlong),
        ("AccumulatedFrames", ctypes.c_uint),
        ("RectsCoalesced", wintypes.BOOL),
        ("ProtectedContentMaskedOut", wintypes.BOOL),
        ("PointerPositionX", ctypes.c_int),
        ("PointerPositionY", ctypes.c_int),
        ("PointerShapeBufferSize", ctypes.c_uint),
    ]


def _hr(valor: int) -> int:
    return ctypes.c_long(valor).value


def _call(puntero, indice: int, tipos: list, args: list) -> int:
    vtable = ctypes.cast(puntero, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p)))[0]
    funcion = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, *tipos)(vtable[indice])
    return funcion(puntero, *args)


def _release(puntero) -> None:
    if puntero:
        _call(puntero, 2, [], [])


class _Duplicador:
    """Duplicador de un monitor; solo se usa para saber cuando hay cuadro nuevo."""

    def __init__(self, salida: int = 0):
        self._device = ctypes.c_void_p()
        self._dup = ctypes.c_void_p()
        self._abierto = False
        self._crear(max(0, int(salida)))

    # ------------------------------------------------------------------ setup
    def _crear(self, salida: int) -> None:
        device = ctypes.c_void_p()
        nivel = ctypes.c_int()
        contexto = ctypes.c_void_p()
        res = _d3d11.D3D11CreateDevice(
            None,
            D3D_DRIVER_TYPE_HARDWARE,
            None,
            0,
            FEATURE_LEVELS,
            1,
            D3D11_SDK_VERSION,
            ctypes.byref(device),
            ctypes.byref(nivel),
            ctypes.byref(contexto),
        )
        if _hr(res) < 0:
            raise OSError(f"D3D11CreateDevice 0x{res & 0xFFFFFFFF:08X}")

        dxgi_device = ctypes.c_void_p()
        res = _call(
            device,
            0,
            [ctypes.POINTER(_GUID), ctypes.POINTER(ctypes.c_void_p)],
            [ctypes.byref(_IID_IDXGIDEVICE), ctypes.byref(dxgi_device)],
        )
        if _hr(res) < 0:
            _release(device)
            raise OSError(f"IDXGIDevice 0x{res & 0xFFFFFFFF:08X}")

        adapter = ctypes.c_void_p()
        res = _call(dxgi_device, 7, [ctypes.POINTER(ctypes.c_void_p)], [ctypes.byref(adapter)])
        if _hr(res) < 0:
            _release(dxgi_device)
            _release(device)
            raise OSError(f"GetAdapter 0x{res & 0xFFFFFFFF:08X}")

        out = ctypes.c_void_p()
        res = _call(
            adapter,
            7,
            [ctypes.c_uint, ctypes.POINTER(ctypes.c_void_p)],
            [salida, ctypes.byref(out)],
        )
        if _hr(res) < 0:
            _release(adapter)
            _release(dxgi_device)
            _release(device)
            raise OSError(f"EnumOutputs({salida}) 0x{res & 0xFFFFFFFF:08X}")

        out1 = ctypes.c_void_p()
        res = _call(
            out,
            0,
            [ctypes.POINTER(_GUID), ctypes.POINTER(ctypes.c_void_p)],
            [ctypes.byref(_IID_IDXGIOUTPUT1), ctypes.byref(out1)],
        )
        if _hr(res) < 0:
            _release(out)
            _release(adapter)
            _release(dxgi_device)
            _release(device)
            raise OSError(f"IDXGIOutput1 0x{res & 0xFFFFFFFF:08X}")

        dup = ctypes.c_void_p()
        res = _call(
            out1,
            22,
            [ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)],
            [device, ctypes.byref(dup)],
        )
        for puntero in (out1, out, adapter, dxgi_device, contexto):
            _release(puntero)
        if _hr(res) < 0:
            _release(device)
            raise OSError(f"DuplicateOutput 0x{res & 0xFFFFFFFF:08X}")

        self._device = device
        self._dup = dup
        self._info = _FrameInfo()
        self._recurso = ctypes.c_void_p()
        self._abierto = True

    # ------------------------------------------------------------------ uso
    def cuadro(self, espera_ms: int = 400) -> int:
        """Devuelve 0 si hubo cuadro nuevo, o el HRESULT del intento."""
        self._recurso = ctypes.c_void_p()
        res = _hr(
            _call(
                self._dup,
                8,
                [ctypes.c_uint, ctypes.POINTER(_FrameInfo), ctypes.POINTER(ctypes.c_void_p)],
                [espera_ms, ctypes.byref(self._info), ctypes.byref(self._recurso)],
            )
        )
        if res == 0:
            _release(self._recurso)
            self._recurso = ctypes.c_void_p()
            _call(self._dup, 14, [], [])
        return res

    def cerrar(self) -> None:
        if not self._abierto:
            return
        self._abierto = False
        _release(self._dup)
        _release(self._device)
        self._dup = ctypes.c_void_p()
        self._device = ctypes.c_void_p()


def nombre_en_primer_plano() -> str:
    """Nombre del ejecutable con la ventana activa (sin extension)."""
    try:
        hwnd = _user32.GetForegroundWindow()
        if not hwnd:
            return ""
        pid = wintypes.DWORD(0)
        _user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if not pid.value:
            return ""
        handle = _kernel32.OpenProcess(_PROCESS_QUERY_LIMITED_INFORMATION, False, pid.value)
        if not handle:
            return ""
        try:
            buffer = ctypes.create_unicode_buffer(1024)
            tamano = wintypes.DWORD(len(buffer))
            if not _kernel32.QueryFullProcessImageNameW(handle, 0, buffer, ctypes.byref(tamano)):
                return ""
            return Path(buffer.value).stem
        finally:
            _kernel32.CloseHandle(handle)
    except OSError:
        return ""


class FpsSampler(QThread):
    """Hilo que mide cuadros mostrados y avisa dos veces por segundo."""

    muestra = Signal(float, str, bool)

    def __init__(self, salida: int = 0, hz: float = 0.0, parent=None):
        super().__init__(parent)
        self._salida = max(0, int(salida))
        self._salida_deseada = self._salida
        self._hz = max(0.0, float(hz))
        self._parar = threading.Event()

    # ------------------------------------------------------------------ API
    def set_salida(self, indice: int) -> None:
        self._salida_deseada = max(0, int(indice))

    def set_hz(self, hz: float) -> None:
        """Tope del contador: la tasa real del monitor (0 = sin tope)."""
        self._hz = max(0.0, float(hz))

    def detener(self) -> None:
        self._parar.set()
        if self.isRunning():
            self.wait(1500)

    # ------------------------------------------------------------------ hilo
    def run(self) -> None:  # noqa: D401
        _ole32.CoInitializeEx(None, _COINIT_MULTITHREADED)
        try:
            while not self._parar.is_set():
                if self._salida_deseada != self._salida:
                    self._salida = self._salida_deseada
                try:
                    duplicador = _Duplicador(self._salida)
                except OSError:
                    self.muestra.emit(0.0, "", False)
                    if self._parar.wait(2.0):
                        break
                    continue

                try:
                    self._medir(duplicador)
                finally:
                    duplicador.cerrar()

                if not self._parar.is_set():
                    self._parar.wait(1.0)
        finally:
            _ole32.CoUninitialize()

    def _medir(self, duplicador: _Duplicador) -> None:
        inicio = time.perf_counter()
        cuadros = 0
        while not self._parar.is_set():
            if self._salida_deseada != self._salida:
                return
            res = duplicador.cuadro(400)
            if res == 0:
                cuadros += 1
            elif res == DXGI_ERROR_WAIT_TIMEOUT:
                pass
            else:
                self.muestra.emit(0.0, "", False)
                return

            ahora = time.perf_counter()
            transcurrido = ahora - inicio
            if transcurrido >= 0.5:
                fps = cuadros / transcurrido
                if self._hz > 0.0:
                    fps = min(fps, self._hz)
                self.muestra.emit(fps, nombre_en_primer_plano(), True)
                inicio = ahora
                cuadros = 0
