from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QApplication, QComboBox, QFrame, QHBoxLayout, QLabel, QListWidget,
    QListWidgetItem, QMainWindow, QMessageBox, QPushButton, QScrollArea, QSizePolicy, QTextEdit,
    QVBoxLayout, QWidget,
)

from ai.factory import PROVIDERS, get_provider
from ai.prompts import TARGET_LANGUAGES
from config.settings import APP_VERSION, get_bool, get_str, set_value
from core.clipboard import get_clipboard_text, set_clipboard_text
from core.worker import AIWorker
from database.history import History
from ui.components.card import Card
from ui.components.tool_button import ToolButton
from ui.history_dialog import HistoryDialog
from ui.icons import icon, logo_pixmap
from ui.settings_window import SettingsWindow
from ui.winutils import bring_to_front, dark_title_bar, fit_height

WINDOW_WIDTH = 400
WINDOW_HEIGHT = 640   # altura preferida; en pantallas pequeñas se reduce sola
# Herramientas agrupadas por lo que se quiere conseguir (dos filas con su título).
TOOL_GROUPS = (
    ("ENTENDER", (
        ("Traducir", "translate", "Pasa el texto al idioma elegido arriba"),
        ("Resumir", "summarize", "Lo cuenta en pocas líneas"),
        ("Explicar", "explain", "Lo explica con palabras sencillas"),
        ("Extraer", "extract", "Saca fechas, nombres, teléfonos, importes y tareas"),
    )),
    ("ESCRIBIR MEJOR", (
        ("Corregir", "correct", "Arregla faltas y puntuación"),
        ("Mejorar", "improve", "Lo reescribe más claro y profesional"),
        ("Acortar", "shorten", "Lo deja en la mitad, con lo esencial"),
        ("Responder", "reply", "Redacta una respuesta al mensaje que copiaste"),
    )),
)


