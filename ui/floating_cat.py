from PySide6.QtCore import QPoint, QPropertyAnimation, QEasingCurve, Qt, QTimer
from PySide6.QtGui import QAction, QGuiApplication
from PySide6.QtWidgets import QFrame, QGridLayout, QHBoxLayout, QLabel, QMenu, QPushButton, QVBoxLayout, QWidget

from core.detector import suggest
from config.settings import get_bool, get_int, set_value
from ui.icons import logo_pixmap

SIZE = 44
MARGIN = 14


class FloatingCat(QWidget):
    """El gatito flotante, siempre a mano en una esquina de la pantalla (como el clip de Windows XP).

    Clic: abre CLIPCAT con el texto que acabas de copiar. Arrastrar: lo mueves donde quieras.
    Clic derecho: menú con más opciones.
    """

    def __init__(self, window, tray=None):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
                         | Qt.NoDropShadowWindowHint)
        self.window_ref = window
        self.tray = tray
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setFixedSize(SIZE, SIZE)
        self.setToolTip("CLIPCAT · clic para abrir con el texto copiado\n"
                        "Arrástralo para moverlo · clic derecho para más opciones")
        self.setCursor(Qt.PointingHandCursor)

        self.image = QLabel(self)
        self.image.setPixmap(logo_pixmap(SIZE))
        self.image.setGeometry(0, 0, SIZE, SIZE)
        self.image.setAttribute(Qt.WA_TransparentForMouseEvents)

        self._press = None
        self._moved = False
        self._place()

        # el gato vigila lo que copias y, si sirve de algo, te ofrece ayuda
        self.bubble = CatBubble(self)
        self._last_text = ""
        self._debounce = QTimer(self)
        self._debounce.setSingleShot(True)
        self._debounce.timeout.connect(self._clipboard_changed)
        QGuiApplication.clipboard().dataChanged.connect(lambda: self._debounce.start(400))

    # ------------------------------------------------------------- posición
    def _screen_rect(self):
        screen = QGuiApplication.primaryScreen()
        return screen.availableGeometry()

    def _place(self):
        area = self._screen_rect()
        default_x = area.right() - SIZE - MARGIN
        default_y = area.bottom() - SIZE - MARGIN
        x = get_int("cat_x", default_x)
        y = get_int("cat_y", default_y)
        # si la pantalla cambió, lo traemos de vuelta a una zona visible
        x = min(max(x, area.left()), area.right() - SIZE)
        y = min(max(y, area.top()), area.bottom() - SIZE)
        self.move(x, y)

    def _clipboard_changed(self):
        if not (self.isVisible() and get_bool("cat_suggest", True)):
            return
        if self.window_ref.isActiveWindow():  # copiaste dentro de CLIPCAT: no molestamos
            return
        text = QGuiApplication.clipboard().text()
        if not text or text == self._last_text:
            return
        self._last_text = text
        idea = suggest(text)
        if idea is None:
            return
        self.hop()
        self.bubble.say(idea.message, idea.actions,
                        lambda action: self.window_ref.quick_action(action, text))

    def hop(self):
        """Saltito para llamar tu atención."""
        self._hop = QPropertyAnimation(self, b"pos", self)
        start = self.pos()
        self._hop.setDuration(600)
        self._hop.setKeyValueAt(0, start)
        self._hop.setKeyValueAt(0.25, start - QPoint(0, 16))
        self._hop.setKeyValueAt(0.5, start)
        self._hop.setKeyValueAt(0.75, start - QPoint(0, 8))
        self._hop.setKeyValueAt(1, start)
        self._hop.setEasingCurve(QEasingCurve.OutQuad)
        self._hop.start()

    def apply_setting(self):
        """Lo muestra u oculta según lo marcado en Ajustes."""
        if get_bool("show_cat", True):
            self._place()
            self.show()
        else:
            self.hide()
            self.bubble.hide()

    # ------------------------------------------------------------- ratón
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._press = event.globalPosition().toPoint() - self.pos()
            self._start = event.globalPosition().toPoint()
            self._moved = False

    def mouseMoveEvent(self, event):
        if self._press is not None and event.buttons() & Qt.LeftButton:
            now = event.globalPosition().toPoint()
            if (now - self._start).manhattanLength() > 5:
                self._moved = True
            if self._moved:
                self.move(now - self._press)

    def mouseReleaseEvent(self, event):
        if event.button() != Qt.LeftButton or self._press is None:
            return
        self._press = None
        if self._moved:
            set_value("cat_x", self.x())
            set_value("cat_y", self.y())
        else:
            self.window_ref.show_with_clipboard()

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        self._add(menu, "Abrir con el texto copiado", self.window_ref.show_with_clipboard)
        self._add(menu, "Abrir CLIPCAT", self.window_ref.show_window)
        self._add(menu, "Ajustes", self.window_ref.open_settings)
        menu.addSeparator()
        self._add(menu, "Ocultar el gato (se activa en Ajustes)", self._hide_forever)
        menu.exec(event.globalPos())

    @staticmethod
    def _add(menu, text, slot):
        action = QAction(text, menu)
        action.triggered.connect(lambda _=False: slot())
        menu.addAction(action)

    def _hide_forever(self):
        set_value("show_cat", False)
        self.hide()
        self.bubble.hide()


