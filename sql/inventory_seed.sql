
INSERT INTO inventario
(id_sucursal, id_producto, stock_actual, stock_minimo)
VALUES
(1, 1, 120, 20),
(1, 2, 80, 15),
(1, 3, 50, 10),
(1, 4, 100, 20),
(2, 1, 65, 15),
(2, 2, 40, 10),
(2, 3, 90, 15),
(2, 4, 70, 15),
(3, 1, 30, 10),
(3, 2, 55, 10),
(3, 3, 75, 15),
(3, 4, 40, 10);

INSERT INTO movimientos_inventario
(id_sucursal, id_producto, tipo_movimiento,
 cantidad, fecha_movimiento, referencia)
VALUES
(1, 1, 'ENTRADA', 50, '2026-11-01 08:00:00', 'COMP-001'),
(1, 2, 'SALIDA', 10, '2026-11-02 09:00:00', 'VENTA-001'),
(2, 1, 'ENTRADA', 30, '2026-11-03 10:00:00', 'COMP-002'),
(3, 3, 'SALIDA', 5, '2026-11-04 11:00:00', 'VENTA-002');
