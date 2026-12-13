# Mira

**Mira (crosshair) superpuesta para Windows.** Transparente, que no estorba al ratón
(*click-through*) y configurable: forma, color, tamaño, grosor, separación, opacidad,
contorno, desplazamiento fino, tema del panel y contador de FPS.

- **Página del proyecto:** https://blamanexd.github.io/Mira/
- **Descargar (Windows 10/11):** https://github.com/blamanexd/Mira/releases/latest/download/Mira.exe
- **Versión:** 1.2
- **Licencia:** MIT

---

## 1. Qué hace

Dibuja una figura de mira en el centro de la pantalla, **por encima de cualquier ventana**.
Sirve cuando un programa no trae mira propia o cuando la suya no resulta cómoda.
No modifica juegos, no lee memoria de otros procesos, no inyecta código y no usa internet:
es una ventana transparente más, pintada encima del escritorio.

Formas incluidas: cruz, cruz con punto, punto, círculo, T, chevron, cuadrado y rombo.

## 2. Contador de FPS

Mide los cuadros que el escritorio muestra en pantalla usando la **duplicación de
escritorio de Windows** (DXGI), la misma vía que usan OBS o las herramientas de captura.
No inyecta nada en el juego, no lee su memoria y no pide permisos de administrador.

- Se muestra en la esquina que elijas: superior o inferior, izquierda o derecha, o junto a la mira.
- **F7** lo muestra u oculta en cualquier momento.
- El valor se limita automáticamente a los **Hz reales del monitor**: si tu pantalla es de
  144 Hz, el contador nunca marcará más de 144.
- Requiere que el juego vaya en **ventana sin bordes o ventana completa**; en pantalla
  completa exclusiva Windows no permite medir ni dibujar encima.

## 3. Uso rápido

1. Descarga `Mira.exe` desde la página de *releases* (no necesita Python ni instalación).
2. Ábrelo: aparece el panel de ajustes y la mira encima de todo.
3. Ajusta y listo. **F8** muestra u oculta la mira; **F7** el contador de FPS.
4. El icono queda en la bandeja del sistema: doble clic para reabrir el panel, clic derecho → *Salir*.

La configuración se guarda en `%APPDATA%\MiraCrosshair\settings.json` y se recupera al abrir.

## 4. Ajustes disponibles

| Ajuste | Qué controla |
|---|---|
| Tema | Color del panel: OpenCode, Medianoche, Bosque, Ciruela o Claro |
| Forma | Las ocho figuras de la lista |
| Color | Paleta neón (verde, magenta, cian, amarillo, rojo, naranja, blanco) o color personalizado |
| Tamaño | Longitud de los brazos o radio de la figura |
| Grosor | Ancho del trazo |
| Separación | Hueco central (útil para no tapar el punto de mira real) |
| Opacidad | Transparencia de la mira (0–100 %) |
| Desplaz. X / Y | Mueve el centro unos píxeles para calibrar |
| Contorno | Borde negro para verla sobre fondos claros |
| Monitor | En qué pantalla aparece (equipos con varios monitores) |
| FPS | Encender el contador y elegir su esquina |
| Visible | Encendida o apagada al arrancar |

## 5. Limitaciones conocidas

- **No se dibuja sobre juegos en pantalla completa exclusiva**: Windows no permite superponer
  ventanas en ese modo. Usa «ventana sin bordes» en el juego.
- El contador de FPS mide lo que el escritorio presenta: en ventana completa exclusiva no hay
  lectura (el panel muestra «No disponible»).
- La duplicación de escritorio solo puede usarla un programa a la vez en cada monitor; si otra
  aplicación la está usando (por ejemplo OBS capturando esa pantalla), el contador puede
  mostrar «No disponible» hasta que se libere.
- No aparece sobre el menú de inicio ni sobre pantallas seguras del sistema.
- Solo Windows 10/11 (usa APIs nativas de ventanas).

## 6. Privacidad

- No recoge datos, no tiene cuentas ni publicidad.
- No realiza conexiones de red.
- Solo escribe su propio archivo de configuración en `%APPDATA%`.
- No requiere permisos de administrador.

## 7. Compilar desde el código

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

## 8. Estructura

```
main.py              punto de entrada (bandeja, panel, overlay)
crosshair/
  config.py          ajustes y persistencia (settings.json)
  control.py         panel de control (PySide6)
  themes.py          paletas y hoja de estilos del panel
  overlay.py         ventana transparente click-through
  shapes.py          dibujo de las ocho formas (QPainter)
  fps.py             contador de FPS por duplicación de escritorio (DXGI)
  ventana.py         traer el panel al frente en Windows
  hotkeys.py         atajos globales F7 y F8
  icons.py           icono generado en memoria
assets/              iconos de la app
Mira.spec            receta de PyInstaller
index.html           página del proyecto (GitHub Pages)
```

## 9. Aviso

El proyecto es independiente y no está afiliado a ningún juego ni fabricante. Cada juego y
servicio tiene sus propias normas sobre superposiciones: úsala solo donde esté permitido.

---

Hecho con PySide6 (Qt para Python). Licencia MIT.
