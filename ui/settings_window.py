"""Ventana de ajustes: vertical, fija y con cuatro pestañas."""
from PySide6.QtCore import QSize, Qt, QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QFormLayout, QFrame, QHBoxLayout, QLabel, QLineEdit,
    QListWidget, QListWidgetItem, QMessageBox, QPushButton, QScrollArea, QStackedWidget, QTabWidget,
    QTextEdit, QVBoxLayout, QWidget,
)

from ai.factory import PROVIDERS, get_provider
from ai.prompts import TARGET_LANGUAGES
from config import secrets
from config.settings import (
    APP_VERSION, AUTHOR_NAME, GITHUB_REPO_URL, GITHUB_URL, HOTKEY_DEFAULT, LINKEDIN_URL, get_bool, get_provider_setting, get_str, set_value,
)
from core.worker import CallWorker
from ui.components.card import Card
from ui.history_dialog import HistoryDialog
from ui.icons import icon, logo_pixmap
from ui.winutils import dark_title_bar, fit_height


class SettingsWindow(QDialog):
    history_changed = Signal()

    def __init__(self, history, hotkey=None, parent=None):
        super().__init__(parent)
        self.history = history
        self.hotkey = hotkey
        self.test_worker = None
        self.setWindowTitle("CLIPCAT · Ajustes")
        self.setWindowFlags(Qt.Dialog | Qt.WindowTitleHint | Qt.WindowCloseButtonHint)
        self.setFixedSize(448, fit_height(620))
        self._build()
        self._load_history()

    # ------------------------------------------------------------------ estructura
    def _build(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        outer.addWidget(self._banner())

        body = QWidget()
        layout = QVBoxLayout(body)
        layout.setContentsMargins(12, 4, 12, 10)
        layout.setSpacing(8)

        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.setUsesScrollButtons(False)
        self.tabs.addTab(self._scroll(self._general_tab()), "General")
        self.tabs.addTab(self._scroll(self._ai_tab()), "IA / Clave API")
        self.tabs.addTab(self._scroll(self._history_tab()), "Historial")
        self.tabs.addTab(self._scroll(self._about_tab()), "Licencia")
        layout.addWidget(self.tabs, 1)

        actions = QHBoxLayout()
        actions.addStretch()
        save = QPushButton("Guardar")
        save.setMinimumWidth(104)
        save.setCursor(Qt.PointingHandCursor)
        save.clicked.connect(self.save)
        cancel = QPushButton("Cancelar")
        cancel.setObjectName("secondary")
        cancel.setMinimumWidth(104)
        cancel.setCursor(Qt.PointingHandCursor)
        cancel.clicked.connect(self.reject)
        actions.addWidget(save)
        actions.addWidget(cancel)
        layout.addLayout(actions)

        separator = QFrame()
        separator.setObjectName("line")
        layout.addWidget(separator)

        footer = QHBoxLayout()
        footer.setSpacing(8)
        author = QLabel(f"Autor: <b>{AUTHOR_NAME}</b>")
        author.setObjectName("muted")
        author.setTextFormat(Qt.RichText)
        footer.addWidget(author)
        footer.addStretch()
        for text, icon_name, url in ((" GitHub", "code", GITHUB_URL), (" LinkedIn", "linkedin", LINKEDIN_URL)):
            button = QPushButton(text)
            button.setObjectName("secondary")
            button.setIcon(icon(icon_name, "#F1F2FA", 18))
            button.setMinimumWidth(96)
            button.setCursor(Qt.PointingHandCursor)
            button.setToolTip(url)
            button.clicked.connect(lambda _=False, u=url: QDesktopServices.openUrl(QUrl(u)))
            footer.addWidget(button)
        layout.addLayout(footer)
        outer.addWidget(body, 1)

    def _banner(self):
        banner = QFrame()
        banner.setObjectName("banner")
        banner.setFixedHeight(58)
        row = QHBoxLayout(banner)
        row.setContentsMargins(16, 0, 16, 0)
        row.setSpacing(10)
        logo = QLabel()
        logo.setPixmap(logo_pixmap(32))
        logo.setFixedSize(32, 32)
        row.addWidget(logo)
        titles = QVBoxLayout()
        titles.setSpacing(0)
        title = QLabel("Ajustes")
        title.setObjectName("bannertitle")
        sub = QLabel(f"CLIPCAT · Intelligent Clipboard · v{APP_VERSION}")
        sub.setObjectName("bannersub")
        titles.addWidget(title)
        titles.addWidget(sub)
        row.addLayout(titles)
        row.addStretch()
        return banner

    @staticmethod
    def _group(title):
        """Tarjeta con título para agrupar filas de ajustes."""
        card = Card(title)
        return card, card.body

    @staticmethod
    def _muted(text):
        label = QLabel(text)
        label.setObjectName("muted")
        label.setWordWrap(True)
        return label

    @staticmethod
    def _section(text):
        label = QLabel(text.upper())
        label.setObjectName("section")
        label.setContentsMargins(0, 8, 0, 0)
        return label

    @staticmethod
    def _label(text, soon=False):
        """Etiqueta de fila con ancho fijo, para que todos los controles queden alineados."""
        label = QLabel(text)
        label.setObjectName("fieldlabel")
        label.setFixedWidth(140)
        if soon:
            label.setText(f'{text}  <span style="color:#B9A6FF; font-size:7pt; font-weight:800;">PRONTO</span>')
            label.setEnabled(False)
        return label

    @staticmethod
    def _soon_check(text):
        """Casilla desactivada con la marca PRONTO (función aún no disponible)."""
        row = QWidget()
        row.setObjectName("row")
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 0, 0, 0)
        box = QCheckBox(text)
        box.setEnabled(False)
        tag = QLabel("PRONTO")
        tag.setObjectName("tag")
        layout.addWidget(box)
        layout.addWidget(tag)
        layout.addStretch()
        return row

    @staticmethod
    def _scroll(page):
        """Cada pestaña se desplaza si la pantalla es baja: nada queda cortado."""
        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setFrameShape(QFrame.NoFrame)
        area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        area.setWidget(page)
        return area

    @staticmethod
    def _page():
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(6, 10, 6, 6)
        layout.setSpacing(8)
        return page, layout

    @staticmethod
    def _form():
        form = QFormLayout()
        form.setLabelAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        form.setHorizontalSpacing(12)
        form.setVerticalSpacing(8)
        form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        return form

    def showEvent(self, event):
        super().showEvent(event)
        dark_title_bar(self)

    # ------------------------------------------------------------------ pestaña General
    def _general_tab(self):
        page, layout = self._page()

        card, box = self._group("Idioma y apariencia")
        form = self._form()
        language = QComboBox()
        language.addItem("Español")
        language.setEnabled(False)
        theme = QComboBox()
        theme.addItem("Negro y naranja")
        theme.setEnabled(False)
        self.target_language = QComboBox()
        self.target_language.addItems(TARGET_LANGUAGES)
        self.target_language.setCurrentText(get_str("target_language", "Español"))
        form.addRow(self._label("Idioma", soon=True), language)
        form.addRow(self._label("Tema", soon=True), theme)
        form.addRow(self._label("Traducir a"), self.target_language)
        box.addLayout(form)
        layout.addWidget(card)

        card, box = self._group("Activación")
        self.auto_copy = QCheckBox("Copiar el resultado automáticamente al terminar")
        self.auto_copy.setChecked(get_bool("auto_copy", False))
        self.minimize_on_close = QCheckBox("Al cerrar la ventana, seguir en la bandeja del sistema")
        self.minimize_on_close.setChecked(get_bool("minimize_on_close", True))
        self.show_cat = QCheckBox("Mostrar el gatito flotante en la esquina de la pantalla")
        self.show_cat.setChecked(get_bool("show_cat", True))
        box.addWidget(self.auto_copy)
        box.addWidget(self.minimize_on_close)
        self.cat_suggest = QCheckBox("El gato me sugiere qué hacer cuando copio un texto")
        self.cat_suggest.setChecked(get_bool("cat_suggest", True))
        box.addWidget(self.show_cat)
        box.addWidget(self.cat_suggest)
        hotkey_form = self._form()
        hotkey_field = QLineEdit(HOTKEY_DEFAULT.replace("+", " + ").title())
        hotkey_field.setEnabled(False)
        hotkey_form.addRow(self._label("Atajo de teclado", soon=True), hotkey_field)
        box.addLayout(hotkey_form)
        state = "activo" if (self.hotkey and self.hotkey.active) else "no disponible en este equipo"
        box.addWidget(self._muted(f"El atajo actual es fijo. Estado: {state}."))
        layout.addWidget(card)

        card, box = self._group("Sistema")
        box.addWidget(self._soon_check("Iniciar con Windows"))
        box.addWidget(self._soon_check("Ocultar el icono de la bandeja del sistema"))
        layout.addWidget(card)
        layout.addStretch()
        return page

    # ------------------------------------------------------------------ pestaña IA
    def _ai_tab(self):
        page, layout = self._page()

        card, box = self._group("Proveedor de IA")
        form = self._form()
        self.provider = QComboBox()
        for pid, cls in PROVIDERS.items():
            self.provider.addItem(cls.label, pid)
        current = self.provider.findData(get_provider_setting("provider"))
        self.provider.setCurrentIndex(max(current, 0))
        form.addRow(self._label("IA activa"), self.provider)
        box.addLayout(form)

        self.stack = QStackedWidget()
        self.stack.setObjectName("row")
        self.fields = {}
        for pid in PROVIDERS:
            self.stack.addWidget(self._provider_page(pid))
        self.provider.currentIndexChanged.connect(self._on_provider_changed)
        box.addWidget(self.stack)

        row = QHBoxLayout()
        self.test_button = QPushButton(" Guardar y probar conexión")
        self.test_button.setIcon(icon("test", "#FFFFFF", 18))
        self.test_button.setCursor(Qt.PointingHandCursor)
        self.test_button.clicked.connect(self._test_connection)
        self.remove_key_button = QPushButton("Quitar clave")
        self.remove_key_button.setObjectName("secondary")
        self.remove_key_button.setCursor(Qt.PointingHandCursor)
        self.remove_key_button.clicked.connect(self._remove_key)
        row.addWidget(self.test_button, 1)
        row.addWidget(self.remove_key_button)
        box.addLayout(row)
        self.test_result = QLabel("")
        self.test_result.setObjectName("status")
        self.test_result.setWordWrap(True)
        box.addWidget(self.test_result)
        self._on_provider_changed()
        layout.addWidget(card)

        card, box = self._group("Instrucciones personalizadas")
        self.instructions = QTextEdit()
        self.instructions.setFixedHeight(86)
        self.instructions.setPlaceholderText("Ej.: usa un tono cercano y frases cortas...")
        self.instructions.setPlainText(get_str("custom_instructions", ""))
        box.addWidget(self.instructions)
        box.addWidget(self._muted(
            "Se envían a la IA en todas las herramientas. Tu texto se envía al servicio elegido "
            "Las claves se guardan en el almacén de credenciales de Windows."
        ))
        layout.addWidget(card)
        layout.addStretch()
        return page

    def _provider_page(self, pid):
        page = QWidget()
        page.setObjectName("row")
        form = self._form()
        form.setContentsMargins(0, 4, 0, 0)
        page.setLayout(form)
        fields = {}

        key = QLineEdit()
        key.setEchoMode(QLineEdit.Password)
        show = QPushButton()
        show.setObjectName("iconbtn")
        show.setIcon(icon("eye", "#F1F2FA", 18))
        show.setCheckable(True)
        show.setFixedSize(34, 32)
        show.setToolTip("Mostrar u ocultar la clave")
        show.toggled.connect(
            lambda on, k=key: k.setEchoMode(QLineEdit.Normal if on else QLineEdit.Password)
        )
        holder = QHBoxLayout()
        holder.setContentsMargins(0, 0, 0, 0)
        holder.addWidget(key, 1)
        holder.addWidget(show)
        form.addRow(self._label("Clave API"), holder)
        fields["key"] = key
        self._refresh_key_placeholder(pid, key)

        if pid == "openai":
            fields["url"] = QLineEdit(get_provider_setting("openai_url"))
            fields["model"] = QLineEdit(get_provider_setting("openai_model"))
            form.addRow(self._label("Modelo"), fields["model"])
            form.addRow(self._label("Dirección (URL)"), fields["url"])
        else:  # gemini
            fields["model"] = QLineEdit(get_provider_setting("gemini_model"))
            form.addRow(self._label("Modelo"), fields["model"])
        self.fields[pid] = fields
        return page

    @staticmethod
    def _refresh_key_placeholder(pid, key_field):
        has_key = bool(secrets.get_key(pid))
        key_field.setPlaceholderText(
            "Clave guardada · escribe aquí solo para cambiarla" if has_key
            else "Pega aquí tu clave API"
        )

    def _on_provider_changed(self):
        pid = self.provider.currentData()
        self.stack.setCurrentIndex(list(PROVIDERS).index(pid))
        if hasattr(self, "remove_key_button"):
            self.remove_key_button.setVisible(True)
            self.test_result.setText("")

    def _apply_ai_fields(self):
        """Guarda los campos de IA (los de todos los proveedores)."""
        set_value("provider", self.provider.currentData())
        for pid, fields in self.fields.items():
            for name in ("url", "model"):
                if name in fields:
                    set_value(f"{pid}_{name}", fields[name].text().strip())
            key = fields.get("key")
            if key is not None and key.text().strip():
                secrets.save_key(pid, key.text().strip())
                key.clear()
                self._refresh_key_placeholder(pid, key)
        set_value("custom_instructions", self.instructions.toPlainText().strip())

    def _test_connection(self):
        try:
            self._apply_ai_fields()
        except Exception as exc:
            self._show_test("error", str(exc))
            return
        self.test_button.setEnabled(False)
        self._show_test("busy", "Probando…")
        self.test_worker = CallWorker(lambda: get_provider().test())
        self.test_worker.succeeded.connect(self._test_ok)
        self.test_worker.failed.connect(self._test_failed)
        self.test_worker.start()

    def _test_ok(self, message):
        self.test_button.setEnabled(True)
        self._show_test("ok", message)

    def _test_failed(self, message):
        self.test_button.setEnabled(True)
        self._show_test("error", message)

    def _show_test(self, kind, message):
        self.test_result.setText(message)
        self.test_result.setProperty("kind", kind)
        self.test_result.style().unpolish(self.test_result)
        self.test_result.style().polish(self.test_result)

    def _remove_key(self):
        pid = self.provider.currentData()
        if QMessageBox.question(self, "Quitar clave",
                                "¿Borrar la clave guardada de este proveedor?") != QMessageBox.Yes:
            return
        try:
            secrets.delete_key(pid)
        except Exception as exc:
            QMessageBox.warning(self, "No se pudo borrar", str(exc))
            return
        self._refresh_key_placeholder(pid, self.fields[pid]["key"])
        self._show_test("ok", "Clave borrada.")

    # ------------------------------------------------------------------ pestaña Historial
    def _history_tab(self):
        page, layout = self._page()
        card, box = self._group("Historial de operaciones")
        self.save_history = QCheckBox("Guardar el historial de operaciones en este equipo")
        self.save_history.setChecked(get_bool("save_history", True))
        box.addWidget(self.save_history)

        self.history_list = QListWidget()
        self.history_list.setMinimumHeight(150)
        self.history_list.itemDoubleClicked.connect(lambda _: self._view_selected())
        box.addWidget(self.history_list, 1)
        box.addWidget(self._muted("Doble clic sobre una operación para ver el resultado completo."))

        row = QHBoxLayout()
        view = QPushButton("Ver")
        view.setObjectName("secondary")
        view.clicked.connect(self._view_selected)
        delete = QPushButton(" Eliminar")
        delete.setObjectName("secondary")
        delete.setIcon(icon("trash", "#F1F2FA", 16))
        delete.clicked.connect(self._delete_selected)
        clear = QPushButton("Eliminar todo")
        clear.setObjectName("danger")
        clear.clicked.connect(self._clear_history)
        for button in (view, delete, clear):
            button.setCursor(Qt.PointingHandCursor)
            row.addWidget(button)
        box.addLayout(row)
        layout.addWidget(card, 1)
        return page

    def _load_history(self):
        self.history_list.clear()
        rows = self.history.latest(100)
        if not rows:
            item = QListWidgetItem("Todavía no hay operaciones guardadas.")
            item.setFlags(Qt.NoItemFlags)
            self.history_list.addItem(item)
            return
        for op_id, action, original, _result, created in rows:
            preview = " ".join(original.split())[:44]
            item = QListWidgetItem(f"{created}  ·  {action}\n{preview}")
            item.setData(Qt.UserRole, op_id)
            self.history_list.addItem(item)

    def _selected_id(self):
        item = self.history_list.currentItem()
        return item.data(Qt.UserRole) if item else None

    def _view_selected(self):
        op_id = self._selected_id()
        if op_id is None:
            return
        dialog = HistoryDialog(self.history, op_id, self)
        dialog.exec()
        if dialog.deleted:
            self._load_history()
            self.history_changed.emit()

    def _delete_selected(self):
        op_id = self._selected_id()
        if op_id is None:
            return
        self.history.delete(op_id)
        self._load_history()
        self.history_changed.emit()

    def _clear_history(self):
        answer = QMessageBox.question(
            self, "Eliminar historial", "¿Seguro que quieres eliminar TODAS las operaciones guardadas?"
        )
        if answer == QMessageBox.Yes:
            self.history.clear()
            self._load_history()
            self.history_changed.emit()

    # ------------------------------------------------------------------ pestaña Licencia
    def _about_tab(self):
        page, layout = self._page()
        card, box = self._group("Acerca de CLIPCAT")
        top = QHBoxLayout()
        logo = QLabel()
        logo.setPixmap(logo_pixmap(52))
        logo.setFixedSize(52, 52)
        top.addWidget(logo)
        info = QVBoxLayout()
        info.setSpacing(0)
        title = QLabel("CLIPCAT")
        title.setObjectName("cardtitle")
        info.addWidget(title)
        info.addWidget(self._muted(f"Intelligent Clipboard · Desktop Edition · v{APP_VERSION}"))
        top.addLayout(info, 1)
        box.addLayout(top)
        layout.addWidget(card)

        card, box = self._group("Licencia")
        box.addWidget(self._muted(
            "Edición comunitaria. Esta versión no usa claves de licencia ni "
            "comprobaciones en línea."
        ))
        layout.addWidget(card)

        card, box = self._group("Desarrollo")
        box.addWidget(self._muted(f"Desarrollado por {AUTHOR_NAME}. Proyecto independiente de código abierto."))
        github = QPushButton(" Abrir el repositorio en GitHub")
        github.setObjectName("secondary")
        github.setIcon(icon("code", "#F1F2FA", 18))
        github.setCursor(Qt.PointingHandCursor)
        github.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(GITHUB_REPO_URL)))
        box.addWidget(github)
        layout.addWidget(card)
        layout.addStretch()
        return page

    # ------------------------------------------------------------------ guardar
    def save(self):
        try:
            self._apply_ai_fields()
            set_value("target_language", self.target_language.currentText())
            set_value("auto_copy", self.auto_copy.isChecked())
            set_value("minimize_on_close", self.minimize_on_close.isChecked())
            set_value("show_cat", self.show_cat.isChecked())
            set_value("cat_suggest", self.cat_suggest.isChecked())
            set_value("save_history", self.save_history.isChecked())
        except Exception as exc:
            QMessageBox.warning(self, "No se pudo guardar", str(exc))
            return
        self.accept()

    def done(self, result):
        if self.test_worker and self.test_worker.isRunning():
            self.test_worker.wait(3000)
        super().done(result)
