from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget


class Card(QFrame):
    """Tarjeta blanca con título (y número de paso opcional) y un widget opcional a la derecha."""

    def __init__(self, title: str, right_widget: QWidget | None = None,
                 number: int | None = None, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.body = QVBoxLayout(self)
        self.body.setContentsMargins(10, 7, 10, 9)
        self.body.setSpacing(5)

        header = QHBoxLayout()
        header.setContentsMargins(0, 0, 0, 0)
        header.setSpacing(8)
        if number is not None:
            badge = QLabel(str(number))
            badge.setObjectName("badge")
            header.addWidget(badge)
        label = QLabel(title)
        label.setObjectName("cardtitle")
        header.addWidget(label)
        header.addStretch()
        if right_widget is not None:
            header.addWidget(right_widget)
        self.body.addLayout(header)
