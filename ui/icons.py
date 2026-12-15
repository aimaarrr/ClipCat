"""Iconos propios de CLIPCAT, dibujados con código (sin archivos externos).

Todos se dibujan sobre una cuadrícula de 24x24 y se escalan al tamaño pedido,
así que se ven nítidos en cualquier zoom de Windows.
"""
import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (
    QBrush, QColor, QIcon, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap,
)

_SCALE = 2  # se dibuja al doble de resolución y se reduce, para bordes suaves


def _canvas(size: int) -> QPixmap:
    pix = QPixmap(size * _SCALE, size * _SCALE)
    pix.setDevicePixelRatio(_SCALE)
    pix.fill(Qt.transparent)
    return pix


def _painter(pix: QPixmap, size: int, stroke: QColor, width: float = 1.9) -> QPainter:
    p = QPainter(pix)
    p.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
    p.scale(size / 24.0, size / 24.0)
    pen = QPen(stroke, width)
    pen.setCapStyle(Qt.RoundCap)
    pen.setJoinStyle(Qt.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.NoBrush)
    return p


def _sparkle_path(cx, cy, r_out, r_in) -> QPainterPath:
    path = QPainterPath()
    for i in range(8):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi / 4 * i - math.pi / 2
        pt = QPointF(cx + r * math.cos(a), cy + r * math.sin(a))
        path.moveTo(pt) if i == 0 else path.lineTo(pt)
    path.closeSubpath()
    return path


def _draw(name: str, p: QPainter, color: QColor) -> None:
    if name == "translate":  # globo terráqueo
        p.drawEllipse(QRectF(3.5, 3.5, 17, 17))
        p.drawEllipse(QRectF(8.5, 3.5, 7, 17))
        p.drawLine(QPointF(3.5, 12), QPointF(20.5, 12))
    elif name == "summarize":  # líneas de texto que se acortan
        p.drawLine(QPointF(4, 6.5), QPointF(20, 6.5))
        p.drawLine(QPointF(4, 12), QPointF(16, 12))
        p.drawLine(QPointF(4, 17.5), QPointF(11, 17.5))
    elif name == "correct":  # visto
        path = QPainterPath()
        path.moveTo(4.5, 12.5)
        path.lineTo(9.5, 17.5)
        path.lineTo(19.5, 6.5)
        p.drawPath(path)
    elif name == "improve":  # destello
        p.setBrush(QBrush(color))
        p.drawPath(_sparkle_path(11, 13, 8, 2.6))
        p.drawPath(_sparkle_path(19, 5, 3.2, 1.1))
    elif name == "gear":
        p.drawEllipse(QRectF(8.5, 8.5, 7, 7))
        for i in range(8):
            a = math.pi / 4 * i
            p.drawLine(
                QPointF(12 + 6.2 * math.cos(a), 12 + 6.2 * math.sin(a)),
                QPointF(12 + 9 * math.cos(a), 12 + 9 * math.sin(a)),
            )
        p.drawEllipse(QRectF(5.5, 5.5, 13, 13))
    elif name == "paste":
        p.drawRoundedRect(QRectF(5, 5, 14, 16), 2.5, 2.5)
        p.setBrush(QBrush(color))
        p.drawRoundedRect(QRectF(8.5, 2.5, 7, 4), 1.5, 1.5)
        p.setBrush(Qt.NoBrush)
        p.drawLine(QPointF(8.5, 12), QPointF(15.5, 12))
        p.drawLine(QPointF(8.5, 16), QPointF(13.5, 16))
    elif name == "copy":
        p.drawRoundedRect(QRectF(8.5, 8.5, 12, 12), 2.5, 2.5)
        p.drawLine(QPointF(5.5, 15.5), QPointF(5.5, 6.5))
        p.drawLine(QPointF(5.5, 6.5), QPointF(6.5, 5.5))
        p.drawLine(QPointF(6.5, 5.5), QPointF(15.5, 5.5))
    elif name == "clear":
        p.drawLine(QPointF(6, 6), QPointF(18, 18))
        p.drawLine(QPointF(18, 6), QPointF(6, 18))
    elif name == "trash":
        p.drawLine(QPointF(4.5, 7), QPointF(19.5, 7))
        p.drawRoundedRect(QRectF(6.5, 7, 11, 13), 2, 2)
        p.drawLine(QPointF(9.5, 4), QPointF(14.5, 4))
        p.drawLine(QPointF(10, 11), QPointF(10, 16))
        p.drawLine(QPointF(14, 11), QPointF(14, 16))
    elif name == "test":  # rayo
        path = QPainterPath()
        path.moveTo(13, 3)
        path.lineTo(6, 13.5)
        path.lineTo(12, 13.5)
        path.lineTo(11, 21)
        path.lineTo(18, 10.5)
        path.lineTo(12, 10.5)
        path.closeSubpath()
        p.drawPath(path)
    elif name == "reply":  # flecha que responde
        path = QPainterPath()
        path.moveTo(10, 6); path.lineTo(4.5, 11.5); path.lineTo(10, 17)
        p.drawPath(path)
        body = QPainterPath()
        body.moveTo(4.5, 11.5); body.lineTo(14, 11.5); body.cubicTo(18, 11.5, 19.5, 13.5, 19.5, 18)
        p.drawPath(body)
    elif name == "explain":  # bombilla
        p.drawEllipse(QRectF(6.5, 3.5, 11, 11))
        p.drawLine(QPointF(10, 18), QPointF(14, 18))
        p.drawLine(QPointF(10.6, 20.5), QPointF(13.4, 20.5))
    elif name == "shorten":  # líneas cada vez más cortas
        p.drawLine(QPointF(4, 6.5), QPointF(20, 6.5))
        p.drawLine(QPointF(4, 12), QPointF(15, 12))
        p.drawLine(QPointF(4, 17.5), QPointF(10, 17.5))
    elif name == "extract":  # embudo: se queda con lo importante
        path = QPainterPath()
        path.moveTo(4, 5); path.lineTo(20, 5); path.lineTo(14, 12.5); path.lineTo(14, 19); path.lineTo(10, 17); path.lineTo(10, 12.5)
        path.closeSubpath()
        p.drawPath(path)
    elif name == "code":  # < >
        for sign in (1, -1):
            x0 = 9 if sign == 1 else 15
            path = QPainterPath()
            path.moveTo(x0, 6.5)
            path.lineTo(x0 - sign * 5, 12)
            path.lineTo(x0, 17.5)
            p.drawPath(path)
    elif name == "linkedin":  # monograma «in»
        p.drawRoundedRect(QRectF(3.5, 3.5, 17, 17), 3.2, 3.2)
        p.drawLine(QPointF(8.3, 11.3), QPointF(8.3, 16.4))
        p.drawPoint(QPointF(8.3, 8.4))
        p.drawLine(QPointF(12.2, 11.3), QPointF(12.2, 16.4))
        path = QPainterPath()
        path.moveTo(12.2, 13.6)
        path.cubicTo(12.2, 10.6, 16.3, 10.4, 16.3, 13.7)
        path.lineTo(16.3, 16.4)
        p.drawPath(path)
    elif name == "eye":
        p.drawEllipse(QRectF(9, 9, 6, 6))
        p.drawArc(QRectF(2.5, 4.5, 19, 15), 30 * 16, 120 * 16)
        p.drawArc(QRectF(2.5, 4.5, 19, 15), 210 * 16, 120 * 16)
    else:
        raise ValueError(f"Icono desconocido: {name}")


