import os
import sqlite3
import hashlib
import secrets
from typing import Any, Dict, Iterable, List, Optional


def _default_db_path() -> str:
    base = os.environ.get("APP_DB_PATH")
    if base:
        return base
    data_dir = os.path.join(os.getcwd(), "data")
    os.makedirs(data_dir, exist_ok=True)
    return os.path.join(data_dir, "app.db")


class Database:
    """Tiny SQLite wrapper without external deps.

    - File path configurable via env `APP_DB_PATH`.
    - Provides basic user auth + reservations CRUD helpers.
    """

    def __init__(self, db_path: Optional[str] = None) -> None:
        self.db_path = db_path or _default_db_path()
        self._ensure_db()

    def _conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, detect_types=sqlite3.PARSE_DECLTYPES)
        conn.row_factory = sqlite3.Row
        return conn

    def _ensure_db(self) -> None:
        # Touch file path by opening a connection
        with self._conn() as conn:
            pass

    # Schema -----------------------------------------------------------------
    def init_schema(self) -> None:
        with self._conn() as conn:
            c = conn.cursor()
            c.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT UNIQUE NOT NULL,
                    name TEXT,
                    password_hash TEXT NOT NULL,
                    salt TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            c.execute(
                """
                CREATE TABLE IF NOT EXISTS reservations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    start_at TEXT,
                    end_at TEXT,
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(user_id) REFERENCES users(id)
                )
                """
            )
            conn.commit()

    # Users ------------------------------------------------------------------
    @staticmethod
    def _hash_password(password: str, salt: Optional[str] = None) -> (str, str):
        if salt is None:
            salt = secrets.token_hex(16)
        h = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
        return h, salt

    def create_user(self, email: str, password: str, name: str = "") -> int:
        email = email.strip().lower()
        pwd_hash, salt = self._hash_password(password)
        with self._conn() as conn:
            try:
                cur = conn.execute(
                    "INSERT INTO users(email, name, password_hash, salt) VALUES(?,?,?,?)",
                    (email, name, pwd_hash, salt),
                )
                conn.commit()
                return int(cur.lastrowid)
            except sqlite3.IntegrityError:
                raise ValueError("El correo ya está registrado")

    def verify_user(self, email: str, password: str) -> Optional[Dict[str, Any]]:
        email = email.strip().lower()
        with self._conn() as conn:
            row = conn.execute(
                "SELECT id, email, name, password_hash, salt FROM users WHERE email=?",
                (email,),
            ).fetchone()
            if not row:
                return None
            expected = row["password_hash"]
            salt = row["salt"]
            got, _ = self._hash_password(password, salt)
            if got != expected:
                return None
            return {"id": row["id"], "email": row["email"], "name": row["name"]}

    # Reservations -----------------------------------------------------------
    def create_reservation(
        self,
        user_id: int,
        title: str,
        start_at: Optional[str] = None,
        end_at: Optional[str] = None,
        notes: str = "",
    ) -> int:
        with self._conn() as conn:
            cur = conn.execute(
                "INSERT INTO reservations(user_id, title, start_at, end_at, notes) VALUES(?,?,?,?,?)",
                (user_id, title, start_at, end_at, notes),
            )
            conn.commit()
            return int(cur.lastrowid)

    def list_reservations(self, user_id: int) -> List[Dict[str, Any]]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT id, title, start_at, end_at, notes, created_at FROM reservations WHERE user_id=? ORDER BY created_at DESC",
                (user_id,),
            ).fetchall()
            return [dict(row) for row in rows]


# Singleton de conveniencia
db = Database()

if __name__ == "__main__":
    # Inicializa las tablas cuando ejecutes: python -m app.db
    db.init_schema()
    print(f"DB lista en: {db.db_path}")

