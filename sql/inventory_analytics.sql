SELECT
    s.nombre AS sucursal,
    p.nombre AS producto,
    i.stock_actual,
    i.stock_minimo,
    CASE
        WHEN i.stock_actual <= i.stock_minimo
        THEN 'REABASTECER'
        ELSE 'NORMAL'
    END AS estado_stock
FROM inventario i
JOIN sucursales s
    ON i.id_sucursal = s.id_sucursal
JOIN productos p
    ON i.id_producto = p.id_producto
ORDER BY s.nombre, p.nombre;