
-- Inventario actual por sucursal y producto

CREATE TABLE inventario (
    id_inventario SERIAL PRIMARY KEY,
    id_sucursal INTEGER NOT NULL
        REFERENCES sucursales(id_sucursal),
    id_producto INTEGER NOT NULL
        REFERENCES productos(id_producto),
    stock_actual INTEGER NOT NULL DEFAULT 0
        CHECK (stock_actual >= 0),
    stock_minimo INTEGER NOT NULL DEFAULT 10
        CHECK (stock_minimo >= 0),
    fecha_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT uq_inventario_sucursal_producto
        UNIQUE (id_sucursal, id_producto)
);

-- Historial de movimientos de inventario

CREATE TABLE movimientos_inventario (
    id_movimiento SERIAL PRIMARY KEY,
    id_sucursal INTEGER NOT NULL
        REFERENCES sucursales(id_sucursal),
    id_producto INTEGER NOT NULL
        REFERENCES productos(id_producto),
    tipo_movimiento VARCHAR(20) NOT NULL
        CHECK (tipo_movimiento IN ('ENTRADA', 'SALIDA')),
    cantidad INTEGER NOT NULL CHECK (cantidad > 0),
    fecha_movimiento TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    referencia VARCHAR(100),
    observacion TEXT
);

CREATE INDEX idx_movimientos_fecha
ON movimientos_inventario(fecha_movimiento);

CREATE INDEX idx_movimientos_producto
ON movimientos_inventario(id_producto);
