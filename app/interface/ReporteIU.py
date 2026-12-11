import flet as ft
from app.interface.Config import Config
import datetime
from app.logic.Reporte import Reporte
from app.logic.Alquiler import Alquiler
from app.logic.Producto import Producto as ProductoLogic

class ReporteIU:
    def __init__(self, page: ft.Page, menu_principal):
        self.page = page
        self.menu_principal = menu_principal
        self.reporte = Reporte()

        self.alquiler_logic = Alquiler()
        # --- FECHAS (Valores por defecto) ---
        fecha_actual = datetime.date.today()
        inicio_min = fecha_actual - datetime.timedelta(days=365 * 2)
        self.fecha_inicio = inicio_min
        self.fecha_fin = fecha_actual

        # --- DATOS ---
        self.reportesData = self.reporte.obtener_reportes_alquiler(
            self.fecha_inicio.strftime("%Y-%m-%d"),
            self.fecha_fin.strftime("%Y-%m-%d"),
        )

        # Crear la tabla una sola vez
        self.tabla = self._crear_tabla()        

    def refresh_data(self):
        self.reportesData = self.reporte.obtener_reportes_alquiler(
            self.fecha_inicio.strftime("%Y-%m-%d"),
            self.fecha_fin.strftime("%Y-%m-%d"),
        )
        self.tabla.rows = self._build_rows_func()

    def generar_reporte(self, e=None):
        """Genera el reporte. Acepta un posible evento `e` pasado por el manejador UI."""
        # Aceptar callback con o sin argumento de evento
        # Asegurarse de tener fechas válidas antes de llamar al repositorio
        if not self.fecha_inicio or not self.fecha_fin:
            return
        if self.fecha_fin < self.fecha_inicio:
            Config.showMessageSnackbar(
                "La fecha final no puede ser anterior a la fecha inicial.",
                type="error",
            )
            return

        self.reportesData = self.reporte.obtener_reportes_alquiler(
            self.fecha_inicio.strftime("%Y-%m-%d"),
            self.fecha_fin.strftime("%Y-%m-%d"),
        )
        # Actualizar solo las filas de la tabla existente
        if self.tabla:
            self.tabla.rows = self._build_rows_func()
            self.page.update()

    def seccion_filtros(self):
        print("Building seccion_filtros")
        # === FECHAS ===
        # Límite actual
        fecha_actual = datetime.date.today()
        # Fecha mínima permitida para el inicio: 365 días antes del día actual
        inicio_min = fecha_actual - datetime.timedelta(days=365 * 2)

        # Valores por defecto: inicio = un año antes, fin = día actual
        fecha_inicio_val = ft.Text(self.fecha_inicio.strftime("%d/%m/%Y"), color="white")
        fecha_fin_val = ft.Text(self.fecha_fin.strftime("%d/%m/%Y"), color="white")

        # --- DatePicker Inicio ---
        def on_fecha_inicio_change(e):
            if e.control.value:
                nueva_fecha = e.control.value
                # asignar la fecha de inicio seleccionada al atributo
                self.fecha_inicio = nueva_fecha
                fecha_inicio_val.value = nueva_fecha.strftime("%d/%m/%Y")

                # Ajustar fin si es menor o igual a inicio
                fecha_min_fin = nueva_fecha
                if (
                    date_picker_fin.value is None
                    or date_picker_fin.value <= nueva_fecha
                ):
                    date_picker_fin.value = fecha_min_fin
                    # actualizar atributo de fecha final cuando se reajusta
                    fecha_fin_val.value = date_picker_fin.value.strftime("%d/%m/%Y")
                    self.fecha_fin = date_picker_fin.value

                # Actualizar límites del fin
                date_picker_fin.first_date = fecha_min_fin

                # Si el control de fin ya tiene valor y no fue modificado aquí,
                # mantener ese valor en el atributo
                if date_picker_fin.value is not None:
                    self.fecha_fin = date_picker_fin.value

                self.page.update()

        date_picker_inicio = ft.DatePicker(
            first_date=inicio_min,
            last_date=fecha_actual,
            value=self.fecha_inicio,
            on_change=on_fecha_inicio_change,
        )

        # --- DatePicker Fin ---
        def on_fecha_fin_change(e):
            if e.control.value:
                # asignar la fecha de fin seleccionada al atributo
                self.fecha_fin = e.control.value
                fecha_fin_val.value = e.control.value.strftime("%d/%m/%Y")
                self.page.update()

        date_picker_fin = ft.DatePicker(
            first_date=self.fecha_inicio,
            last_date=fecha_actual,
            value=self.fecha_fin,
            on_change=on_fecha_fin_change,
        )

        def aplicar_periodo(e):
            hoy = datetime.date.today()
            periodo = e.control.value
            if periodo == "dia":
                inicio = hoy
            elif periodo == "semana":
                inicio = hoy - datetime.timedelta(days=6)
            elif periodo == "mes":
                inicio = hoy.replace(day=1)
            elif periodo == "anio":
                inicio = hoy.replace(month=1, day=1)
            else:
                return

            self.fecha_inicio = inicio
            self.fecha_fin = hoy
            fecha_inicio_val.value = inicio.strftime("%d/%m/%Y")
            fecha_fin_val.value = hoy.strftime("%d/%m/%Y")
            date_picker_inicio.value = inicio
            date_picker_fin.first_date = inicio
            date_picker_fin.value = hoy
            self.generar_reporte()

        periodo_rapido = ft.Dropdown(
            label="Período rápido",
            width=170,
            options=[
                ft.DropdownOption(key="dia", content=ft.Text("Hoy")),
                ft.DropdownOption(key="semana", content=ft.Text("Últimos 7 días")),
                ft.DropdownOption(key="mes", content=ft.Text("Mes actual")),
                ft.DropdownOption(key="anio", content=ft.Text("Año actual")),
            ],
            on_change=aplicar_periodo,
        )

        # --- Container FECHA INICIO ---
        fechaInicio = ft.Container(
            content=ft.Row(
                [
                    ft.Row([ft.Text("Inicio:", color="white"), fecha_inicio_val]),
                    ft.Container(
                        content=ft.Icon(ft.Icons.DATE_RANGE, color="white"),
                        bgcolor=Config.SIDEBAR_COLOR,
                        on_click=lambda e: self.page.open(date_picker_inicio),
                        ink=True,
                        padding=5,
                        height=49,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            padding=ft.Padding(left=10, top=0, right=0, bottom=0),
            border=ft.border.Border(
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
            ),
            border_radius=5,
            height=49,
            width=170,
        )

        # --- Container FECHA FIN ---
        fechaFin = ft.Container(
            content=ft.Row(
                [
                    ft.Row([ft.Text("Fin:", color="white"), fecha_fin_val]),
                    ft.Container(
                        content=ft.Icon(ft.Icons.DATE_RANGE, color="white"),
                        bgcolor=Config.SIDEBAR_COLOR,
                        on_click=lambda e: self.page.open(date_picker_fin),
                        ink=True,
                        padding=5,
                        height=49,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            padding=ft.Padding(left=10, top=0, right=0, bottom=0),
            border=ft.border.Border(
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
            ),
            border_radius=5,
            height=49,
            width=170,
        )

        fechas = ft.Container(
            content=ft.Row(
                [
                    fechaInicio,
                    fechaFin,
                ],
                alignment=ft.MainAxisAlignment.START,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=10,
            ),
            padding=ft.Padding(left=5, right=5, top=0, bottom=0),
            expand=True,
            margin=0,
            bgcolor=Config.PRIMARY_COLOR,
        )

        generarReporteBtn = ft.ElevatedButton(            
            content=ft.Text("Generar Reporte"),
            bgcolor=Config.SIDEBAR_COLOR,
            color="white",
            on_click=self.generar_reporte,
            height=49,
            width=150,
        )

        return ft.Container(
            content=ft.Column(
                [
                    ft.Row(
                        [periodo_rapido, generarReporteBtn],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        spacing=10,
                    ),
                    fechas,
                ],
                spacing=10,
            ),
            padding=ft.Padding(left=10, right=10, top=10, bottom=10),
            margin=0,
            bgcolor=Config.PRIMARY_COLOR,
        )
    
    def _build_rows_func(self):
        rows = []
        for item in self.reportesData:
            acciones = [
                ft.IconButton(
                    icon=ft.Icons.VISIBILITY,
                    tooltip="Ver recibo",
                    on_click=lambda e, id=item["ID"]: self.abrir_recibo_por_id(id),
                    icon_color=Config.SIDEBAR_COLOR,
                ),
            ]

            rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(
                            ft.Text(
                                str(item["ID"]),
                                style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                color=Config.TEXT_COLOR,
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                item["Cliente"],
                                style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                color=Config.TEXT_COLOR,
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                item["Registro"],
                                style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                color=Config.TEXT_COLOR,
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                item["Inicio"],
                                style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                color=Config.TEXT_COLOR,
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                item["Fin"],
                                style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                color=Config.TEXT_COLOR,
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                str(item["Total Productos"]),
                                style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                color=Config.TEXT_COLOR,
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                str(item["Total Costo"]),
                                style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                color=Config.TEXT_COLOR,
                            )
                        ),
                        ft.DataCell(
                            ft.Row(
                                acciones,
                                spacing=0,
                                alignment=ft.MainAxisAlignment.START,
                            )
                        ),
                    ]
                )
            )
        return rows

    def _crear_tabla(self):
        print("Building tabla_reportes")

        data_columns = [
            "ID",
            "Cliente",
            "Registro",
            "Inicio",
            "Fin",
            "Total Productos (unid.)",
            "Total Costo (Bs.)",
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

        # Construir la tabla con los datos iniciales
        tabla = ft.DataTable(
            columns=build_columns(),
            rows=self._build_rows_func(),
            heading_row_color=ft.Colors.BLUE_GREY_100,
            data_row_color=ft.Colors.WHITE,
            width=float("inf"),
            expand=True,
        )
        return tabla

    def _abrir_dialogo(self, dialogo):
        if dialogo is None:
            raise ValueError("No se pudo construir el diálogo.")
        Config.open_dialog(self.page, dialogo)

    def abrir_recibo_por_id(self, alquiler_id):
        try:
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

    def ver_recibo(self, alquiler_id):
        # Construye un diálogo con los datos del alquiler y su detalle
        try:
            alquiler = self.alquiler_logic.buscarAlquilerPorID(alquiler_id)
        except Exception:
            alquiler = {}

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
        detalles = self.alquiler_logic.buscarDetalleAlquilerPorID(alquiler_id)

        detalles_column = ft.Column(spacing=6)
        total_calc = 0.0
        for d in detalles:
            pid = d.get("idProducto")
            cantidad = d.get("stockUsado") or d.get("cantidad") or 0
            subtotal = d.get("subtotal") or 0.0
            total_calc += float(subtotal or 0)
            prod = producto_logic.buscarProductoPorID(pid)
            pname = prod.get("nombreProducto", f"Producto {pid}")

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
                                ft.Text("Cliente", size=12, weight=ft.FontWeight.BOLD, color=Config.SIDEBAR_COLOR),
                                ft.Text(f"{alquiler.get('nombreCliente', '')}", size=14, color=Config.TEXT_COLOR),
                                ft.Text(f"Dirección: {alquiler.get('direccionEntrega', '')}", size=12, color=Config.TEXT_COLOR),
                            ],
                            expand=True,
                        ),
                        ft.Column(
                            [
                                ft.Text("Fechas", size=12, weight=ft.FontWeight.BOLD, color=Config.SIDEBAR_COLOR),
                                ft.Text(f"Inicio: {alquiler.get('fechaInicio', '')}", size=14, color=Config.TEXT_COLOR),
                                ft.Text(f"Fin: {alquiler.get('fechaFin', '')}", size=14, color=Config.TEXT_COLOR),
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
            ),
            ft.Divider(thickness=1, color=Config.LINE_COLOR),
            ft.Container(
                content=ft.Row(
                    [
                        ft.Column([
                            ft.Text("Observaciones", size=12, weight=ft.FontWeight.BOLD, color=Config.SIDEBAR_COLOR),
                            ft.Text("Gracias por confiar en Tauro Eventos.", size=12, color=Config.TEXT_COLOR),
                        ], expand=True),
                        ft.Text(f"Total: Bs {total_calc:.2f}", size=18, weight=ft.FontWeight.BOLD, color=Config.PRIMARY_COLOR),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                padding=ft.Padding(8, 8, 8, 8),
            ),
        ], spacing=16)

        dialog = ft.AlertDialog(
            modal=True,
            content=ft.Container(
                content=ft.Column([header_recibo, ft.Divider(thickness=1, color=Config.LINE_COLOR), recibo_content]),
                width=760, height=540, padding=16, border=ft.border.Border(
                    ft.border.BorderSide(1, Config.LINE_COLOR),
                    ft.border.BorderSide(1, Config.LINE_COLOR),
                    ft.border.BorderSide(1, Config.LINE_COLOR),
                    ft.border.BorderSide(1, Config.LINE_COLOR),
                ),
                border_radius=16, bgcolor="white",
            ),
            bgcolor="transparent",
            actions=[ft.TextButton("Cerrar", on_click=lambda e: Config.close_dialog(self.page))],
            actions_alignment=ft.MainAxisAlignment.END,
        )

        return dialog

    def body(self):
        return ft.Container(
            content=ft.Column(
                [
                    # Header
                    ft.Container(
                        content=ft.Text(
                            "Gestion de Reportes",
                            size=30,
                            weight=ft.FontWeight.BOLD,
                            color="white",
                        ),
                        padding=ft.Padding(left=40, right=40, top=40, bottom=40),
                        bgcolor=Config.PRIMARY_COLOR,
                        alignment=ft.Alignment(0, 0),
                        width=float("inf"),
                    ),
                    # Body
                    ft.Container(
                        content=ft.Column(
                            [
                                self.seccion_filtros(),
                                ft.Column(
                                    [self.tabla],
                                    expand=True,
                                    scroll=ft.ScrollMode.AUTO,
                                ),
                            ],
                            spacing=20,
                            expand=True,
                        ),
                        padding=ft.Padding(left=20, right=20, top=10, bottom=10),
                        expand=True,
                        bgcolor=Config.PRIMARY_COLOR,
                    ),
                ],
                auto_scroll=True,
                alignment=ft.MainAxisAlignment.SPACE_AROUND,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=0,
            ),
            padding=0,
            expand=True,
        )

    def contenedor(self):
        return self.body()
