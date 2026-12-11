import flet as ft
import psycopg2

from app.interface.Config import Config
from app.logic.Usuario import Usuario


class UsuariosIU:
    def __init__(self, page: ft.Page, menu_principal, usuario_actual):
        self.page = page
        self.menu_principal = menu_principal
        self.usuario_actual = usuario_actual
        self.usuario = Usuario()
        self.usuarios = self.usuario.listar_usuarios()

    def actualizar_datos(self):
        self.usuarios = self.usuario.listar_usuarios()
        self.menu_principal.actualizarVista(self.contenedor())

    def dialog_agregar(self):
        nombre = ft.TextField(
            label="Nombre de usuario",
            bgcolor=ft.Colors.WHITE,
            text_style=ft.TextStyle(color=ft.Colors.BLACK),
        )
        password = ft.TextField(
            label="Contraseña (mínimo 8 caracteres)",
            password=True,
            can_reveal_password=True,
            bgcolor=ft.Colors.WHITE,
            text_style=ft.TextStyle(color=ft.Colors.BLACK),
        )
        rol = ft.Dropdown(
            label="Rol",
            value=Usuario.OPERADOR,
            options=[
                ft.DropdownOption(key=Usuario.ADMIN, content=ft.Text("Administrador")),
                ft.DropdownOption(key=Usuario.OPERADOR, content=ft.Text("Operador")),
            ],
        )

        def guardar(e):
            try:
                self.usuario.crear_usuario(nombre.value, password.value, rol.value)
            except (ValueError, psycopg2.Error) as error:
                Config.showMessageSnackbar(f"No se creó el usuario: {error}", "error")
                return
            Config.close_dialog(self.page)
            Config.showMessageSnackbar("Usuario creado.", "success")
            self.actualizar_datos()

        return ft.AlertDialog(
            modal=True,
            title=ft.Text("Crear usuario"),
            content=ft.Column([nombre, password, rol], tight=True, width=380),
            actions=[
                ft.TextButton("Guardar", on_click=guardar),
                ft.TextButton("Cancelar", on_click=lambda e: Config.close_dialog(self.page)),
            ],
        )

    def dialog_editar(self, usuario):
        rol = ft.Dropdown(
            label="Rol",
            value=usuario["rolUsuario"],
            options=[
                ft.DropdownOption(key=Usuario.ADMIN, content=ft.Text("Administrador")),
                ft.DropdownOption(key=Usuario.OPERADOR, content=ft.Text("Operador")),
            ],
        )
        activo = ft.Switch(
            label="Cuenta activa",
            value=usuario["activoUsuario"],
        )
        password = ft.TextField(
            label="Nueva contraseña (opcional, mínimo 8 caracteres)",
            password=True,
            can_reveal_password=True,
            bgcolor=ft.Colors.WHITE,
            text_style=ft.TextStyle(color=ft.Colors.BLACK),
        )

        def guardar(e):
            try:
                self.usuario.actualizar_usuario(
                    usuario["idUsuario"],
                    rol.value,
                    activo.value,
                    self.usuario_actual["idUsuario"],
                    password.value,
                )
            except (ValueError, psycopg2.Error) as error:
                Config.showMessageSnackbar(f"No se actualizaron los cambios: {error}", "error")
                return
            Config.close_dialog(self.page)
            Config.showMessageSnackbar("Usuario actualizado.", "success")
            self.actualizar_datos()

        return ft.AlertDialog(
            modal=True,
            title=ft.Text(f"Usuario: {usuario['nombreUsuario']}"),
            content=ft.Column([rol, activo, password], tight=True, width=420),
            actions=[
                ft.TextButton("Guardar", on_click=guardar),
                ft.TextButton("Cancelar", on_click=lambda e: Config.close_dialog(self.page)),
            ],
        )

    def tabla_usuarios(self):
        filas = []
        for usuario in self.usuarios:
            filas.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(str(usuario["idUsuario"]), color=Config.TEXT_COLOR)),
                        ft.DataCell(ft.Text(usuario["nombreUsuario"], color=Config.TEXT_COLOR)),
                        ft.DataCell(
                            ft.Text(
                                "Administrador"
                                if usuario["rolUsuario"] == Usuario.ADMIN
                                else "Operador",
                                color=Config.TEXT_COLOR,
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                "Activo" if usuario["activoUsuario"] else "Inactivo",
                                color=ft.Colors.GREEN
                                if usuario["activoUsuario"]
                                else ft.Colors.RED,
                            )
                        ),
                        ft.DataCell(
                            ft.IconButton(
                                icon=ft.Icons.EDIT,
                                tooltip="Editar rol, estado o contraseña",
                                icon_color=Config.PRIMARY_COLOR,
                                on_click=lambda e, u=usuario: Config.open_dialog(
                                    self.page, self.dialog_editar(u)
                                ),
                            )
                        ),
                    ]
                )
            )

        return ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("ID")),
                ft.DataColumn(ft.Text("Usuario")),
                ft.DataColumn(ft.Text("Rol")),
                ft.DataColumn(ft.Text("Estado")),
                ft.DataColumn(ft.Text("Acciones")),
            ],
            rows=filas,
            heading_row_color=ft.Colors.BLUE_GREY_100,
            data_row_color=ft.Colors.WHITE,
            width=float("inf"),
            expand=True,
        )

    def contenedor(self):
        tabla = self.tabla_usuarios()
        return ft.Container(
            content=ft.Column(
                [
                    ft.Container(
                        content=ft.Row(
                            [
                                ft.Text(
                                    "Gestión de Usuarios",
                                    size=28,
                                    weight=ft.FontWeight.BOLD,
                                    color=ft.Colors.WHITE,
                                    expand=True,
                                ),
                                ft.ElevatedButton(
                                    "Nuevo usuario",
                                    icon=ft.Icons.PERSON_ADD,
                                    bgcolor=Config.SIDEBAR_COLOR,
                                    color=ft.Colors.WHITE,
                                    on_click=lambda e: Config.open_dialog(
                                        self.page, self.dialog_agregar()
                                    ),
                                ),
                            ]
                        ),
                        bgcolor=Config.PRIMARY_COLOR,
                        padding=24,
                    ),
                    ft.Container(
                        content=ft.Column([tabla], scroll=ft.ScrollMode.AUTO, expand=True),
                        bgcolor=ft.Colors.WHITE,
                        padding=16,
                        expand=True,
                    ),
                ],
                expand=True,
                spacing=0,
            ),
            expand=True,
        )
