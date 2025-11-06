import flet as ft
try:
    from app.mysql_db import mysql
    from app.emailer import send_verification_email
except Exception:
    # Soporta ejecución directa del archivo: python app/pages/signup.py
    import os, sys
    sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
    from app.mysql_db import mysql
    from app.emailer import send_verification_email
import secrets


def view(page: ft.Page) -> ft.View:
    def do_signup(e: ft.ControlEvent) -> None:
        e_mail = (email.value or "").strip()
        password = (pwd.value or "").strip()
        full_name = f"{(name.value or '').strip()} {(last.value or '').strip()}".strip()
        if not e_mail or not password:
            notify("Completa los campos obligatorios")
            return
        try:
            # Por ahora almacenamos texto plano según tu esquema.
            user_id = mysql.create_usuario(e_mail, full_name, password, tipo_usuario="cliente")
            # Generar token de verificación y enviar correo
            token = secrets.token_urlsafe(32)
            mysql.create_verification_token(user_id, token)
            verify_url = f"http://127.0.0.1:8000/verify?token={token}"
            try:
                send_verification_email(e_mail, verify_url)
            except Exception as mail_err:
                notify(f"Usuario creado, pero no se pudo enviar el correo: {mail_err}")
        except Exception as ex:
            notify(f"No se pudo crear el usuario: {ex}")
            return
        notify("Te enviamos un correo de verificación. Revisa tu bandeja.")
        page.go("/login")

    def notify(msg: str) -> None:
        sb = ft.SnackBar(ft.Text(msg))
        try:
            setattr(page, "snack_bar", sb)
            page.snack_bar.open = True  # type: ignore[attr-defined]
        except Exception:
            pass
        page.update()

    email = ft.TextField(label="E-mail")
    name = ft.TextField(label="Nombre")
    last = ft.TextField(label="Apellidos")
    pwd = ft.TextField(label="Contraseña", password=True, can_reveal_password=True)

    form = ft.Column([
        ft.Text("Crear cuenta", size=22, weight=ft.FontWeight.W_600),
        name,
        last,
        email,
        pwd,
        ft.Row([
            ft.ElevatedButton("Sign Up", on_click=do_signup, expand=True),
        ]),
        ft.TextButton("Ya tengo cuenta", on_click=lambda e: page.go("/login")),
    ], spacing=10, tight=True)

    return ft.View(route="/signup", controls=[
        ft.Stack([
            ft.Container(content=form, padding=20),
            ft.Container(
                content=ft.Row([
                    ft.IconButton(icon="arrow_back", on_click=lambda e: page.go("/start"))
                ], alignment=ft.MainAxisAlignment.START),
                padding=10,
                expand=True,
            ),
        ])
    ])

if __name__ == "__main__":
    def _app(page: ft.Page):
        page.views.clear()
        page.views.append(view(page))
        page.update()
    ft.app(target=_app)
