import sqlite3
from pathlib import Path
from typing import Any, Dict, Optional


class SqlStorage:
    def __init__(self, db_path: str = "backend/data.sqlite"):
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self._init()

    def _init(self):
        cur = self.conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS config (
                key TEXT PRIMARY KEY,
                value TEXT
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS devices (
                id TEXT PRIMARY KEY,
                name TEXT
            )
            """
        )
        self.conn.commit()

    def get_config(self) -> Dict[str, Any]:
        cur = self.conn.cursor()
        cur.execute("SELECT key, value FROM config")
        rows = cur.fetchall()
        return {k: v for k, v in rows}

    def set_config(self, key: str, value: str):
        cur = self.conn.cursor()
        cur.execute(
            "INSERT INTO config(key, value) VALUES(?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (key, value),
        )
        self.conn.commit()

