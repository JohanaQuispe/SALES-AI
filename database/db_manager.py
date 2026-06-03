"""
Manejador de conexiones a la base de datos.
Auto-inicializa la DB si no existe (necesario para Streamlit Cloud).
"""
import os
import sqlite3
import pandas as pd
from pathlib import Path
 
# Streamlit Cloud usa st.secrets; local usa .env
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass
 
DB_TYPE = os.getenv("DB_TYPE", "sqlite")
SQLITE_PATH = os.getenv("SQLITE_PATH", "data/sales.db")
 
 
def _ensure_db_initialized():
    """Crea e inicializa la DB si no existe."""
    db_path = Path(SQLITE_PATH)
    if not db_path.exists():
        db_path.parent.mkdir(parents=True, exist_ok=True)
        import sys
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from database.seed_data import (
            create_database, seed_sucursales, seed_categorias_y_productos,
            seed_vendedores, seed_clientes, seed_ventas
        )
        conn = create_database()
        seed_sucursales(conn)
        seed_categorias_y_productos(conn)
        seed_vendedores(conn)
        seed_clientes(conn)
        seed_ventas(conn)
        conn.close()
 
 
def get_connection():
    """Retorna una conexión SQLite, inicializando la DB si es necesario."""
    _ensure_db_initialized()
    db_path = Path(SQLITE_PATH)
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
    conn = get_connection()
    try:
        total_ingresos = pd.read_sql_query(
            "SELECT COALESCE(SUM(total), 0) as val FROM ventas WHERE estado='completada'", conn
        ).iloc[0]['val']
        total_ventas = pd.read_sql_query(
            "SELECT COUNT(*) as val FROM ventas WHERE estado='completada'", conn
        ).iloc[0]['val']
        ticket_promedio = (total_ingresos / total_ventas) if total_ventas > 0 else 0
        mejor_mes_df = pd.read_sql_query(
            "SELECT periodo, ingresos_totales FROM v_ventas_por_mes ORDER BY ingresos_totales DESC LIMIT 1", conn
        )
        mejor_mes = mejor_mes_df.iloc[0]['periodo'] if not mejor_mes_df.empty else "N/A"
        mejor_mes_ingresos = mejor_mes_df.iloc[0]['ingresos_totales'] if not mejor_mes_df.empty else 0
        top_producto_df = pd.read_sql_query(
            "SELECT producto, unidades_vendidas FROM v_productos_top LIMIT 1", conn
        )
        top_producto = top_producto_df.iloc[0]['producto'] if not top_producto_df.empty else "N/A"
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
