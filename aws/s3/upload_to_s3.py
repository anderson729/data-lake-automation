
import os
import logging
from pathlib import Path

import boto3
from botocore.exceptions import ClientError
from dotenv import load_dotenv


# --------------------------------------------------
# 1. CONFIGURACIÓN
# --------------------------------------------------

load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[2]

BUCKET_NAME = os.getenv("S3_BUCKET_NAME")
AWS_PROFILE = os.getenv("AWS_PROFILE", "opl-dev")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")

if not BUCKET_NAME:
    raise ValueError("Falta S3_BUCKET_NAME en el archivo .env")


# --------------------------------------------------
# 2. LOGGING
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# 3. CONEXIÓN A AWS
# --------------------------------------------------

session = boto3.Session(
    profile_name=AWS_PROFILE,
    region_name=AWS_REGION
)

s3 = session.client("s3")


# --------------------------------------------------
# 4. VALIDAR ACCESO AL BUCKET
# --------------------------------------------------

def validate_bucket():
    try:
        s3.head_bucket(Bucket=BUCKET_NAME)

        logger.info(
            "Conexión exitosa con bucket: %s",
            BUCKET_NAME
        )

    except ClientError:
        logger.exception(
            "No se pudo acceder al bucket %s",
            BUCKET_NAME
        )
        raise


# --------------------------------------------------
# 5. SUBIR ARCHIVOS
# --------------------------------------------------

def upload_directory(local_dir, layer):
    if not local_dir.exists():
        raise FileNotFoundError(
            f"No existe la carpeta: {local_dir}"
        )

    uploaded = 0

    for file_path in local_dir.rglob("*"):

        if not file_path.is_file():
            continue

        # Bronze: subir JSON originales.
        # Silver y Gold: subir Parquet.
        if layer == "bronze" and file_path.suffix != ".json":
            continue

        if layer in ["silver", "gold"] and file_path.suffix != ".parquet":
            continue

        relative_path = file_path.relative_to(local_dir)

        s3_key = (
            f"{layer}/{relative_path.as_posix()}"
        )

        logger.info(
            "Subiendo %s -> s3://%s/%s",
            file_path.name,
            BUCKET_NAME,
            s3_key
        )

        s3.upload_file(
            str(file_path),
            BUCKET_NAME,
            s3_key
        )

        uploaded += 1

    logger.info(
        "Capa %s: %s archivos subidos",
        layer,
        uploaded
    )

    return uploaded


# --------------------------------------------------
# 6. EJECUCIÓN
# --------------------------------------------------

def run():
    logger.info("Iniciando carga del Data Lake a S3")

    validate_bucket()

    bronze_dir = BASE_DIR / "data" / "bronze"
    silver_dir = BASE_DIR / "data" / "silver"
    gold_dir = BASE_DIR / "data" / "gold"

    total = 0

    total += upload_directory(bronze_dir, "bronze")
    total += upload_directory(silver_dir, "silver")
    total += upload_directory(gold_dir, "gold")

    logger.info(
        "Carga finalizada. Total de archivos: %s",
        total
    )


if __name__ == "__main__":
    run()
