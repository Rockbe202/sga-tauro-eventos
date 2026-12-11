from app.logic.Producto import Producto
p = Producto()
productos = p.consultarProductos()
print('PRODUCTOS_COUNT:', len(productos))
for i, prod in enumerate(productos[:50], 1):
    print(i, prod.get('idProducto'), prod.get('nombreProducto'))
