
import json
import logging
from pathlib import Path

import pandas as pd


# --------------------------------------------------
# 1. CONFIGURACIÓN
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]

BRONZE_DIR = BASE_DIR / "data" / "bronze" / "source=erp"
SILVER_DIR = BASE_DIR / "data" / "silver" / "source=erp"

GOLD_DIR = BASE_DIR / "data" / "gold"

for folder in [
    SILVER_DIR,
    GOLD_DIR / "dimensions",
    GOLD_DIR / "facts",
    GOLD_DIR / "aggregations"
]:
    folder.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# 2. CARGAR EL ÚLTIMO JSON DE BRONZE
# --------------------------------------------------

def load_latest_bronze(entity):
    entity_dir = BRONZE_DIR / f"entity={entity}"

    files = list(entity_dir.glob("**/*.json"))

    if not files:
        raise FileNotFoundError(
            f"No se encontraron archivos JSON para {entity}"
        )

    latest_file = max(files, key=lambda f: f.stat().st_mtime)

    logger.info("Leyendo %s", latest_file)

    with open(latest_file, "r", encoding="utf-8") as file:
        records = json.load(file)

    return pd.DataFrame(records)


# --------------------------------------------------
# 3. LIMPIEZA Y VALIDACIÓN
# --------------------------------------------------

def clean_entity(df, entity, primary_key, required_columns):
    logger.info("Procesando entidad: %s", entity)

    # Comprobar campos necesarios
    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"{entity}: faltan columnas {missing_columns}. "
            f"Columnas recibidas: {list(df.columns)}"
        )

    initial_count = len(df)

    # Eliminar registros sin clave primaria
    df = df.dropna(subset=[primary_key]).copy()

    # Eliminar duplicados
    df = df.drop_duplicates(
        subset=[primary_key],
        keep="last"
    )

    logger.info(
        "%s: %s registros iniciales, %s después de limpieza",
        entity,
        initial_count,
        len(df)
    )

    return df


# --------------------------------------------------
# 4. GUARDAR ENTIDADES SILVER
# --------------------------------------------------

def save_silver(df, entity):
    output_dir = SILVER_DIR / f"entity={entity}"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / f"{entity}.parquet"

    df.to_parquet(output_path, index=False)

    logger.info("Silver guardado: %s", output_path)


# --------------------------------------------------
# 5. PROCESAR DIMENSIONES
# --------------------------------------------------

def transform_dimensions():
    specifications = {
        "clientes": {
            "key": "id_cliente",
            "required": ["id_cliente", "nombre"]
        },
        "productos": {
            "key": "id_producto",
            "required": ["id_producto", "nombre"]
        },
        "sucursales": {
            "key": "id_sucursal",
            "required": ["id_sucursal", "nombre"]
        }
    }

    dimensions = {}

    for entity, config in specifications.items():
        df = load_latest_bronze(entity)

        df = clean_entity(
            df,
            entity,
            config["key"],
            config["required"]
        )

        if entity == "clientes" and "fecha_registro" in df.columns:
            df["fecha_registro"] = pd.to_datetime(
                df["fecha_registro"],
                errors="coerce"
            )

        if entity == "productos":
            for column in ["precio", "costo"]:
                if column in df.columns:
                    df[column] = pd.to_numeric(
                        df[column],
                        errors="coerce"
                    )

        dimensions[entity] = df

        save_silver(df, entity)

        df.to_parquet(
            GOLD_DIR / "dimensions" / f"dim_{entity}.parquet",
            index=False
        )

    return dimensions


# --------------------------------------------------
# 6. PROCESAR OTRAS ENTIDADES SILVER
# --------------------------------------------------

def transform_operational_entities():
    specifications = {
        "ventas": ("id_venta", ["id_venta", "fecha_venta"]),
        "detalle-ventas": (
            "id_detalle",
            ["id_detalle", "id_venta", "id_producto", "cantidad"]
        ),
        "inventario": (
            "id_inventario",
            ["id_inventario", "stock_actual", "stock_minimo"]
        ),
        "movimientos": (
            "id_movimiento",
            ["id_movimiento", "cantidad"]
        )
    }

    entities = {}

    for entity, (key, required) in specifications.items():
        df = load_latest_bronze(entity)

        if entity == "ventas":
            df = df.rename(columns={
                "factura": "numero_factura",
                "fecha": "fecha_venta"
            })

        df = clean_entity(df, entity, key, required)

        entities[entity] = df

        save_silver(df, entity)

    return entities


# --------------------------------------------------
# 7. CONSTRUIR HECHOS Y AGREGACIONES
# --------------------------------------------------

def build_gold(dimensions, entities):
    details = entities["detalle-ventas"].copy()

    # Convertir campos numéricos
    for column in ["cantidad", "precio_unitario", "costo"]:
        details[column] = pd.to_numeric(
            details[column],
            errors="coerce"
        )

    details["fecha_venta"] = pd.to_datetime(
        details["fecha_venta"],
        errors="coerce"
    )

    # Solo considerar ventas pagadas
    details = details[
        details["estado"].astype(str).str.upper() == "PAGADA"
    ].copy()

    # Validar campos esenciales
    details = details.dropna(
        subset=[
            "fecha_venta",
            "cantidad",
            "precio_unitario",
            "costo"
        ]
    )

    # Métricas
    details["ingreso"] = (
        details["cantidad"] * details["precio_unitario"]
    )

    details["costo_total"] = (
        details["cantidad"] * details["costo"]
    )

    details["utilidad_bruta"] = (
        details["ingreso"] - details["costo_total"]
    )

    # Guardar tabla de hechos
    fact_ventas = details.copy()

    fact_ventas.to_parquet(
        GOLD_DIR / "facts" / "fact_ventas.parquet",
        index=False
    )

    # Agregación diaria por sucursal
    agg_ventas = (
        fact_ventas
        .assign(fecha=fact_ventas["fecha_venta"].dt.date)
        .groupby(
            ["fecha", "id_sucursal"],
            as_index=False
        )
        .agg(
            total_ventas=("id_venta", "nunique"),
            unidades_vendidas=("cantidad", "sum"),
            ingresos=("ingreso", "sum"),
            costos=("costo_total", "sum"),
            utilidad_bruta=("utilidad_bruta", "sum")
        )
    )

    agg_ventas.to_parquet(
        GOLD_DIR / "aggregations" / "agg_ventas_diarias.parquet",
        index=False
    )

    # Hechos de inventario
    inventario = entities["inventario"].copy()

    inventario["stock_actual"] = pd.to_numeric(
        inventario["stock_actual"],
        errors="coerce"
    )

    inventario["stock_minimo"] = pd.to_numeric(
        inventario["stock_minimo"],
        errors="coerce"
    )

    inventario["estado_stock"] = (
        inventario["stock_actual"] <= inventario["stock_minimo"]
    ).map({
        True: "REABASTECER",
        False: "OK"
    })

    inventario.to_parquet(
        GOLD_DIR / "facts" / "fact_inventario.parquet",
        index=False
    )

    logger.info("Tablas Gold generadas correctamente")


# --------------------------------------------------
# 8. EJECUTAR TRANSFORMACIONES
# --------------------------------------------------

def run():
    logger.info("Iniciando transformación Bronze -> Silver -> Gold")

    dimensions = transform_dimensions()
    entities = transform_operational_entities()

    build_gold(dimensions, entities)

    logger.info("Transformación finalizada")


if __name__ == "__main__":
    run()