class CatBubble(QWidget):
    """Globo de texto del gato, con botones de un clic. Se cierra solo."""

    def __init__(self, cat):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.cat = cat
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setObjectName("bubble")
        self.setStyleSheet("""
            #bubbleBody { background:#171A2B; border:1px solid #7C5CFF; border-radius:14px; }
            #bubbleBody QLabel { color:#F1F2FA; font-size:10pt; background:transparent; }
            #bubbleBody QPushButton { background:#7C5CFF; color:#FFFFFF; border:0; border-radius:9px;
                                      padding:6px 12px; font-weight:700; }
            #bubbleBody QPushButton:hover { background:#B9A6FF; }
            #bubbleBody QPushButton#ghost { background:#22263F; color:#F1F2FA; }
            #bubbleBody QPushButton#ghost:hover { background:#2F3452; }
        """)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        self.body = QFrame()
        self.body.setObjectName("bubbleBody")
        self.body.setFixedWidth(270)
        self.layout_ = QVBoxLayout(self.body)
        self.layout_.setContentsMargins(12, 10, 12, 10)
        self.layout_.setSpacing(8)
        self.label = QLabel()
        self.label.setWordWrap(True)
        self.layout_.addWidget(self.label)
        self.row = QGridLayout()
        self.row.setSpacing(6)
        self.buttons = []
        self.layout_.addLayout(self.row)
        outer.addWidget(self.body)
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.hide)

    def say(self, message, actions, on_action, seconds=10):
        self.label.setText(message)
        while self.row.count():
            item = self.row.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.buttons = []
        for i, name in enumerate(actions):
            button = QPushButton(name)
            button.setCursor(Qt.PointingHandCursor)
            if i > 0:
                button.setObjectName("ghost")  # la primera es la recomendada (naranja)
            button.clicked.connect(lambda _=False, n=name: (self.hide(), on_action(n)))
            self.row.addWidget(button, i // 2, i % 2)
            self.buttons.append(button)
        close = QPushButton("No, gracias")
        close.setObjectName("ghost")
        close.setCursor(Qt.PointingHandCursor)
        close.clicked.connect(self.hide)
        self.row.addWidget(close, (len(actions) + 1) // 2, 0, 1, 2)
        self.adjustSize()
        self._position()
        self.show()
        self.timer.start(seconds * 1000)

    def _position(self):
        area = QGuiApplication.primaryScreen().availableGeometry()
        x = self.cat.x() + SIZE - self.width()
        y = self.cat.y() - self.height() - 8
        if y < area.top():
            y = self.cat.y() + SIZE + 8
        x = min(max(x, area.left() + 4), area.right() - self.width() - 4)
        self.move(x, y)
