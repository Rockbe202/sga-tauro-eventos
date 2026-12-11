import flet as ft
import datetime
from app.interface.Config import Config
from app.logic.Alquiler import Alquiler
from app.logic.Cliente import Cliente
from app.logic.Producto import Producto


class AgregarAlquiler:
    """Interfaz sencilla y robusta para registrar un alquiler.

    - Lista de clientes (buscador en modal).
    - Lista de productos (lista clicable para añadir al carrito).
    - Carrito con cantidades, total y botón Registrar.
    Diseñada para Flet v0.28.3.
    """

    def __init__(self, page: ft.Page, menu_principal):
        self.page = page
        self.menu_principal = menu_principal

        # Datos
        self.clientes = Cliente().consultarClientes()
        self.productos = Producto().consultarProductos()

        # Estado
        self.cliente_id = None
        self.cliente_nombre = "Seleccione un cliente"
        self.cliente_cedula = ""
        self.carrito = []  # lista de dicts: {idProducto, nombre, precio, cantidad}
        self.total = 0.0
        self.fecha_inicio = datetime.date.today()
        self.fecha_fin = self.fecha_inicio + datetime.timedelta(days=1)
        self.direccion_entrega = ""

        # Controles
        self.nombre_label = ft.Text(self.cliente_nombre, color=Config.TEXT_COLOR)
        self.ci_label = ft.Text(self.cliente_cedula, color=Config.TEXT_COLOR)
        self.product_list = ft.ListView(expand=True, spacing=8)
        self.cart_list = ft.ListView(expand=True, spacing=6)
        self.total_text = ft.Text(f"Total (Bs): {self.total:.2f}", weight=ft.FontWeight.BOLD, color=Config.TEXT_COLOR)
        self.direccion_field = ft.TextField(
            hint_text="Dirección de entrega",
            expand=True,
            text_style=ft.TextStyle(color=Config.TEXT_COLOR),
            hint_style=ft.TextStyle(color=ft.Colors.GREY_600),
            border_color=Config.SIDEBAR_COLOR,
            bgcolor=ft.Colors.WHITE,
        )

        # Poblar productos
        self._build_product_items()

    # ----- construcción UI -----
    def header(self):
        return ft.Container(
            content=ft.Text("Registrar Alquiler", size=28, weight=ft.FontWeight.BOLD, color="white"),
            bgcolor=Config.PRIMARY_COLOR,
            padding=ft.Padding(20, 20, 20, 20),
            width=float("inf"),
        )

    def _build_product_items(self):
        self.product_list.controls.clear()
        for p in self.productos:
            title = p.get("nombreProducto", "-")
            cat = p.get("categoriaProducto", "-")
            precio = p.get("precioProducto", 0.0)
            pid = p.get("idProducto")
            disponible = max(
                0,
                int(p.get("stockProducto", 0))
                - int(p.get("stockNoDisponible", 0))
                - int(p.get("stockEnMantenimiento", 0)),
            )

            tile = ft.ListTile(
                leading=ft.Image(src=p.get("imagenProducto") or "images/placeholder.png", width=56, height=56),
                title=ft.Text(title, color=Config.TEXT_COLOR),
                subtitle=ft.Text(
                    f"{cat} • Bs {precio} • Disponibles: {disponible}",
                    color=Config.TEXT_COLOR,
                ),
                on_click=lambda e, pid=pid, title=title, precio=precio, disponible=disponible: self.add_to_cart(
                    pid, title, precio, disponible
                ),
            )

            self.product_list.controls.append(tile)

    def _build_client_search_dialog(self):
        list_view = ft.ListView(expand=True)

        def update_list(q=""):
            q = (q or "").lower().strip()
            list_view.controls.clear()
            for c in self.clientes:
                nombre = c.get("nombreCliente", "")
                cedula = c.get("cedulaCliente", "")
                if not q or q in nombre.lower() or q in cedula.lower():
                    def _sel(e, c=c):
                        self.cliente_id = c.get("idCliente")
                        self.cliente_nombre = c.get("nombreCliente")
                        self.cliente_cedula = c.get("cedulaCliente")
                        self.nombre_label.value = self.cliente_nombre
                        self.ci_label.value = self.cliente_cedula
                        try:
                            Config.close_dialog(self.page)
                        except Exception:
                            pass
                        self.page.update()

                    list_view.controls.append(
                        ft.ListTile(title=ft.Text(f"{nombre} - {cedula}"), leading=ft.Icon(ft.Icons.PERSON), on_click=_sel)
                    )

            self.page.update()

        search = ft.TextField(hint_text="Buscar cliente...")
        search.on_change = lambda e: update_list(e.control.value)

        update_list("")

        return ft.AlertDialog(
            title=ft.Text("Buscar Cliente"),
            content=ft.Column([search, list_view], spacing=10, width=450, height=300),
            actions=[ft.TextButton("Cerrar", on_click=lambda e: Config.close_dialog(self.page))],
            modal=True,
        )

    def build_left(self):
        client_row = ft.Row([
            ft.Column([ft.Row([ft.Text("Cliente:", color=Config.TEXT_COLOR), self.nombre_label]), ft.Row([ft.Text("C.I:", color=Config.TEXT_COLOR), self.ci_label])]),
            ft.ElevatedButton(":Buscar", on_click=lambda e: Config.open_dialog(self.page, self._build_client_search_dialog()), bgcolor=Config.SIDEBAR_COLOR, color="white")
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)

        # fecha selectors
        self.inicio_label = ft.Text(self.fecha_inicio.strftime("%d/%m/%Y"), color=Config.TEXT_COLOR)
        self.fin_label = ft.Text(self.fecha_fin.strftime("%d/%m/%Y"), color=Config.TEXT_COLOR)

        def pick_fecha_inicio(e):
            dp = ft.DatePicker(value=self.fecha_inicio, first_date=datetime.date.today(), last_date=datetime.date(2050,12,31))
            dlg = ft.AlertDialog(title=ft.Text("Fecha inicio"), content=dp, actions=[ft.TextButton("OK", on_click=lambda ev: (self._set_fecha_inicio(dp.value), Config.close_dialog(self.page)))])
            Config.open_dialog(self.page, dlg)

        def pick_fecha_fin(e):
            dp = ft.DatePicker(value=self.fecha_fin, first_date=self.fecha_inicio or datetime.date.today(), last_date=datetime.date(2050,12,31))
            dlg = ft.AlertDialog(title=ft.Text("Fecha fin"), content=dp, actions=[ft.TextButton("OK", on_click=lambda ev: (self._set_fecha_fin(dp.value), Config.close_dialog(self.page)))])
            Config.open_dialog(self.page, dlg)

        fecha_row = ft.Row([
            ft.Row([ft.Text("Inicio:", color=Config.TEXT_COLOR), self.inicio_label]),
            ft.IconButton(icon=ft.Icons.DATE_RANGE, on_click=pick_fecha_inicio, tooltip="Seleccionar inicio"),
            ft.Row([ft.Text("Fin:", color=Config.TEXT_COLOR), self.fin_label]),
            ft.IconButton(icon=ft.Icons.DATE_RANGE, on_click=pick_fecha_fin, tooltip="Seleccionar fin"),
        ], alignment=ft.MainAxisAlignment.START)

        left_col = ft.Column([
            client_row,
            fecha_row,
            ft.Divider(),
            ft.Text("Productos", size=16, weight=ft.FontWeight.BOLD, color=Config.TEXT_COLOR),
            self.product_list,
        ], expand=True)

        return ft.Container(content=left_col, padding=10, bgcolor="white", expand=True)

    def _set_fecha_inicio(self, date_val):
        if date_val:
            self.fecha_inicio = date_val
            try:
                self.inicio_label.value = self.fecha_inicio.strftime("%d/%m/%Y")
            except Exception:
                pass
        self.page.update()

    def _set_fecha_fin(self, date_val):
        if date_val:
            self.fecha_fin = date_val
            try:
                self.fin_label.value = self.fecha_fin.strftime("%d/%m/%Y")
            except Exception:
                pass
        self.page.update()

    # ----- carrito -----
    def add_to_cart(self, idProducto, nombre, precio, disponible):
        if disponible <= 0:
            Config.showMessageSnackbar("Este producto no tiene stock disponible.", type="error")
            return
        for item in self.carrito:
            if item["idProducto"] == idProducto:
                if item["cantidad"] >= disponible:
                    Config.showMessageSnackbar(
                        f"Stock disponible para {nombre}: {disponible}.", type="error"
                    )
                    return
                item["cantidad"] += 1
                self.total += precio
                self._refresh_cart()
                return

        self.carrito.append({"idProducto": idProducto, "nombre": nombre, "precio": precio, "cantidad": 1})
        self.total += precio
        self._refresh_cart()

    def remove_one(self, idProducto):
        for item in list(self.carrito):
            if item["idProducto"] == idProducto:
                item["cantidad"] -= 1
                self.total -= item["precio"]
                if item["cantidad"] <= 0:
                    self.carrito.remove(item)
                self._refresh_cart()
                return

    def _refresh_cart(self):
        # recalcula total desde el contenido del carrito
        self.total = sum(i["cantidad"] * i["precio"] for i in self.carrito)
        self.cart_list.controls.clear()
        for item in self.carrito:
            linha = ft.Row([
                ft.Text(item["nombre"], expand=True, color=Config.TEXT_COLOR),
                ft.Text(f"{item['cantidad']} x Bs {item['precio']}", color=Config.TEXT_COLOR),
                ft.IconButton(icon=ft.Icons.REMOVE, on_click=lambda e, pid=item['idProducto']: self.remove_one(pid)),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
            self.cart_list.controls.append(linha)

        self.total_text.value = f"Total (Bs): {self.total:.2f}"
        self.page.update()

    def build_right(self):
        right = ft.Column([
            ft.Text("Carrito", size=16, weight=ft.FontWeight.BOLD, color=Config.TEXT_COLOR),
            self.cart_list,
            self.total_text,
            self.direccion_field,
            ft.ElevatedButton("Registrar Alquiler", on_click=lambda e: self._registrar_alquiler(), bgcolor=Config.SIDEBAR_COLOR, color="white"),
        ], spacing=10, width=360)

        return ft.Container(content=right, padding=10, bgcolor="white")

    def _registrar_alquiler(self):
        if not self.cliente_id:
            Config.showMessageSnackbar("Seleccione un cliente antes de registrar.", type="error")
            return
        if not self.carrito:
            Config.showMessageSnackbar("Agregue al menos un producto al carrito.", type="error")
            return
        # Validar dirección de entrega obligatoria
        direccion_val = (self.direccion_field.value or "").strip()
        if not direccion_val:
            Config.showMessageSnackbar("La dirección de entrega es obligatoria.", type="error")
            return

        alquiler_logic = Alquiler()
        payload = {
            "cliente_id": self.cliente_id,
            "costo_total": self.total,
            "total_productos": sum(i["cantidad"] for i in self.carrito),
            "direccionEntrega": direccion_val,
            "fecha_inicio": self.fecha_inicio.strftime("%Y-%m-%d") if self.fecha_inicio else None,
            "fecha_fin": self.fecha_fin.strftime("%Y-%m-%d") if self.fecha_fin else None,
            "productos": self.carrito,
        }

        try:
            ok = alquiler_logic.registrarAlquiler(**payload)
            if ok:
                Config.showMessageSnackbar("Alquiler registrado.", type="success")
                # limpiar estado
                self.carrito.clear()
                self.total = 0.0
                self.productos = Producto().consultarProductos()
                self._build_product_items()
                self._refresh_cart()
                self.nombre_label.value = "Seleccione un cliente"
                self.ci_label.value = ""
                self.cliente_id = None
                self.direccion_field.value = ""
                self.page.update()
        except Exception as e:
            Config.showMessageSnackbar(f"Error: {e}", type="error")

    # ----- contenedor público -----
    def contenedor(self):
        body = ft.Row([self.build_left(), self.build_right()], spacing=12, expand=True)
        cont = ft.Column([self.header(), body], expand=True, spacing=0)
        return ft.Container(content=cont, expand=True, padding=0)
