import os
from pathlib import Path
import base64
import flet as ft


def view(page: ft.Page) -> ft.View:
    def logout(e: ft.ControlEvent) -> None:
        page.session.remove("user")
        page.go("/login")

    # Construye la ruta absoluta para que funcione tanto al ejecutar el paquete
    # como al ejecutar este archivo directamente desde app/pages.
    def asset_path(rel: str) -> str:
        base = Path(__file__).resolve().parents[2]
        p = (base / rel).resolve()
        return str(p)

    # Nueva imagen colocada por ti: "iPhone 16 Plus -5.png"
    # Resolver imagen de fondo con varias opciones robustas
    def find_home_image() -> Path:
        # 1) Variable de entorno con ruta completa
        env_path = os.environ.get("HOME_IMAGE_PATH")
        if env_path:
            p = Path(env_path)
            if p.exists():
                return p

        # 2) Candidatos comunes dentro de /exports
        base = Path(__file__).resolve().parents[2]
        candidates = [
            base / "exports/iPhone 16 Plus -5.png",
            base / "exports/iPhone 16 Plus - 5.png",
            base / "exports/iPhone 16 Plus - 5_2-107.png",
        ]
        for c in candidates:
            if c.exists():
                return c

        # 3) Buscar por patrón genérico dentro de exports
        exports_dir = base / "exports"
        if exports_dir.is_dir():
            for pat in ("*5*.png", "*5*.jpg", "*5*.jpeg"):
                for f in exports_dir.glob(pat):
                    return f
        return candidates[0]

    img_file = find_home_image()
    if img_file.exists():
        try:
            data = img_file.read_bytes()
            b64 = base64.b64encode(data).decode("ascii")
            bg = ft.Image(src_base64=b64, fit=ft.ImageFit.COVER)
        except Exception:
            bg = ft.Image(src=img_path, fit=ft.ImageFit.COVER)
    else:
        # Muestra un aviso claro si el archivo no existe
        bg = ft.Container(
            content=ft.Text(f"Imagen no encontrada: {img_path}", size=16, color="#ff0000"),
            alignment=ft.alignment.center,
        )

    layout = ft.Stack([
        ft.Container(content=bg, expand=True),
        ft.Container(content=ft.IconButton(icon="logout", tooltip="Salir", on_click=logout), left=8, top=8),
    ], expand=True)

    return ft.View(route="/home", controls=[layout])

if __name__ == "__main__":
    def _app(page: ft.Page):
        page.views.clear()
        page.views.append(view(page))
        page.update()
    ft.app(target=_app)
