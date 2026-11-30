
from pathlib import Path
import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]
GOLD_DIR = BASE_DIR / "data" / "gold"


def test_fact_ventas():
    df = pd.read_parquet(
        GOLD_DIR / "facts" / "fact_ventas.parquet"
    )

    assert not df.empty, "No hay ventas en Gold"
    assert df["id_detalle"].is_unique, "Hay detalles duplicados"
    assert (df["cantidad"] > 0).all(), "Hay cantidades no válidas"
    assert (df["precio_unitario"] >= 0).all()
    assert (df["ingreso"] >= 0).all()


def test_fact_inventario():
    df = pd.read_parquet(
        GOLD_DIR / "facts" / "fact_inventario.parquet"
    )

    assert not df.empty, "No hay inventario en Gold"
    assert (df["stock_actual"] >= 0).all()
    assert (df["stock_minimo"] >= 0).all()

    valid_states = {"OK", "REABASTECER"}

    assert set(df["estado_stock"].dropna()).issubset(valid_states)


def test_agg_ventas():
    df = pd.read_parquet(
        GOLD_DIR / "aggregations" / "agg_ventas_diarias.parquet"
    )

    assert not df.empty, "No hay agregaciones de ventas"
    assert (df["ingresos"] >= 0).all()
    assert (df["unidades_vendidas"] > 0).all()
