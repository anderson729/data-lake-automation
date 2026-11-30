
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
GOLD_DIR = BASE_DIR / "data" / "gold"

files = [
    GOLD_DIR / "facts" / "fact_ventas.parquet",
    GOLD_DIR / "facts" / "fact_inventario.parquet",
    GOLD_DIR / "aggregations" / "agg_ventas_diarias.parquet"
]

for file in files:
    print("\n" + "=" * 60)
    print(f"ARCHIVO: {file.name}")

    df = pd.read_parquet(file)

    print("\nPrimeros registros:")
    print(df.head())

    print("\nDimensiones:")
    print(df.shape)

    print("\nTipos de datos:")
    print(df.dtypes)
