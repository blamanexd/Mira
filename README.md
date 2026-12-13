# Mira

**Mira (crosshair) superpuesta para Windows.** Transparente, que no estorba al ratón
(*click-through*) y configurable: forma, color, tamaño, grosor, separación, opacidad,
contorno y desplazamiento fino.

- **Página del proyecto:** https://blamanexd.github.io/Mira/
- **Descargar (Windows 10/11):** https://github.com/blamanexd/Mira/releases/latest/download/Mira.exe
- **Versión:** 1.0
- **Licencia:** MIT

---

## 1. Qué hace

Dibuja una figura de mira en el centro de la pantalla, **por encima de cualquier ventana**.
Sirve cuando un programa no trae mira propia o cuando la suya no resulta cómoda.
No modifica juegos, no lee memoria de otros procesos, no inyecta código y no usa internet:
es una ventana transparente más, pintada encima del escritorio.

Formas incluidas: cruz, cruz con punto, punto, círculo, T, chevron, cuadrado y rombo.

## 2. Uso rápido

1. Descarga `Mira.exe` desde la página de *releases* (no necesita Python ni instalación).
2. Ábrelo: aparece el panel de ajustes y la mira encima de todo.
3. Ajusta y listo. **F8** muestra u oculta la mira; el icono queda en la bandeja del sistema.
4. Para salir: clic derecho en el icono de la bandeja → *Salir*.

La configuración se guarda en `%APPDATA%\MiraCrosshair\settings.json` y se recupera al abrir.

## 3. Ajustes disponibles

| Ajuste | Qué controla |
|---|---|
| Forma | Las ocho figuras de la lista |
| Color | Paleta neón (verde, magenta, cian, amarillo, rojo, naranja, blanco) o color personalizado |
| Tamaño | Longitud de los brazos o radio de la figura |
| Grosor | Ancho del trazo |
| Separación | Hueco central (útil para no tapar el punto de mira real) |
| Opacidad | Transparencia de la mira (0–100 %) |
| Desplaz. X / Y | Mueve el centro unos píxeles para calibrar |
| Contorno | Borde negro para verla sobre fondos claros |
| Monitor | En qué pantalla aparece (equipos con varios monitores) |
| Visible | Encendida o apagada al arrancar |

## 4. Limitaciones conocidas

- **No se dibuja sobre juegos en pantalla completa exclusiva**: Windows no permite superponer
  ventanas en ese modo. Usa «ventana sin bordes» en el juego.
- No aparece sobre el menú de inicio ni sobre pantallas seguras del sistema.
- Solo Windows 10/11 (usa APIs nativas de ventanas).

## 5. Privacidad

- No recoge datos, no tiene cuentas ni publicidad.
- No realiza conexiones de red.
- Solo escribe su propio archivo de configuración en `%APPDATA%`.
- No requiere permisos de administrador.

## 6. Compilar desde el código

Requisitos: Windows 10/11 y Python 3.10+ (probado con 3.12).

```bat
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python main.py
```

Ejecutable portable (un solo archivo, sin consola):

```bat
.venv\Scripts\pip install pyinstaller
pyinstaller Mira.spec
```

El resultado queda en `dist\Mira.exe`.

## 7. Estructura

```
main.py              punto de entrada (bandeja, panel, overlay)
crosshair/
  config.py          ajustes y persistencia (settings.json)
  control.py         panel de control (PySide6)
  overlay.py         ventana transparente click-through
  shapes.py          dibujo de las ocho formas (QPainter)
  hotkeys.py         atajo global F8
  icons.py           icono generado en memoria
assets/              iconos de la app
Mira.spec            receta de PyInstaller
index.html           página del proyecto (GitHub Pages)
```

## 8. Aviso

El proyecto es independiente y no está afiliado a ningún juego ni fabricante. Cada juego y
servicio tiene sus propias normas sobre superposiciones: úsala solo donde esté permitido.

---

Hecho con PySide6 (Qt para Python). Licencia MIT.
