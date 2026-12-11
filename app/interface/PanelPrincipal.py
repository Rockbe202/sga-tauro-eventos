import flet as ft
from app.interface.Config import Config

image_src = ("assets/Fondo.png",)
fit = "cover"


class PanelPrincipal:
    def __init__(self, page: ft.Page, menu_principal):
        self.page = page
        self.menu_principal = menu_principal

    def header(self):
        return ft.Container(
            content=ft.Column(
                [
                    ft.Text("Panel Principal", size=30, weight=ft.FontWeight.BOLD),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            padding=10,
            bgcolor="#273456",
            alignment=ft.Alignment(x=0, y=0),
            width=float("inf"),
        )

    def ir_a_registrar_alquiler(self, e):
        self.menu_principal.seleccionarInterfaz(1),
        self.page.update()

    def body(self):
        btn_ingresar_alquiler = ft.ElevatedButton(
            content=ft.Text("Ingresar Alquiler"),
            on_click=lambda e: self.ir_a_registrar_alquiler(e),
            width=200,
            height=50,
            bgcolor=Config.BUTTON_COLOR,
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=10),
                text_style=ft.TextStyle(color=ft.Colors.WHITE, size=16),
            ),
        )

        return ft.Container(
            expand=True,  # <- NECESARIO para que se vea el fondo
            content=ft.Stack(
                [
                    # Fondo con la imagen
                    ft.Container(
                        expand=True,
                        content=ft.Image(src="assets/background.png", fit="cover"),
                        padding=0,
                    ),
                    # Contenido original
                    ft.Container(
                        content=ft.Column(
                            [
                                btn_ingresar_alquiler,
                            ],
                            alignment=ft.MainAxisAlignment.END,
                            height=float("inf"),
                        ),
                        padding=ft.Padding(bottom=100, left=90, right=0, top=0),
                        expand=True,
                    ),
                ]
            ),
        )

    def contenedor(self):
        return ft.Container(
            content=ft.Column(
                [
                    self.header(),
                    self.body(),
                ],
                auto_scroll=True,
                alignment=ft.MainAxisAlignment.SPACE_AROUND,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=0,
            ),
            padding=0,
            expand=True,
        )
