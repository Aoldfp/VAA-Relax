import flet as ft
from pathlib import Path


def view(page: ft.Page) -> ft.View:
    base = Path(__file__).resolve().parents[2]
    img = (base / "exports/iPhone 16 Plus - 6_3-218.png").resolve().as_uri()
    bg = ft.Image(src=img, fit=ft.ImageFit.COVER)
    layout = ft.Stack([
        ft.Container(content=bg, expand=True),
    ], expand=True)
    return ft.View(route="/screen6", controls=[layout])

if __name__ == "__main__":
    def _app(page: ft.Page):
        page.views.clear()
        page.views.append(view(page))
        page.update()
    ft.app(target=_app)
