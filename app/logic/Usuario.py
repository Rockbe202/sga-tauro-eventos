import hashlib
import hmac
import os
import secrets

from app.logic.database.Conexion import db


class Usuario:
    ADMIN = "ADMIN"
    OPERADOR = "OPERADOR"
    ROLES = (ADMIN, OPERADOR)
    ITERACIONES = 310000

    @staticmethod
    def _validar_credenciales(nombre, password):
        nombre = (nombre or "").strip()
        if not 3 <= len(nombre) <= 40:
            raise ValueError("El usuario debe tener entre 3 y 40 caracteres.")
        if len(password or "") < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres.")
        return nombre

    @classmethod
    def _hash_password(cls, password, salt):
        return hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt), cls.ITERACIONES
        ).hex()

    def asegurar_esquema(self):
        conn = db.get_conexion()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS TUsuario (
                    idUsuario SERIAL PRIMARY KEY,
                    nombreUsuario TEXT NOT NULL UNIQUE,
                    passwordHash TEXT NOT NULL,
                    passwordSalt TEXT NOT NULL,
                    rolUsuario TEXT NOT NULL
                        CHECK (rolUsuario IN ('ADMIN', 'OPERADOR')),
                    activoUsuario BOOLEAN NOT NULL DEFAULT TRUE,
                    fechaCreacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            cursor.execute("SELECT pg_advisory_xact_lock(85791102)")
            cursor.execute("SELECT COUNT(*) AS cantidad FROM TUsuario")
            if cursor.fetchone()["cantidad"] == 0:
                nombre = os.getenv("APP_ADMIN_USER", "usuario").strip()
                password = os.getenv("APP_ADMIN_PASSWORD", "usuario123")
                nombre = self._validar_credenciales(nombre, password)
                salt = secrets.token_hex(16)
                cursor.execute(
                    """
                    INSERT INTO TUsuario
                        (nombreUsuario, passwordHash, passwordSalt, rolUsuario)
                    VALUES (?, ?, ?, ?)
                    """,
                    (nombre, self._hash_password(password, salt), salt, self.ADMIN),
                )
            conn.commit()
        except Exception:
            conn.rollback()
            raise

    def autenticar(self, nombre, password):
        nombre = (nombre or "").strip()
        if not nombre or not password:
            return None

        conn = db.get_conexion()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT idUsuario AS "idUsuario",
                   nombreUsuario AS "nombreUsuario",
                   rolUsuario AS "rolUsuario",
                   passwordHash AS "passwordHash",
                   passwordSalt AS "passwordSalt"
            FROM TUsuario
            WHERE nombreUsuario = ? AND activoUsuario = TRUE
            """,
            (nombre,),
        )
        usuario = cursor.fetchone()
        if not usuario:
            return None

        hash_ingresado = self._hash_password(password, usuario["passwordSalt"])
        if not hmac.compare_digest(hash_ingresado, usuario["passwordHash"]):
            return None

        return {
            "idUsuario": usuario["idUsuario"],
            "nombreUsuario": usuario["nombreUsuario"],
            "rolUsuario": usuario["rolUsuario"],
        }

    def listar_usuarios(self):
        cursor = db.get_conexion().cursor()
        cursor.execute(
            """
            SELECT idUsuario AS "idUsuario",
                   nombreUsuario AS "nombreUsuario",
                   rolUsuario AS "rolUsuario",
                   activoUsuario AS "activoUsuario",
                   fechaCreacion AS "fechaCreacion"
            FROM TUsuario
            ORDER BY nombreUsuario
            """
        )
        return cursor.fetchall()

    def crear_usuario(self, nombre, password, rol):
        nombre = self._validar_credenciales(nombre, password)
        rol = (rol or "").upper()
        if rol not in self.ROLES:
            raise ValueError("Seleccione un rol válido.")

        salt = secrets.token_hex(16)
        conn = db.get_conexion()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO TUsuario
                    (nombreUsuario, passwordHash, passwordSalt, rolUsuario)
                VALUES (?, ?, ?, ?)
                """,
                (nombre, self._hash_password(password, salt), salt, rol),
            )
            conn.commit()
        except Exception:
            conn.rollback()
            raise

    def actualizar_usuario(
        self, usuario_id, rol, activo, actor_id, nueva_password=None
    ):
        rol = (rol or "").upper()
        if rol not in self.ROLES:
            raise ValueError("Seleccione un rol válido.")
        if nueva_password and len(nueva_password) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres.")
        if int(usuario_id) == int(actor_id) and not activo:
            raise ValueError("No puedes desactivar tu propia cuenta.")

        conn = db.get_conexion()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                SELECT rolUsuario AS "rolUsuario",
                       activoUsuario AS "activoUsuario"
                FROM TUsuario
                WHERE idUsuario = ?
                FOR UPDATE
                """,
                (int(usuario_id),),
            )
            usuario = cursor.fetchone()
            if not usuario:
                raise ValueError("No se encontró el usuario.")
            if int(usuario_id) == int(actor_id) and rol != usuario["rolUsuario"]:
                raise ValueError("No puedes cambiar tu propio rol.")

            pierde_admin = (
                usuario["rolUsuario"] == self.ADMIN
                and usuario["activoUsuario"]
                and (rol != self.ADMIN or not activo)
            )
            if pierde_admin:
                cursor.execute(
                    """
                    SELECT COUNT(*) AS cantidad FROM TUsuario
                    WHERE rolUsuario = 'ADMIN' AND activoUsuario = TRUE
                    """
                )
                if cursor.fetchone()["cantidad"] <= 1:
                    raise ValueError(
                        "Debe quedar al menos un administrador activo."
                    )

            if nueva_password:
                salt = secrets.token_hex(16)
                cursor.execute(
                    """
                    UPDATE TUsuario
                    SET rolUsuario = ?, activoUsuario = ?,
                        passwordHash = ?, passwordSalt = ?
                    WHERE idUsuario = ?
                    """,
                    (
                        rol,
                        bool(activo),
                        self._hash_password(nueva_password, salt),
                        salt,
                        int(usuario_id),
                    ),
                )
            else:
                cursor.execute(
                    """
                    UPDATE TUsuario
                    SET rolUsuario = ?, activoUsuario = ?
                    WHERE idUsuario = ?
                    """,
                    (rol, bool(activo), int(usuario_id)),
                )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
