-- ==============================================
-- SGA Tauro Eventos - Esquema PostgreSQL
-- ==============================================

CREATE TABLE IF NOT EXISTS TCliente (
    idCliente SERIAL PRIMARY KEY,
    cedulaCliente TEXT UNIQUE NOT NULL,
    nombreCliente TEXT NOT NULL,
    telefonoCliente TEXT UNIQUE NOT NULL,
    direccionCliente TEXT NOT NULL,
    fechaRegistro TIMESTAMP NOT NULL,
    eliminadoCliente BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS TProducto (
    idProducto SERIAL PRIMARY KEY,
    nombreProducto TEXT NOT NULL,
    colorProducto TEXT NOT NULL,
    categoriaProducto TEXT NOT NULL CHECK (categoriaProducto IN ('SILLAS','MESAS','MANTELES','TOLDOS')),
    precioProducto NUMERIC(10,2) NOT NULL,
    stockProducto INTEGER NOT NULL,
    stockNoDisponible INTEGER NOT NULL DEFAULT 0,
    stockEnMantenimiento INTEGER NOT NULL DEFAULT 0,
    imagenProducto TEXT,
    descripcionProducto TEXT,
    eliminadoProducto BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS TAlquiler (
    idAlquiler SERIAL PRIMARY KEY,
    idCliente INTEGER NOT NULL REFERENCES TCliente(idCliente),
    costoTotal NUMERIC(10,2) NOT NULL,
    totalProductos INTEGER NOT NULL,
    direccionEntrega TEXT NOT NULL,
    estadoDevolucion BOOLEAN NOT NULL DEFAULT FALSE,
    fechaRegistro TIMESTAMP NOT NULL,
    fechaInicio DATE NOT NULL,
    fechaFin DATE NOT NULL,
    fechaDevolucion TIMESTAMP,
    eliminadoAlquiler BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS TDetalleAlquiler (
    idDetalleAlquiler SERIAL PRIMARY KEY,
    idAlquiler INTEGER NOT NULL REFERENCES TAlquiler(idAlquiler),
    idProducto INTEGER NOT NULL REFERENCES TProducto(idProducto),
    stockUsado INTEGER NOT NULL,
    subtotal NUMERIC(10,2) NOT NULL
);

CREATE TABLE IF NOT EXISTS TUsuario (
    idUsuario SERIAL PRIMARY KEY,
    nombreUsuario TEXT NOT NULL UNIQUE,
    passwordHash TEXT NOT NULL,
    passwordSalt TEXT NOT NULL,
    rolUsuario TEXT NOT NULL CHECK (rolUsuario IN ('ADMIN', 'OPERADOR')),
    activoUsuario BOOLEAN NOT NULL DEFAULT TRUE,
    fechaCreacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
