from app.logic.database.Conexion import db
from datetime import datetime
from app.interface.Config import Config
import psycopg2

sql = db.get_conexion()
cursor = sql.cursor()


class Cliente:
    def __init__(self):
        pass

    @staticmethod
    def _validar_datos(cedula, nombre, telefono, direccion):
        datos = tuple(
            str(valor or "").strip()
            for valor in (cedula, nombre, telefono, direccion)
        )
        if any(not valor for valor in datos):
            raise ValueError("Complete todos los campos del cliente.")
        return datos

    def guardarDatosDelCliente(
        self,
        cedula,
        nombre,
        telefono,
        direccion,
    ) -> bool:
        try:
            cedula, nombre, telefono, direccion = self._validar_datos(
                cedula, nombre, telefono, direccion
            )
            fecha_registro = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            cursor.execute(
                "INSERT INTO TCliente (cedulaCliente, nombreCliente, telefonoCliente, direccionCliente, fechaRegistro) VALUES (?, ?, ?, ?, ?)",
                (cedula, nombre, telefono, direccion, fecha_registro),
            )
            sql.commit()
            Config.showMessageSnackbar("Cliente guardado exitosamente.", type="success")
            return True
        except (ValueError, psycopg2.Error) as e:
            sql.rollback()
            Config.showMessageSnackbar(
                f"Error al guardar el cliente: {e}", type="error"
            )
            return False

    def consultarClientes(self) -> list:
        try:
            cursor.execute("SELECT * FROM TCliente WHERE eliminadoCliente = FALSE")
            clientes = cursor.fetchall()
            return [dict(cliente) for cliente in clientes]
        except Exception as e:
            Config.showMessageSnackbar(
                f"Error al consultar los clientes: {e}", type="error"
            )
            return []

    def mostrarEstadisticasClientes(self) -> dict:
        try:
            cursor.execute(
                "SELECT COUNT(*) AS totalClientes, (SELECT COUNT(DISTINCT A.idCliente) FROM TAlquiler AS A INNER JOIN TCliente AS C2 ON C2.idCliente = A.idCliente WHERE C2.eliminadoCliente = FALSE AND A.eliminadoAlquiler = FALSE AND ( A.estadoDevolucion = FALSE OR CURRENT_DATE BETWEEN DATE(A.fechaInicio) AND DATE(A.fechaFin) ) ) AS conServiciosActivos, ( SELECT COUNT(*) FROM TCliente AS C3 WHERE C3.eliminadoCliente = FALSE AND DATE(C3.fechaRegistro) >= CURRENT_DATE - INTERVAL '7 days' ) AS clientesRecientes FROM TCliente AS C WHERE C.eliminadoCliente = FALSE;"
            )
            estadisticas = cursor.fetchall()
            return [dict(estadistica) for estadistica in estadisticas][0]
        except Exception as e:
            Config.showMessageSnackbar(
                f"Error al obtener las estadísticas de clientes: {e}", type="error"
            )
            return {}

    def buscarClientePorID(self, id: int) -> dict:
        try:
            cursor.execute(
                "SELECT * FROM TCliente WHERE idCliente = ? AND eliminadoCliente = FALSE",
                (int(id),),
            )
            cliente = cursor.fetchone()
            return dict(cliente) if cliente else {}
        except Exception as e:
            Config.showMessageSnackbar(f"Error al buscar el cliente: {e}", type="error")
            return {}

    def actualizarCliente(
        self,
        id,
        cedula,
        nombre,
        telefono,
        direccion,
    ) -> bool:
        try:
            cedula, nombre, telefono, direccion = self._validar_datos(
                cedula, nombre, telefono, direccion
            )
            cursor.execute(
                "UPDATE TCliente SET cedulaCliente = ?, nombreCliente = ?, telefonoCliente = ?, direccionCliente = ? WHERE idCliente = ? AND eliminadoCliente = FALSE",
                (cedula, nombre, telefono, direccion, int(id)),
            )
            sql.commit()
            Config.showMessageSnackbar(
                "Cliente actualizado exitosamente.", type="success"
            )
            return True
        except (ValueError, psycopg2.Error) as e:
            sql.rollback()
            Config.showMessageSnackbar(
                f"Error al actualizar el cliente: {e}", type="error"
            )
            return False

    def eliminarCliente(self, id: int) -> bool:
        try:
            cursor.execute(
                "UPDATE TCliente SET eliminadoCliente = TRUE WHERE idCliente = ?",
                (int(id),),
            )
            sql.commit()
            Config.showMessageSnackbar(
                "Cliente eliminado exitosamente.", type="success"
            )
            return True
        except Exception as e:
            Config.showMessageSnackbar(
                f"Error al eliminar el cliente: {e}", type="error"
            )
            return False
