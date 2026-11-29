SELECT
    v.numero_factura,
    c.nombre AS cliente,
    s.nombre AS sucursal,
    p.nombre AS producto,
    dv.cantidad,
    dv.precio_unitario,
    dv.cantidad * dv.precio_unitario AS total
FROM ventas v
INNER JOIN clientes c
    ON v.id_cliente = c.id_cliente
INNER JOIN sucursales s
    ON v.id_sucursal = s.id_sucursal
INNER JOIN detalle_ventas dv
    ON v.id_venta = dv.id_venta
INNER JOIN productos p
    ON dv.id_producto = p.id_producto
ORDER BY v.fecha_venta;