def icon(name: str, color: str = "#E6EBF2", size: int = 20) -> QIcon:
    qcolor = QColor(color)
    pix = _canvas(size)
    p = _painter(pix, size, qcolor)
    _draw(name, p, qcolor)
    p.end()
    return QIcon(pix)


def _star(cx, cy, r_out, r_in) -> QPainterPath:
    path = QPainterPath()
    for i in range(8):
        r = r_out if i % 2 == 0 else r_in
        ang = math.pi / 4 * i - math.pi / 2
        pt = QPointF(cx + r * math.cos(ang), cy + r * math.sin(ang))
        path.moveTo(pt) if i == 0 else path.lineTo(pt)
    path.closeSubpath()
    return path


def logo_pixmap(size: int = 64) -> QPixmap:
    """Logotipo ClipCat (de «copycat»): gato morado de ojos felices con una pinza de portapapeles."""
    pix = _canvas(size)
    p = QPainter(pix)
    p.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
    p.scale(size / 24.0, size / 24.0)

    # base negro azulado con un filo morado muy fino
    base = QLinearGradient(0, 0, 24, 24)
    base.setColorAt(0.0, QColor("#1B1F36"))
    base.setColorAt(1.0, QColor("#090A12"))
    p.setPen(QPen(QColor("#4B3A9A"), 0.7))
    p.setBrush(QBrush(base))
    p.drawRoundedRect(QRectF(0.6, 0.6, 22.8, 22.8), 6.4, 6.4)

    # cabeza del gato
    head = QPainterPath()
    head.moveTo(5.0, 3.8)
    head.lineTo(9.6, 7.0)
    head.quadTo(12.0, 6.3, 14.4, 7.0)
    head.lineTo(19.0, 3.8)
    head.cubicTo(19.9, 8.0, 20.6, 10.6, 20.4, 13.2)
    head.cubicTo(20.0, 17.6, 16.4, 20.6, 12.0, 20.6)
    head.cubicTo(7.6, 20.6, 4.0, 17.6, 3.6, 13.2)
    head.cubicTo(3.4, 10.6, 4.1, 8.0, 5.0, 3.8)
    head.closeSubpath()
    fur = QLinearGradient(12, 3.5, 12, 21)
    fur.setColorAt(0.0, QColor("#C4B5FD"))
    fur.setColorAt(1.0, QColor("#7C5CFF"))
    p.setPen(Qt.NoPen)
    p.setBrush(QBrush(fur))
    p.drawPath(head)

    # interior de las orejas
    p.setBrush(QBrush(QColor("#5B3FD6")))
    for pts in (((6.2, 6.0), (8.6, 7.6), (6.0, 8.8)), ((17.8, 6.0), (15.4, 7.6), (18.0, 8.8))):
        ear = QPainterPath()
        ear.moveTo(*pts[0]); ear.lineTo(*pts[1]); ear.lineTo(*pts[2]); ear.closeSubpath()
        p.drawPath(ear)

    # ojos felices: arcos ^ ^
    p.setBrush(Qt.NoBrush)
    eye = QPen(QColor("#0B0D16"), 1.1)
    eye.setCapStyle(Qt.RoundCap)
    p.setPen(eye)
    p.drawArc(QRectF(6.6, 10.6, 3.4, 3.4), 20 * 16, 140 * 16)
    p.drawArc(QRectF(14.0, 10.6, 3.4, 3.4), 20 * 16, 140 * 16)

    # bigotes
    whisker = QPen(QColor("#0B0D16"), 0.7)
    whisker.setCapStyle(Qt.RoundCap)
    p.setPen(whisker)
    p.drawLine(QPointF(3.9, 15.4), QPointF(8.2, 16.0))
    p.drawLine(QPointF(4.4, 17.7), QPointF(8.4, 17.4))
    p.drawLine(QPointF(20.1, 15.4), QPointF(15.8, 16.0))
    p.drawLine(QPointF(19.6, 17.7), QPointF(15.6, 17.4))

    # nariz en forma de destello
    p.setPen(Qt.NoPen)
    p.setBrush(QBrush(QColor("#EDE9FE")))
    p.drawPath(_star(12.0, 15.6, 2.0, 0.6))

    # pinza de portapapeles sujeta a la cabeza (el «clip»)
    p.setPen(QPen(QColor("#0B0D16"), 0.6))
    p.setBrush(QBrush(QColor("#EDE9FE")))
    p.drawRoundedRect(QRectF(10.0, 4.6, 4.0, 2.8), 1.0, 1.0)
    p.setPen(QPen(QColor("#5B3FD6"), 0.6, Qt.SolidLine, Qt.RoundCap))
    p.drawLine(QPointF(10.9, 6.0), QPointF(13.1, 6.0))
    p.end()
    return pix


