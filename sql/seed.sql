
-- CLIENTES

INSERT INTO clientes
(documento, nombre, correo, ciudad)
VALUES
('1098765432', 'Andres Gomez', 'andres@email.com', 'Bucaramanga'),
('1098765433', 'Maria Rodriguez', 'maria@email.com', 'Floridablanca'),
('1098765434', 'Carlos Perez', 'carlos@email.com', 'Giron'),
('1098765435', 'Laura Martinez', 'laura@email.com', 'Bucaramanga');

-- PRODUCTOS

INSERT INTO productos
(codigo, nombre, categoria, precio, costo)
VALUES
('P001', 'Cafe Premium', 'Bebidas', 18000, 11000),
('P002', 'Chocolate', 'Alimentos', 12000, 7000),
('P003', 'Te Verde', 'Bebidas', 8000, 4500),
('P004', 'Galletas', 'Alimentos', 6000, 3000);

-- SUCURSALES

INSERT INTO sucursales
(nombre, ciudad)
VALUES
('Sucursal Centro', 'Bucaramanga'),
('Sucursal Norte', 'Floridablanca'),
('Sucursal Sur', 'Giron');

-- VENTAS

INSERT INTO ventas
(numero_factura, id_cliente, id_sucursal,
 fecha_venta, estado)
VALUES
('FAC-001', 1, 1, '2026-11-01 10:30:00', 'PAGADA'),
('FAC-002', 2, 2, '2026-11-02 11:00:00', 'PAGADA'),
('FAC-003', 3, 3, '2026-11-03 14:00:00', 'PAGADA'),
('FAC-004', 1, 1, '2026-11-04 16:00:00', 'PENDIENTE'),
('FAC-005', 4, 2, '2026-11-05 09:00:00', 'PAGADA');

-- DETALLE DE VENTAS

INSERT INTO detalle_ventas
(id_venta, id_producto, cantidad, precio_unitario)
VALUES
(1, 1, 2, 18000),
(1, 2, 3, 12000),
(2, 2, 2, 12000),
(3, 3, 4, 8000),
(4, 1, 1, 18000),
(5, 4, 5, 6000);
