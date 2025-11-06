import flet as ft
from pathlib import Path


def view(page: ft.Page) -> ft.View:
    # Redirect to login if no session user
    try:
        if not page.session.get("user"):
            # Allow viewing without auth if needed; comment next line to disable redirect
            pass
    except Exception:
        pass

    base = Path(__file__).resolve().parents[2]
    # Use the beach image already present in exports (screen 5) as background
    bg_path = (base / "exports/iPhone 16 Plus - 5.png").resolve()
    bg = ft.Image(src=str(bg_path), fit=ft.ImageFit.COVER)

    # Responsive scale (designed for 430x932 artboard)
    BASE_W, BASE_H = 430, 932
    cur_w = int(getattr(page, "width", BASE_W) or BASE_W)
    cur_h = int(getattr(page, "height", BASE_H) or BASE_H)
    s = min(cur_w / BASE_W, cur_h / BASE_H)

    # Sizes based on scale
    title_size = int(16 * s)
    section_title_size = int(22 * s)
    avatar_size = int(150 * s)
    card_w = int(300 * s)
    card_pad = int(18 * s)
    field_height = int(42 * s)
    button_w = int(300 * s)
    button_h = int(44 * s)

    # Top bar (back, centered title, settings)
    top_back = ft.IconButton(icon="arrow_back", on_click=lambda e: page.go("/home"))
    top_settings = ft.IconButton(icon="settings")

    topbar = ft.Stack([
        ft.Row([top_back], alignment=ft.MainAxisAlignment.START),
        ft.Row([ft.Text("PERFIL DE USUARIOS", size=title_size, weight=ft.FontWeight.W_700)],
               alignment=ft.MainAxisAlignment.CENTER),
        ft.Row([top_settings], alignment=ft.MainAxisAlignment.END),
    ],
        width=cur_w,
        height=int(48 * s),
        padding=ft.padding.symmetric(horizontal=8),
    )

    # Photo section
    foto_title = ft.Text("Foto", size=section_title_size, weight=ft.FontWeight.W_700, color="#000000")
    avatar = ft.CircleAvatar(radius=avatar_size // 2, bgcolor="#D9D9D9")

    # Card with fields
    def _tf(placeholder: str) -> ft.TextField:
        return ft.TextField(
            hint_text=placeholder,
            border=ft.InputBorder.UNDERLINE,
            height=field_height,
            dense=True,
            border_color="#B0B0B0",
            cursor_color="#000000",
            read_only=True,
        )

    nombre = _tf("Nombre completo")
    correo = _tf("Correo")
    telefono = _tf("Telefono")
    fecha_nac = _tf("Fecha de Nacimiento")
    domicilio = _tf("Domicilio")
    pais = _tf("Pais")

    form_card = ft.Container(
        content=ft.Column([
            nombre,
            correo,
            telefono,
            fecha_nac,
            domicilio,
            pais,
        ], spacing=int(6 * s), tight=True),
        width=card_w,
        padding=card_pad,
        bgcolor=ft.colors.WHITE,
        border_radius=int(26 * s),
        opacity=0.96,
    )

    # Buttons
    edit_btn = ft.ElevatedButton(
        text="Editar Informacion",
        width=button_w,
        height=button_h,
        bgcolor="#3C5A99",
        color=ft.colors.WHITE,
        on_click=lambda e: [setattr(tf, "read_only", False) for tf in (nombre, correo, telefono, fecha_nac, domicilio, pais)] and page.update(),
    )
    save_btn = ft.ElevatedButton(
        text="Guardar Cambios",
        width=button_w,
        height=button_h,
        bgcolor="#3C5A99",
        color=ft.colors.WHITE,
        on_click=lambda e: None,
    )

    cerrar_btn = ft.ElevatedButton(
        text="Cerrar\nSesion",
        width=int(150 * s),
        height=int(42 * s),
        bgcolor="#2C4B90",
        color=ft.colors.WHITE,
        on_click=lambda e: page.go("/login"),
    )
    eliminar_btn = ft.ElevatedButton(
        text="Eliminar\nCuenta",
        width=int(150 * s),
        height=int(42 * s),
        bgcolor="#BFBFBF",
        color=ft.colors.BLACK,
        on_click=lambda e: None,
    )

    content_col = ft.Column(
        [
            topbar,
            ft.Container(height=int(8 * s)),
            ft.Row([foto_title], alignment=ft.MainAxisAlignment.CENTER),
            ft.Row([avatar], alignment=ft.MainAxisAlignment.CENTER),
            ft.Container(height=int(8 * s)),
            ft.Row([form_card], alignment=ft.MainAxisAlignment.CENTER),
            ft.Container(height=int(12 * s)),
            ft.Row([edit_btn], alignment=ft.MainAxisAlignment.CENTER),
            ft.Row([save_btn], alignment=ft.MainAxisAlignment.CENTER),
            ft.Container(height=int(12 * s)),
            ft.Row([cerrar_btn, eliminar_btn], alignment=ft.MainAxisAlignment.CENTER, spacing=int(12 * s)),
            ft.Container(height=int(16 * s)),
        ],
        expand=True,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=int(6 * s),
    )

    layout = ft.Stack([
        ft.Container(content=bg, expand=True),
        ft.Container(content=content_col, expand=True, padding=ft.padding.symmetric(horizontal=int(20 * s), vertical=int(10 * s))),
    ], expand=True)

    return ft.View(route="/profile", controls=[layout])


if __name__ == "__main__":
    def _app(page: ft.Page):
        page.views.clear()
        page.views.append(view(page))
        page.update()
    ft.app(target=_app)
