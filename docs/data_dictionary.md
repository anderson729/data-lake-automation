
# Data Dictionary - OPL ERP

## Fuente: ERP PostgreSQL

Tipo: Base de datos relacional
Sistema: ERP simulado
Protocolo: PostgreSQL / API REST

### Tabla: clientes

| Campo | Tipo | Descripcion |
|---|---|---|
| id_cliente | INTEGER | Identificador |
| documento | VARCHAR | Documento del cliente |
| nombre | VARCHAR | Nombre |
| correo | VARCHAR | Correo |
| ciudad | VARCHAR | Ciudad |
| fecha_registro | TIMESTAMP | Registro |

### Tabla: productos

| Campo | Tipo | Descripcion |
|---|---|---|
| id_producto | INTEGER | Identificador |
| codigo | VARCHAR | Codigo producto |
| nombre | VARCHAR | Nombre |
| categoria | VARCHAR | Categoria |
| precio | DECIMAL | Precio de venta |
| costo | DECIMAL | Costo |
| activo | BOOLEAN | Estado |

### Tabla: ventas

| Campo | Tipo | Descripcion |
|---|---|---|
| id_venta | INTEGER | Identificador |
| numero_factura | VARCHAR | Factura |
| id_cliente | INTEGER | Cliente |
| id_sucursal | INTEGER | Sucursal |
| fecha_venta | TIMESTAMP | Fecha |
| estado | VARCHAR | Estado venta |

### Tabla: detalle_ventas

| Campo | Tipo | Descripcion |
|---|---|---|
| id_detalle | INTEGER | Identificador |
| id_venta | INTEGER | Venta |
| id_producto | INTEGER | Producto |
| cantidad | INTEGER | Cantidad |
| precio_unitario | DECIMAL | Precio |

### Tabla: inventario

| Campo | Tipo | Descripcion |
|---|---|---|
| id_inventario | INTEGER | Identificador |
| id_sucursal | INTEGER | Sucursal |
| id_producto | INTEGER | Producto |
| stock_actual | INTEGER | Stock |
| stock_minimo | INTEGER | Stock minimo |

### Tabla: movimientos_inventario

| Campo | Tipo | Descripcion |
|---|---|---|
| id_movimiento | INTEGER | Identificador |
| id_sucursal | INTEGER | Sucursal |
| id_producto | INTEGER | Producto |
| tipo_movimiento | VARCHAR | Entrada o salida |
| cantidad | INTEGER | Cantidad |
| fecha_movimiento | TIMESTAMP | Fecha |
| referencia | VARCHAR | Referencia |
