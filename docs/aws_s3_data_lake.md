# AWS Data Lake — Amazon S3

## Objetivo

Implementar almacenamiento cloud para las capas Bronze, Silver y Gold del proyecto OPL.

## Servicio utilizado

Amazon S3.

## Región

US East (N. Virginia) — us-east-1.

## Arquitectura de almacenamiento

### Bronze
- Fuente: ERP mediante API REST.
- Formato: JSON.
- Organización: source, entity y fecha de extracción.
- Conservación de datos originales.

### Silver
- Formato: Parquet.
- Contiene datos limpios y estandarizados.
- Organización por entidad.

### Gold
- Formato: Parquet.
- Dimensiones, hechos y agregaciones.
- Preparado para consumo analítico.

## Integración

- AWS CLI para administración.
- IAM para control de acceso.
- Boto3 para conexión desde Python.
- Variables de entorno para configuración.

## Seguridad

- Bucket privado.
- Bloqueo de acceso público habilitado.
- Cifrado predeterminado SSE-S3.
- Permisos IAM limitados al bucket del proyecto.
- Credenciales fuera del repositorio.

## Consideraciones

- Bronze conserva versiones por fecha de extracción.
- Silver y Gold se publican como versiones actuales.
- El procesamiento se ejecuta localmente.
- S3 funciona como almacenamiento central del Data Lake.

## Próximas mejoras

- AWS Glue Data Catalog.
- Consultas con Amazon Athena.
- Procesamiento automatizado.
- Monitoreo y trazabilidad.
