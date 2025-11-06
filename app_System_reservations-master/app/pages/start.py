import flet as ft
from pathlib import Path


def view(page: ft.Page) -> ft.View:
    # Fondo exportado desde Figma (usar URI absoluta para fiabilidad)
    def asset_path(rel: str) -> str:
        base = Path(__file__).resolve().parents[2]
        return str((base / rel).resolve())

    bg = ft.Image(src=asset_path("exports/iPhone 16 Plus - 1_2-2.png"), fit=ft.ImageFit.COVER)

    # Zonas clicables transparentes ubicadas cerca de los controles del diseño
    # 1) Botón grande "Log In"
    login_hit = ft.GestureDetector(
        on_tap=lambda e: page.go("/login"),
        content=ft.Container(width=330, height=56, bgcolor="#00000000"),
    )

    # 2) Enlace "Sign Up"
    signup_hit = ft.GestureDetector(
        on_tap=lambda e: page.go("/signup"),
        content=ft.Container(width=140, height=24, bgcolor="#00000000"),
    )

    # 3) Botón volver (arriba-izquierda)
    back_btn = ft.IconButton(icon="arrow_back", on_click=lambda e: page.go("/start"))

    # Coloca los hotspots cerca de la parte inferior para coincidir con el arte
    hotspots = ft.Container(
        content=ft.Column(
            [
                login_hit,
                ft.Container(height=12),
                signup_hit,
            ],
            alignment=ft.MainAxisAlignment.END,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.padding.only(left=20, right=20, bottom=28, top=12),
        expand=True,
    )

    topbar = ft.Container(
        content=ft.Row([back_btn], alignment=ft.MainAxisAlignment.START),
        padding=ft.padding.all(8),
        expand=False,
    )

    # Importante: no expandir el contenedor del topbar para que no cubra
    # toda la pantalla y bloquee los toques de los hotspots.
    layout = ft.Stack([
        ft.Container(content=bg, expand=True),
        hotspots,              # zonas clicables (login / signup)
        topbar,                # botón volver (pequeño, no cubre toda el área)
    ], expand=True)

    return ft.View(route="/start", controls=[layout])

if __name__ == "__main__":
    def _app(page: ft.Page):
        page.views.clear()
        page.views.append(view(page))
        page.update()
    ft.app(target=_app)
