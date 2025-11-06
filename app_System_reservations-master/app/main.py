import flet as ft
# Permite ejecutar como paquete (python -m app.main) o como script directo (Run Python File)
try:
    from .router import route_change  # type: ignore
except Exception:
    # Fallback cuando se ejecuta app/main.py directamente
    import os
    import sys
    sys.path.append(os.path.dirname(os.path.dirname(__file__)))
    from app.router import route_change  # type: ignore


def main(page: ft.Page) -> None:
    page.title = "VAA Relax"
    page.theme_mode = ft.ThemeMode.LIGHT
    # Modo ventana centrado: tamaño relativo y centrado en pantalla
    try:
        # Asegurar ventana (no fullscreen ni maximizada)
        if hasattr(page, "window_full_screen"):
            setattr(page, "window_full_screen", False)
        win = getattr(page, "window", None)
        if win is not None and hasattr(win, "full_screen"):
            try:
                win.full_screen = False
            except Exception:
                pass
        if hasattr(page, "window_maximized"):
            setattr(page, "window_maximized", False)
        if win is not None and hasattr(win, "maximized"):
            try:
                win.maximized = False
            except Exception:
                pass

        # Tamaño sugerido (ventana) con límites mínimos
        base_w, base_h = 400, 820
        try:
            # Si la API expone medidas del monitor, úsalo para escalar
            screen_w = int(getattr(page, "width", base_w) or base_w)
            screen_h = int(getattr(page, "height", base_h) or base_h)
        except Exception:
            screen_w, screen_h = base_w, base_h
        target_w = max(360, min(520, int(screen_w * 0.6)))
        target_h = max(700, min(940, int(screen_h * 0.9)))

        if hasattr(page, "window_width"):
            setattr(page, "window_width", target_w)
        if hasattr(page, "window_height"):
            setattr(page, "window_height", target_h)
        if win is not None:
            try:
                win.width = target_w
                win.height = target_h
                if hasattr(win, "center"):
                    win.center()
            except Exception:
                pass

        # Permitir redimensionar
        if hasattr(page, "window_resizable"):
            setattr(page, "window_resizable", True)
    except Exception:
        pass

    # Recalcular layout al cambiar tamaño (para mantener el escalado)
    try:
        def _on_resize(_):
            route_change(page)
        setattr(page, "on_resize", _on_resize)
    except Exception:
        pass
    page.on_route_change = lambda e: route_change(page)
    if not page.route:
        page.go("/start")
    else:
        route_change(page)


if __name__ == "__main__":
    ft.app(target=main)
