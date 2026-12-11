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
        self.estadisticasData = self.producto.mostrarEstadisticasProductos()
        # filtros disponibles para el buscador (True = activo)
        # Usamos las claves correspondientes a productos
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

    def dialog_agregar(self):

        categorias = [
            {"label": "Sillas", "value": "SILLAS"},
            {"label": "Mesas", "value": "MESAS"},
            {"label": "Manteles", "value": "MANTELES"},
            {"label": "Toldos", "value": "TOLDOS"},
        ]

        colors = [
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

        colorSeleccionado = {
            "label": "Seleccione un color",
            "value": Config.SIDEBAR_COLOR,
        }

        def change_color(e):
            nonlocal colorSeleccionado
            colorSeleccionado = e.control.data
            selectedColor.content.controls[0].value = (
                f"Color: {colorSeleccionado['label']}"
            )
            selectedColor.content.controls[0].style = ft.TextStyle(
                size=16, color=ft.Colors.BLACK
            )
            selectedColor.content.controls[2].bgcolor = colorSeleccionado["value"]
            popupColor.icon_color = colorSeleccionado["value"]
            self.page.update()

        def get_options():
            options = []
            for categoria in categorias:
                options.append(
                    ft.DropdownOption(
                        key=categoria["value"],
                        content=ft.Text(
                            value=categoria["label"],
                        ),
                    )
                )
            return options

        def dropdown_changed(e):
            selectedCategoria.value = e.control.value
            self.page.update()

        popupColor = ft.PopupMenuButton(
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
                for color in colors
            ],
            bgcolor=Config.SIDEBAR_COLOR,
            width=40,
            height=40,
            icon=ft.Icons.SQUARE_ROUNDED,
            icon_size=20,
        )

        textNombre = ft.TextField(
            label="Nombre",
            border_color=Config.SIDEBAR_COLOR,
            bgcolor=ft.Colors.WHITE,
            text_style=ft.TextStyle(color=ft.Colors.BLACK),
            label_style=ft.TextStyle(color=ft.Colors.BLACK54),
            width=320,
        )
        selectedColor = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Text(
                        colorSeleccionado["label"],
                        expand=True,
                        style=(ft.TextStyle(size=16, color=ft.Colors.BLACK87)),
                    ),
                    ft.Container(
                        width=24,
                        height=24,
                        bgcolor=colorSeleccionado["value"],
                        border_radius=5,
                        border=ft.border.Border(
                            ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                            ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                            ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                            ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                        ),
                    ),
                    popupColor,
                ],
                spacing=10,
                alignment=ft.MainAxisAlignment.START,
            ),
            border=ft.border.Border(
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
            ),
            border_radius=5,
            padding=ft.Padding(left=11, right=3, top=5, bottom=5),
            bgcolor=ft.Colors.WHITE,
            width=320,
        )
        selectedCategoria = ft.Dropdown(
            editable=False,
            label="Categoria",
            options=get_options(),
            on_change=dropdown_changed,
            border_color=Config.SIDEBAR_COLOR,
            text_style=ft.TextStyle(color=ft.Colors.BLACK),
            label_style=ft.TextStyle(color=ft.Colors.BLACK54),
            bgcolor=ft.Colors.WHITE,
            width=320,
        )
        textPrecio = ft.TextField(
            label="Precio",
            border_color=Config.SIDEBAR_COLOR,
            bgcolor=ft.Colors.WHITE,
            text_style=ft.TextStyle(color=ft.Colors.BLACK),
            label_style=ft.TextStyle(color=ft.Colors.BLACK54),
            width=320,
        )
        textStock = ft.TextField(
            label="Stock",
            border_color=Config.SIDEBAR_COLOR,
            bgcolor=ft.Colors.WHITE,
            text_style=ft.TextStyle(color=ft.Colors.BLACK),
            label_style=ft.TextStyle(color=ft.Colors.BLACK54),
            width=320,
        )
        textDescripcion = ft.TextField(
            label="Descripcion",
            border_color=Config.SIDEBAR_COLOR,
            bgcolor=ft.Colors.WHITE,
            text_style=ft.TextStyle(color=ft.Colors.BLACK),
            label_style=ft.TextStyle(color=ft.Colors.BLACK54),
            width=320,
        )

        def guardar_cliente(e):
            nonlocal colorSeleccionado

            if colorSeleccionado["label"] == "Seleccione un color":
                colorSeleccionado = {"label": "Blanco", "value": "#FFFFFF"}

            guardado = self.producto.guardarDatosDelProducto(
                textNombre.value,
                colorSeleccionado["label"],
                selectedCategoria.value,
                textPrecio.value,
                textStock.value,
                "",  # Imagen vacía por ahora
                textDescripcion.value,
            )
            if not guardado:
                return
            Config.close_dialog(self.page)
            self.data_products = self.producto.consultarProductos()
            self.estadisticasData = self.producto.mostrarEstadisticasProductos()
            self.menu_principal.actualizarVista(
                self.contenedor()
            )  # Actualiza la vista de clientes
            self.page.update()

        # Construir ruta absoluta a la imagen relativa a este archivo
        _placeholder_path = (
            Path(__file__)
            .resolve()
            .parent.joinpath("..", "images", "placeholder.png")
            .resolve()
        )

        imagenView = ft.Container(
            content=ft.Stack(
                [
                    ft.Image(
                        src="images/placeholder.png",
                        width=340,
                        height=340,
                    ),
                    ft.Stack(
                        controls=[
                            ft.Container(
                                bgcolor=ft.Colors.BLACK45,
                                width=340,
                                height=340,
                            ),
                            ft.Container(
                                content=ft.Column(
                                    controls=[
                                        ft.ElevatedButton(
                                            "Seleccionar Imagen",
                                            icon=ft.Icons.IMAGE,
                                            bgcolor=Config.PRIMARY_COLOR,
                                        )
                                    ],
                                    alignment=ft.MainAxisAlignment.CENTER,
                                ),
                                expand=True,
                                alignment=ft.Alignment(0, 0),
                            ),
                        ],
                        alignment=ft.Alignment(0, 0),
                    ),
                ],
                width=340,
                height=340,
                alignment=ft.Alignment(0, 0),
            ),
            border=ft.border.Border(
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
            ),
            border_radius=10,
            width=340,
            height=340,
            padding=0,
            alignment=ft.Alignment(0, 0),
        )

        formulario = ft.Container(
            content=ft.Column(
                [
                    textNombre,
                    selectedColor,
                    selectedCategoria,
                    textPrecio,
                    textStock,
                    textDescripcion,
                ],
                spacing=10,
                tight=False,
                alignment=ft.MainAxisAlignment.START,
            ),
            padding=ft.Padding(left=12, right=12, top=12, bottom=12),
            width=360,
            bgcolor=ft.Colors.WHITE,
        )

        dlg_modal = ft.AlertDialog(
            modal=True,
            title=ft.Text(
                "Agregar Nuevo Producto",
                style=ft.TextStyle(color=ft.Colors.WHITE),
            ),
            content=ft.Container(
                content=ft.Row([imagenView, formulario], spacing=20),
                padding=ft.Padding(left=20, right=20, top=20, bottom=20),
                bgcolor=ft.Colors.WHITE,
                width=860,
                height=420,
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
            if not self.producto.eliminarProducto(int(id)):
                return
            Config.close_dialog(self.page)
            self.data_products = self.producto.consultarProductos()
            self.estadisticasData = self.producto.mostrarEstadisticasProductos()
            self.menu_principal.actualizarVista(
                self.contenedor()
            )  # Actualiza la vista de clientes
            self.page.update()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Eliminar Producto"),
            content=ft.Text("¿Estás seguro de que deseas eliminar este producto?"),
            actions=[
                ft.TextButton("Si", on_click=lambda e: eliminar_cliente(e)),
                ft.TextButton("No", on_click=lambda e: Config.close_dialog(self.page)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        return dialog

    def dialog_editar(self, id):
        product = self.producto.buscarProductoPorID(int(id))

        categorias = [
            {"label": "Sillas", "value": "SILLAS"},
            {"label": "Mesas", "value": "MESAS"},
            {"label": "Manteles", "value": "MANTELES"},
            {"label": "Toldos", "value": "TOLDOS"},
        ]

        colors = [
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

        colorSeleccionado = {
            "label": "Seleccione un color",
            "value": Config.SIDEBAR_COLOR,
        }

        if product.get("colorProducto", ""):
            for color in colors:
                if color["label"] == product.get("colorProducto", ""):
                    colorSeleccionado = {
                        "label": color["label"],
                        "value": color["value"],
                    }
                    break

        def change_color(e):
            nonlocal colorSeleccionado
            colorSeleccionado = e.control.data
            selectedColor.content.controls[0].value = (
                f"Color: {colorSeleccionado['label']}"
            )
            selectedColor.content.controls[0].style = ft.TextStyle(
                size=16, color=ft.Colors.BLACK
            )
            selectedColor.content.controls[2].bgcolor = colorSeleccionado["value"]
            popupColor.icon_color = colorSeleccionado["value"]
            self.page.update()

        def get_options():
            options = []
            for categoria in categorias:
                options.append(
                    ft.DropdownOption(
                        key=categoria["value"],
                        content=ft.Text(
                            value=categoria["label"],
                        ),
                    )
                )
            return options

        def dropdown_changed(e):
            selectedCategoria.value = e.control.value
            self.page.update()

        popupColor = ft.PopupMenuButton(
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
                for color in colors
            ],
            bgcolor=Config.SIDEBAR_COLOR,
            width=40,
            height=40,
            icon=ft.Icons.SQUARE_ROUNDED,
            icon_size=20,
            icon_color=colorSeleccionado["value"],
        )

        textNombre = ft.TextField(
            label="Nombre",
            border_color=Config.SIDEBAR_COLOR,
            bgcolor=ft.Colors.WHITE,
            text_style=ft.TextStyle(color=ft.Colors.BLACK),
            label_style=ft.TextStyle(color=ft.Colors.BLACK54),
            value=product.get("nombreProducto", ""),
            width=320,
        )
        selectedColor = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Text(
                        colorSeleccionado["label"],
                        expand=True,
                        style=(ft.TextStyle(size=16, color=ft.Colors.BLACK87)),
                    ),
                    ft.Container(
                        width=24,
                        height=24,
                        bgcolor=colorSeleccionado["value"],
                        border_radius=5,
                        border=ft.border.Border(
                            ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                            ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                            ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                            ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                        ),
                    ),
                    popupColor,
                ],
                spacing=10,
                alignment=ft.MainAxisAlignment.START,
            ),
            border=ft.border.Border(
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
            ),
            border_radius=5,
            padding=ft.Padding(left=11, right=3, top=5, bottom=5),
            bgcolor=ft.Colors.WHITE,
            width=320,
        )

        selectedCategoria = ft.Dropdown(
            editable=False,
            label="Categoria",
            options=get_options(),
            on_change=dropdown_changed,
            border_color=Config.SIDEBAR_COLOR,
            text_style=ft.TextStyle(color=ft.Colors.BLACK),
            label_style=ft.TextStyle(color=ft.Colors.BLACK54),
            bgcolor=ft.Colors.WHITE,
            width=320,
            value=product.get("categoriaProducto", ""),
        )
        textPrecio = ft.TextField(
            label="Precio",
            border_color=Config.SIDEBAR_COLOR,
            bgcolor=ft.Colors.WHITE,
            text_style=ft.TextStyle(color=ft.Colors.BLACK),
            label_style=ft.TextStyle(color=ft.Colors.BLACK54),
            value=product.get("precioProducto", ""),
            width=320,
        )
        textStock = ft.TextField(
            label="Stock",
            border_color=Config.SIDEBAR_COLOR,
            bgcolor=ft.Colors.WHITE,
            text_style=ft.TextStyle(color=ft.Colors.BLACK),
            label_style=ft.TextStyle(color=ft.Colors.BLACK54),
            value=product.get("stockProducto", ""),
            width=320,
        )
        textDescripcion = ft.TextField(
            label="Descripcion",
            border_color=Config.SIDEBAR_COLOR,
            bgcolor=ft.Colors.WHITE,
            text_style=ft.TextStyle(color=ft.Colors.BLACK),
            label_style=ft.TextStyle(color=ft.Colors.BLACK54),
            value=product.get("descripcionProducto", ""),
            width=320,
        )

        def editar_cliente(e):
            actualizado = self.producto.actualizarProducto(
                id,
                textNombre.value,
                colorSeleccionado["label"],
                textPrecio.value,
                textStock.value,
                "",  # Imagen vacía por ahora
                textDescripcion.value,
                selectedCategoria.value,
            )
            if not actualizado:
                return
            Config.close_dialog(self.page)
            self.data_products = self.producto.consultarProductos()
            self.estadisticasData = self.producto.mostrarEstadisticasProductos()
            self.menu_principal.actualizarVista(
                self.contenedor()
            )  # Actualiza la vista de clientes
            self.page.update()

        imagenView = ft.Container(
            content=ft.Stack(
                [
                    ft.Image(
                        src="images/placeholder.png",
                        width=340,
                        height=340,
                    ),
                    ft.Stack(
                        controls=[
                            ft.Container(
                                bgcolor=ft.Colors.BLACK45,
                                width=340,
                                height=340,
                            ),
                            ft.Container(
                                content=ft.Column(
                                    controls=[
                                        ft.ElevatedButton(
                                            "Seleccionar Imagen",
                                            icon=ft.Icons.IMAGE,
                                            bgcolor=Config.PRIMARY_COLOR,
                                        )
                                    ],
                                    alignment=ft.MainAxisAlignment.CENTER,
                                ),
                                expand=True,
                                alignment=ft.Alignment(0, 0),
                            ),
                        ],
                        alignment=ft.Alignment(0, 0),
                    ),
                ],
                width=340,
                height=340,
                alignment=ft.Alignment(0, 0),
            ),
            border=ft.border.Border(
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
            ),
            border_radius=10,
            width=340,
            height=340,
            padding=0,
            alignment=ft.Alignment(0, 0),
        )

        formulario = ft.Container(
            content=ft.Column(
                [
                    textNombre,
                    selectedColor,
                    selectedCategoria,
                    textPrecio,
                    textStock,
                    textDescripcion,
                ],
                spacing=12,
                tight=False,
                alignment=ft.MainAxisAlignment.START,
            ),
            padding=ft.Padding(left=14, right=14, top=14, bottom=14),
            width=360,
            bgcolor=ft.Colors.WHITE,
        )

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Editar Producto"),
            content=ft.Container(
                content=ft.Row([imagenView, formulario], spacing=24),
                padding=ft.Padding(left=20, right=20, top=20, bottom=20),
                bgcolor=ft.Colors.WHITE,
                width=860,
                height=420,
            ),
            actions=[
                ft.TextButton("Guardar", on_click=lambda e: editar_cliente(e)),
                ft.TextButton("Cancelar", on_click=lambda e: Config.close_dialog(self.page)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
            bgcolor=Config.PRIMARY_COLOR,
        )
        return dialog

    def dialog_previsualizar(self, id):
        product = self.producto.buscarProductoPorID(int(id))

        imagenView = ft.Container(
            content=ft.Stack(
                [
                    ft.Image(
                        src="images/placeholder.png",
                        width=340,
                        height=340,
                    ),
                ],
                width=340,
                height=340,
                alignment=ft.Alignment(0, 0),
            ),
            border=ft.border.Border(
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
                ft.border.BorderSide(1, Config.SIDEBAR_COLOR),
            ),
            border_radius=10,
            width=340,
            height=340,
            padding=0,
            alignment=ft.Alignment(0, 0),
        )

        dialog = ft.AlertDialog(
            modal=False,
            title=ft.Text(
                product.get("nombreProducto", ""),
                style=ft.TextStyle(color=ft.Colors.WHITE),
                text_align=ft.TextAlign.CENTER,
                width=float("inf"),
            ),
            content=imagenView,
            bgcolor=Config.PRIMARY_COLOR,
        )
        return dialog

    def header(self):
        return ft.Container(
            content=ft.Row(
                [
                    ft.Container(
                        content=ft.Text(
                            "Gestion de Productos",
                            size=30,
                            weight=ft.FontWeight.BOLD,
                            color="white",
                        )
                    ),
                    ft.Container(
                        content=ft.ElevatedButton(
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
                        value=str(self.estadisticasData.get("totalProductos", 0)),
                    ),
                    self.tarjeta(
                        title="Disponibles",
                        value=str(self.estadisticasData.get("productosDisponibles", 0)),
                    ),
                    self.tarjeta(
                        title="Ocupados",
                        value=str(
                            self.estadisticasData.get("productosNoDisponibles", 0)
                        ),
                    ),
                    self.tarjeta(
                        title="En Mantenimiento",
                        value=str(
                            self.estadisticasData.get("productosEnMantenimiento", 0)
                        ),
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

    def _acciones_producto(self, producto, incluir_previsualizacion=False):
        producto_id = producto.get("idProducto", "")
        acciones = []
        if incluir_previsualizacion:
            acciones.append(
                ft.IconButton(
                    icon=ft.Icons.REMOVE_RED_EYE,
                    icon_color=Config.PRIMARY_COLOR,
                    on_click=lambda e, id=producto_id: Config.open_dialog(
                        self.page, self.dialog_previsualizar(id)
                    ),
                )
            )
        acciones.append(
            ft.IconButton(
                icon=ft.Icons.EDIT,
                icon_color=Config.PRIMARY_COLOR,
                on_click=lambda e, id=producto_id: Config.open_dialog(
                    self.page, self.dialog_editar(id)
                ),
            )
        )
        if self.menu_principal.es_administrador:
            acciones.append(
                ft.IconButton(
                    icon=ft.Icons.DELETE,
                    icon_color=ft.Colors.RED,
                    on_click=lambda e, id=producto_id: Config.open_dialog(
                        self.page, self.dialog_eliminar(id)
                    ),
                )
            )
        return acciones

    def filtrar_productos(self, query: str) -> list:
        """Filtra los clientes según el query y los filtros activos."""
        all_products = self.producto.consultarProductos()
        filtered_products = []

        query_lower = query.lower()

        for product in all_products:
            match = False
            if (
                self.search_filters["nombreProducto"]
                and query_lower in str(product.get("nombreProducto", "")).lower()
            ):
                match = True
            if (
                self.search_filters["colorProducto"]
                and query_lower in str(product.get("colorProducto", "")).lower()
            ):
                match = True
            if (
                self.search_filters["categoriaProducto"]
                and query_lower in str(product.get("categoriaProducto", "")).lower()
            ):
                match = True

            if match:
                filtered_products.append(product)

        self.data_products = filtered_products

        if self.tabla:
            self.tabla.rows = [
                ft.DataRow(
                    cells=[
                        ft.DataCell(
                            ft.Text(
                                str(p.get("idProducto", "")),
                                color=Config.TEXT_COLOR,
                                style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                p.get("nombreProducto", ""),
                                color=Config.TEXT_COLOR,
                                style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                p.get("colorProducto", ""),
                                color=Config.TEXT_COLOR,
                                style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                p.get("categoriaProducto", ""),
                                color=Config.TEXT_COLOR,
                                style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                p.get("precioProducto", ""),
                                color=Config.TEXT_COLOR,
                                style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                p.get("stockProducto", ""),
                                color=Config.TEXT_COLOR,
                                style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                p.get("descripcionProducto", ""),
                                color=Config.TEXT_COLOR,
                                style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                            )
                        ),
                        ft.DataCell(
                            ft.Row(
                                self._acciones_producto(p),
                                spacing=0,
                                alignment=ft.MainAxisAlignment.START,
                            )
                        ),
                    ]
                )
                for p in self.data_products
            ]
        self.page.update()

    def tabla_productos(self):

        data_columns = [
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
            columns = []
            for col in data_columns:
                columns.append(
                    ft.DataColumn(
                        ft.Text(
                            col,
                            style=ft.TextStyle(weight=ft.FontWeight.BOLD),
                            color=Config.TEXT_COLOR,
                        )
                    )
                )
            return columns

        def build_rows():
            rows = []
            for item in self.data_products:
                rows.append(
                    ft.DataRow(
                        cells=[
                            ft.DataCell(
                                ft.Text(
                                    str(item.get("idProducto", "")),
                                    color=Config.TEXT_COLOR,
                                    style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                )
                            ),
                            ft.DataCell(
                                ft.Text(
                                    item.get("nombreProducto", ""),
                                    color=Config.TEXT_COLOR,
                                    style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                )
                            ),
                            ft.DataCell(
                                ft.Text(
                                    item.get("colorProducto", ""),
                                    color=ft.Colors.BLACK,
                                    style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                )
                            ),
                            ft.DataCell(
                                ft.Text(
                                    item.get("categoriaProducto", ""),
                                    color=ft.Colors.BLACK,
                                    style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                )
                            ),
                            ft.DataCell(
                                ft.Text(
                                    item.get("precioProducto", ""),
                                    color=Config.TEXT_COLOR,
                                    style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                )
                            ),
                            ft.DataCell(
                                ft.Text(
                                    item.get("stockProducto", ""),
                                    color=Config.TEXT_COLOR,
                                    style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                )
                            ),
                            ft.DataCell(
                                ft.Text(
                                    item.get("descripcionProducto", ""),
                                    color=Config.TEXT_COLOR,
                                    style=ft.TextStyle(weight=ft.FontWeight.NORMAL),
                                )
                            ),
                            ft.DataCell(
                                ft.Row(
                                    self._acciones_producto(item, incluir_previsualizacion=True),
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
                data_row_color={
                    ft.ControlState.DEFAULT: ft.Colors.WHITE,
                    ft.ControlState.HOVERED: ft.Colors.WHITE,
                    ft.ControlState.SELECTED: ft.Colors.WHITE,
                },
                width=float("inf"),
                expand=True,
            )
        else:
            self.tabla.rows = build_rows()

        return ft.Container(
            content=ft.Column(
                [
                    # Contenedor con título, campo de búsqueda y filtrador en UNA sola fila
                    ft.Container(
                        content=ft.Row(
                            [
                                ft.Container(
                                    content=ft.Text(
                                        "Tabla de Productos",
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
                        controls=[self.tabla],
                        expand=True,
                        scroll=ft.ScrollMode.AUTO,
                    ),
                ],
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

    def _build_filter_popup(self):
        """Construye el PopupMenuButton para seleccionar los filtros de búsqueda."""

        def _toggle(e):
            # Alternar check
            e.control.checked = not e.control.checked
            # Mapeo correcto entre el texto del menú y las claves del dict
            display_to_key = {
                "Nombre": "nombreProducto",
                "Color": "colorProducto",
                "Categoria": "categoriaProducto",
            }
            key = display_to_key[e.control.text]
            self.search_filters[key] = e.control.checked
            # Actualizar hint
            mapping_display = {
                "nombreProducto": "Nombre",
                "colorProducto": "Color",
                "categoriaProducto": "Categoria",
            }
            # Obtener nombres visibles activados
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