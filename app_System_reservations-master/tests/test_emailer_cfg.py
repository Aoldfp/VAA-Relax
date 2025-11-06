from pathlib import Path
from app.emailer import _cfg


def test_emailer_cfg_reads_env_and_dotenv(tmp_path, monkeypatch):
    # Env var tiene prioridad
    monkeypatch.setenv("SMTP_HOST", "mail.env.local")
    assert _cfg("SMTP_HOST", "smtp.example") == "mail.env.local"

    # Si no está en env, se lee de .env
    monkeypatch.delenv("SMTP_HOST", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text("SMTP_HOST=mail.dot.env\n", encoding="utf-8")
    cwd = Path.cwd()
    try:
        # Cambiar cwd temporalmente para que el lector encuentre .env
        import os

        os.chdir(tmp_path)
        assert _cfg("SMTP_HOST", "smtp.example") == "mail.dot.env"
    finally:
        os.chdir(cwd)

