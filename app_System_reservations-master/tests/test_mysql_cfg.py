from app.mysql_db import MySQLDB, _cfg


def test__cfg_env(monkeypatch):
    monkeypatch.setenv("DB_HOST", "example.local")
    assert _cfg("DB_HOST", "127.0.0.1") == "example.local"
    # default is returned as string when not set
    assert _cfg("NO_VAR", "x") == "x"


def test_verify_usuario_with_fallback(monkeypatch):
    db = MySQLDB()

    # Fuerza que get_usuario_by_correo use la consulta sin tilde
    calls = {"with_tilde": 0, "without_tilde": 0}

    def fake_fetchone(sql, args=None):
        if "`Contraseña`" in sql:
            calls["with_tilde"] += 1
            raise Exception("columna con tilde no disponible")
        calls["without_tilde"] += 1
        # Devolver un usuario válido
        return {
            "ID_Usuario": 1,
            "Correo": "user@mail.com",
            "Nombre": "Alexis",
            "Tipo_usuario": "cliente",
            "Contrasena": "secret",
        }

    # Monkeypatch de nivel instancia
    db.fetchone = fake_fetchone  # type: ignore[assignment]

    u = db.get_usuario_by_correo("user@mail.com")
    assert u and u["Correo"] == "user@mail.com"
    assert calls["with_tilde"] == 1 and calls["without_tilde"] == 1

    # Verificar contraseña correcta/incorrecta
    def fake_get_by_mail(correo: str):
        return {
            "ID_Usuario": 2,
            "Correo": correo,
            "Nombre": "Alexis",
            "Tipo_usuario": "cliente",
            "Contrasena": "secret",
        }

    db.get_usuario_by_correo = fake_get_by_mail  # type: ignore[assignment]
    assert db.verify_usuario("user@mail.com", "secret")
    assert db.verify_usuario("user@mail.com", "bad") is None