def logo_icon(size: int = 64) -> QIcon:
    return QIcon(logo_pixmap(size))


def save_check(file_path, size=14, color="#FFFFFF"):
    """Marca de verificación para las casillas activadas (se usa desde el estilo QSS)."""
    pix = _canvas(size)
    p = _painter(pix, size, QColor(color), 2.8)
    tick = QPainterPath()
    tick.moveTo(5.0, 12.8)
    tick.lineTo(10.0, 17.6)
    tick.lineTo(19.0, 7.2)
    p.drawPath(tick)
    p.end()
    pix.save(str(file_path))


def save_chevron(file_path, size=12, color="#C9CFD9"):
    """Flechita hacia abajo para los desplegables."""
    pix = _canvas(size)
    p = _painter(pix, size, QColor(color), 2.6)
    arrow = QPainterPath()
    arrow.moveTo(5.0, 9.0)
    arrow.lineTo(12.0, 16.0)
    arrow.lineTo(19.0, 9.0)
    p.drawPath(arrow)
    p.end()
    pix.save(str(file_path))


def tile_icon(name: str, fg: str, bg: str, size: int = 36) -> QIcon:
    """Icono de ficha: símbolo de color sobre un recuadro redondeado de tono suave."""
    pix = _canvas(size)
    p = QPainter(pix)
    p.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
    p.setPen(Qt.NoPen)
    p.setBrush(QBrush(QColor(bg)))
    p.drawRoundedRect(QRectF(0, 0, size, size), size * 0.3, size * 0.3)
    inner = size * 0.58
    offset = (size - inner) / 2
    p.translate(offset, offset)
    p.scale(inner / 24.0, inner / 24.0)
    pen = QPen(QColor(fg), 2.0)
    pen.setCapStyle(Qt.RoundCap)
    pen.setJoinStyle(Qt.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.NoBrush)
    _draw(name, p, QColor(fg))
    p.end()
    return QIcon(pix)
