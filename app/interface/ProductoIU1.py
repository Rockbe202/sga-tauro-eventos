import flet as ft
from app.interface.Config import Config
from app.logic.Producto import Producto
from pathlib import Path


class ProductoIU:
    def __init__(self, page: ft.Page, menu_principal):
        self.page = page
        self.menu_principal = menu_principal
        self.producto = Producto()
        self.tabla = None
        self.data_products = self.producto.consultarProductos()
        self.CATEGORIAS = [
            {"label": "Sillas", "value": "SILLAS"},
            {"label": "Mesas", "value": "MESAS"},
            {"label": "Manteles", "value": "MANTELES"},
            {"label": "Toldos", "value": "TOLDOS"},
        ]
        self.COLORES = [
            {"label": "Negro", "value": "#000000"},
            {"label": "Blanco", "value": "#FFFFFF"},
            {"label": "Rojo", "value": "#FF0000"},
            {"label": "Verde", "value": "#00FF00"},
            {"label": "Azul", "value": "#0000FF"},
            {"label": "Amarillo", "value": "#FFFF00"},
            {"label": "Cian", "value": "#00FFFF"},
            {"label": "Magenta", "value": "#FF00FF"},
            {"label": "Gris", "value": "#808080"},
            {"label": "Naranja", "value": "#FFA500"},
            {"label": "Marrón", "value": "#A52A2A"},
            {"label": "Púrpura", "value": "#800080"},
        ]

        # Filtros disponibles para el buscador (True = activo)
        self.search_filters = {
            "nombreProducto": True,
            "colorProducto": True,
            "categoriaProducto": True,
        }

        # TextField de búsqueda (referencia para actualizar hint dinámicamente)
        self.search_field = ft.TextField(
            hint_text="Buscar producto...",
            suffix_icon=ft.Icons.SEARCH,
            border_color=Config.BACKGROUND_COLOR,
            bgcolor=Config.BACKGROUND_COLOR,
            border_radius=10,
            hint_style=ft.TextStyle(color=ft.Colors.GREY_600),
            text_style=ft.TextStyle(color=ft.Colors.BLACK),
            on_change=lambda e: self.filtrar_productos(e.control.value),
        )

    def _build_color_picker(self, selected_color):
        def change_color(e):
            selected_color["label"] = e.control.data["label"]
            selected_color["value"] = e.control.data["value"]
            color_label.value = f"Color: {selected_color['label']}"
            popup.icon_color = selected_color["value"]
            self.page.update()

        popup = ft.PopupMenuButton(
            items=[
                ft.PopupMenuItem(
                    content=ft.Row(
                        controls=[
                            ft.Text(color["label"], expand=True),
                            ft.Container(
                                width=20,
                                height=20,
                                bgcolor=color["value"],
                                border_radius=5,
                            ),
                        ]
                    ),
                    data=color,
                    on_click=change_color,
                )
                for color in self.COLORES
            ],
            bgcolor=Config.SIDEBAR_COLOR,
            width=40,
            height=40,
            icon=ft.Icons.SQUARE_ROUNDED,
            icon_size=20,
        )

        color_label = ft.Text(
            f"Color: {selected_color['label']}",
            style=ft.TextStyle(size=16, color=ft.Colors.WHITE),
        )

        return ft.Container(
            content=ft.Row(controls=[color_label, popup], spacing=10),
            border=ft.border.Border(
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
            ),
            border_radius=5,
            padding=ft.Padding(left=10, right=10, top=10, bottom=10),
        )

    def _build_categoria_dropdown(self, selected_categoria):
        return ft.Dropdown(
            label="Categoria",
            options=[
                ft.DropdownOption(key=cat["value"], content=ft.Text(cat["label"]))
                for cat in self.CATEGORIAS
            ],
            value=selected_categoria,
            border_color=Config.SIDEBAR_COLOR,
            expand=True,
        )

    def _build_producto_form(self, data=None):
        # Para agregar el producto, data será None
        data = data or {}

        selected_color = {
            "label": data.get("colorProducto", "Seleccione un color"),
            "value": data.get("colorHex", Config.SIDEBAR_COLOR),
        }

        form_fields = {
            "Nombre": ft.TextField(
                label="Nombre",
                border_color=Config.SIDEBAR_COLOR,
                value=data.get("nombreProducto", ""),
            ),
            "Color": self._build_color_picker(selected_color),
            "Categoria": self._build_categoria_dropdown(
                selected_categoria=data.get("categoriaProducto", None)
            ),
            "Precio": ft.TextField(
                label="Precio",
                border_color=Config.SIDEBAR_COLOR,
                value=data.get("precioProducto", ""),
            ),
            "Stock": ft.TextField(
                label="Stock",
                border_color=Config.SIDEBAR_COLOR,
                value=data.get("stockProducto", ""),
            ),
            "Descripcion": ft.TextField(
                label="Descripcion",
                border_color=Config.SIDEBAR_COLOR,
                value=data.get("descripcionProducto", ""),
            ),
        }

        return form_fields, selected_color

    def _build_filter_popup(self):
        """Construye el PopupMenuButton para seleccionar los filtros de búsqueda."""

        def _toggle(e):
            # Alternar el estado de check
            e.control.checked = not e.control.checked

            # Mapeo correcto entre el texto del menú y las claves del dict
            display_to_key = {
                "Nombre": "nombreProducto",
                "Color": "colorProducto",
                "Categoria": "categoriaProducto",
            }
            key = display_to_key[e.control.text]
            self.search_filters[key] = e.control.checked

            # Actualizar hint dinámico en el campo de búsqueda
            mapping_display = {
                "nombreProducto": "Nombre",
                "colorProducto": "Color",
                "categoriaProducto": "Categoria",
            }

            active = [mapping_display[k] for k, v in self.search_filters.items() if v]

            if active:
                self.search_field.hint_text = (
                    "Buscar producto por: " + ", ".join(active) + "..."
                )
            else:
                self.search_field.hint_text = "Buscar producto..."
            self.page.update()

        return ft.PopupMenuButton(
            icon=ft.Icons.FILTER_LIST,
            items=[
                ft.PopupMenuItem(
                    content=ft.Text("Nombre"),
                    checked=self.search_filters["nombreProducto"],
                    on_click=_toggle,
                ),
                ft.PopupMenuItem(
                    content=ft.Text("Color"),                    
                    checked=self.search_filters["colorProducto"],
                    on_click=_toggle,
                ),
                ft.PopupMenuItem(
                    content=ft.Text("Categoria"),
                    checked=self.search_filters["categoriaProducto"],
                    on_click=_toggle,
                ),
            ],
        )

    def dialog_agregar(self):
        form_fields, selected_color = self._build_producto_form()

        def on_guardar(e):
            self.producto.guardarDatosDelProducto(
                form_fields["Nombre"].value,
                selected_color["label"],
                form_fields["Categoria"].value,
                form_fields["Precio"].value,
                form_fields["Stock"].value,
                "",
                form_fields["Descripcion"].value,
            )
            self.post_dialog_close("Producto agregado exitosamente!")

        return self._build_dialog(
            title="Agregar Nuevo Producto",
            formulario=form_fields,
            on_guardar=on_guardar,
        )

    def dialog_editar(self, id):
        product = self.producto.buscarProductoPorID(int(id))
        form_fields, selected_color = self._build_producto_form(data=product)

        def on_guardar(e):
            self.producto.actualizarProducto(
                id,
                form_fields["Nombre"].value,
                selected_color["label"],
                form_fields["Precio"].value,
                form_fields["Stock"].value,
                "",
                form_fields["Descripcion"].value,
                form_fields["Categoria"].value,
            )
            self.post_dialog_close("Producto editado exitosamente!")

        return self._build_dialog(
            title="Editar Producto", formulario=form_fields, on_guardar=on_guardar
        )

    def _build_dialog(self, title, formulario, on_guardar):
        form_column = ft.Column(
            controls=list(formulario.values()), spacing=10, tight=True
        )

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text(title),
            content=ft.Container(content=form_column, padding=ft.Padding(left=10, right=10, top=10, bottom=10)),
            actions=[
                ft.TextButton("Guardar", on_click=on_guardar),
                ft.TextButton("Cancelar", on_click=lambda e: Config.close_dialog(self.page)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
            bgcolor=Config.PRIMARY_COLOR,
        )

        return dlg

    def post_dialog_close(self, message):
        Config.close_dialog(self.page)
        self.data_products = self.producto.consultarProductos()
        self.menu_principal.actualizarVista(self.contenedor())

        snackbar = ft.SnackBar(
            content=ft.Text(message, style=ft.TextStyle(color=ft.Colors.WHITE)),
            bgcolor=ft.Colors.GREEN,
        )
        self.page.open(snackbar)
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
                            "Nuevo Producto",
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

    def estadisticas(self):
        # Información de ejemplo, reemplazar con datos reales
        total = len(self.data_products)
        disponibles = sum(
            1 for p in self.data_products if p.get("stockProducto", 0) > 0
        )
        ocupados = sum(1 for p in self.data_products if p.get("stockProducto", 0) == 0)
        mantenimiento = 0  # Dato ficticio

        stats = [
            ("Total", total),
            ("Disponibles", disponibles),
            ("Ocupados", ocupados),
            ("En Mantenimiento", mantenimiento),
        ]

        def build_stat_card(title, value):
            return ft.Container(
                content=ft.Card(
                    content=ft.Container(
                        content=ft.Column(
                            [
                                ft.Text(title, size=20, weight=ft.FontWeight.BOLD),
                                ft.Text(str(value), size=30, weight=ft.FontWeight.BOLD),
                            ]
                        ),
                        padding=10,
                    ),
                    shadow_color=ft.Colors.ON_SURFACE_VARIANT,
                    bgcolor=Config.SIDEBAR_COLOR,
                ),
                padding=0,
                expand=True,
            )

        return ft.Container(
            content=ft.Row(
                [build_stat_card(title, value) for title, value in stats],
                spacing=20,
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            padding=0,
            margin=0,
            alignment=ft.Alignment(0, 0),
        )

    def tabla_productos(self):
        columns = [
            "ID",
            "Nombre",
            "Color",
            "Categoria",
            "Precio",
            "Stock",
            "Descripcion",
            "Acciones",
        ]

        def build_columns():
            return [
                ft.DataColumn(
                    ft.Text(
                        col,
                        style=ft.TextStyle(weight=ft.FontWeight.BOLD),
                        color=Config.PRIMARY_COLOR,
                    )
                )
                for col in columns
            ]

        def build_row(item):
            return ft.DataRow(
                cells=[
                    ft.DataCell(ft.Text(str(item.get("idProducto", "")))),
                    ft.DataCell(ft.Text(item.get("nombreProducto", ""))),
                    ft.DataCell(ft.Text(item.get("colorProducto", ""))),
                    ft.DataCell(ft.Text(item.get("categoriaProducto", ""))),
                    ft.DataCell(ft.Text(item.get("precioProducto", ""))),
                    ft.DataCell(ft.Text(item.get("stockProducto", ""))),
                    ft.DataCell(ft.Text(item.get("descripcionProducto", ""))),
                    ft.DataCell(
                        ft.Row(
                            [
                                ft.IconButton(
                                    icon=ft.Icons.EDIT,
                                    icon_color=Config.PRIMARY_COLOR,
                                    on_click=lambda e, id=item.get(
                                        "idProducto", ""
                                    ): Config.open_dialog(self.page, self.dialog_editar(id)),
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.DELETE,
                                    icon_color=ft.Colors.RED,
                                    on_click=lambda e, id=item.get(
                                        "idProducto", ""
                                    ): Config.open_dialog(self.page, self.dialog_eliminar(id)),
                                ),
                            ],
                            spacing=0,
                        )
                    ),
                ]
            )

        rows = [build_row(item) for item in self.data_products]

        if self.tabla is None:
            self.tabla = ft.DataTable(
                columns=build_columns(),
                rows=rows,
                heading_row_color=ft.Colors.BLUE_GREY_100,
                data_row_color=ft.Colors.WHITE,
                expand=True,
            )
        else:
            self.tabla.rows = rows

        # Encabezado y filtros
        return ft.Container(
            content=ft.Column(
                [
                    ft.Container(
                        content=ft.Row(
                            [
                                ft.Text("Tabla de Productos", size=20, color="white"),
                                ft.Row(
                                    [
                                        self.search_field,
                                        self._build_filter_popup(),
                                    ],
                                    spacing=10,
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                        bgcolor=Config.SIDEBAR_COLOR,
                        padding=10,
                    ),
                    self.tabla,
                ],
                spacing=0,
            ),
            bgcolor="#fff",
            expand=True,
            border_radius=10,
            margin=ft.Margin(left=5, right=5, top=0, bottom=0),
        )

    def body(self):
        # No se modifica la lógica de estructura, solo se integran los componentes refactorizados
        return ft.Container(
            content=ft.Column(
                [
                    self.estadisticas(),
                    self.tabla_productos(),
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
