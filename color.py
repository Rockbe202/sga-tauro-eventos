import flet as ft

def main(page: ft.Page):
    page.title = "Selector de Colores Básicos"
    page.vertical_alignment = ft.MainAxisAlignment.START

    colors = {
        "Negro": "#000000",
        "Blanco": "#FFFFFF",
        "Rojo": "#FF0000",
        "Verde": "#00FF00",
        "Azul": "#0000FF",
        "Amarillo": "#FFFF00",
        "Cian": "#00FFFF",
        "Magenta": "#FF00FF",
        "Gris": "#808080",
        "Naranja": "#FFA500",
        "Marrón": "#A52A2A",
        "Púrpura": "#800080"
    }

    # Label para nombre y hex del color seleccionado
    selected_color_name = ft.Text("Selecciona un color", size=20, weight=ft.FontWeight.BOLD)
    selected_color_hex = ft.Text("", size=16)
    color_preview = ft.Container(width=100, height=50, bgcolor="#FFFFFF", border_radius=10)

    def color_click(e):
        color = e.control.data
        selected_color_name.value = e.control.tooltip
        selected_color_hex.value = f"Valor HEX: {color}"
        color_preview.bgcolor = color
        page.update()

    # Crear contenedores por cada color
    palette = ft.Row(
        [
            ft.Container(
                width=50,
                height=50,
                bgcolor=color,
                border_radius=5,
                tooltip=name,
                data=color,
                on_click=color_click
            )
            for name, color in colors.items()
        ],
        spacing=10,
        wrap=True
    )

    # Colocar en la página
    page.add(
        palette,
        ft.Column(
            [
                selected_color_name,
                selected_color_hex,
                color_preview
            ],
            spacing=10
        )
    )

ft.app(target=main)
