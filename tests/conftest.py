import os
import sys
import tempfile
from pathlib import Path

# Pruebas sin pantalla y sin tocar los ajustes reales del usuario.
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
_home = tempfile.mkdtemp(prefix="clipnova_test_home_")
os.environ["HOME"] = _home
os.environ["XDG_CONFIG_HOME"] = _home
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from PySide6.QtWidgets import QApplication


@pytest.fixture(scope="session")
def qapp():
    return QApplication.instance() or QApplication([])


def wait_for(condition, timeout=3.0):
    """Espera (procesando eventos de Qt) hasta que se cumpla la condición."""
    import time
    from PySide6.QtCore import QCoreApplication
    end = time.time() + timeout
    while time.time() < end:
        QCoreApplication.processEvents()
        if condition():
            return True
        time.sleep(0.01)
    return False
