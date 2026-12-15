# CLIPCAT Desktop · v1.0.0

> Antes llamado CLIPNOVA. Los datos internos (ajustes, clave API, historial) conservan el nombre antiguo a propósito, para que al actualizar no pierdas nada.

**ES** · Asistente de portapapeles con IA para Windows. Copia un texto, pulsa `Ctrl + Shift + Space` y **traduce, resume, corrige o mejora** el texto con la IA que elijas (ChatGPT o Gemini).

**EN** · AI clipboard assistant for Windows. Copy some text, press `Ctrl + Shift + Space`, and **translate, summarize, fix or improve** it with the AI of your choice (ChatGPT or Gemini).

> Estado: versión de desarrollo. Todo lo que aparece en la interfaz funciona; lo que aún no existe está marcado como «próximamente».

## Así funciona

> Los resultados de estas animaciones son **ejemplos escritos a mano** para explicar el uso, no respuestas en vivo de una IA. La ventana, el gato y los menús sí son los reales de la aplicación.

### 1 · Copias un texto y el gato te ayuda
Copias un texto con `Ctrl + C` en cualquier programa. El gatito de la esquina da un saltito y te ofrece las herramientas que mejor le van a ese texto (aquí, un correo en inglés: **Traducir**, Resumir, Explicar, Responder). Un clic y CLIPCAT se abre con el texto cargado y te da el resultado, listo para copiar.

![Copiar un texto y traducirlo con el gato](assets/01-traducir-con-el-gato.gif)

### 2 · Ocho herramientas, ordenadas por lo que quieres conseguir
- **Entender**: Traducir (7 idiomas), Resumir, Explicar (con palabras sencillas), Extraer (fechas, nombres, teléfonos, importes y tareas).
- **Escribir mejor**: Corregir, Mejorar, Acortar, Responder (redacta la respuesta a un mensaje).

![Las 8 herramientas de CLIPCAT](assets/02-las-8-herramientas.gif)

### 3 · Ajustes: tu IA, tu clave, tus reglas
Eliges **ChatGPT** o **Gemini**, pegas tu clave (se guarda en el almacén de credenciales de Windows, nunca en un archivo) y pulsas «Guardar y probar conexión». Desde aquí también activas o apagas el gato, ves tu historial local y consultas los datos del autor.

![Ajustes de CLIPCAT](assets/03-ajustes.gif)

## Qué hace hoy

- **El gato vivo**: detecta lo que copias y te ofrece la herramienta adecuada en un globo.
- Gatito flotante en la esquina de la pantalla: un clic abre CLIPCAT con el texto copiado (opcional, en Ajustes).
- Ventana vertical fija y compacta (400 × 640, se adapta a pantallas bajas). Mientras está abierta aparece en la barra de tareas; al cerrarla **desaparece de la barra y se queda junto al reloj** (bandeja del sistema).
- Atajo global `Ctrl + Shift + Space`: abre CLIPCAT con el texto que acabas de copiar.
- 8 herramientas en dos grupos: *Entender* (Traducir en 7 idiomas, Resumir, Explicar, Extraer) y *Escribir mejor* (Corregir, Mejorar, Acortar, Responder).
- 2 proveedores de IA, cada uno en su propio módulo: **ChatGPT (OpenAI)** y **Gemini (Google)**.
- Claves API guardadas en el almacén de credenciales de Windows (nunca en archivos).
- Botón «Guardar y probar conexión» con mensajes de error comprensibles.
- Historial local (SQLite) con consulta, borrado individual y borrado total.
- Copia automática opcional del resultado.
- Instrucciones personalizadas que se añaden a todas las herramientas.

## Próximamente (visible en Ajustes, desactivado)

Idioma de la interfaz · temas · atajo configurable · iniciar con Windows · ocultar el icono de la bandeja.

## Instalación (Windows 10/11, Python 3.10 o superior)

1. Descomprime el ZIP. Dentro hay una carpeta llamada `CLIPCAT_DESKTOP`.
2. Ábrela en **VS Code** (`Archivo → Abrir carpeta…`) y abre una terminal con `Terminal → Nueva terminal`.
   (Sin VS Code: clic derecho dentro de la carpeta → «Abrir en Terminal».)
3. En esa terminal de PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

Si PowerShell dice que *la ejecución de scripts está deshabilitada*, escribe una vez
`Set-ExecutionPolicy -Scope Process Bypass` y repite la segunda línea.

## Primer uso

1. Abre **Ajustes** (rueda dentada) → **IA / Clave API**.
2. Elige «ChatGPT (OpenAI)» o «Gemini (Google)», pega tu clave y pulsa **Guardar y probar conexión**.
   La clave de Gemini se crea en https://aistudio.google.com/apikey (tiene capa gratuita).
3. Pulsa **Guardar**. Copia un texto en cualquier programa y pulsa `Ctrl + Shift + Space`.

Para salir del todo: clic derecho en el icono de CLIPCAT junto al reloj → **Salir de CLIPCAT**.

## Pruebas automáticas

```powershell
pip install -r requirements-dev.txt
python -m pytest -q tests
```

## Estructura

```
main.py            punto de entrada
ai/                un archivo por proveedor (openai, gemini) + prompts + factory
core/              portapapeles, atajo global, hilos de trabajo
config/            ajustes (QSettings) y claves (keyring)
database/          historial SQLite
ui/                ventana principal, ajustes, historial, estilos, iconos, componentes
tests/             pruebas automáticas
```

## Créditos de tipografía

Poppins (Indian Type Foundry) y Lato (Łukasz Dziedzic) se distribuyen bajo la licencia SIL Open Font License 1.1. Los textos de licencia están en `ui/assets/fonts/`.

