import flet as ft
from app.interface.Config import Config
from app.interface.AgregarAlquiler import AgregarAlquiler
from app.logic.Alquiler import Alquiler


class AlquilerIU:
    def __init__(self, page: ft.Page, menu_principal):
        self.page = page
        self.menu_principal = menu_principal
        self.alquiler = Alquiler()
        self.table = None
        self.search_filters = {"nombre": True, "id": True}
        # TextField de búsqueda (referencia para actualizar hint dinámicamente)
        self.search_field = ft.TextField(
            hint_text="Buscar...",
            suffix_icon=ft.Icons.SEARCH,
            border_color=Config.BACKGROUND_COLOR,
            bgcolor=Config.BACKGROUND_COLOR,
            border_radius=10,
            hint_style=ft.TextStyle(color=ft.Colors.GREY_600),
            text_style=ft.TextStyle(color=ft.Colors.BLACK),
        )
        # Conectar búsqueda en tiempo real
        self.search_field.on_change = lambda e: self._filtrar_alquileres(e.control.value)
        self.alquilerData = self.alquiler.consultarAlquileres()
        self.estadisticasData = self.alquiler.mostrarEstadisticasAlquileres()

    def refresh_data(self):
        self.alquilerData = self.alquiler.consultarAlquileres()
        self.estadisticasData = self.alquiler.mostrarEstadisticasAlquileres()
        self.table = None

    def marcarComoDevuelto(self, alquiler_id):
        self.alquiler.marcarComoDevuelto(alquiler_id)
        self.refresh_data()
        self.menu_principal.actualizarVista(
            self.contenedor()
        )  # Actualiza la vista de clientes
        self.page.update()

    def eliminarAlquiler(self, alquiler_id):
        self.alquiler.eliminarAlquiler(alquiler_id)
        self.refresh_data()
        self.menu_principal.actualizarVista(
            self.contenedor()
        )  # Actualiza la vista de clientes
        self.page.update()

    def header(self):
        return ft.Container(
            content=ft.Row(
                [
                    ft.Container(
                        content=ft.Text(
                            "Gestion de Alquileres",
                            size=30,
                            weight=ft.FontWeight.BOLD,
                            color="white",
                        )
                    ),
                    ft.Container(
                        content=ft.Button(
                            "Nuevo Alquiler",
                            on_click=lambda e: Config.open_dialog(
                                self.page,
                                ft.AlertDialog(
                                    title=ft.Text("Nuevo Alquiler"),
                                    content=ft.Container(content=AgregarAlquiler(self.page, self.menu_principal).contenedor(), width=920, height=620),
                                    actions=[ft.TextButton("Cerrar", on_click=lambda ev: Config.close_dialog(self.page))],
                                    modal=True,
                                )
                            ),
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
                        title="En curso",
                        value=str(self.estadisticasData.get("activos", 0)),
                    ),
                    self.tarjeta(
                        title="Programados",
                        value=str(self.estadisticasData.get("programados", 0)),
                    ),
                    self.tarjeta(
                        title="Finalizados",
                        value=str(self.estadisticasData.get("finalizados", 0)),
                    ),
                    self.tarjeta(
                        title="Vencidos",
                        value=str(self.estadisticasData.get("vencidos", 0)),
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

    def ver_recibo(self, alquiler_id):
        # Construye un diálogo con los datos del alquiler y su detalle
        try:
            alquiler = self.alquiler.buscarAlquilerPorID(alquiler_id)
        except Exception:
            alquiler = {}

        from app.logic.Producto import Producto as ProductoLogic
        producto_logic = ProductoLogic()

        header_recibo = ft.Container(
            content=ft.Row(
                [
                    ft.Container(
                        content=ft.Column(
                            [
                                ft.Text(
                                    "TAURO EVENTOS",
                                    size=18,
                                    weight=ft.FontWeight.BOLD,
                                    color=Config.PRIMARY_COLOR,
                                ),
                                ft.Text(
                                    "Servicios y alquiler de equipo",
                                    size=12,
                                    color=Config.TEXT_COLOR,
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.START,
                        ),
                        width=220,
                    ),
                    ft.Column(
                        [
                            ft.Text(
                                "RECIBO DE ALQUILER",
                                size=32,
                                weight=ft.FontWeight.BOLD,
                                color=Config.PRIMARY_COLOR,
                            ),
                            ft.Text(
                                "Comprobante oficial de servicio",
                                size=14,
                                color=Config.SIDEBAR_LIGHT_COLOR,
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                    ft.Container(
                        content=ft.Column(
                            [
                                ft.Text(
                                    "NIT: 2024-01-01",
                                    weight=ft.FontWeight.BOLD,
                                    size=12,
                                    color=Config.TEXT_COLOR,
                                ),
                                ft.Text(
                                    "FACTURA No: 0001",
                                    weight=ft.FontWeight.BOLD,
                                    size=12,
                                    color=Config.TEXT_COLOR,
                                ),
                                ft.Text(
                                    "AUTORIZACION: 123456789",
                                    size=12,
                                    color=Config.TEXT_COLOR,
                                ),
                            ],
                            spacing=4,
                            horizontal_alignment=ft.CrossAxisAlignment.END,
                        ),
                        padding=ft.Padding(12, 12, 12, 12),
                        border=ft.border.Border(
                            ft.border.BorderSide(1, Config.LINE_COLOR),
                            ft.border.BorderSide(1, Config.LINE_COLOR),
                            ft.border.BorderSide(1, Config.LINE_COLOR),
                            ft.border.BorderSide(1, Config.LINE_COLOR),
                        ),
                        border_radius=10,
                        bgcolor=Config.BACKGROUND_COLOR,
                        width=240,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding(16, 16, 16, 16),
            bgcolor=Config.BACKGROUND_COLOR,
            border=ft.border.Border(
                ft.border.BorderSide(1, Config.LINE_COLOR),
                ft.border.BorderSide(1, Config.LINE_COLOR),
                ft.border.BorderSide(1, Config.LINE_COLOR),
                ft.border.BorderSide(1, Config.LINE_COLOR),
            ),
            border_radius=12,
        )

        # Detalle: obtener filas del detalle del alquiler
        detalles = []
        try:
            detalles = self.alquiler.buscarDetalleAlquilerPorID(alquiler_id)
        except Exception:
            detalles = []

        detalles_column = ft.Column(spacing=6)
        total_calc = 0.0
        for d in detalles:
            pid = d.get("idProducto")
            cantidad = d.get("stockUsado") or d.get("cantidad") or 0
            subtotal = d.get("subtotal") or 0.0
            total_calc += float(subtotal or 0)
            # intentar resolver nombre del producto
            try:
                prod = producto_logic.buscarProductoPorID(pid)
                pname = prod.get("nombreProducto", f"Producto {pid}")
            except Exception:
                pname = f"Producto {pid}"

            detalles_column.controls.append(
                ft.Row([
                    ft.Text(pname, expand=True, color=Config.TEXT_COLOR),
                    ft.Text(f"{cantidad} x", color=Config.TEXT_COLOR),
                    ft.Text(f"Bs {float(subtotal):.2f}", color=Config.TEXT_COLOR),
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
            )

        recibo_content = ft.Column([
            ft.Container(
                content=ft.Row(
                    [
                        ft.Column(
                            [
                                ft.Text(
                                    "Cliente",
                                    size=12,
                                    weight=ft.FontWeight.BOLD,
                                    color=Config.SIDEBAR_COLOR,
                                ),
                                ft.Text(
                                    f"{alquiler.get('nombreCliente', '')}",
                                    size=14,
                                    color=Config.TEXT_COLOR,
                                ),
                                ft.Text(
                                    f"Dirección: {alquiler.get('direccionEntrega', '')}",
                                    size=12,
                                    color=Config.TEXT_COLOR,
                                ),
                            ],
                            expand=True,
                        ),
                        ft.Column(
                            [
                                ft.Text(
                                    "Fechas",
                                    size=12,
                                    weight=ft.FontWeight.BOLD,
                                    color=Config.SIDEBAR_COLOR,
                                ),
                                ft.Text(
                                    f"Inicio: {alquiler.get('fechaInicio', '')}",
                                    size=14,
                                    color=Config.TEXT_COLOR,
                                ),
                                ft.Text(
                                    f"Fin: {alquiler.get('fechaFin', '')}",
                                    size=14,
                                    color=Config.TEXT_COLOR,
                                ),
                            ],
                            horizontal_alignment=ft.CrossAxisAlignment.END,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                padding=ft.Padding(8, 0, 8, 0),
            ),
            ft.Divider(thickness=1, color=Config.LINE_COLOR),
            ft.Container(
                content=ft.Column(
                    [
                        ft.Row(
                            [
                                ft.Text("Producto", weight=ft.FontWeight.BOLD, color=Config.SIDEBAR_COLOR, expand=True),
                                ft.Text("Cant.", weight=ft.FontWeight.BOLD, color=Config.SIDEBAR_COLOR, width=50, text_align=ft.TextAlign.RIGHT),
                                ft.Text("Subtotal", weight=ft.FontWeight.BOLD, color=Config.SIDEBAR_COLOR, width=120, text_align=ft.TextAlign.RIGHT),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                        ft.Divider(thickness=1, color=Config.LINE_COLOR),
                        detalles_column,
                    ],
                    spacing=8,
                ),
                padding=ft.Padding(0, 0, 0, 0),
            ),
            ft.Divider(thickness=1, color=Config.LINE_COLOR),
            ft.Container(
                content=ft.Row(
                    [
                        ft.Column(
                            [
                                ft.Text(
                                    "Observaciones",
                                    size=12,
                                    weight=ft.FontWeight.BOLD,
                                    color=Config.SIDEBAR_COLOR,
                                ),
                                ft.Text(
                                    "Gracias por confiar en Tauro Eventos.",
                                    size=12,
                                    color=Config.TEXT_COLOR,
                                ),
                            ],
                            expand=True,
                        ),
                        ft.Text(
                            f"Total: Bs {total_calc:.2f}",
                            size=18,
                            weight=ft.FontWeight.BOLD,
                            color=Config.PRIMARY_COLOR,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                padding=ft.Padding(8, 8, 8, 8),
            ),
        ], spacing=16)

        dialog = ft.AlertDialog(
            modal=True,
            content=ft.Container(
                content=ft.Column([
                    header_recibo,
                    ft.Divider(thickness=1, color=Config.LINE_COLOR),
                    recibo_content,
                ]),
                width=760,
                height=540,
                padding=16,
                border=ft.border.Border(
                    ft.border.BorderSide(1, Config.LINE_COLOR),
                    ft.border.BorderSide(1, Config.LINE_COLOR),
                    ft.border.BorderSide(1, Config.LINE_COLOR),
                    ft.border.BorderSide(1, Config.LINE_COLOR),
                ),
                border_radius=16,
                bgcolor="white",
            ),
            bgcolor="transparent",
            actions=[
                ft.TextButton(
                    "Cerrar",
                    on_click=lambda e: Config.close_dialog(self.page),
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )

        return dialog

    def _acciones_alquiler(self, item):
        acciones = [
            ft.IconButton(
                icon=ft.Icons.VISIBILITY,
                tooltip="Ver detalles",
                on_click=lambda e, id=item["idAlquiler"]: self.abrir_recibo_por_id(id),
                icon_color=Config.SIDEBAR_COLOR,
            )
        ]
        if self.menu_principal.es_administrador:
            acciones.append(
                ft.IconButton(
                    icon=ft.Icons.DELETE,
                    tooltip="Eliminar alquiler",
                    on_click=lambda e, id=item["idAlquiler"]: self.eliminarAlquiler(id),
                    icon_color=ft.Colors.RED,
                )
            )
        if not item["estadoDevolucion"]:
            acciones.append(
                ft.IconButton(
                    icon=ft.Icons.ASSIGNMENT_RETURN,
                    tooltip="Marcar como devuelto",
                    on_click=lambda e, id=item["idAlquiler"]: self.marcarComoDevuelto(id),
                    icon_color=ft.Colors.GREEN,
                )
            )
        return acciones

    def tabla_clientes(self):

        data_columns = [
            "ID",
            "Cliente",
            "Inicio",
            "Fin",
            "Estado",
            "Devolucion",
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

            columns.append(
                ft.DataColumn(
                    ft.Text(
                        "Acciones",
                        style=ft.TextStyle(weight=ft.FontWeight.BOLD),
                        text_align=ft.TextAlign.RIGHT,
                        color=Config.PRIMARY_COLOR,
                    ),
                    heading_row_alignment=ft.CrossAxisAlignment.END,
                )
            )

            return columns

        def build_rows(self=self):
            rows = []
            for item in self.alquilerData:
                acciones = self._acciones_alquiler(item)
                estado = item["estado"]
                rows.append(
                    ft.DataRow(
                        cells=[
                            ft.DataCell(
                                ft.Text(
                                    str(item["idAlquiler"]),
                                    style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                    color=Config.TEXT_COLOR,
                                )
                            ),
                            ft.DataCell(
                                ft.Text(
                                    item["nombreCliente"],
                                    style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                    color=Config.TEXT_COLOR,
                                )
                            ),
                            ft.DataCell(
                                ft.Text(
                                    item["fechaInicio"],
                                    style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                    color=Config.TEXT_COLOR,
                                )
                            ),
                            ft.DataCell(
                                ft.Text(
                                    item["fechaFin"],
                                    style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                    color=Config.TEXT_COLOR,
                                )
                            ),
                            ft.DataCell(
                                ft.Text(
                                    estado,
                                    style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                    color={
                                        "En curso": ft.Colors.GREEN,
                                        "Programado": ft.Colors.BLUE,
                                        "Vencido": ft.Colors.RED,
                                        "Devuelto": ft.Colors.GREY,
                                    }.get(estado, Config.TEXT_COLOR),
                                )
                            ),
                            ft.DataCell(
                                ft.Text(
                                    "Devuelto"
                                    if item["estadoDevolucion"]
                                    else "Pendiente",
                                    style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                    color=(
                                        ft.Colors.GREEN
                                        if item["estadoDevolucion"]
                                        else ft.Colors.RED
                                    ),
                                )
                            ),
                            ft.DataCell(
                                ft.Row(acciones, alignment=ft.MainAxisAlignment.START)
                            ),
                        ]
                    )
                )
            return rows

        # Exponer método para reconstruir filas desde self.alquilerData
        def _rows_from_data():
            rows = []
            for item in self.alquilerData:
                acciones = self._acciones_alquiler(item)

                rows.append(
                    ft.DataRow(
                        cells=[
                            ft.DataCell(ft.Text(str(item["idAlquiler"]), style=ft.TextStyle(weight=ft.FontWeight.NORMAL), color=Config.TEXT_COLOR)),
                            ft.DataCell(ft.Text(item["nombreCliente"], style=ft.TextStyle(weight=ft.FontWeight.NORMAL), color=Config.TEXT_COLOR)),
                            ft.DataCell(ft.Text(item["fechaInicio"], style=ft.TextStyle(weight=ft.FontWeight.NORMAL), color=Config.TEXT_COLOR)),
                            ft.DataCell(ft.Text(item["fechaFin"], style=ft.TextStyle(weight=ft.FontWeight.NORMAL), color=Config.TEXT_COLOR)),
                            ft.DataCell(ft.Text(item["estado"], style=ft.TextStyle(weight=ft.FontWeight.NORMAL), color={"En curso": ft.Colors.GREEN, "Programado": ft.Colors.BLUE, "Vencido": ft.Colors.RED, "Devuelto": ft.Colors.GREY}.get(item["estado"], Config.TEXT_COLOR))),
                            ft.DataCell(ft.Text("Devuelto" if item["estadoDevolucion"] else "Pendiente", style=ft.TextStyle(weight=ft.FontWeight.NORMAL), color=(ft.Colors.GREEN if item["estadoDevolucion"] else ft.Colors.RED))),
                            ft.DataCell(ft.Row(acciones, alignment=ft.MainAxisAlignment.START)),
                        ]
                    )
                )
            return rows

        # construir filas y mostrar alternativa si no hay datos
        filas = build_rows()

        header_row = ft.Container(
            content=ft.Row(
                [
                    ft.Container(
                        content=ft.Text(
                            "Tabla de Alquileres",
                            text_align=ft.TextAlign.LEFT,
                            style=ft.TextStyle(color="white"),
                            size=20,
                        ),
                        height=50,
                        padding=5,
                        expand=True,
                        alignment=ft.Alignment(x=-1, y=0),
                    ),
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
        )

        if not filas:
            self.table = None
            empty_view = ft.Container(
                content=ft.Column(
                    [
                        ft.Text("No hay alquileres registrados.", size=18),
                        ft.ElevatedButton(
                            "Nuevo Alquiler",
                            icon=ft.Icons.ADD,
                            bgcolor=Config.SIDEBAR_COLOR,
                            on_click=lambda e: self.menu_principal.seleccionarInterfaz(1),
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=20,
                ),
                expand=True,
                alignment=ft.Alignment(0, 0),
                bgcolor="#ffffff",
            )

            return ft.Container(
                content=ft.Column([header_row, empty_view], spacing=0, expand=True),
                bgcolor="#ffffff",
                width=float("inf"),
                height=float("inf"),
                padding=0,
                expand=True,
                border_radius=10,
                margin=ft.Margin(left=5, right=5, top=0, bottom=0),
            )

        # si hay filas, mostrar la tabla
        # Crear DataTable y guardarla en self.table para poder actualizar filas dinámicamente
        self.table = ft.DataTable(
            columns=build_columns(),
            rows=filas,
            heading_row_color=ft.Colors.BLUE_GREY_100,
            data_row_color={
                ft.ControlState.DEFAULT: ft.Colors.WHITE,
                ft.ControlState.HOVERED: ft.Colors.WHITE,
                ft.ControlState.SELECTED: ft.Colors.WHITE,
            },
            width=float("inf"),
            expand=True,
        )

        return ft.Container(
            content=ft.Column(
                [header_row, ft.Column(controls=[self.table], expand=True, scroll=ft.ScrollMode.AUTO)],
                spacing=0,
                expand=True,
            ),
            bgcolor="#ffffff",
            width=float("inf"),
            height=float("inf"),
            padding=0,
            expand=True,
            border_radius=10,
            margin=ft.Margin(left=5, right=5, top=0, bottom=0),
        )

    def body(self):
        return ft.Container(
            content=ft.Column(
                [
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

    def _build_filter_popup(self):
        """Construye el PopupMenuButton para seleccionar los filtros de búsqueda."""

        def _toggle(e):
            e.control.checked = not e.control.checked
            key = e.control.data
            self.search_filters[key] = e.control.checked
            filtros = [
                etiqueta
                for clave, etiqueta in (("nombre", "cliente"), ("id", "número"))
                if self.search_filters[clave]
            ]
            self.search_field.hint_text = (
                "Buscar alquiler por " + " o ".join(filtros) + "..."
                if filtros
                else "Buscar alquiler..."
            )
            self.page.update()

        return ft.PopupMenuButton(
            icon=ft.Icons.FILTER_LIST,
            items=[
                ft.PopupMenuItem(
                    content=ft.Text("Nombre"),
                    data="nombre",
                    checked=self.search_filters["nombre"],
                    on_click=_toggle,
                ),
                ft.PopupMenuItem(
                    content=ft.Text("Número de alquiler"),
                    data="id",
                    checked=self.search_filters["id"],
                    on_click=_toggle,
                ),
            ],
        )
    def _filtrar_alquileres(self, query: str):
        q = (query or "").lower().strip()
        todos = self.alquiler.consultarAlquileres()
        if not q:
            self.alquilerData = todos
        else:
            self.alquilerData = [
                alquiler
                for alquiler in todos
                if (
                    self.search_filters["nombre"]
                    and q in (alquiler.get("nombreCliente", "") or "").lower()
                )
                or (
                    self.search_filters["id"]
                    and q in str(alquiler.get("idAlquiler", ""))
                )
            ]

        if self.table is not None:
            filas = []
            for item in self.alquilerData:
                estado = item["estado"]
                color_estado = {
                    "En curso": ft.Colors.GREEN,
                    "Programado": ft.Colors.BLUE,
                    "Vencido": ft.Colors.RED,
                    "Devuelto": ft.Colors.GREY,
                }.get(estado, Config.TEXT_COLOR)
                filas.append(
                    ft.DataRow(
                        cells=[
                            ft.DataCell(ft.Text(str(item["idAlquiler"]), color=Config.TEXT_COLOR)),
                            ft.DataCell(ft.Text(item["nombreCliente"], color=Config.TEXT_COLOR)),
                            ft.DataCell(ft.Text(item["fechaInicio"], color=Config.TEXT_COLOR)),
                            ft.DataCell(ft.Text(item["fechaFin"], color=Config.TEXT_COLOR)),
                            ft.DataCell(ft.Text(estado, color=color_estado)),
                            ft.DataCell(
                                ft.Text(
                                    "Devuelto" if item["estadoDevolucion"] else "Pendiente",
                                    color=ft.Colors.GREEN
                                    if item["estadoDevolucion"]
                                    else ft.Colors.RED,
                                )
                            ),
                            ft.DataCell(ft.Row(self._acciones_alquiler(item))),
                        ]
                    )
                )
            self.table.rows = filas
            self.page.update()

    def _abrir_dialogo(self, dialogo):
        if dialogo is None:
            raise ValueError("No se pudo construir el diálogo.")
        Config.open_dialog(self.page, dialogo)

    def abrir_recibo_por_id(self, alquiler_id):
        try:
            print(f"DEBUG: abrir_recibo_por_id -> {alquiler_id}")
            dialog = self.ver_recibo(alquiler_id)
            if dialog is None:
                print(f"DEBUG: ver_recibo devolvió None para id {alquiler_id}")
            self._abrir_dialogo(dialog)
        except Exception as e:
            print(f"Error al generar recibo para id {alquiler_id}: {e}")
            try:
                Config.showMessageSnackbar(f"Error al abrir recibo: {e}", type="error")
            except Exception:
                pass