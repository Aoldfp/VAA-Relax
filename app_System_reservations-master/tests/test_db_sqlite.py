import os

from app.db import Database


def test_sqlite_user_and_reservations(tmp_path, monkeypatch):
    db_path = tmp_path / "app.db"
    monkeypatch.setenv("APP_DB_PATH", str(db_path))

    db = Database()
    db.init_schema()

    # Crear usuario
    user_id = db.create_user("user@mail.com", "secret", name="Alexis")
    assert isinstance(user_id, int) and user_id > 0

    # Verificar autenticación correcta
    user = db.verify_user("user@mail.com", "secret")
    assert user and user["email"] == "user@mail.com"

    # Verificar autenticación incorrecta
    assert db.verify_user("user@mail.com", "bad") is None

    # Reservas
    rid = db.create_reservation(user_id, "Reserva demo", "2025-10-22 10:00")
    assert isinstance(rid, int)
    lst = db.list_reservations(user_id)
    assert len(lst) == 1 and lst[0]["title"] == "Reserva demo"

    # Duplicado de correo debe fallar
    try:
        db.create_user("user@mail.com", "secret2")
    except ValueError:
        pass
    else:
        raise AssertionError("Se esperaba ValueError por correo duplicado")

