"""Historial de operaciones en SQLite (archivo local en ~/.clipnova)."""
import sqlite3
from contextlib import closing
from datetime import datetime

from config.settings import DB_PATH, get_bool


class History:
    def __init__(self, path=None):
        self.path = path or DB_PATH
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._execute(
            """CREATE TABLE IF NOT EXISTS operations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                action TEXT NOT NULL,
                original TEXT NOT NULL,
                result TEXT NOT NULL,
                created_at TEXT NOT NULL
            )"""
        )

    def _execute(self, sql, params=(), fetch=False):
        with closing(sqlite3.connect(self.path)) as con:
            with con:
                cur = con.execute(sql, params)
                return cur.fetchall() if fetch else None

    def add(self, action, original, result):
        if not get_bool("save_history", True):
            return
        self._execute(
            "INSERT INTO operations(action, original, result, created_at) VALUES(?,?,?,?)",
            (action, original, result, datetime.now().strftime("%d/%m/%Y %H:%M")),
        )

    def latest(self, limit=30):
        """Devuelve filas (id, acción, original, resultado, fecha), la más nueva primero."""
        return self._execute(
            "SELECT id, action, original, result, created_at FROM operations "
            "ORDER BY id DESC LIMIT ?",
            (limit,), fetch=True,
        )

    def get(self, op_id):
        rows = self._execute(
            "SELECT id, action, original, result, created_at FROM operations WHERE id=?",
            (op_id,), fetch=True,
        )
        return rows[0] if rows else None

    def delete(self, op_id):
        self._execute("DELETE FROM operations WHERE id=?", (op_id,))

    def clear(self):
        self._execute("DELETE FROM operations")
