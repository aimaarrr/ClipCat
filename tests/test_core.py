import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from ai import factory
from ai.base import AIError
from ai.prompts import build_system_prompt
from config import secrets, settings
from database.history import History
from tests.conftest import wait_for


# ---------- ajustes: el fallo de los "sí/no" de la v0.6 ----------
def test_bool_guardado_como_texto_false_se_lee_false():
    settings.set_value("prueba_bool", "false")
    assert settings.get_bool("prueba_bool", True) is False
    settings.set_value("prueba_bool", "true")
    assert settings.get_bool("prueba_bool", False) is True
    settings.set_value("prueba_bool", False)
    assert settings.get_bool("prueba_bool", True) is False


def test_int_invalido_usa_valor_por_defecto():
    settings.set_value("prueba_int", "abc")
    assert settings.get_int("prueba_int", 7) == 7


# ---------- historial ----------
def test_historial_crud(tmp_path):
    settings.set_value("save_history", True)
    h = History(tmp_path / "h.db")
    h.add("Traducir", "hola", "hello")
    h.add("Resumir", "texto", "res")
    rows = h.latest()
    assert [r[1] for r in rows] == ["Resumir", "Traducir"]
    assert h.get(rows[1][0])[3] == "hello"
    h.delete(rows[0][0])
    assert len(h.latest()) == 1
    h.clear()
    assert h.latest() == []


def test_historial_desactivado_no_guarda(tmp_path):
    settings.set_value("save_history", "false")
    h = History(tmp_path / "h2.db")
    h.add("Traducir", "a", "b")
    assert h.latest() == []
    settings.set_value("save_history", True)


# ---------- prompts ----------
def test_prompt_traducir_incluye_idioma_e_instrucciones():
    p = build_system_prompt("Traducir", "Francés", "tono formal")
    assert "Francés" in p and "tono formal" in p


def test_prompt_accion_invalida():
    with pytest.raises(ValueError):
        build_system_prompt("Bailar")


# ---------- proveedores contra un servidor falso ----------
class _Fake(BaseHTTPRequestHandler):
    seen = {}

    def log_message(self, *a):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        _Fake.seen = {"path": self.path, "headers": dict(self.headers), "body": body}
        if self.headers.get("Authorization") == "Bearer MALA" or self.headers.get("x-goog-api-key") == "MALA":
            self.send_response(401); self.end_headers(); self.wfile.write(b"{}"); return
        if self.path.endswith("/chat/completions"):
            out = {"choices": [{"message": {"content": " respuesta openai "}}]}
        elif ":generateContent" in self.path:
            out = {"candidates": [{"content": {"parts": [{"text": "respuesta "}, {"text": "gemini"}]}}]}
        else:
            out = {}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


@pytest.fixture()
def server(monkeypatch):
    srv = HTTPServer(("127.0.0.1", 0), _Fake)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_port}"
    keys = {"openai": "SK-OPENAI", "gemini": "SK-GEMINI"}
    monkeypatch.setattr(secrets, "get_key", lambda pid: keys.get(pid, ""))
    import ai.gemini_provider as gp
    monkeypatch.setattr(gp, "API_BASE", base + "/v1beta")
    settings.set_value("openai_url", base + "/v1")
    settings.set_value("openai_model", "m-openai")
    settings.set_value("gemini_model", "m-gemini")
    yield keys
    srv.shutdown()


def test_openai(server):
    settings.set_value("provider", "openai")
    out = factory.run_action("Corregir", "ola")
    assert out == "respuesta openai"
    seen = _Fake.seen
    assert seen["headers"]["Authorization"] == "Bearer SK-OPENAI"
    assert seen["body"]["model"] == "m-openai"
    assert seen["body"]["messages"][1]["content"] == "ola"


def test_gemini(server):
    settings.set_value("provider", "gemini")
    out = factory.run_action("Resumir", "texto largo")
    assert out == "respuesta gemini"
    seen = _Fake.seen
    assert seen["path"] == "/v1beta/models/m-gemini:generateContent"
    assert seen["headers"]["x-goog-api-key"] == "SK-GEMINI"
    assert seen["body"]["systemInstruction"]["parts"][0]["text"]
    assert seen["body"]["contents"][0]["parts"][0]["text"] == "texto largo"


