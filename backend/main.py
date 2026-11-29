from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv
import os
import psycopg

# Cargar variables de entorno desde el archivo .env
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

app = FastAPI(
    title="ERP API",
    description="API para interactuar con el ERP simulado",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "API del ERP simulado funcionando", 
        "version": "1.0.0"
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
def obtener_clientes():
    try:
        with psycopg.connect(DATABASE_URL) as conn:
            rows = conn.execute(
                """
                SELECT id_cliente, documento, nombre, ciudad 
                FROM clientes
                ORDER BY id_cliente
                """             
            ).fetchall()

        return [
            {
                "id_cliente": row[0],
                "documento": row[1],
                "nombre": row[2],
                "ciudad": row[3]
            }
            for row in rows
        ]

    except Exception:
        raise HTTPException(
            status_code=500, 
            detail="Error retrieving clients from the database"
        )


@app.get("/ventas")
def obtener_ventas():
    try:
        with psycopg.connect(DATABASE_URL) as conn:
            rows = conn.execute(
                """
                SELECT v.numero_factura, c.nombre AS cliente, v.fecha_venta, v.estado
                FROM ventas v
                JOIN clientes c 
                    ON v.id_cliente = c.id_cliente
                ORDER BY v.fecha_venta
                """             
            ).fetchall()

        return [
            {
                "numero_factura": row[0],
                "cliente": row[1],
                "fecha_venta": row[2],
                "estado": row[3]
            }
            for row in rows
        ]

    except Exception:
        raise HTTPException(
            status_code=500, 
            detail="Error retrieving sales from the database"
        )