## Privacidad

- El texto se envía solo al proveedor que elijas, y solo cuando pulsas una herramienta.
- Las claves se guardan con `keyring` (Windows Credential Manager). No se incluyen en el código ni en `.env`.
- No se envía ninguna estadística de uso.

## Web de presentación

La web del proyecto vive en su propia rama, **`gh-pages`** (un solo archivo, `index.html`), para no mezclarla con el código. Se publica en GitHub Pages desde **Settings → Pages → Branch: gh-pages → / (root) → Save**: https://aimaarrr.github.io/ClipCat/

## Historial de versiones

- **1.0.0** — Nueva imagen **morado y negro** con logo nuevo (gato de ojos felices) y tipografía Poppins. **Gemini (Google)** como segunda IA; se retiran Ollama y Claude. Herramientas reorganizadas en dos grupos: *Entender* (Traducir, Resumir, Explicar, Extraer) y *Escribir mejor* (Corregir, Mejorar, Acortar, Responder). El globo del gato siempre incluye *Traducir*. La ventana se trae al frente de forma fiable al pulsar el gato. Mensaje claro en español cuando la cuenta no tiene saldo. Se quita el ajuste «Invocar agitando el ratón».
- **0.9.0** — **4 herramientas nuevas** en la fila «Más»: **Responder** (redacta la respuesta a un mensaje o correo que has recibido, dejando huecos como [fecha] en lo que no sabe), **Explicar** (con palabras sencillas), **Acortar** (a la mitad) y **Extraer** (saca fechas, nombres, teléfonos, importes y tareas en una lista). El globo del gato ahora ofrece 4 opciones según lo copiado (mensaje, texto largo, otro idioma…). El gato es más pequeño (44 px).

- **0.8.1** — El gato también reconoce titulares y frases cortas en inglés (sin palabras de enlace como «the» o «and»).

- **0.8.0** — **El gato vivo**, lo que hace distinto a CLIPCAT. El gatito vigila lo que copias (solo en tu equipo, sin IA ni internet) y, si sirve de algo, salta y te ofrece ayuda en un globo: texto en inglés/francés/alemán → «¿Lo traduzco?»; texto largo → «¿Te hago un resumen?»; otro texto → «Corregir / Mejorar». Un clic y CLIPCAT lo hace. No molesta con enlaces, correos, código ni textos muy cortos. Se apaga en Ajustes → General.

- **0.7.7** — **Gatito flotante** (idea del profe, como el clip de Windows XP): un pequeño gato siempre visible abajo a la derecha de la pantalla. Un clic abre CLIPCAT con el texto que acabas de copiar; se puede arrastrar a otro sitio y con clic derecho sale un menú. Se activa o desactiva en Ajustes → General.

- **0.7.6** — Ventanas más pequeñas y adaptables: la principal mide 400×610 y se encoge sola en pantallas bajas; Ajustes e Historial también. Si algo no cabe, aparece una barra de desplazamiento en vez de cortarse. Nueva web de presentación en `docs/`.

- **0.7.5** — El proyecto pasa a llamarse **CLIPCAT** (de *copycat*, «el que copia»). Logo nuevo: un gato naranja con una pinza de portapapeles en la cabeza y un destello como nariz, a juego con la paleta negro y naranja. Se conservan los ajustes, la clave API y el historial de versiones anteriores.

- **0.7.4** — Logo nuevo: portapapeles con destello. La ventana vuelve a la barra de tareas mientras está abierta y, al cerrarla, solo queda el icono junto al reloj. Pie de Ajustes con «Autor», GitHub y LinkedIn.

- **0.7.3** — Nueva identidad **negro y naranja**: tipografías propias incluidas en la app (Marcellus para títulos, Lato para el texto), logo nuevo (anillo abierto con una «nova»), ventana principal reordenada: acciones pequeñas dentro de cada tarjeta (Pegar, Vaciar, Copiar), cajas de texto más grandes, la IA activa en la cabecera y el estado en el pie.

- **0.7.2** — Nueva identidad visual corporativa: cabecera de marca azul noche, superficies claras, color de acción verde azulado. Nuevo flujo en la ventana principal: ① Texto → ② Herramienta (cuatro fichas con icono) → ③ Resultado. Ajustes agrupados en tarjetas con cabecera propia.

- **0.7.1** — Nuevo estilo visual: gris grafito plano (en lugar del negro azulado), Ajustes con filas «etiqueta a la izquierda, control a la derecha», marcas PRONTO en lo que aún no existe, casillas con ✓, flechas en los desplegables, botones de herramienta planos y pie con botón GitHub.

- **0.7.0** — Rediseño de la ventana principal (iconos propios, botones con color, contador de caracteres, historial con detalle). Sin botón en la barra de tareas. Proveedores separados y soporte de **Claude**. «Guardar y probar conexión». Historial con ver/eliminar. **Correcciones:** los interruptores de Ajustes ahora se leen bien en Windows, el atajo ya no toca la ventana desde otro hilo, la respuesta de la IA se procesa en el hilo correcto, los botones ya no se cortan, abrir desde la bandeja ya no borra lo escrito, cerrar con la opción desactivada cierra de verdad, versión única. Se retiran ajustes que no hacían nada.
- 0.6.x — Ajustes con pestañas, Ollama y API compatible con OpenAI, historial, bandeja y atajo.

## Hoja de ruta

- 0.8 Atajo configurable, iniciar con Windows, ocultar icono de la bandeja.
- 0.9 Idioma de la interfaz y temas; activación agitando el ratón (si es viable).
- 1.0 Licencia del proyecto, capturas reales, página web de presentación, ejecutable (`pyinstaller`).
