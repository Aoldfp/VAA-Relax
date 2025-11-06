import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


def _cfg(k: str, default: str = "") -> str:
    v = os.environ.get(k)
    if v is not None:
        return v
    # Simple .env reader (no deps)
    try:
        with open(".env", "r", encoding="utf-8") as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, val = line.split("=", 1)
                if key.strip() == k:
                    return val.strip().strip('"').strip("'")
    except Exception:
        pass
    return default


def send_verification_email(to_email: str, verify_url: str) -> None:
    host = _cfg("SMTP_HOST", "smtp.gmail.com")
    port = int(_cfg("SMTP_PORT", "587"))
    user = _cfg("SMTP_USER", "")
    pwd = _cfg("SMTP_PASSWORD", "")
    sender = _cfg("SMTP_FROM", user or "no-reply@example.com")

    subject = "Verifica tu cuenta - VAA Relax"
    html = f"""
    <html>
      <body>
        <p>Hola,</p>
        <p>Gracias por registrarte. Haz clic en el siguiente enlace para verificar tu correo:</p>
        <p><a href="{verify_url}">{verify_url}</a></p>
        <p>Si no fuiste tú, ignora este mensaje.</p>
      </body>
    </html>
    """

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = to_email
    msg.attach(MIMEText("Verifica tu cuenta: " + verify_url, "plain", "utf-8"))
    msg.attach(MIMEText(html, "html", "utf-8"))

    with smtplib.SMTP(host, port) as server:
        server.starttls()
        if user and pwd:
            server.login(user, pwd)
        server.sendmail(sender, [to_email], msg.as_string())

