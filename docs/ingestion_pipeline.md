# ERP Ingestion Pipeline

## Objetivo
Extraer datos del ERP simulado mediante una API REST.

## Fuente
API desarrollada con FastAPI y PostgreSQL.

## Entidades extraídas
- Clientes
- Productos
- Ventas
- Sucursales
- Inventario
- Movimientos de inventario

## Tecnologías
- Python
- Requests
- Pandas
- JSON
- CSV
- Logging

## Destino
Zona Bronze local.

## Características
- Extracción mediante HTTP.
- Paginación para clientes y ventas.
- Manejo de errores.
- Registro de eventos.
- Conservación de datos originales.
- Organización por fuente, entidad y fecha.