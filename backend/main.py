from fastapi import FastAPI, HTTPException, Query
from dotenv import load_dotenv
from datetime import date
import os
import psycopg

# Cargar variables de entorno desde el archivo .env
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

app = FastAPI(
    title="ERP API",
    description="API para interactuar con el ERP simulado",
    version="2.0.0"
)

def get_connection():
    return psycopg.connect(DATABASE_URL)

@app.get("/")
def home():
    return {
        "message": "API del ERP simulado funcionando", 
        "version": "2.0.0"
    }


@app.get("/health")
def health():
    try:
        with psycopg.connect(DATABASE_URL) as conn:
            conn.execute("SELECT 1")
        return {
            "status": "healthy", 
            "database": "connected"
        }

    except Exception:
        raise HTTPException(
            status_code=503, 
            detail="Database connection failed"
        )


@app.get("/clientes")
def obtener_clientes(
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0)
):
    try:
        with get_connection() as conn:
            rows = conn.execute(
                """
                SELECT id_cliente, documento, nombre, correo, ciudad
                FROM clientes
                ORDER BY id_cliente
                LIMIT %s OFFSET %s
                """,
                (limit, offset)
            ).fetchall()

        return [
            {
                "id_cliente": r[0],
                "documento": r[1],
                "nombre": r[2],
                "correo": r[3],
                "ciudad": r[4]
            }
            for r in rows
        ]

    except Exception:
        raise HTTPException(500, "Error retrieving customers")


@app.get("/productos")
def obtener_productos():
    try:
        with get_connection() as conn:
            rows = conn.execute(
                """
                SELECT id_producto, codigo, nombre,
                       categoria, precio, costo, activo
                FROM productos
                ORDER BY id_producto
                """
            ).fetchall()

        return [
            {
                "id_producto": r[0],
                "codigo": r[1],
                "nombre": r[2],
                "categoria": r[3],
                "precio": float(r[4]),
                "costo": float(r[5]),
                "activo": r[6]
            }
            for r in rows
        ]

    except Exception:
        raise HTTPException(500, "Error retrieving products")


@app.get("/ventas")
def obtener_ventas(
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    estado: str | None = None,
    fecha_desde: date | None = None
):
    try:
        query = """
            SELECT
                v.id_venta,
                v.numero_factura,
                c.nombre AS cliente,
                s.nombre AS sucursal,
                v.fecha_venta,
                v.estado
            FROM ventas v
            JOIN clientes c ON v.id_cliente = c.id_cliente
            JOIN sucursales s ON v.id_sucursal = s.id_sucursal
                        WHERE (%s::varchar IS NULL OR v.estado = %s)
                            AND (%s::date IS NULL OR v.fecha_venta >= %s)
            ORDER BY v.fecha_venta, v.id_venta
            LIMIT %s OFFSET %s
        """

        with get_connection() as conn:
            rows = conn.execute(
                query,
                (
                    estado, estado,
                    fecha_desde, fecha_desde,
                    limit, offset
                )
            ).fetchall()

        return [
            {
                "id_venta": r[0],
                "factura": r[1],
                "cliente": r[2],
                "sucursal": r[3],
                "fecha": r[4].isoformat(),
                "estado": r[5]
            }
            for r in rows
        ]

    except Exception:
        raise HTTPException(500, "Error retrieving sales")


@app.get("/sucursales")
def obtener_sucursales():
    try:
        with get_connection() as conn:
            rows = conn.execute(
                """
                SELECT id_sucursal, nombre, ciudad
                FROM sucursales
                ORDER BY id_sucursal
                """
            ).fetchall()

        return [
            {"id_sucursal": r[0], "nombre": r[1], "ciudad": r[2]}
            for r in rows
        ]

    except Exception:
        raise HTTPException(500, "Error retrieving branches")


@app.get("/inventario")
def obtener_inventario(
    sucursal: int | None = None
):
    try:
        with get_connection() as conn:
            rows = conn.execute(
                """
                SELECT
                    i.id_inventario,
                    s.nombre AS sucursal,
                    p.codigo,
                    p.nombre AS producto,
                    i.stock_actual,
                    i.stock_minimo,
                    i.fecha_actualizacion
                FROM inventario i
                JOIN sucursales s
                    ON i.id_sucursal = s.id_sucursal
                JOIN productos p
                    ON i.id_producto = p.id_producto
                WHERE (%s IS NULL OR i.id_sucursal = %s)
                ORDER BY s.nombre, p.nombre
                """,
                (sucursal, sucursal)
            ).fetchall()

        return [
            {
                "id_inventario": r[0],
                "sucursal": r[1],
                "codigo_producto": r[2],
                "producto": r[3],
                "stock_actual": r[4],
                "stock_minimo": r[5],
                "fecha_actualizacion": r[6].isoformat()
            }
            for r in rows
        ]

    except Exception:
        raise HTTPException(500, "Error retrieving inventory")


@app.get("/movimientos")
def obtener_movimientos():
    try:
        with get_connection() as conn:
            rows = conn.execute(
                """
                SELECT
                    m.id_movimiento,
                    s.nombre,
                    p.nombre,
                    m.tipo_movimiento,
                    m.cantidad,
                    m.fecha_movimiento,
                    m.referencia
                FROM movimientos_inventario m
                JOIN sucursales s
                    ON m.id_sucursal = s.id_sucursal
                JOIN productos p
                    ON m.id_producto = p.id_producto
                ORDER BY m.fecha_movimiento
                """
            ).fetchall()

        return [
            {
                "id_movimiento": r[0],
                "sucursal": r[1],
                "producto": r[2],
                "tipo": r[3],
                "cantidad": r[4],
                "fecha": r[5].isoformat(),
                "referencia": r[6]
            }
            for r in rows
        ]

    except Exception:
        raise HTTPException(500, "Error retrieving movements")
