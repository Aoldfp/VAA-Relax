import os
import flet as ft
try:
    from app.mysql_db import mysql
except Exception:
    # Soporta ejecución directa del archivo: python app/pages/login.py
    import sys
    sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
    from app.mysql_db import mysql


def view(page: ft.Page) -> ft.View:
    def _env_true(name: str, default: str = "0") -> bool:
        val = os.environ.get(name, default)
        return str(val).lower() in ("1", "true", "yes", "on")

    def notify(msg: str) -> None:
        # Intento 1: SnackBar (preferido)
        try:
            sb = ft.SnackBar(ft.Text(msg))
            setattr(page, "snack_bar", sb)
            page.snack_bar.open = True  # type: ignore[attr-defined]
            page.update()
            return
        except Exception:
            pass
        # Intento 2: AlertDialog (fallback)
        try:
            dlg = ft.AlertDialog(content=ft.Text(msg))
            # Evita advertencia de Pylance: atributo "dialog" desconocido
            setattr(page, "dialog", dlg)
            dlg.open = True
            page.update()
        except Exception:
            # Último recurso: imprimir en consola
            print("NOTIFY:", msg)

    # Fondo del diseño (usar URI absoluta)
    from pathlib import Path
    def asset_path(rel: str) -> str:
        base = Path(__file__).resolve().parents[2]
        return str((base / rel).resolve())
    bg = ft.Image(src=asset_path("exports/iPhone 16 Plus - 2_2-38.png"), fit=ft.ImageFit.COVER)

    # Escala en función del tamaño actual de la ventana para mantener proporciones
    base_w, base_h = 430, 932
    cur_w = int(getattr(page, "width", base_w) or base_w)
    cur_h = int(getattr(page, "height", base_h) or base_h)
    sx = cur_w / base_w
    sy = cur_h / base_h
    s = sx if sx < sy else sy

    # Coordenadas base (calibradas para 430x932) y escaladas a la ventana actual
    BX = 84
    B_EMAIL_Y = 536
    B_PASS_Y = 607
    B_LOGIN_Y = 708
    B_SIGNUP_Y = 752

    X = int(BX * s)
    EMAIL_Y = int(B_EMAIL_Y * s)
    PASS_Y = int(B_PASS_Y * s)
    LOGIN_Y = int(B_LOGIN_Y * s)
    SIGNUP_Y = int(B_SIGNUP_Y * s)

    # Hotspot del tab superior "Sign Up"
    B_TAB_Y = B_EMAIL_Y - 140
    TAB_Y = int(B_TAB_Y * s)
    TAB_SIGNUP_X = int((BX + 160) * s)
    TAB_W = int(160 * s)
    TAB_H = int(48 * s)
    FIELD_W = int(320 * s)
    FIELD_H = int(36 * s)

    # TextFields TRANSPARENTES (sin borde) ubicados exactamente sobre el arte
    email_tf = ft.TextField(
        label=None,
        hint_text=None,
        width=FIELD_W,
        height=FIELD_H,
        border=ft.InputBorder.NONE,
        border_color="#00000000",
        bgcolor="#00000000",
        content_padding=ft.padding.only(left=int(18 * s), right=8, top=0, bottom=0),
        cursor_color="#000000",
        color="#000000",
        autofocus=True,
        dense=True,
    )
    pass_tf = ft.TextField(
        label=None,
        hint_text=None,
        password=True,
        can_reveal_password=False,
        width=FIELD_W,
        height=FIELD_H,
        border=ft.InputBorder.NONE,
        border_color="#00000000",
        bgcolor="#00000000",
        content_padding=ft.padding.only(left=int(18 * s), right=8, top=0, bottom=0),
        cursor_color="#000000",
        color="#000000",
        dense=True,
    )

    def on_login(e: ft.ControlEvent) -> None:
        email = (email_tf.value or "").strip()
        pwd = (pass_tf.value or "").strip()
        if not email or not pwd:
            notify("Ingresa correo y contraseña")
            return
        # Validación estricta contra la base de datos
        try:
            u = mysql.get_usuario_by_correo(email)
        except Exception as ex:
            # Si quieres habilitar bypass en caso de fallo, cambia el 0 a 1 abajo
            if _env_true("AUTH_BYPASS", "0"):
                page.session.set("user", {"email": email, "name": "Demo", "id": 0})
                page.go("/screen6")
                return
            notify(f"Error de conexión: {ex}")
            return
        if not u:
            notify("Correo no registrado")
            return
        stored = str(u.get("Contrasena", ""))
        if stored != pwd:
            notify("Contraseña incorrecta")
            return
        user_info = {
            "id": u.get("ID_Usuario"),
            "email": u.get("Correo"),
            "name": u.get("Nombre"),
            "role": u.get("Tipo_usuario"),
        }
        page.session.set("user", user_info)
        page.go("/screen6")

    login_hit = ft.Container(on_click=on_login, width=FIELD_W, height=56, bgcolor="#00000000")
    signup_hit = ft.Container(on_click=lambda e: page.go("/signup"), width=120, height=24, bgcolor="#00000000")

    # Placeholders estilo diseño (desaparecen al escribir o enfocar)
    email_ph = ft.Text("Correo", color="#9AA0A6", size=int(16 * s))
    pass_ph = ft.Text("Contraseña", color="#9AA0A6", size=int(16 * s))

    # Estado de foco
    state = {"email": False, "pass": False}

    def refresh_placeholders() -> None:
        email_empty = (email_tf.value or "") == ""
        pass_empty = (pass_tf.value or "") == ""
        email_ph.visible = email_empty and (not state["email"])
        pass_ph.visible = pass_empty and (not state["pass"])
        page.update()

    def on_email_change(e: ft.ControlEvent) -> None:
        refresh_placeholders()

    def on_pass_change(e: ft.ControlEvent) -> None:
        refresh_placeholders()

    def on_email_focus(e: ft.ControlEvent) -> None:
        state["email"] = True
        refresh_placeholders()

    def on_email_blur(e: ft.ControlEvent) -> None:
        state["email"] = False
        refresh_placeholders()

    def on_pass_focus(e: ft.ControlEvent) -> None:
        state["pass"] = True
        refresh_placeholders()

    def on_pass_blur(e: ft.ControlEvent) -> None:
        state["pass"] = False
        refresh_placeholders()

    email_tf.on_change = on_email_change
    email_tf.on_focus = on_email_focus
    email_tf.on_blur = on_email_blur
    pass_tf.on_change = on_pass_change
    pass_tf.on_focus = on_pass_focus
    pass_tf.on_blur = on_pass_blur

    # Ya que los TextField están transparentes sobre el arte, no necesitamos áreas extra

    # Apilamos la imagen y los controles posicionados por coordenadas
    layout = ft.Stack([
        ft.Container(content=bg, expand=True),
        # Hotspot del tab "Sign Up" en la parte superior del panel
        ft.Container(content=ft.Container(on_click=lambda e: page.go("/signup"), width=TAB_W, height=TAB_H, bgcolor="#00000000"), left=TAB_SIGNUP_X, top=TAB_Y),
        # Campos transparentes editables exactamente sobre el arte
        ft.Container(content=email_tf, left=X, top=EMAIL_Y),
        ft.Container(content=pass_tf, left=X, top=PASS_Y),
        # Placeholders del diseño (solo visibles cuando el campo está vacío y sin foco)
        ft.Container(content=email_ph, left=X+int(18 * s), top=EMAIL_Y+int(8 * s)),
        ft.Container(content=pass_ph, left=X+int(18 * s), top=PASS_Y+int(8 * s)),
        ft.Container(content=login_hit, left=X, top=LOGIN_Y),
        ft.Container(content=signup_hit, left=X + 170, top=SIGNUP_Y),
        ft.Container(content=ft.IconButton(icon="arrow_back", on_click=lambda e: page.go("/start")), left=10, top=10),
    ], expand=True)

    return ft.View(route="/login", controls=[layout])

if __name__ == "__main__":
    def _app(page: ft.Page):
        page.views.clear()
        page.views.append(view(page))
        page.update()
    ft.app(target=_app)
