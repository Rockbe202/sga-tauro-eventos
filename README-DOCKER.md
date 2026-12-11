# SGA Tauro Eventos - Docker y PostgreSQL

El proyecto se ejecuta en dos contenedores: la aplicación web (Python/Flet) y
la base de datos PostgreSQL. Docker Compose los conecta y conserva los datos de
PostgreSQL en el volumen `pgdata`.

## Requisitos

- Docker Desktop instalado y en ejecución.
- Abrir PowerShell en la carpeta del proyecto (donde está `docker-compose.yml`).

## Levantar el servidor

En PowerShell, ejecutar:

```powershell
docker compose up --build
```

La primera vez, Docker descarga las imágenes, construye la aplicación y crea
los contenedores. PostgreSQL crea las tablas y carga los datos de ejemplo desde
`db/init/` al inicializar un volumen vacío. Cuando la app esté iniciada, abrir:

**http://localhost:8550**

Deja esa terminal abierta mientras uses el servidor. Para iniciarlo en segundo
plano:

```powershell
docker compose up --build -d
docker compose logs -f app
```

El acceso inicial es `usuario` / `usuario123`. La aplicación crea este
administrador de demostración solamente si todavía no existen usuarios; las
contraseñas se guardan con hash y salt. Al entrar, crea otros usuarios y asigna
los roles **Administrador** u **Operador** desde la opción Usuarios. El
Administrador puede gestionar usuarios y borrar registros; el Operador puede
gestionar clientes, productos y alquileres, consultar reportes y registrar
devoluciones, pero no puede administrar usuarios ni borrar registros.

Para definir otras credenciales iniciales, configura `APP_ADMIN_USER` y
`APP_ADMIN_PASSWORD` antes del primer inicio de sesión. Esto no cambia una
cuenta que ya fue creada.

En Reportes puedes filtrar por fechas o elegir Hoy, Últimos 7 días, Mes actual
o Año actual. Estos períodos usan la fecha en que se registró el alquiler.

## Comprobar y detener

```powershell
docker compose ps
docker compose logs -f app
docker compose down
```

`docker compose down` detiene y elimina los contenedores, pero conserva los
datos de PostgreSQL en `pgdata`. Al volver a ejecutar `docker compose up`, se
reutilizan esos datos y los scripts de `db/init/` no se ejecutan otra vez.
Para reiniciar la app después de cambiar código, ejecutar
`docker compose up --build -d`.

**Atención:** `docker compose down -v` también elimina el volumen y todos los
datos de la base. Úsalo solo si quieres borrar la base y volver a cargar los
datos iniciales.

## Conexión a PostgreSQL

- Desde la app en Docker: host `db`, puerto `5432`.
- Desde la computadora: `localhost`, puerto `5432`.
- Base de datos: `sga_tauro`; usuario: `sga_user`.
- La contraseña predeterminada de desarrollo es `sga_pass`.

Para abrir la consola de PostgreSQL:

```powershell
docker exec -it sga_tauro_db psql -U sga_user -d sga_tauro
```

Las credenciales se pueden cambiar definiendo `DB_NAME`, `DB_USER` y
`DB_PASSWORD` en el entorno antes de ejecutar Compose.