class MainWindow(QMainWindow):
    """Ventana principal: fija, vertical y sin botón en la barra de tareas."""

    def __init__(self, hotkey=None):
        super().__init__()
        self.hotkey = hotkey
        self.cat = None  # el gatito flotante, si existe
        self.history = History()
        self.worker = None
        self._pending = ("", "")
        self.setWindowTitle("CLIPCAT · Intelligent Clipboard")
        # Ventana normal: aparece en la barra de tareas mientras está abierta. Al cerrarla se
        # oculta (hide) y Windows quita su botón de la barra; solo queda el icono junto al reloj.
        self.has_tray = True
        self.setWindowFlags(
            Qt.Window | Qt.WindowTitleHint | Qt.WindowSystemMenuHint
            | Qt.WindowMinimizeButtonHint | Qt.WindowCloseButtonHint
        )
        self.setFixedSize(WINDOW_WIDTH, fit_height(WINDOW_HEIGHT))
        self._build()
        self.refresh_history()

    # ------------------------------------------------------------------ construcción
    def _build(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(self._banner())

        body = QWidget()
        layout = QVBoxLayout(body)
        layout.setContentsMargins(10, 8, 10, 6)
        layout.setSpacing(6)
        layout.addWidget(self._input_card(), 2)
        layout.addWidget(self._tools_card())
        layout.addWidget(self._output_card(), 2)
        layout.addWidget(self._history_card(), 1)
        layout.addLayout(self._footer())
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setWidget(body)
        root.addWidget(scroll, 1)

    @staticmethod
    def _chip(text, icon_name=None, primary=False, tooltip=""):
        """Botón pequeño para las acciones que viven en la cabecera de cada tarjeta."""
        button = QPushButton(text)
        button.setObjectName("chipprimary" if primary else "chip")
        if icon_name:
            color = "#FFFFFF" if primary else "#F1F2FA"
            button.setIcon(icon(icon_name, color, 14))
            button.setIconSize(QSize(14, 14))
        button.setCursor(Qt.PointingHandCursor)
        button.setFixedHeight(26)
        if tooltip:
            button.setToolTip(tooltip)
        return button

    @staticmethod
    def _holder(*widgets):
        holder = QWidget()
        holder.setObjectName("row")
        row = QHBoxLayout(holder)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(6)
        for widget in widgets:
            row.addWidget(widget)
        return holder

    def _banner(self):
        """Cabecera de marca: logo, nombre, IA activa y ajustes."""
        banner = QFrame()
        banner.setObjectName("banner")
        banner.setFixedHeight(56)
        row = QHBoxLayout(banner)
        row.setContentsMargins(14, 0, 14, 0)
        row.setSpacing(9)
        logo = QLabel()
        logo.setPixmap(logo_pixmap(36))
        logo.setFixedSize(36, 36)
        row.addWidget(logo)
        names = QVBoxLayout()
        names.setSpacing(1)
        brand = QLabel('CLIP<span style="color:#7C5CFF">CAT</span>')
        brand.setObjectName("brand")
        brand.setTextFormat(Qt.RichText)
        tagline = QLabel("INTELLIGENT CLIPBOARD")
        tagline.setObjectName("tagline")
        names.addWidget(brand)
        names.addWidget(tagline)
        row.addLayout(names)
        row.addStretch()
        self.provider_pill = QLabel()
        self.provider_pill.setObjectName("pill")
        self.provider_pill.setToolTip("IA activa (se cambia en Ajustes)")
        self.provider_pill.setFixedHeight(24)
        row.addWidget(self.provider_pill, 0, Qt.AlignVCenter)
        settings = QPushButton()
        settings.setObjectName("ghost")
        settings.setIcon(icon("gear", "#F1F2FA", 20))
        settings.setIconSize(QSize(20, 20))
        settings.setFixedSize(34, 34)
        settings.setCursor(Qt.PointingHandCursor)
        settings.setToolTip("Ajustes")
        settings.clicked.connect(self.open_settings)
        row.addWidget(settings)
        return banner

    def _input_card(self):
        self.counter = QLabel("0 caracteres")
        self.counter.setObjectName("counter")
        paste = self._chip(" Pegar", "paste", tooltip="Pegar el texto del portapapeles")
        paste.clicked.connect(self.paste_clipboard)
        clear = self._chip("", "clear", tooltip="Vaciar el texto")
        clear.setFixedWidth(30)
        card = Card("Texto original", self._holder(self.counter, paste, clear), number=1)
        self.input = QTextEdit()
        self.input.setMinimumHeight(46)
        self.input.setPlaceholderText("Pega o escribe aquí el texto que quieras transformar...")
        self.input.textChanged.connect(self._update_counter)
        clear.clicked.connect(self.input.clear)
        card.body.addWidget(self.input, 1)
        return card

    def _tools_card(self):
        # Selector rápido del idioma de traducción (es el mismo ajuste que en Ajustes).
        self.target = QComboBox()
        self.target.addItems(TARGET_LANGUAGES)
        self.target.setCurrentText(get_str("target_language", "Español"))
        self.target.setToolTip("Idioma al que traduce «Traducir»")
        self.target.setFixedHeight(26)
        self.target.setStyleSheet("QComboBox { padding: 1px 8px; font-size: 8.5pt; }")
        self.target.currentTextChanged.connect(lambda t: set_value("target_language", t))
        small = QLabel("Traducir a")
        small.setObjectName("counter")

        card = Card("Herramientas", self._holder(small, self.target), number=2)
        self.tool_buttons = []
        for title, tools in TOOL_GROUPS:
            label = QLabel(title)
            label.setObjectName("groupname")
            card.body.addWidget(label)
            row = QHBoxLayout()
            row.setSpacing(6)
            for action, icon_name, hint in tools:
                button = ToolButton(action, icon_name)
                button.setToolTip(hint)
                button.clicked.connect(lambda _=False, a=action: self.process(a))
                row.addWidget(button)
                self.tool_buttons.append(button)
            card.body.addLayout(row)
        return card

    def _output_card(self):
        copy = self._chip(" Copiar", "copy", primary=True, tooltip="Copiar el resultado al portapapeles")
        copy.clicked.connect(self.copy_result)
        card = Card("Resultado", self._holder(copy), number=3)
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setMinimumHeight(46)
        self.output.setPlaceholderText("El texto transformado aparecerá aquí...")
        card.body.addWidget(self.output, 1)
        return card

    def _history_card(self):
        card = Card("Actividad reciente")
        self.history_list = QListWidget()
        self.history_list.setMinimumHeight(48)
        self.history_list.setToolTip("Doble clic para ver la operación completa")
        self.history_list.itemDoubleClicked.connect(self._open_history_item)
        card.body.addWidget(self.history_list, 1)
        return card

    def _footer(self):
        """Pie: estado de lo que acaba de pasar (izquierda) y versión (derecha)."""
        row = QHBoxLayout()
        row.setSpacing(10)
        self.status = QLabel()
        self.status.setObjectName("status")
        self.status.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.set_status("Listo · Ctrl + Shift + Espacio")
        version = QLabel(f"v{APP_VERSION}")
        version.setObjectName("muted")
        row.addWidget(self.status, 1)
        row.addWidget(version)
        self.refresh_footer()
        return row

    # ------------------------------------------------------------------ estado
    def set_status(self, text, kind="idle"):
        self.status.setText(text)
        self.status.setProperty("kind", kind)
        self.status.style().unpolish(self.status)
        self.status.style().polish(self.status)

    def refresh_footer(self):
        """Actualiza la IA activa (cabecera) y avisa si el atajo no está disponible."""
        try:
            provider = get_provider().label
        except Exception:
            provider = "IA sin configurar"
        self.provider_pill.setText(provider.split(" (")[0])
        self.provider_pill.setToolTip(f"IA activa: {provider} (se cambia en Ajustes)")
        if self.hotkey is not None and not self.hotkey.active:
            self.set_status("Atajo no disponible · usa el icono junto al reloj", "error")

    def _update_counter(self):
        n = len(self.input.toPlainText())
        self.counter.setText(f"{n} carácter" if n == 1 else f"{n} caracteres")

    def _set_busy(self, busy):
        for button in self.tool_buttons:
            button.setEnabled(not busy)

    # ------------------------------------------------------------------ acciones
    def paste_clipboard(self):
        text = get_clipboard_text()
        if text:
            self.input.setPlainText(text)
            self.set_status("Texto del portapapeles cargado.", "ok")
        else:
            self.set_status("El portapapeles no contiene texto.", "error")

    def copy_result(self):
        result = self.output.toPlainText()
        if result:
            set_clipboard_text(result)
            self.set_status("Resultado copiado al portapapeles.", "ok")
        else:
            self.set_status("Todavía no hay ningún resultado que copiar.", "error")

    def show_window(self):
        """Muestra la ventana sin tocar lo que hubiera escrito."""
        bring_to_front(self)

    def show_with_clipboard(self):
        """Muestra la ventana y carga en ella el texto que acabas de copiar."""
        text = get_clipboard_text()
        if text:
            self.input.setPlainText(text)
            self.set_status("Texto del portapapeles cargado. Elige una herramienta.", "ok")
        self.show_window()

    def quick_action(self, action, text):
        """Lo usa el gato: carga el texto, abre la ventana y lanza la herramienta."""
        self.input.setPlainText(text)
        self.show_window()
        self.process(action)

    def open_settings(self):
        if not self.isVisible():
            self.show_window()
        dialog = SettingsWindow(self.history, self.hotkey, self)
        dialog.history_changed.connect(self.refresh_history)
        if dialog.exec():
            self.target.blockSignals(True)
            self.target.setCurrentText(get_str("target_language", "Español"))
            self.target.blockSignals(False)
            self.refresh_footer()
            if self.cat is not None:
                self.cat.apply_setting()
            self.set_status("Configuración guardada.", "ok")
        self.refresh_history()

    def process(self, action):
        text = self.input.toPlainText().strip()
        if not text:
            self.set_status("Escribe o pega un texto primero.", "error")
            return
        if self.worker and self.worker.isRunning():
            self.set_status("Espera: sigo trabajando en lo anterior…", "busy")
            return
        self._set_busy(True)
        self.set_status(f"{action}…  (esperando a la IA)", "busy")
        self._pending = (action, text)
        self.worker = AIWorker(action, text)
        # Se conectan métodos de la ventana (no 'lambda'): así Qt entrega la respuesta
        # en el hilo de la pantalla y no en el hilo de trabajo.
        self.worker.succeeded.connect(self._success)
        self.worker.failed.connect(self._error)
        self.worker.start()

    def _success(self, result):
        action, original = self._pending
        self._set_busy(False)
        self.output.setPlainText(result)
        self.history.add(action, original, result)
        self.refresh_history()
        if get_bool("auto_copy", False):
            set_clipboard_text(result)
            self.set_status(f"{action} completado y copiado al portapapeles.", "ok")
        else:
            self.set_status(f"{action} completado.", "ok")

    def _error(self, message):
        self._set_busy(False)
        self.set_status("No se pudo completar la operación.", "error")
        QMessageBox.warning(self, "No se pudo completar", message)

    # ------------------------------------------------------------------ historial
    def refresh_history(self):
        self.history_list.clear()
        rows = self.history.latest(20)
        if not rows:
            item = QListWidgetItem("Todavía no hay operaciones.")
            item.setFlags(Qt.NoItemFlags)
            self.history_list.addItem(item)
            return
        for op_id, action, original, _result, created in rows:
            preview = " ".join(original.split())[:32]
            item = QListWidgetItem(f"{created[:5]} {created[11:]}  ·  {action}  ·  {preview}")
            item.setData(Qt.UserRole, op_id)
            self.history_list.addItem(item)

    def _open_history_item(self, item):
        op_id = item.data(Qt.UserRole)
        if op_id is None:
            return
        dialog = HistoryDialog(self.history, op_id, self)
        dialog.reuse_requested.connect(self.input.setPlainText)
        dialog.exec()
        self.refresh_history()

    # ------------------------------------------------------------------ ciclo de vida
    def showEvent(self, event):
        super().showEvent(event)
        dark_title_bar(self)

    def shutdown(self):
        """Espera un instante a que termine una petición a la IA antes de salir."""
        if self.worker and self.worker.isRunning():
            if not self.worker.wait(3000):
                self.worker.terminate()
                self.worker.wait(500)

    def closeEvent(self, event):
        # Sin icono de bandeja no habría forma de recuperar la ventana: en ese caso se cierra del todo.
        if self.has_tray and get_bool("minimize_on_close", True):
            event.ignore()
            self.hide()
        else:
            event.accept()
            QApplication.quit()
