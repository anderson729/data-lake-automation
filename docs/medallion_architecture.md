# Arquitectura Medallion — OPL Data Lake

## Objetivo

Implementar un proceso de transformación de datos que permita pasar de información operacional del ERP a datos confiables para análisis y toma de decisiones.

## Arquitectura

### Bronze
- Fuente: API REST del ERP.
- Formatos: JSON y CSV.
- Conserva los datos originales.
- Organiza archivos por fuente, entidad y fecha de extracción.

### Silver
- Formato: Parquet.
- Conversión de tipos de datos.
- Eliminación de registros sin identificador.
- Eliminación de duplicados por clave primaria.
- Validaciones básicas de campos obligatorios.

### Gold
- Dimensiones de clientes, productos y sucursales.
- Hechos de ventas e inventario.
- Agregación diaria de ventas por sucursal.
- Cálculo de ingresos, costos y utilidad bruta.
- Clasificación de inventario según stock mínimo.

## Tecnologías

- Python
- Pandas
- PyArrow
- Parquet
- Pytest

## Limitaciones de la primera versión

- No implementa procesamiento incremental.
- No implementa una zona de registros rechazados.
- No realiza todas las validaciones de integridad referencial.
- Las tablas analíticas todavía no están enriquecidas con todas las dimensiones.

## Próximas mejoras

- Controles avanzados de calidad.
- Modelo dimensional completo.
- Ejecución automatizada.
- Almacenamiento en Amazon S3.