def test_ids_antiguos_pasan_a_chatgpt():
    for antiguo in ("ollama", "claude", "api"):
        assert factory.get_provider(antiguo).id == "openai"


def test_clave_incorrecta_da_mensaje_claro(server):
    server["openai"] = "MALA"
    settings.set_value("provider", "openai")
    with pytest.raises(AIError, match="rechazó la clave"):
        factory.run_action("Corregir", "x")


def test_sin_clave_da_mensaje_claro(server):
    server["gemini"] = ""
    settings.set_value("provider", "gemini")
    with pytest.raises(AIError, match="Falta la clave"):
        factory.run_action("Corregir", "x")


def test_sin_conexion_da_mensaje_claro(monkeypatch):
    monkeypatch.setattr(secrets, "get_key", lambda pid: "K")
    settings.set_value("openai_url", "http://127.0.0.1:1")
    settings.set_value("provider", "openai")
    with pytest.raises(AIError, match="No hay conexión"):
        factory.run_action("Corregir", "x")


def test_proveedor_antiguo_api_equivale_a_openai():
    assert factory.get_provider("api").id == "openai"


def test_proveedor_invalido():
    with pytest.raises(AIError):
        factory.get_provider("inventado")


def test_test_conexion(server):
    settings.set_value("provider", "openai")
    assert "Conexión correcta" in factory.get_provider().test()


# ---------- atajo: debe entregarse en el hilo de la pantalla ----------
def test_senal_del_atajo_llega_al_hilo_principal(qapp):
    from PySide6.QtCore import QThread
    from core.hotkey import HotkeyListener
    hk = HotkeyListener()
    got = []
    hk.triggered.connect(lambda: got.append(QThread.currentThread() == qapp.thread()))
    threading.Thread(target=hk.triggered.emit).start()  # simula el hilo de 'keyboard'
    assert wait_for(lambda: bool(got))
    assert got == [True]


# ---------- ventana principal ----------
def test_flujo_completo_ventana(qapp, monkeypatch, tmp_path):
    import core.worker as worker
    from ui.main_window import MainWindow

    settings.set_value("save_history", True)
    settings.set_value("auto_copy", True)
    monkeypatch.setattr("ui.main_window.History", lambda: History(tmp_path / "w.db"))
    monkeypatch.setattr(worker, "run_action", lambda a, t: f"{a.upper()}: {t}")
    w = MainWindow()
    w.show()
    from PySide6.QtGui import QGuiApplication
    disponible = QGuiApplication.primaryScreen().availableGeometry().height()
    assert w.size().width() == 400
    assert w.size().height() <= disponible - 60  # cabe en la pantalla, con margen
    w.input.setPlainText("hola")
    assert w.counter.text() == "4 caracteres"
    w.process("Corregir")
    assert wait_for(lambda: w.output.toPlainText() != "")
    assert w.output.toPlainText() == "CORREGIR: hola", w.status.text()
    assert all(b.isEnabled() for b in w.tool_buttons)
    assert qapp.clipboard().text() == "CORREGIR: hola"
    assert w.history_list.count() == 1 and w.history_list.item(0).data(0x0100)


def test_error_de_ia_reactiva_botones(qapp, monkeypatch, tmp_path):
    from PySide6.QtWidgets import QMessageBox
    import core.worker as worker
    from ui.main_window import MainWindow

    monkeypatch.setattr("ui.main_window.History", lambda: History(tmp_path / "e.db"))
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)

    def boom(a, t):
        raise AIError("Falta la clave")
    monkeypatch.setattr(worker, "run_action", boom)
    w = MainWindow()
    w.input.setPlainText("hola")
    w.process("Traducir")
    assert wait_for(lambda: "No se pudo" in w.status.text())
    assert all(b.isEnabled() for b in w.tool_buttons)
    assert "No se pudo" in w.status.text()


