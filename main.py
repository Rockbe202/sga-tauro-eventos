import os
import flet as ft
from app.interface.InicioSesion import InicioSesion
import warnings
from app.interface.Config import Config


warnings.filterwarnings("ignore", category=DeprecationWarning)


def main(page: ft.Page):
    Config.set_page(page)
    inicioSesion = InicioSesion(page)
    inicioSesion.build()


if os.getenv("FLET_WEB", "0") == "1":
    # Modo contenedor (Docker): sirve la app como web en el puerto indicado
    ft.app(
        target=main,
        view=None,
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8550")),
        assets_dir="public",
    )
else:
    # Modo escritorio (como antes)
    ft.app(target=main)
