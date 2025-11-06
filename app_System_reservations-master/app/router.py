import flet as ft
from .pages.start import view as start_view
from .pages.login import view as login_view
from .pages.signup import view as signup_view
from .pages.home import view as home_view
from .pages.screen6 import view as screen6_view
from .pages.profile import view as profile_view
from .pages.screen10 import view as screen10_view
from .pages.perfil_de_usuario import view as perfil_view


def route_change(page: ft.Page) -> None:
    try:
        route = page.route or "/start"
        page.views.clear()
        if route.startswith("/start") or route == "/":
            page.views.append(start_view(page))
        elif route.startswith("/login"):
            page.views.append(login_view(page))
        elif route.startswith("/signup"):
            page.views.append(signup_view(page))
        elif route.startswith("/home"):
            page.views.append(home_view(page))
        elif route.startswith("/screen6"):
            page.views.append(screen6_view(page))
        elif route.startswith("/screen10"):
            page.views.append(screen10_view(page))
        elif route.startswith("/profile"):
            page.views.append(profile_view(page))
        elif route.startswith("/perfil"):
            page.views.append(perfil_view(page))
        else:
            page.views.append(start_view(page))
    except Exception as ex:
        page.views.clear()
        page.views.append(ft.View(route="/error", controls=[ft.Text(f"Error: {ex}")]))
    page.update()
