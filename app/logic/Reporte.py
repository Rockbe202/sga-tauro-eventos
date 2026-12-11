from app.logic.database.Conexion import db
from datetime import datetime
from app.interface.Config import Config


class Reporte:
    def __init__(self):
        pass

    def obtener_reportes_alquiler(self, fecha_inicio=None, fecha_fin=None):
        try:
            conn = db.get_conexion()
            cur = conn.cursor()

            query = "SELECT A.idAlquiler AS \"ID\", C.nombreCliente AS \"Cliente\", A.fechaRegistro AS \"Registro\", A.fechaInicio AS \"Inicio\", A.fechaFin AS \"Fin\", A.totalProductos AS \"Total Productos\", A.costoTotal AS \"Total Costo\" FROM TAlquiler AS A INNER JOIN TCliente AS C ON C.idCliente = A.idCliente WHERE A.eliminadoAlquiler = FALSE AND A.fechaRegistro::date BETWEEN ?::date AND ?::date ORDER BY A.fechaRegistro ASC;"

            cur.execute(query, (fecha_inicio, fecha_fin))
            reportes = cur.fetchall()

            return [dict(reporte) for reporte in reportes]
        
        except Exception as e:
            Config.showMessageSnackbar(f"Error al obtener reportes: {str(e)}", "error")
            return []
