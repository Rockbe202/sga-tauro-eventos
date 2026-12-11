import flet as ft
import psycopg2

from app.interface.MenuPrincipal import MenuPrincipal
from app.interface.Config import Config
from app.logic.Usuario import Usuario


class InicioSesion:
    def __init__(self, page: ft.Page):
        self.page = page
        self.usuario = Usuario()
        self.username_field, self.password_field = self.create_text_fields()
        self.title_box = self.create_title_box()
        self.login_box = self.create_login_box()

    # Método para manejar el evento de inicio de sesión
    def on_login(self, e):
        try:
            self.usuario.asegurar_esquema()
            usuario = self.usuario.autenticar(
                self.username_field.value, self.password_field.value
            )
        except (ValueError, psycopg2.Error) as error:
            self.page.snack_bar = ft.SnackBar(
                content=ft.Text(f"No se pudo validar el acceso: {error}"),
                open=True,
            )
            self.page.update()
            return

        if usuario is None:
            self.page.snack_bar = ft.SnackBar(
                content=ft.Text("Usuario o contraseña incorrectos, o cuenta inactiva."),
                open=True,
            )
            self.page.update()
            return

        menu_principal = MenuPrincipal(self.page, usuario)
        self.page.clean()
        menu_principal.construirPagina()

    # Método para crear los campos de texto
    def create_text_fields(self):
        username_field = ft.TextField(
            label="Usuario",
            width=250,
            border_radius=10,
            border_color=Config.LINE_COLOR,
            color=ft.Colors.WHITE,
        )
        password_field = ft.TextField(
            label="Contraseña",
            password=True,
            can_reveal_password=True,
            width=250,
            border_color="#e9ddcc",
            border_radius=10,
            color=ft.Colors.WHITE,
        )
        return username_field, password_field

    # Método para crear el contenedor de bienvenida
    def create_title_box(self):
        return ft.Container(
            content=ft.Column(
                [
                    ft.Text(
                        "BIENVENIDO",
                        size=40,
                        weight=ft.FontWeight.BOLD,
                        color=ft.Colors.WHITE,
                    )
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            bgcolor=Config.SECONDARY_COLOR,
            border_radius=ft.BorderRadius(top_left=0, top_right=100, bottom_right=100, bottom_left=0),
            width=self.page.width * 0.4,
            height=float("inf"),  # Ocupa toda la altura
            alignment=ft.Alignment(0, 0),
        )

    # Método para crear el contenedor de login
    def create_login_box(self):
        login_content = ft.Column(
            [
                ft.Text("Iniciar sesión", size=30, weight=ft.FontWeight.BOLD, color="#ffffff"),
                ft.Container(
                    content=ft.Column(
                        [
                            self.username_field,
                            self.password_field,
                        ],
                    )
                ),
                ft.ElevatedButton(
                    "Ingresar",
                    color="#ffffff",
                    on_click=self.on_login,
                    bgcolor="#5FCFB7",
                    width=250,
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=40,
            expand_loose=True,
        )

        return ft.Container(
            content=ft.Column(
                [
                    ft.Container(
                        content=login_content,
                        margin=0,
                        bgcolor=Config.CARD_COLOR,
                        alignment=ft.Alignment(0, 0),
                        border_radius=30,
                        padding=20,
                    ),
                ],
                width=300,
                height=600,
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=20,
            margin=0,
            border_radius=10,
            bgcolor="#273456",
            width=self.page.width * 0.45,
            height=float("inf"),
            alignment=ft.Alignment(0, 0),
        )

    # Método para construir la interfaz de la página
    def build(self):
        self.page.title = "Login Page"
        self.page.padding = 0
        self.page.theme_mode = ft.ThemeMode.DARK
        self.page.vertical_alignment = ft.MainAxisAlignment.CENTER
        self.page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
        self.page.bgcolor = "#273456"

        # Añadir los contenedores a la página
        self.page.add(
            ft.Row(
                [self.title_box, self.login_box],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.STRETCH,
                expand=True,
            )
        )