def test_cerrar_sin_bandeja_cierra_de_verdad(qapp, monkeypatch, tmp_path):
    from PySide6.QtWidgets import QApplication
    from ui.main_window import MainWindow
    monkeypatch.setattr("ui.main_window.History", lambda: History(tmp_path / "c.db"))
    called = []
    monkeypatch.setattr(QApplication, "quit", staticmethod(lambda: called.append(1)))
    settings.set_value("minimize_on_close", "false")
    w = MainWindow()
    w.show()
    w.close()
    assert called == [1]
    settings.set_value("minimize_on_close", True)
    w2 = MainWindow()
    w2.show()
    w2.close()
    assert not w2.isVisible() and called == [1]


# ---------- tipografías incluidas ----------
def test_fuentes_incluidas_se_cargan(qapp):
    from ui.fonts import load_fonts
    families = load_fonts()
    assert "Poppins" in families and "Lato" in families


# ---------- barra de tareas y bandeja ----------
def test_ventana_normal_con_boton_en_barra_de_tareas(qapp, monkeypatch, tmp_path):
    from PySide6.QtCore import Qt
    from ui.main_window import MainWindow
    monkeypatch.setattr("ui.main_window.History", lambda: History(tmp_path / "t.db"))
    w = MainWindow()
    assert w.windowType() == Qt.Window              # ventana normal: sale en la barra de tareas al abrirse
    assert w.windowFlags() & Qt.WindowMinimizeButtonHint
    assert not (w.windowFlags() & Qt.WindowMaximizeButtonHint)


def test_cerrar_oculta_y_sin_bandeja_cierra(qapp, monkeypatch, tmp_path):
    from PySide6.QtWidgets import QApplication
    from ui.main_window import MainWindow
    monkeypatch.setattr("ui.main_window.History", lambda: History(tmp_path / "b.db"))
    called = []
    monkeypatch.setattr(QApplication, "quit", staticmethod(lambda: called.append(1)))
    settings.set_value("minimize_on_close", True)
    w = MainWindow()
    w.show()
    w.close()
    assert not w.isVisible() and called == []        # oculta: desaparece de la barra de tareas
    w2 = MainWindow()
    w2.has_tray = False                              # sin bandeja no se podría recuperar
    w2.show()
    w2.close()
    assert called == [1]


def test_pie_de_ajustes_con_autor_y_enlaces(qapp, monkeypatch, tmp_path):
    from PySide6.QtWidgets import QLabel, QPushButton
    from ui.settings_window import SettingsWindow
    from config.settings import AUTHOR_NAME, GITHUB_URL, LINKEDIN_URL
    s = SettingsWindow(History(tmp_path / "s.db"), None)
    texts = [l.text() for l in s.findChildren(QLabel)]
    assert any(AUTHOR_NAME in t for t in texts)
    tips = [b.toolTip() for b in s.findChildren(QPushButton)]
    assert GITHUB_URL in tips and LINKEDIN_URL in tips


def test_gato_flotante(qapp, monkeypatch, tmp_path):
    """El gato flotante cabe en la pantalla, abre la ventana con un clic y se puede ocultar."""
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QGuiApplication
    from PySide6.QtTest import QTest
    from database.history import History
    from ui.floating_cat import FloatingCat
    from ui.main_window import MainWindow

    monkeypatch.setattr("ui.main_window.History", lambda: History(tmp_path / "g.db"))
    monkeypatch.setattr("ui.floating_cat.set_value", lambda *a: None)
    monkeypatch.setattr("ui.floating_cat.get_bool", lambda *a: True)
    monkeypatch.setattr("ui.floating_cat.get_int", lambda k, d=0: d)
    window = MainWindow()
    window.hide()
    cat = FloatingCat(window)
    cat.apply_setting()
    area = QGuiApplication.primaryScreen().availableGeometry()
    assert area.contains(cat.geometry())
    assert cat.windowFlags() & Qt.WindowStaysOnTopHint

    QTest.mouseClick(cat, Qt.LeftButton)
    assert window.isVisible()

    monkeypatch.setattr("ui.floating_cat.get_bool", lambda *a: False)
    cat.apply_setting()
    assert not cat.isVisible()
    cat.close(); window.close()


