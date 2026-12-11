import flet as ft
from app.interface.Config import Config
from app.logic.Cliente import Cliente


class ClienteIU:
    def __init__(self, page: ft.Page, menu_principal):
        self.page = page
        self.menu_principal = menu_principal
        self.cliente = Cliente()
        self.tabla = None
        self.data_clients = self.cliente.consultarClientes()
        self.estadisticasData = self.cliente.mostrarEstadisticasClientes()
        # filtros disponibles para el buscador (True = activo)
        self.search_filters = {
            "cedulaCliente": True,
            "nombreCliente": True,
            "telefonoCliente": True,
        }
        # TextField de búsqueda (referencia para actualizar hint dinámicamente)
        self.search_field = ft.TextField(
            hint_text="Buscar cliente...",
            suffix_icon=ft.Icons.SEARCH,
            border_color=Config.BACKGROUND_COLOR,
            bgcolor=Config.BACKGROUND_COLOR,
            border_radius=10,
            hint_style=ft.TextStyle(color=ft.Colors.GREY_600),
            text_style=ft.TextStyle(color=ft.Colors.BLACK),
            on_change=lambda e: self.filtrar_clientes(e.control.value),
        )

    def refresh_data(self):
        self.data_clients = self.cliente.consultarClientes()
        self.estadisticasData = self.cliente.mostrarEstadisticasClientes()
        self.tabla = None

    def dialog_agregar(self):
        textCedula = ft.TextField(
            label="Cédula",
            border_color=Config.SIDEBAR_COLOR,
            bgcolor=ft.Colors.WHITE,
            text_style=ft.TextStyle(color=ft.Colors.BLACK),
            label_style=ft.TextStyle(color=ft.Colors.BLACK54),
        )
        textNombre = ft.TextField(
            label="Nombre",
            border_color=Config.SIDEBAR_COLOR,
            bgcolor=ft.Colors.WHITE,
            text_style=ft.TextStyle(color=ft.Colors.BLACK),
            label_style=ft.TextStyle(color=ft.Colors.BLACK54),
        )
        textTelefono = ft.TextField(
            label="Teléfono",
            border_color=Config.SIDEBAR_COLOR,
            bgcolor=ft.Colors.WHITE,
            text_style=ft.TextStyle(color=ft.Colors.BLACK),
            label_style=ft.TextStyle(color=ft.Colors.BLACK54),
        )
        textDireccion = ft.TextField(
            label="Dirección",
            border_color=Config.SIDEBAR_COLOR,
            bgcolor=ft.Colors.WHITE,
            text_style=ft.TextStyle(color=ft.Colors.BLACK),
            label_style=ft.TextStyle(color=ft.Colors.BLACK54),
        )

        def guardar_cliente(e):
                guardado = self.cliente.guardarDatosDelCliente(
                    textCedula.value,
                    textNombre.value,
                    textTelefono.value,
                    textDireccion.value,
                )
                if not guardado:
                    return
                Config.close_dialog(self.page)
                self.refresh_data()
                self.menu_principal.actualizarVista(
                    self.contenedor()
                )  # Actualiza la vista de clientes
                self.page.update()
        dlg_modal = ft.AlertDialog(
            modal=True,
            title=ft.Text("Agregar Nuevo Cliente"),
            content=ft.Container(
                content=ft.Column(
                    [
                        textCedula,
                        textNombre,
                        textTelefono,
                        textDireccion,
                    ],
                    spacing=10,
                    tight=False,
                    alignment=ft.MainAxisAlignment.START,
                ),
                padding=ft.Padding(left=16, right=16, top=16, bottom=16),
                width=360,
                height=320,
                bgcolor=ft.Colors.WHITE,
            ),
            actions=[
                ft.TextButton("Guardar", on_click=lambda e: guardar_cliente(e)),
                ft.TextButton(
                    "Cancelar", on_click=lambda e: Config.close_dialog(self.page)
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
            bgcolor=Config.PRIMARY_COLOR,
        )

        return dlg_modal

    def dialog_eliminar(self, id):
        def eliminar_cliente(e):
            if not self.cliente.eliminarCliente(int(id)):
                return
            Config.close_dialog(self.page)
            self.refresh_data()
            self.menu_principal.actualizarVista(
                self.contenedor()
            )  # Actualiza la vista de clientes
            self.page.update()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Eliminar Cliente"),
            content=ft.Text("¿Estás seguro de que deseas eliminar este cliente?"),
            actions=[
                ft.TextButton("Si", on_click=lambda e: eliminar_cliente(e)),
                ft.TextButton("No", on_click=lambda e: Config.close_dialog(self.page)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        return dialog

    def dialog_editar(self, id):
        cliente = self.cliente.buscarClientePorID(int(id))
        textCedula = ft.TextField(
            label="Cédula",
            border_color=Config.SIDEBAR_COLOR,
            bgcolor=ft.Colors.WHITE,
            text_style=ft.TextStyle(color=ft.Colors.BLACK),
            label_style=ft.TextStyle(color=ft.Colors.BLACK54),
            value=cliente.get("cedulaCliente", ""),
        )
        textNombre = ft.TextField(
            label="Nombre",
            border_color=Config.SIDEBAR_COLOR,
            bgcolor=ft.Colors.WHITE,
            text_style=ft.TextStyle(color=ft.Colors.BLACK),
            label_style=ft.TextStyle(color=ft.Colors.BLACK54),
            value=cliente.get("nombreCliente", ""),
        )
        textTelefono = ft.TextField(
            label="Teléfono",
            border_color=Config.SIDEBAR_COLOR,
            bgcolor=ft.Colors.WHITE,
            text_style=ft.TextStyle(color=ft.Colors.BLACK),
            label_style=ft.TextStyle(color=ft.Colors.BLACK54),
            value=cliente.get("telefonoCliente", ""),
        )
        textDireccion = ft.TextField(
            label="Dirección",
            border_color=Config.SIDEBAR_COLOR,
            bgcolor=ft.Colors.WHITE,
            text_style=ft.TextStyle(color=ft.Colors.BLACK),
            label_style=ft.TextStyle(color=ft.Colors.BLACK54),
            value=cliente.get("direccionCliente", ""),
        )

        def editar_cliente(e):
            actualizado = self.cliente.actualizarCliente(
                id,
                textCedula.value,
                textNombre.value,
                textTelefono.value,
                textDireccion.value,
            )
            if not actualizado:
                return
            Config.close_dialog(self.page)
            self.refresh_data()
            self.menu_principal.actualizarVista(
                self.contenedor()
            )  # Actualiza la vista de clientes
            self.page.update()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Editar Cliente"),
            content=ft.Container(
                content=ft.Column(
                    [
                        textCedula,
                        textNombre,
                        textTelefono,
                        textDireccion,
                    ],
                    spacing=10,
                    tight=False,
                    alignment=ft.MainAxisAlignment.START,
                ),
                padding=ft.Padding(left=16, right=16, top=16, bottom=16),
                width=360,
                height=320,
                bgcolor=ft.Colors.WHITE,
            ),
            actions=[
                ft.TextButton("Guardar", on_click=lambda e: editar_cliente(e)),
                ft.TextButton("Cancelar", on_click=lambda e: Config.close_dialog(self.page)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
            bgcolor=Config.PRIMARY_COLOR,
        )
        return dialog

    def header(self):
        return ft.Container(
            content=ft.Row(
                [
                    ft.Container(
                        content=ft.Text(
                            "Gestion de Clientes",
                            size=30,
                            weight=ft.FontWeight.BOLD,
                            color="white",
                        )
                    ),
                    ft.Container(
                        content=ft.Button(
                            "Nuevo Cliente",
                            on_click=lambda e: Config.open_dialog(self.page, self.dialog_agregar()),
                            icon=ft.Icons.ADD,
                            bgcolor="#0678CF",
                            width=150,
                            height=50,
                        ),
                        alignment=ft.Alignment(x=1, y=0),
                        expand=True,
                    ),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            padding=ft.Padding(left=40, right=40, top=40, bottom=40),
            bgcolor=Config.PRIMARY_COLOR,
            alignment=ft.Alignment(0, 0),
            width=float("inf"),
        )

    def tarjeta(self, title="Tarjeta", value="0"):
        return ft.Container(
            content=ft.Card(
                content=ft.Container(
                    content=ft.Column(
                        [
                            ft.Text(title, size=20, weight=ft.FontWeight.BOLD),
                            ft.Text(value, size=30, weight=ft.FontWeight.BOLD),
                        ]
                    ),
                    padding=10,
                ),
                shadow_color=ft.Colors.ON_SURFACE_VARIANT,
                color=Config.SIDEBAR_COLOR,
            ),
            padding=0,
            expand=True,
        )

    def estadisticas(self):
        return ft.Container(
            content=ft.Row(
                [
                    self.tarjeta(
                        title="Total",
                        value=str(self.estadisticasData.get("totalClientes", 0)),
                    ),
                    self.tarjeta(
                        title="Con servicios activos",
                        value=str(self.estadisticasData.get("conServiciosActivos", 0)),
                    ),
                    self.tarjeta(
                        title="Recientes",
                        value=str(self.estadisticasData.get("clientesRecientes", 0)),
                    ),
                ],
                spacing=20,
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=0,
            margin=0,
            alignment=ft.Alignment(0, 0),
        )

    def _acciones_cliente(self, cliente):
        cliente_id = cliente.get("idCliente", "")
        acciones = [
            ft.IconButton(
                icon=ft.Icons.EDIT,
                icon_color=Config.PRIMARY_COLOR,
                on_click=lambda e, id=cliente_id: Config.open_dialog(
                    self.page, self.dialog_editar(id)
                ),
            )
        ]
        if self.menu_principal.es_administrador:
            acciones.append(
                ft.IconButton(
                    icon=ft.Icons.DELETE,
                    icon_color=ft.Colors.RED,
                    on_click=lambda e, id=cliente_id: Config.open_dialog(
                        self.page, self.dialog_eliminar(id)
                    ),
                )
            )
        return acciones

    def filtrar_clientes(self, query: str) -> list:
        """Filtra los clientes según el query y los filtros activos."""
        all_clients = self.cliente.consultarClientes()
        filtered_clients = []

        query_lower = query.lower()

        for client in all_clients:
            match = False
            if (
                self.search_filters["cedulaCliente"]
                and query_lower in str(client.get("cedulaCliente", "")).lower()
            ):
                match = True
            if (
                self.search_filters["nombreCliente"]
                and query_lower in str(client.get("nombreCliente", "")).lower()
            ):
                match = True
            if (
                self.search_filters["telefonoCliente"]
                and query_lower in str(client.get("telefonoCliente", "")).lower()
            ):
                match = True

            if match:
                filtered_clients.append(client)

        self.data_clients = filtered_clients

        if self.tabla:
            self.tabla.rows = [
                ft.DataRow(
                    cells=[
                        ft.DataCell(
                            ft.Text(
                                str(c.get("idCliente", "")),
                                color=ft.Colors.BLACK,
                                style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                c.get("cedulaCliente", ""),
                                color=ft.Colors.BLACK,
                                style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                c.get("nombreCliente", ""),
                                color=ft.Colors.BLACK,
                                style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                c.get("telefonoCliente", ""),
                                color=ft.Colors.BLACK,
                                style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                c.get("direccionCliente", ""),
                                color=ft.Colors.BLACK,
                                style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                c.get("fechaRegistro", "").split(" ")[0],
                                color=ft.Colors.BLACK,
                                style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                            )
                        ),
                        ft.DataCell(
                            ft.Row(
                                self._acciones_cliente(c),
                                spacing=0,
                                alignment=ft.MainAxisAlignment.START,
                            )
                        ),
                    ]
                )
                for c in self.data_clients
            ]
        self.page.update()

    def tabla_clientes(self):
        # Columnas visibles en la tabla (etiquetas legibles)
        data_columns = [
            "ID",
            "Cédula",
            "Nombre",
            "Teléfono",
            "Dirección",
            "Fecha de Registro",
            "Acciones",
        ]

        def build_columns():
            columns = []
            for col in data_columns:
                columns.append(
                    ft.DataColumn(
                        ft.Text(
                            col,
                            style=ft.TextStyle(weight=ft.FontWeight.BOLD),
                            color=Config.PRIMARY_COLOR,
                        )
                    )
                )
            return columns

        def build_rows():
            rows = []
            for item in self.data_clients:
                rows.append(
                    ft.DataRow(
                        cells=[
                            ft.DataCell(
                                ft.Text(
                                    str(item.get("idCliente", "")),
                                    color=ft.Colors.BLACK,
                                    style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                )
                            ),
                            ft.DataCell(
                                ft.Text(
                                    item.get("cedulaCliente", ""),
                                    color=ft.Colors.BLACK,
                                    style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                )
                            ),
                            ft.DataCell(
                                ft.Text(
                                    item.get("nombreCliente", ""),
                                    color=ft.Colors.BLACK,
                                    style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                )
                            ),
                            ft.DataCell(
                                ft.Text(
                                    item.get("telefonoCliente", ""),
                                    color=ft.Colors.BLACK,
                                    style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                )
                            ),
                            ft.DataCell(
                                ft.Text(
                                    item.get("direccionCliente", ""),
                                    color=ft.Colors.BLACK,
                                    style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                )
                            ),
                            ft.DataCell(
                                ft.Text(
                                    item.get("fechaRegistro", "").split(" ")[0],
                                    color=ft.Colors.BLACK,
                                    style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                )
                            ),
                            ft.DataCell(
                                ft.Row(
                                    self._acciones_cliente(item),
                                    spacing=0,
                                    alignment=ft.MainAxisAlignment.START,
                                )
                            ),
                        ]
                    )
                )
            return rows
            # Solo crear una vez la tabla

        if self.tabla is None:
            self.tabla = ft.DataTable(
                columns=build_columns(),
                rows=build_rows(),
                heading_row_color=ft.Colors.BLUE_GREY_100,
                data_row_color=ft.Colors.WHITE,
                width=float("inf"),
                expand=True,
            )
        else:
            self.tabla.rows = build_rows()

        return ft.Container(
            content=ft.Column(
                controls=[
                    # Contenedor con título, campo de búsqueda y filtrador en UNA sola fila
                    ft.Container(
                        content=ft.Row(
                            [
                                ft.Container(
                                    content=ft.Text(
                                        "Tabla de Clientes",
                                        text_align=ft.TextAlign.LEFT,
                                        style=ft.TextStyle(color="white"),
                                        size=20,
                                    ),
                                    height=50,
                                    padding=5,
                                    expand=True,
                                    alignment=ft.Alignment(x=-1, y=0),
                                ),
                                # Agrupamos el TextField y el Popup en una fila a la derecha
                                ft.Row(
                                    [
                                        ft.Container(content=self.search_field),
                                        ft.Container(
                                            content=self._build_filter_popup(),
                                            alignment=ft.Alignment(x=1, y=0),
                                        ),
                                    ],
                                    spacing=10,
                                    alignment=ft.MainAxisAlignment.END,
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        bgcolor=Config.SIDEBAR_COLOR,
                        width=float("inf"),
                        margin=ft.Margin(left=0, right=0, top=0, bottom=0),
                        padding=10,
                    ),
                    ft.Column(
                        controls=[
                            self.tabla,
                        ],
                        expand=True,
                        scroll=ft.ScrollMode.AUTO,
                    ),
                ],
                spacing=0,
            ),
            bgcolor="#ffffff",
            width=float("inf"),
            height=float("inf"),
            padding=0,
            expand=True,
            border_radius=10,
            margin=ft.Margin(left=5, right=5, top=0, bottom=0),
        )

    def actualizarTabla(self):
        contenedor = self.contenedor()
        self.menu_principal.actualizarVista(contenedor.content)

    def body(self):
        return ft.Container(
            content=ft.Column(
                controls=[
                    self.estadisticas(),
                    self.tabla_clientes(),
                ],
                spacing=20,
            ),
            padding=ft.Padding(left=20, right=20, top=10, bottom=10),
            expand=True,
            margin=0,
            alignment=ft.Alignment(0, 0),
            bgcolor=Config.PRIMARY_COLOR,
        )

    def contenedor(self):
        return ft.Container(
            content=ft.Column(
                controls=[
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

    def _build_filter_popup(self):
        """Construye el PopupMenuButton para seleccionar los filtros de búsqueda."""

        def _toggle(e):
            # Alternar check
            e.control.checked = not e.control.checked
            # Mapeo correcto entre el texto del menú y las claves del dict
            display_to_key = {
                "Cedula": "cedulaCliente",
                "Nombre": "nombreCliente",
                "Teléfono": "telefonoCliente",
            }
            key = display_to_key[e.control.text]
            self.search_filters[key] = e.control.checked
            # Actualizar hint
            mapping_display = {
                "cedulaCliente": "Cédula",
                "nombreCliente": "Nombre",
                "telefonoCliente": "Teléfono",
            }
            # Obtener nombres visibles activados
            active = [mapping_display[k] for k, v in self.search_filters.items() if v]

            if active:
                self.search_field.hint_text = (
                    "Buscar cliente por: " + ", ".join(active) + "..."
                )
            else:
                self.search_field.hint_text = "Buscar cliente..."

            self.page.update()

        return ft.PopupMenuButton(
            icon=ft.Icons.FILTER_LIST,
            items=[
                ft.PopupMenuItem(                    
                    content=ft.Text("Cedula"),
                    checked=self.search_filters["cedulaCliente"],
                    on_click=_toggle,
                ),
                ft.PopupMenuItem(
                    content=ft.Text("Nombre"),
                    checked=self.search_filters["nombreCliente"],
                    on_click=_toggle,
                ),
                ft.PopupMenuItem(                    
                    content=ft.Text("Teléfono"),
                    checked=self.search_filters["telefonoCliente"],
                    on_click=_toggle,
                ),
            ],
        )
