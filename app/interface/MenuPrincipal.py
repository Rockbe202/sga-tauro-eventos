import flet as ft
from app.interface.Config import Config
from app.interface.PanelPrincipal import PanelPrincipal
from app.interface.ProductoIU import ProductoIU
from app.interface.AgregarAlquiler import AgregarAlquiler
from app.interface.AlquilerIU import AlquilerIU
from app.interface.ClienteIU import ClienteIU
from app.interface.ReporteIU import ReporteIU
from app.interface.UsuariosIU import UsuariosIU


class MenuPrincipal:
    def __init__(self, page: ft.Page, usuario_actual):
        self.page = page
        self.usuario_actual = usuario_actual
        self.es_administrador = usuario_actual["rolUsuario"] == "ADMIN"
        
        # Instanciar controladores / interfaces de usuario
        self.panelPrincipal = PanelPrincipal(self.page, self)
        self.producto_view = ProductoIU(self.page, self)
        self.agregar_alquiler_view = AgregarAlquiler(self.page, self)
        self.alquiler_view = AlquilerIU(self.page, self)
        self.cliente_view = ClienteIU(self.page, self)
        self.reporte_view = ReporteIU(self.page, self)
        self.usuarios_view = (
            UsuariosIU(self.page, self, usuario_actual)
            if self.es_administrador
            else None
        )
        
        # Inicializar Componentes Base de la estructura
        self.menu = self.menuLateral()
        self.cuerpo = self.contenedorPrincipal()

    def seleccionarInterfaz(self, index):
        """Permite cambiar de interfaz de forma programática usando un índice."""
        if index == 0:
            self.cuerpo.content = self.panelPrincipal.contenedor()
        elif index == 1:
            self.agregar_alquiler_view = AgregarAlquiler(self.page, self)
            self.cuerpo.content = self.agregar_alquiler_view.contenedor()
        elif index == 2:
            self.alquiler_view.refresh_data()
            self.cuerpo.content = self.alquiler_view.contenedor()
        elif index == 3:
            self.producto_view.data_products = self.producto_view.producto.consultarProductos()
            self.producto_view.estadisticasData = (
                self.producto_view.producto.mostrarEstadisticasProductos()
            )
            self.producto_view.tabla = None
            self.cuerpo.content = self.producto_view.contenedor()
        elif index == 4:
            self.cliente_view.refresh_data()
            self.cuerpo.content = self.cliente_view.contenedor()
        elif index == 5:
            self.reporte_view.refresh_data()
            self.cuerpo.content = self.reporte_view.body()
        elif index == 6 and self.usuarios_view is not None:
            self.usuarios_view.usuarios = self.usuarios_view.usuario.listar_usuarios()
            self.cuerpo.content = self.usuarios_view.contenedor()
        else:
            return

        # Sincronizar el indicador del NavigationRail
        try:
            self.menu.selected_index = index
        except Exception:
            pass

        self.page.update()

    def menuLateral(self):
        return ft.NavigationRail(
            selected_index=0,
            label_type=ft.NavigationRailLabelType.ALL,
            min_width=120,
            min_extended_width=400,
            leading=ft.Container(
                content=ft.Image(src="assets/logo.png", fit="cover"),
                width=140,
                height=80,
                padding=5
            ),
            group_alignment=-0.9,
            indicator_color=Config.SIDEBAR_LIGHT_COLOR,
            destinations=[
                ft.NavigationRailDestination(
                    icon=ft.Icons.HOME_OUTLINED,
                    selected_icon=ft.Icons.HOME,
                    label="Dashboard",
                ),
                ft.NavigationRailDestination(
                    icon=ft.Icons.ADD_BOX_OUTLINED,
                    selected_icon=ft.Icons.ADD_BOX,
                    label="Registrar",
                ),
                ft.NavigationRailDestination(
                    icon=ft.Icons.SELL_OUTLINED,
                    selected_icon=ft.Icons.SELL,
                    label="Alquileres",
                ),
                ft.NavigationRailDestination(
                    icon=ft.Icons.CHAIR_OUTLINED,
                    selected_icon=ft.Icons.CHAIR,
                    label="Productos",
                ),
                ft.NavigationRailDestination(
                    icon=ft.Icons.PERSON_OUTLINED,
                    selected_icon=ft.Icons.PERSON,
                    label="Clientes",
                ),
                ft.NavigationRailDestination(
                    icon=ft.Icons.BOOK_OUTLINED,
                    selected_icon=ft.Icons.BOOK,
                    label="Reportes",
                ),
            ] + (
                [
                    ft.NavigationRailDestination(
                        icon=ft.Icons.PEOPLE_OUTLINED,
                        selected_icon=ft.Icons.PEOPLE,
                        label="Usuarios",
                    )
                ]
                if self.es_administrador
                else []
            ),
            bgcolor=Config.SIDEBAR_COLOR,
            on_change=self.cambiarContenedor,
        )

    def contenedorPrincipal(self):
        """Crea un contenedor maestro mutable y con expansión activa."""
        return ft.Container(
            content=self.panelPrincipal.contenedor(),
            expand=True  # Crucial para que ocupe todo el espacio sobrante al lado del menú
        )

    def cambiarContenedor(self, e):
        """Manejador de eventos para el clic en el menú lateral."""
        idx = e.control.selected_index
        self.seleccionarInterfaz(idx)

    def actualizarVista(self, nueva_vista):
        """Permite inyectar cualquier control personalizado al cuerpo dinámico."""
        self.cuerpo.content = nueva_vista
        self.page.update()

    def construirPagina(self):
        self.page.title = "Sistema SGA - Tauro Eventos"
        self.page.padding = 0
        self.page.theme_mode = ft.ThemeMode.DARK
        self.page.theme = ft.Theme(
            scrollbar_theme=ft.ScrollbarTheme(
                track_color={
                    ft.ControlState.HOVERED: ft.Colors.AMBER,
                    ft.ControlState.DEFAULT: ft.Colors.TRANSPARENT,
                },
                track_visibility=False,
                track_border_color=ft.Colors.BLUE,
                thumb_visibility=False,
                thumb_color={
                    ft.ControlState.HOVERED: Config.SIDEBAR_COLOR,
                    ft.ControlState.DEFAULT: ft.Colors.GREY_300,
                },
                thickness=10,
                radius=15,
                main_axis_margin=5,
                cross_axis_margin=10,
            )
        )
        # Añadir layout principal en una fila expandida
        self.page.add(
            ft.Row(
                [
                    self.menu,
                    self.cuerpo,
                ],
                expand=True,
                spacing=0,
            )
        )