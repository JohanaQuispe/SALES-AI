"""
Manejador de conexiones a la base de datos.
Soporta SQLite (desarrollo) y SQL Server (producción).
"""
import os
import sqlite3
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

DB_TYPE = os.getenv("DB_TYPE", "sqlite")
SQLITE_PATH = os.getenv("SQLITE_PATH", "data/sales.db")


def get_connection():
    """Retorna una conexión a la base de datos según la configuración."""
    if DB_TYPE == "sqlserver":
        try:
            import pyodbc
            conn_str = (
                f"DRIVER={{ODBC Driver 17 for SQL Server}};"
                f"SERVER={os.getenv('SQL_SERVER_HOST', 'localhost')};"
                f"DATABASE={os.getenv('SQL_SERVER_DB', 'SalesDB')};"
                f"UID={os.getenv('SQL_SERVER_USER', 'sa')};"
                f"PWD={os.getenv('SQL_SERVER_PASS', '')};"
            )
            return pyodbc.connect(conn_str)
        except Exception as e:
            print(f"⚠️ Error conectando a SQL Server: {e}")
            print("Usando SQLite como fallback...")
    
    # SQLite por defecto
    db_path = Path(SQLITE_PATH)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(db_path)


def execute_query(query: str, params=None) -> pd.DataFrame:
    """Ejecuta una consulta SELECT y retorna un DataFrame."""
    conn = get_connection()
    try:
        if params:
            df = pd.read_sql_query(query, conn, params=params)
        else:
            df = pd.read_sql_query(query, conn)
        return df
    finally:
        conn.close()


def execute_command(query: str, params=None):
    """Ejecuta un comando INSERT/UPDATE/DELETE."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        conn.commit()
    finally:
        conn.close()


def get_schema_summary() -> str:
    """Retorna un resumen del esquema de la DB para el chatbot."""
    return """
    Base de datos de ventas con las siguientes tablas:
    
    - sucursales: id, nombre, ciudad, region, gerente, fecha_apertura, activa
    - categorias: id, nombre, descripcion
    - productos: id, nombre, categoria_id, precio_unitario, costo_unitario, stock_actual
    - vendedores: id, nombre, apellido, sucursal_id, email, fecha_ingreso
    - clientes: id, nombre, apellido, email, telefono, ciudad, fecha_registro
    - ventas: id, fecha, sucursal_id, vendedor_id, cliente_id, total, estado
    - detalle_ventas: id, venta_id, producto_id, cantidad, precio_unitario, descuento, subtotal
    
    Vistas disponibles:
    - v_ventas_por_mes: anio, mes, periodo, total_transacciones, ingresos_totales, ticket_promedio
    - v_ventas_por_sucursal: sucursal, ciudad, region, total_ventas, ingresos, ticket_promedio
    - v_productos_top: producto, categoria, unidades_vendidas, ingresos, num_ventas
    - v_vendedores_rendimiento: vendedor, sucursal, total_ventas, ingresos_generados, ticket_promedio
    """


def get_kpis() -> dict:
    """Retorna KPIs principales para el dashboard."""
    conn = get_connection()
    try:
        # Ingresos totales
        total_ingresos = pd.read_sql_query(
            "SELECT COALESCE(SUM(total), 0) as val FROM ventas WHERE estado='completada'", conn
        ).iloc[0]['val']
        
        # Total transacciones
        total_ventas = pd.read_sql_query(
            "SELECT COUNT(*) as val FROM ventas WHERE estado='completada'", conn
        ).iloc[0]['val']
        
        # Ticket promedio
        ticket_promedio = (total_ingresos / total_ventas) if total_ventas > 0 else 0
        
        # Mejor mes
        mejor_mes_df = pd.read_sql_query(
            "SELECT periodo, ingresos_totales FROM v_ventas_por_mes ORDER BY ingresos_totales DESC LIMIT 1", conn
        )
        mejor_mes = mejor_mes_df.iloc[0]['periodo'] if not mejor_mes_df.empty else "N/A"
        mejor_mes_ingresos = mejor_mes_df.iloc[0]['ingresos_totales'] if not mejor_mes_df.empty else 0
        
        # Producto más vendido
        top_producto_df = pd.read_sql_query(
            "SELECT producto, unidades_vendidas FROM v_productos_top LIMIT 1", conn
        )
        top_producto = top_producto_df.iloc[0]['producto'] if not top_producto_df.empty else "N/A"
        
        # Sucursal con menos ventas (necesita atención)
        sucursal_baja_df = pd.read_sql_query(
            "SELECT sucursal, ingresos FROM v_ventas_por_sucursal ORDER BY ingresos ASC LIMIT 1", conn
        )
        sucursal_baja = sucursal_baja_df.iloc[0]['sucursal'] if not sucursal_baja_df.empty else "N/A"
        
        return {
            "total_ingresos": total_ingresos,
            "total_ventas": int(total_ventas),
            "ticket_promedio": ticket_promedio,
            "mejor_mes": mejor_mes,
            "mejor_mes_ingresos": mejor_mes_ingresos,
            "top_producto": top_producto,
            "sucursal_baja": sucursal_baja,
        }
    finally:
        conn.close()
