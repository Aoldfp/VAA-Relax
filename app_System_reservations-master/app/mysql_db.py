import os
from typing import Any, Dict, List, Optional, Sequence, Tuple


def _read_dotenv_into_env(path: str = ".env") -> None:
    if not os.path.isfile(path):
        return
    try:
        with open(path, "r", encoding="utf-8") as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k = k.strip()
                v = v.strip().strip('"').strip("'")
                if k and k not in os.environ:
                    os.environ[k] = v
    except Exception:
        pass


_read_dotenv_into_env()


def _cfg(key: str, default: Optional[str] = None) -> str:
    val = os.environ.get(key)
    if val is None:
        return "" if default is None else str(default)
    return str(val)


def _build_conn_params() -> Dict[str, Any]:
    params: Dict[str, Any] = {
        "host": _cfg("DB_HOST", "127.0.0.1"),
        "port": int(_cfg("DB_PORT", "3306")),
        "user": _cfg("DB_USER", "root"),
        "password": _cfg("DB_PASSWORD", ""),
        "database": _cfg("DB_NAME", "vaarelax"),
        "charset": "utf8mb4",
        "cursorclass": None,  # set later to DictCursor
        "autocommit": True,
    }
    return params


class MySQLDB:
    """Pequeño wrapper sobre PyMySQL.

    Env vars esperadas (en .env o entorno):
      - DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD
    """

    def __init__(self) -> None:
        self._pymysql = None
        self._params = _build_conn_params()

    def _client(self):
        if self._pymysql is None:
            import pymysql  # type: ignore
            from pymysql.cursors import DictCursor  # type: ignore

            self._pymysql = pymysql
            self._params["cursorclass"] = DictCursor
        return self._pymysql

    def connect(self):
        pm = self._client()
        return pm.connect(**self._params)  # caller closes

    # Helpers ---------------------------------------------------------------
    def fetchall(self, sql: str, args: Optional[Sequence[Any]] = None) -> List[Dict[str, Any]]:
        with self.connect() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, args or ())
                rows = cur.fetchall()
        return list(rows)

    def fetchone(self, sql: str, args: Optional[Sequence[Any]] = None) -> Optional[Dict[str, Any]]:
        with self.connect() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, args or ())
                row = cur.fetchone()
        return dict(row) if row else None

    def execute(self, sql: str, args: Optional[Sequence[Any]] = None) -> int:
        with self.connect() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, args or ())
                return int(cur.lastrowid or 0)

    # Ejemplos con tablas sugeridas (ajusta nombres/columnas a tu esquema)
    def create_user(self, email: str, password_hash: str, name: str = "") -> int:
        sql = "INSERT INTO users(email, name, password_hash) VALUES(%s,%s,%s)"
        return self.execute(sql, (email, name, password_hash))

    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        return self.fetchone("SELECT * FROM users WHERE email=%s", (email,))

    def create_reservation(self, user_id: int, title: str, start_at: str, end_at: str, notes: str = "") -> int:
        sql = (
            "INSERT INTO reservations(user_id, title, start_at, end_at, notes) "
            "VALUES(%s,%s,%s,%s,%s)"
        )
        return self.execute(sql, (user_id, title, start_at, end_at, notes))

    def list_reservations(self, user_id: int) -> List[Dict[str, Any]]:
        sql = "SELECT id, title, start_at, end_at, notes FROM reservations WHERE user_id=%s ORDER BY id DESC"
        return self.fetchall(sql, (user_id,))

    # --- Esquema del proyecto (tablas en español) -------------------------
    # Tabla: usuario
    #   ID_Usuario (PK INT)
    #   Correo VARCHAR(100)
    #   Tipo_usuario VARCHAR(50)
    #   Nombre VARCHAR(100)
    #   Contraseña VARCHAR(100)  (algunos esquemas usan Contrasena sin tilde)

    def get_usuario_by_correo(self, correo: str) -> Optional[Dict[str, Any]]:
        correo = correo.strip().lower()
        # Intento con columna con tilde y alias neutral
        try:
            return self.fetchone(
                "SELECT ID_Usuario, Correo, Tipo_usuario, Nombre, `Contraseña` AS Contrasena FROM usuario WHERE Correo=%s LIMIT 1",
                (correo,),
            )
        except Exception:
            # Fallback si la columna se llama Contrasena (sin tilde)
            return self.fetchone(
                "SELECT ID_Usuario, Correo, Tipo_usuario, Nombre, Contrasena AS Contrasena FROM usuario WHERE Correo=%s LIMIT 1",
                (correo,),
            )

    def create_usuario(self, correo: str, nombre: str, contrasena: str, tipo_usuario: str = "cliente") -> int:
        correo = correo.strip().lower()
        # Usamos SQL con backticks por si hay tilde
        try:
            return self.execute(
                "INSERT INTO usuario (Correo, Nombre, `Contraseña`, Tipo_usuario) VALUES (%s,%s,%s,%s)",
                (correo, nombre, contrasena, tipo_usuario),
            )
        except Exception:
            # Fallback sin tilde
            return self.execute(
                "INSERT INTO usuario (Correo, Nombre, Contrasena, Tipo_usuario) VALUES (%s,%s,%s,%s)",
                (correo, nombre, contrasena, tipo_usuario),
            )

    def verify_usuario(self, correo: str, contrasena: str) -> Optional[Dict[str, Any]]:
        u = self.get_usuario_by_correo(correo)
        if not u:
            return None
        # Comparación simple (la tabla guarda texto plano). Si luego migras a hash, cambia aquí.
        if str(u.get("Contrasena", "")) == str(contrasena):
            return {
                "id": u.get("ID_Usuario"),
                "email": u.get("Correo"),
                "name": u.get("Nombre"),
                "role": u.get("Tipo_usuario"),
            }
        return None

    # --- Verificación de correo -------------------------------------------
    def _ensure_verification_table(self) -> None:
        sql = (
            "CREATE TABLE IF NOT EXISTS usuario_verificacion ("
            " id INT PRIMARY KEY AUTO_INCREMENT,"
            " user_id INT NOT NULL,"
            " token VARCHAR(128) NOT NULL,"
            " expires_at DATETIME NULL,"
            " used_at DATETIME NULL,"
            " created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,"
            " INDEX(user_id),"
            " UNIQUE(token)"
            ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4"
        )
        with self.connect() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)

    def create_verification_token(self, user_id: int, token: str, expires_at: Optional[str] = None) -> int:
        self._ensure_verification_table()
        sql = "INSERT INTO usuario_verificacion(user_id, token, expires_at) VALUES(%s,%s,%s)"
        return self.execute(sql, (user_id, token, expires_at))

    def mark_token_used(self, token: str) -> int:
        sql = "UPDATE usuario_verificacion SET used_at=NOW() WHERE token=%s AND used_at IS NULL"
        return self.execute(sql, (token,))

    def get_verification_by_token(self, token: str) -> Optional[Dict[str, Any]]:
        return self.fetchone(
            "SELECT id, user_id, token, expires_at, used_at FROM usuario_verificacion WHERE token=%s",
            (token,),
        )

    def is_usuario_verificado(self, user_id: int) -> bool:
        row = self.fetchone(
            "SELECT 1 FROM usuario_verificacion WHERE user_id=%s AND used_at IS NOT NULL LIMIT 1",
            (user_id,),
        )
        return bool(row)


# Instancia global
mysql = MySQLDB()

if __name__ == "__main__":
    # Prueba de conexión rápida
    try:
        with mysql.connect() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1 AS ok")
                print(cur.fetchone())
        print("MySQL OK: conectado")
    except Exception as e:
        print(f"Error conectando a MySQL: {e}")
