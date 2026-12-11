from app.logic.Cliente import Cliente
from app.logic.Reporte import Reporte

clientes = Cliente()

""" cliente1 = clientes.guardarDatosDelCliente(
    "12345678A",
    "Juan Pérez",
    "+34 600 123 456",
    "Av. Siempre Viva 123, Springfield",
)

print(cliente1) """
""" 
result = clientes.consultarClientes()
print(result)
 """
 
reportes = Reporte()
reportes_alquiler = reportes.obtener_reportes_alquiler("2024-10-01", "2024-10-31")
print(reportes_alquiler)