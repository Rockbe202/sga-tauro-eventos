from app.logic.database.Conexion import db
from app.interface.Config import Config
from decimal import Decimal, InvalidOperation
import psycopg2

sql = db.get_conexion()
cursor = sql.cursor()


class Producto:
    def __init__(self):
        pass

    @staticmethod
    def _validar_datos(nombre, color, categoria, precio, stock, imagen, descripcion):
        nombre = str(nombre or "").strip()
        color = str(color or "").strip()
        categoria = str(categoria or "").strip().upper()
        if not nombre or not color:
            raise ValueError("El nombre y el color del producto son obligatorios.")
        if categoria not in {"SILLAS", "MESAS", "MANTELES", "TOLDOS"}:
            raise ValueError("Seleccione una categoría válida.")
        try:
            precio = Decimal(str(precio).strip().replace(",", "."))
            stock = int(str(stock).strip())
        except (InvalidOperation, ValueError, AttributeError):
            raise ValueError("El precio y el stock deben ser valores numéricos válidos.")
        if not precio.is_finite() or precio <= 0:
            raise ValueError("El precio debe ser mayor a cero.")
        if stock < 0:
            raise ValueError("El stock no puede ser negativo.")
        return (
            nombre,
            color,
            categoria,
            precio,
            stock,
            str(imagen or "").strip(),
            str(descripcion or "").strip(),
        )

    def guardarDatosDelProducto(
        self,
        nombre,
        color,
        categoria,
        precio,
        stock,
        imagen,
        descripcion,
    ) -> bool:
        try:
            (
                nombre,
                color,
                categoria,
                precio,
                stock,
                imagen,
                descripcion,
            ) = self._validar_datos(
                nombre, color, categoria, precio, stock, imagen, descripcion
            )
            cursor.execute(
                "INSERT INTO TProducto (nombreProducto, colorProducto, categoriaProducto, precioProducto, stockProducto, imagenProducto, descripcionProducto) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (nombre, color, categoria, precio, stock, imagen, descripcion),
            )
            sql.commit()
            Config.showMessageSnackbar(
                "Producto guardado exitosamente.", type="success"
            )
            return True
        except (ValueError, psycopg2.Error) as e:
            sql.rollback()
            Config.showMessageSnackbar(
                f"Error al guardar el producto: {e}", type="error"
            )
            return False

    def consultarProductos(self) -> list:
        try:
            cursor.execute("SELECT * FROM TProducto WHERE eliminadoProducto = FALSE")
            productos = cursor.fetchall()
            return [dict(producto) for producto in productos]
        except Exception as e:
            Config.showMessageSnackbar(
                f"Error al consultar los productos: {e}", type="error"
            )
            return []

    def mostrarEstadisticasProductos(self) -> dict:
        try:
            cursor.execute(
                "SELECT SUM(stockProducto) AS totalProductos, SUM(stockProducto - stockNoDisponible - stockEnMantenimiento) AS productosDisponibles, SUM(stockNoDisponible) AS productosNoDisponibles, SUM(stockEnMantenimiento) AS productosEnMantenimiento FROM TProducto WHERE eliminadoProducto = FALSE;"
            )
            estadisticas = cursor.fetchall()
            return [dict(estadistica) for estadistica in estadisticas][0]
        except Exception as e:
            Config.showMessageSnackbar(
                f"Error al obtener las estadísticas de productos: {e}", type="error"
            )
            return {}

    def buscarProductoPorID(self, id: int) -> dict:
        try:
            cursor.execute(
                "SELECT * FROM TProducto WHERE idProducto = ? AND eliminadoProducto = FALSE",
                (int(id),),
            )
            producto = cursor.fetchone()
            return dict(producto) if producto else {}
        except Exception as e:
            Config.showMessageSnackbar(
                f"Error al buscar el producto: {e}", type="error"
            )
            return {}

    def actualizarProducto(
        self,
        id,
        nombre,
        color,
        precio,
        stock,
        imagen,
        descripcion,
        categoria,
    ) -> bool:
        try:
            (
                nombre,
                color,
                categoria,
                precio,
                stock,
                imagen,
                descripcion,
            ) = self._validar_datos(
                nombre, color, categoria, precio, stock, imagen, descripcion
            )
            cursor.execute(
                "UPDATE TProducto SET nombreProducto = ?, colorProducto = ?, categoriaProducto = ?, precioProducto = ?, stockProducto = ?, imagenProducto = ?, descripcionProducto = ? WHERE idProducto = ?",
                (nombre, color, categoria, precio, stock, imagen, descripcion, id),
            )
            sql.commit()
            Config.showMessageSnackbar(
                "Producto actualizado exitosamente.", type="success"
            )
            return True
        except (ValueError, psycopg2.Error) as e:
            sql.rollback()
            Config.showMessageSnackbar(
                f"Error al actualizar el producto: {e}", type="error"
            )
            return False

    def eliminarProducto(self, id_producto) -> bool:
        try:
            cursor.execute(
                "UPDATE TProducto SET eliminadoProducto = TRUE WHERE idProducto = ?",
                (id_producto,),
            )
            sql.commit()
            Config.showMessageSnackbar(
                "Producto eliminado exitosamente.", type="success"
            )
            return True
        except Exception as e:
            Config.showMessageSnackbar(
                f"Error al eliminar el producto: {e}", type="error"
            )
            return False
