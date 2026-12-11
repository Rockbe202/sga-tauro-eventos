-- Crear base de datos
PRAGMA foreign_keys = ON;

-- ==============================================
-- Tabla: TCliente
-- ==============================================
CREATE TABLE TCliente (
    idCliente INTEGER PRIMARY KEY AUTOINCREMENT,
    cedulaCliente TEXT UNIQUE NOT NULL,
    nombreCliente TEXT NOT NULL,
    telefonoCliente TEXT NOT NULL UNIQUE NOT NULL,
    direccionCliente TEXT NOT NULL,
    fechaRegistro DATE NOT NULL,
    eliminadoCliente BOOLEAN NOT NULL DEFAULT 0
);

-- ==============================================
-- Tabla: TProducto
-- ==============================================
CREATE TABLE TProducto (
    idProducto INTEGER PRIMARY KEY AUTOINCREMENT,
    nombreProducto TEXT NOT NULL,
    colorProducto TEXT NOT NULL,
    categoriaProducto TEXT NOT NULL CHECK(categoriaProducto IN ('SILLAS','MESAS','MANTELES','TOLDOS')),
    precioProducto DECIMAL NOT NULL,
    stockProducto INTEGER NOT NULL,
    stockNoDisponible INTEGER NOT NULL DEFAULT 0,
    stockEnMantenimiento INTEGER NOT NULL DEFAULT 0,
    imagenProducto TEXT,
    descripcionProducto TEXT,
    eliminadoProducto BOOLEAN NOT NULL DEFAULT 0
);

-- ==============================================
-- Tabla: TAlquiler
-- ==============================================
CREATE TABLE TAlquiler (
    idAlquiler INTEGER PRIMARY KEY AUTOINCREMENT,
    idCliente INTEGER NOT NULL,
    costoTotal DECIMAL NOT NULL,
    totalProductos INTEGER NOT NULL,
    direccionEntrega TEXT NOT NULL,
    estadoDevolucion BOOLEAN NOT NULL DEFAULT 0,
    fechaRegistro DATETIME NOT NULL,
    fechaInicio DATETIME NOT NULL,
    fechaFin DATETIME NOT NULL,
    fechaDevolucion DATETIME,
    eliminadoAlquiler BOOLEAN NOT NULL DEFAULT 0,
    FOREIGN KEY (idCliente) REFERENCES TCliente(idCliente)
);

-- ==============================================
-- Tabla: TDetalleAlquiler
-- ==============================================
CREATE TABLE TDetalleAlquiler (
    idDetalleAlquiler INTEGER PRIMARY KEY AUTOINCREMENT,
    idAlquiler INTEGER NOT NULL,
    idProducto INTEGER NOT NULL,
    stockUsado INTEGER NOT NULL,
    subtotal DECIMAL NOT NULL,
    FOREIGN KEY (idAlquiler) REFERENCES TAlquiler(idAlquiler),
    FOREIGN KEY (idProducto) REFERENCES TProducto(idProducto)
);