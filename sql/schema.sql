
-- ======================================
-- ERP SIMULADO
-- CREACION DEL MODELO RELACIONAL
-- ======================================

CREATE TABLE clientes (
    id_cliente SERIAL PRIMARY KEY,
    documento VARCHAR(30) UNIQUE NOT NULL,
    nombre VARCHAR(120) NOT NULL,
    correo VARCHAR(150),
    ciudad VARCHAR(80),
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE productos (
    id_producto SERIAL PRIMARY KEY,
    codigo VARCHAR(30) UNIQUE NOT NULL,
    nombre VARCHAR(120) NOT NULL,
    categoria VARCHAR(80),
    precio DECIMAL(12,2) NOT NULL CHECK (precio >= 0),
    costo DECIMAL(12,2) NOT NULL CHECK (costo >= 0),
    activo BOOLEAN DEFAULT TRUE
);

CREATE TABLE sucursales (
    id_sucursal SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    ciudad VARCHAR(80) NOT NULL
);

CREATE TABLE ventas (
    id_venta SERIAL PRIMARY KEY,
    numero_factura VARCHAR(40) UNIQUE NOT NULL,
    id_cliente INTEGER NOT NULL
        REFERENCES clientes(id_cliente),
    id_sucursal INTEGER NOT NULL
        REFERENCES sucursales(id_sucursal),
    fecha_venta TIMESTAMP NOT NULL,
    estado VARCHAR(30) NOT NULL,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE detalle_ventas (
    id_detalle SERIAL PRIMARY KEY,
    id_venta INTEGER NOT NULL
        REFERENCES ventas(id_venta),
    id_producto INTEGER NOT NULL
        REFERENCES productos(id_producto),
    cantidad INTEGER NOT NULL CHECK (cantidad > 0),
    precio_unitario DECIMAL(12,2) NOT NULL
        CHECK (precio_unitario >= 0)
);

-- Indices para consultas frecuentes

CREATE INDEX idx_ventas_fecha
ON ventas(fecha_venta);

CREATE INDEX idx_ventas_cliente
ON ventas(id_cliente);

CREATE INDEX idx_detalle_producto
ON detalle_ventas(id_producto);
