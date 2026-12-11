from app.logic.Alquiler import Alquiler

alquiler = Alquiler()

""" productos = [
    {"idProducto": 1, "cantidad": 2, "precio": 50.0},
    {"idProducto": 2, "cantidad": 1, "precio": 30.0},
]

resultado = alquiler.registrarAlquiler(
    cliente_id=2,
    costo_total=130.0,
    total_productos=3,
    direccionEntrega="Av. Siempre Viva 123, Springfield",
    fecha_inicio="2024-07-01",
    fecha_fin="2024-07-10",
    productos=productos,
)

lista = alquiler.consultarAlquileres()

print(lista) """

dta = alquiler.consultarAlquileres()
print(dta)