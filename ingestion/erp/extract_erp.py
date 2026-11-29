
import os
import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv


# --------------------------------------------------
# 1. CONFIGURACIÓN
# --------------------------------------------------

load_dotenv()

API_BASE_URL = os.getenv("API_BASE_URL")

if not API_BASE_URL:
    raise ValueError("No se encontró API_BASE_URL en el archivo .env")

BASE_DIR = Path(__file__).resolve().parents[2]
BRONZE_DIR = BASE_DIR / "data" / "bronze"
LOG_DIR = BASE_DIR / "logs"

BRONZE_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. CONFIGURACIÓN DE LOGS
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOG_DIR / "erp_ingestion.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# 3. CONSULTA DE LA API
# --------------------------------------------------

def get_data(endpoint, params=None):
    """Consulta un endpoint y devuelve su respuesta JSON."""

    url = f"{API_BASE_URL.rstrip('/')}/{endpoint.lstrip('/')}"

    try:
        response = requests.get(
            url,
            params=params,
            timeout=30
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.RequestException as error:
        logger.error("Error consultando %s: %s", endpoint, error)
        raise


# --------------------------------------------------
# 4. EXTRACCIÓN CON PAGINACIÓN
# --------------------------------------------------

def extract_paginated(endpoint, page_size=100):
    """Recupera todos los registros de un endpoint paginado."""

    all_records = []
    offset = 0

    while True:
        data = get_data(
            endpoint,
            params={
                "limit": page_size,
                "offset": offset
            }
        )

        if not isinstance(data, list):
            raise ValueError(
                f"Se esperaba una lista JSON en /{endpoint}"
            )

        all_records.extend(data)

        logger.info(
            "%s: recuperados %s registros",
            endpoint,
            len(data)
        )

        if len(data) < page_size:
            break

        offset += page_size

    return all_records


# --------------------------------------------------
# 5. GUARDAR DATOS EN BRONZE
# --------------------------------------------------

def save_data(endpoint, records, extraction_time):
    """Guarda los datos originales en JSON y una copia CSV."""

    if not records:
        logger.warning("No hay registros para guardar: %s", endpoint)
        return

    entity = endpoint.replace("/", "_")

    timestamp = extraction_time.strftime("%Y%m%dT%H%M%SZ")

    output_dir = (
        BRONZE_DIR
        / f"source=erp"
        / f"entity={entity}"
        / f"extraction_date={timestamp[:8]}"
    )

    output_dir.mkdir(parents=True, exist_ok=True)

    # Conservar la respuesta original
    json_path = output_dir / f"{entity}_{timestamp}.json"

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(
            records,
            file,
            ensure_ascii=False,
            indent=2,
            default=str
        )

    # Crear una representación tabular
    dataframe = pd.DataFrame(records)

    csv_path = output_dir / f"{entity}_{timestamp}.csv"
    dataframe.to_csv(
        csv_path,
        index=False,
        encoding="utf-8-sig"
    )

    logger.info(
        "%s: %s registros guardados",
        entity,
        len(dataframe)
    )

    logger.info("JSON: %s", json_path)
    logger.info("CSV: %s", csv_path)


# --------------------------------------------------
# 6. EJECUCIÓN DEL PIPELINE
# --------------------------------------------------

def run_pipeline():

    extraction_time = datetime.now(timezone.utc)

    logger.info("Iniciando ingesta del ERP")

    # Endpoints que utilizan paginación
    paginated_endpoints = [
        "clientes",
        "ventas"
    ]

    # Endpoints que se consultan en una sola petición
    simple_endpoints = [
        "productos",
        "sucursales",
        "inventario",
        "movimientos"
    ]

    for endpoint in paginated_endpoints:
        try:
            records = extract_paginated(endpoint)
            save_data(endpoint, records, extraction_time)
        except Exception:
            logger.exception("Falló la extracción de %s", endpoint)

    for endpoint in simple_endpoints:
        try:
            records = get_data(endpoint)

            if not isinstance(records, list):
                raise ValueError(
                    f"Se esperaba una lista JSON en /{endpoint}"
                )

            save_data(endpoint, records, extraction_time)

        except Exception:
            logger.exception("Falló la extracción de %s", endpoint)

    logger.info("Proceso de ingesta finalizado")


if __name__ == "__main__":
    run_pipeline()
