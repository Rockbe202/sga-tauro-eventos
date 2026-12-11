from app.logic.database.Conexion import db
from datetime import datetime
from decimal import Decimal
import psycopg2
from app.interface.Config import Config


class Alquiler:
    def __init__(self):
        pass

    def registrarAlquiler(
        self,
        cliente_id,
        costo_total,
        total_productos,
        direccionEntrega,
        fecha_inicio,
        fecha_fin,
        productos,
    ):
        if not productos:
            raise ValueError("La lista de productos no puede estar vacía.")

        try:
            fecha_inicio_dt = datetime.strptime(fecha_inicio, "%Y-%m-%d").date()
            fecha_fin_dt = datetime.strptime(fecha_fin, "%Y-%m-%d").date()
        except (TypeError, ValueError):
            raise ValueError("Las fechas del alquiler no son válidas.")
        if fecha_fin_dt < fecha_inicio_dt:
            raise ValueError("La fecha de fin no puede ser anterior a la de inicio.")
        if not (direccionEntrega or "").strip():
            raise ValueError("La dirección de entrega es obligatoria.")

        cantidades = {}
        for producto in productos:
            producto_id = int(producto["idProducto"])
            cantidad = int(producto["cantidad"])
            if cantidad <= 0:
                raise ValueError("La cantidad de cada producto debe ser mayor a cero.")
            cantidades[producto_id] = cantidades.get(producto_id, 0) + cantidad

        conn = db.get_conexion()
        cur = conn.cursor()
        try:
            cur.execute(
                "SELECT idCliente FROM TCliente WHERE idCliente = ? AND eliminadoCliente = FALSE",
                (int(cliente_id),),
            )
            if not cur.fetchone():
                raise ValueError("El cliente no existe o está inactivo.")

            cur.execute(
                "INSERT INTO TAlquiler (idCliente, costoTotal, totalProductos, direccionEntrega, fechaInicio, fechaFin, fechaRegistro) VALUES (?, ?, ?, ?, ?, ?, ?) RETURNING idAlquiler",
                (
                    int(cliente_id),
                    0,
                    0,
                    (direccionEntrega or "").strip(),
                    fecha_inicio_dt,
                    fecha_fin_dt,
                    datetime.now(),
                ),
            )
            alquiler_id = cur.fetchone()["idAlquiler"]
            total_calculado = Decimal("0")
            unidades = 0

            for producto_id, cantidad in cantidades.items():
                cur.execute(
                    """
                    SELECT precioProducto, stockProducto, stockNoDisponible,
                           stockEnMantenimiento
                    FROM TProducto
                    WHERE idProducto = ? AND eliminadoProducto = FALSE
                    FOR UPDATE
                    """,
                    (producto_id,),
                )
                producto = cur.fetchone()
                if not producto:
                    raise ValueError(f"El producto {producto_id} no existe o está inactivo.")

                disponible = (
                    producto["stockProducto"]
                    - producto["stockNoDisponible"]
                    - producto["stockEnMantenimiento"]
                )
                if cantidad > disponible:
                    raise ValueError(
                        f"Stock insuficiente para el producto {producto_id}. "
                        f"Disponible: {max(disponible, 0)}."
                    )

                subtotal = Decimal(str(producto["precioProducto"])) * cantidad
                cur.execute(
                    "INSERT INTO TDetalleAlquiler (idAlquiler, idProducto, stockUsado, subtotal) VALUES (?, ?, ?, ?)",
                    (
                        alquiler_id,
                        producto_id,
                        cantidad,
                        subtotal,
                    ),
                )
                cur.execute(
                    "UPDATE TProducto SET stockProducto = stockProducto - ? WHERE idProducto = ?",
                    (cantidad, producto_id),
                )
                total_calculado += subtotal
                unidades += cantidad

            cur.execute(
                "UPDATE TAlquiler SET costoTotal = ?, totalProductos = ? WHERE idAlquiler = ?",
                (total_calculado, unidades, alquiler_id),
            )

            conn.commit()
            return True
        except (ValueError, KeyError, TypeError, psycopg2.Error) as e:
            conn.rollback()
            Config.showMessageSnackbar(f"Error: {e}", type="error")
            return False

    def consultarAlquileres(self) -> list:
        sql = db.get_conexion()
        cursor = sql.cursor()
        try:
            cursor.execute(
                """
                SELECT A.idAlquiler, C.nombreCliente, A.fechaInicio, A.fechaFin,
                       A.estadoDevolucion,
                       CASE
                           WHEN A.estadoDevolucion = TRUE THEN 'Devuelto'
                           WHEN CURRENT_DATE < A.fechaInicio THEN 'Programado'
                           WHEN CURRENT_DATE > A.fechaFin THEN 'Vencido'
                           ELSE 'En curso'
                       END AS estado
                FROM TAlquiler AS A
                INNER JOIN TCliente AS C ON A.idCliente = C.idCliente
                WHERE A.eliminadoAlquiler = FALSE
                ORDER BY A.fechaRegistro DESC
                """
            )
            alquileres = cursor.fetchall()
            return [dict(alquiler) for alquiler in alquileres]
        except Exception as e:
            print(f"Error al consultar los alquileres: {e}")
            return []

    def mostrarEstadisticasAlquileres(self) -> dict:
        sql = db.get_conexion()
        cursor = sql.cursor()
        try:
            cursor.execute(
                """
                SELECT
                    COUNT(*) FILTER (
                        WHERE estadoDevolucion = FALSE
                          AND CURRENT_DATE BETWEEN fechaInicio AND fechaFin
                    ) AS activos,
                    COUNT(*) FILTER (WHERE estadoDevolucion = TRUE) AS finalizados,
                    COUNT(*) FILTER (
                        WHERE estadoDevolucion = FALSE AND CURRENT_DATE > fechaFin
                    ) AS vencidos,
                    COUNT(*) FILTER (
                        WHERE estadoDevolucion = FALSE AND CURRENT_DATE < fechaInicio
                    ) AS programados
                FROM TAlquiler
                WHERE eliminadoAlquiler = FALSE
                """
            )
            estadisticas = cursor.fetchall()
            return [dict(estadistica) for estadistica in estadisticas][0]
        except Exception as e:
            Config.showMessageSnackbar(
                f"Error al obtener las estadísticas de alquileres: {e}", type="error"
            )
            return {}

    def buscarAlquilerPorID(self, id: int) -> dict:
        sql = db.get_conexion()
        cursor = sql.cursor()
        try:
            cursor.execute(
                "SELECT * FROM TAlquiler WHERE idAlquiler = ? AND eliminadoAlquiler = FALSE",
                (int(id),),
            )
            alquiler = cursor.fetchone()
            return dict(alquiler) if alquiler else {}
        except Exception as e:
            Config.showMessageSnackbar(
                f"Error al buscar el alquiler: {e}", type="error"
            )
            return {}

    def buscarDetalleAlquilerPorID(self, id: int) -> list:
        sql = db.get_conexion()
        cursor = sql.cursor()
        try:
            cursor.execute(
                "SELECT * FROM TDetalleAlquiler WHERE idAlquiler = ?",
                (int(id),),
            )
            detalles = cursor.fetchall()
            return [dict(detalle) for detalle in detalles]
        except Exception as e:
            Config.showMessageSnackbar(
                f"Error al buscar el detalle del alquiler: {e}", type="error"
            )
            return []

    def marcarComoDevuelto(self, id: int) -> bool:
        conn = db.get_conexion()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                SELECT estadoDevolucion AS "estadoDevolucion"
                FROM TAlquiler
                WHERE idAlquiler = ? AND eliminadoAlquiler = FALSE
                FOR UPDATE
                """,
                (int(id),),
            )
            alquiler = cursor.fetchone()
            if not alquiler:
                raise ValueError("No se encontró el alquiler activo.")
            if alquiler["estadoDevolucion"]:
                raise ValueError("Este alquiler ya fue devuelto.")

            cursor.execute(
                "SELECT idProducto, stockUsado FROM TDetalleAlquiler WHERE idAlquiler = ?",
                (int(id),),
            )
            for detalle in cursor.fetchall():
                cursor.execute(
                    "UPDATE TProducto SET stockProducto = stockProducto + ? WHERE idProducto = ?",
                    (detalle["stockUsado"], detalle["idProducto"]),
                )

            cursor.execute(
                """
                UPDATE TAlquiler
                SET estadoDevolucion = TRUE, fechaDevolucion = CURRENT_TIMESTAMP
                WHERE idAlquiler = ? AND eliminadoAlquiler = FALSE
                """,
                (int(id),),
            )
            conn.commit()
            Config.showMessageSnackbar(
                "Alquiler marcado como devuelto.", type="success"
            )
            return True
        except (ValueError, psycopg2.Error) as e:
            conn.rollback()
            Config.showMessageSnackbar(
                f"Error al marcar el alquiler como devuelto: {e}", type="error"
            )
            return False

    def eliminarAlquiler(self, id: int) -> bool:
        conn = db.get_conexion()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                SELECT estadoDevolucion AS "estadoDevolucion"
                FROM TAlquiler
                WHERE idAlquiler = ? AND eliminadoAlquiler = FALSE
                FOR UPDATE
                """,
                (int(id),),
            )
            alquiler = cursor.fetchone()
            if not alquiler:
                raise ValueError("No se encontró el alquiler.")

            if not alquiler["estadoDevolucion"]:
                cursor.execute(
                    "SELECT idProducto, stockUsado FROM TDetalleAlquiler WHERE idAlquiler = ?",
                    (int(id),),
                )
                for detalle in cursor.fetchall():
                    cursor.execute(
                        "UPDATE TProducto SET stockProducto = stockProducto + ? WHERE idProducto = ?",
                        (detalle["stockUsado"], detalle["idProducto"]),
                    )

            cursor.execute(
                "UPDATE TAlquiler SET eliminadoAlquiler = TRUE WHERE idAlquiler = ? AND eliminadoAlquiler = FALSE",
                (int(id),),
            )
            conn.commit()
            Config.showMessageSnackbar(
                "Alquiler eliminado exitosamente.", type="success"
            )
            return True
        except (ValueError, psycopg2.Error) as e:
            conn.rollback()
            Config.showMessageSnackbar(
                f"Error al eliminar el alquiler: {e}", type="error"
            )
            return False
