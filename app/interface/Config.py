import flet as ft


class Config:
    PRIMARY_COLOR = "#273456"
    SECONDARY_COLOR = "#5FCFB7"
    ACCENT_COLOR = "#F4A261"
    BACKGROUND_COLOR = "#F0F0F0"
    TEXT_COLOR = "#333333"
    LINE_COLOR = "#E0E0E0"
    CARD_COLOR = "#495470"
    SIDEBAR_COLOR = "#456CA4"
    SIDEBAR_LIGHT_COLOR = "#96B2DA"
    BUTTON_COLOR = "#904EFA"

    # Referencia interna a la página principal
    _page: ft.Page | None = None 
    _dialog_stack: dict[int, list[ft.Control]] = {}

    @classmethod
    def set_page(cls, page: ft.Page):
        """Registrar la página principal de la app.

        Llamar a `Config.set_page(page)` desde la función principal de la app
        permite usar `Config.showMessageSnackbar` desde cualquier módulo
        sin pasar `page` como parámetro.
        """
        cls._page = page

    @classmethod
    def _get_page(cls):
        # Preferir la página registrada; si no existe, intentar usar ft.page
        return cls._page or getattr(ft, "page", None)

    @classmethod
    def open_dialog(cls, page: ft.Page, dialog: ft.Control):
        page.open(dialog)
        cls._dialog_stack.setdefault(id(page), []).append(dialog)

    @classmethod
    def close_dialog(cls, page: ft.Page):
        stack = cls._dialog_stack.get(id(page), [])
        if not stack:
            raise RuntimeError("No hay ningún diálogo abierto para cerrar.")
        page.close(stack[-1])
        stack.pop()
        if not stack:
            cls._dialog_stack.pop(id(page), None)

    @classmethod
    def showMessageSnackbar(
        cls, message: str, type: str = "info", duration: int = 3000
    ):
        """Mostrar un Snackbar (tipo toast) usando la página registrada.

        Levanta `RuntimeError` si no hay página registrada.
        """
        page = cls._get_page()

        if page is None:
            raise RuntimeError(
                "No hay `page` registrada. Llama a Config.set_page(page) desde la función principal de la app."
            )

        snackbar = None

        if type == "info":
            snackbar = ft.SnackBar(
                ft.Text(message, color=ft.Colors.WHITE),
                bgcolor=ft.Colors.BLUE,
                duration=duration,
            )
        elif type == "success":
            snackbar = ft.SnackBar(
                ft.Text(message, color=ft.Colors.WHITE),
                bgcolor=ft.Colors.GREEN,
                duration=duration,
            )
        elif type == "error":
            snackbar = ft.SnackBar(
                ft.Text(message, color=ft.Colors.WHITE),
                bgcolor=ft.Colors.RED,
                duration=duration,
            )
        else:
            snackbar = ft.SnackBar(
                ft.Text(message, color=ft.Colors.WHITE),
                bgcolor=ft.Colors.GREY,
                duration=duration,
            )

        page.open(snackbar)

    # Alias con estilo snake_case por compatibilidad
    @classmethod
    def show_message_snackbar(cls, message: str):
        return cls.showMessageSnackbar(message)