def test_detector_del_gato():
    from core.detector import detect_language, suggest
    assert suggest("hola") is None                                   # muy corto
    assert suggest("https://github.com/aimaarrr") is None            # un enlace
    assert suggest("def f(x):\n    return {x: [1,2,3]}; # code();") is None
    assert detect_language("The meeting is on Monday and you have to be there") == "en"
    assert detect_language("Nous sommes dans la maison et je vous attends pour manger") == "fr"
    ingles = suggest("The report is ready and I think you should read this before the meeting")
    assert "Traducir" in ingles.actions and "inglés" in ingles.message
    largo = suggest("Esta es una frase de ejemplo que se repite. " * 20)
    assert largo.actions[0] == "Resumir"
    normal = suggest("ola komo estas, nesesito q me mandes el informe antes del biernes")
    assert normal.actions[0] == "Corregir" and "Mejorar" in normal.actions and len(normal.actions) == 4
    mensaje = suggest("Hola Aimar, ¿puedes enviarme el informe antes del viernes?")
    assert mensaje.actions[0] == "Responder"


def test_gato_ofrece_ayuda(qapp, monkeypatch, tmp_path):
    from PySide6.QtWidgets import QApplication
    from database.history import History
    from ui.floating_cat import FloatingCat
    from ui.main_window import MainWindow

    monkeypatch.setattr("ui.main_window.History", lambda: History(tmp_path / "b.db"))
    monkeypatch.setattr("ui.floating_cat.get_bool", lambda *a: True)
    monkeypatch.setattr("ui.floating_cat.get_int", lambda k, d=0: d)
    monkeypatch.setattr("ui.floating_cat.set_value", lambda *a: None)
    window = MainWindow()
    window.hide()
    llamadas = []
    monkeypatch.setattr(window, "quick_action", lambda a, t: llamadas.append((a, t)))
    cat = FloatingCat(window)
    cat.apply_setting()
    texto = "The report is ready and I think you should read this before the meeting"
    QApplication.clipboard().setText(texto)
    assert wait_for(lambda: cat.bubble.isVisible(), 3)
    botones = cat.bubble.buttons
    assert botones[0].text() == "Traducir" and len(botones) == 4
    botones[0].click()
    assert llamadas == [("Traducir", texto)]
    assert not cat.bubble.isVisible()
    cat.close(); window.close()


def test_titular_en_ingles_sin_palabras_de_enlace():
    from core.detector import suggest
    idea = suggest("NFL Week 14 Defining Stats: Shedeur Sanders Shines, JSN Chases Megatron")
    assert idea is not None and "Traducir" in idea.actions
    assert suggest("Quedamos mañana en la estación a las diez").actions[0] == "Corregir"


def test_herramientas_extra():
    from ai.prompts import ACTIONS, EXTRA_ACTIONS, build_system_prompt
    for accion in EXTRA_ACTIONS:
        assert build_system_prompt(accion)
    assert "corchetes" in build_system_prompt("Responder")
    assert len(ACTIONS) + len(EXTRA_ACTIONS) == 8


def test_traducir_siempre_en_el_globo():
    from core.detector import suggest
    for texto in ("Hi John, can we talk about the project later today?",
                  "Hola Aimar, ¿puedes enviarme el informe antes del viernes?",
                  "Quedamos mañana en la estación a las diez en punto"):
        assert "Traducir" in suggest(texto).actions


def test_ocho_herramientas_en_dos_grupos(qapp, monkeypatch, tmp_path):
    from database.history import History
    from ui.main_window import MainWindow, TOOL_GROUPS
    monkeypatch.setattr("ui.main_window.History", lambda: History(tmp_path / "t.db"))
    w = MainWindow()
    assert [g for g, _ in TOOL_GROUPS] == ["ENTENDER", "ESCRIBIR MEJOR"]
    assert len(w.tool_buttons) == 8
    w.close()
