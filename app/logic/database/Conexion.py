"""Conexión a PostgreSQL.

Expone la misma interfaz que se usaba con sqlite3 (get_conexion / cursor /
execute / fetchall / commit / rollback) para que el resto de la lógica no
cambie. La configuración se lee de variables de entorno (ver docker-compose.yml).
"""
import os
import time
from datetime import date, datetime
from decimal import Decimal

import psycopg2
import psycopg2.extras

# PostgreSQL guarda los identificadores sin comillas en minúsculas
# (nombrecliente). La interfaz espera camelCase (nombreCliente), así que se
# restauran los nombres al devolver las filas.
_NOMBRES = [
    # TCliente
    "idCliente", "cedulaCliente", "nombreCliente", "telefonoCliente",
    "direccionCliente", "fechaRegistro", "eliminadoCliente",
    # TProducto
    "idProducto", "nombreProducto", "colorProducto", "categoriaProducto",
    "precioProducto", "stockProducto", "stockNoDisponible",
    "stockEnMantenimiento", "imagenProducto", "descripcionProducto",
    "eliminadoProducto",
    # TAlquiler
    "idAlquiler", "costoTotal", "totalProductos", "direccionEntrega",
    "estadoDevolucion", "fechaInicio", "fechaFin", "fechaDevolucion",
    "eliminadoAlquiler",
    # TDetalleAlquiler
    "idDetalleAlquiler", "stockUsado", "subtotal",
    # Alias de las consultas de estadísticas
    "totalClientes", "conServiciosActivos", "clientesRecientes",
    "productosDisponibles", "productosNoDisponibles", "productosEnMantenimiento",
]
_MAPA = {n.lower(): n for n in _NOMBRES}


def _convertir(valor):
    """Devuelve los mismos tipos que entregaba sqlite (str / float)."""
    if isinstance(valor, datetime):
        return valor.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(valor, date):
        return valor.strftime("%Y-%m-%d")
    if isinstance(valor, Decimal):
        return float(valor)
    return valor


class _Cursor:
    def __init__(self, conexion):
        self._conn = conexion
        self._cur = conexion.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    def execute(self, consulta, parametros=None):
        # Los placeholders del proyecto son '?' (sqlite); psycopg2 usa '%s'
        consulta = consulta.replace("?", "%s")
        try:
            self._cur.execute(consulta, parametros)
        except Exception:
            # En PostgreSQL un error deja la transacción abortada:
            # se revierte para que la conexión siga usable.
            self._conn.rollback()
            raise
        return self

    def _fila(self, fila):
        if fila is None:
            return None
        return {_MAPA.get(k, k): _convertir(v) for k, v in fila.items()}

    def fetchone(self):
        return self._fila(self._cur.fetchone())

    def fetchall(self):
        return [self._fila(f) for f in self._cur.fetchall()]


class _Conexion:
    def __init__(self, conexion):
        self._conn = conexion

    def cursor(self):
        return _Cursor(self._conn)

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        self._conn.close()


def _conectar(intentos=30, espera=2):
    config = dict(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME", "sga_tauro"),
        user=os.getenv("DB_USER", "sga_user"),
        password=os.getenv("DB_PASSWORD", "sga_pass"),
    )
    ultimo_error = None
    for _ in range(intentos):
        try:
            return psycopg2.connect(**config)
        except psycopg2.OperationalError as e:
            ultimo_error = e
            print("Esperando a PostgreSQL...")
            time.sleep(espera)
    raise ultimo_error


class db:
    _conexion = None

    @staticmethod
    def get_conexion():
        if db._conexion is None:
            db._conexion = _Conexion(_conectar())
        return db._conexion


def cerrar_conexion():
    if db._conexion is not None:
        db._conexion.close()
        db._conexion = None
        print("Conexión cerrada.")
