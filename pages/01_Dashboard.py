"""
Página 1: Dashboard Principal con métricas y KPIs
"""
import streamlit as st
import pandas as pd
from database.db_manager import execute_query, get_kpis
from components.charts import (
    ingresos_por_mes_chart,
    ventas_por_sucursal_chart,
    productos_top_chart,
    categorias_pie_chart,
)

st.set_page_config(page_title="Dashboard | Sales AI", page_icon="📊", layout="wide")

st.markdown("# 📊 Dashboard Principal")
st.markdown("Resumen ejecutivo de métricas clave de ventas.")
st.divider()

# ─── KPIs ────────────────────────────────────────────────────────────────────
with st.spinner("Cargando métricas..."):
    try:
        kpis = get_kpis()
    except Exception as e:
        st.error(f"Error cargando KPIs: {e}")
        st.stop()

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric(
        label="💰 Ingresos Totales",
        value=f"${kpis['total_ingresos']:,.2f}",
        help="Suma total de todas las ventas completadas"
    )
with col2:
    st.metric(
        label="🛒 Total Transacciones",
        value=f"{kpis['total_ventas']:,}",
        help="Número total de ventas registradas"
    )
with col3:
    st.metric(
        label="🎫 Ticket Promedio",
        value=f"${kpis['ticket_promedio']:,.2f}",
        help="Valor promedio por transacción"
    )
with col4:
    st.metric(
        label="📅 Mejor Mes",
        value=kpis['mejor_mes'],
        help=f"Mes con mayores ingresos: ${kpis['mejor_mes_ingresos']:,.2f}"
    )

st.markdown("<br>", unsafe_allow_html=True)

# ─── Gráficos principales ─────────────────────────────────────────────────────
col_left, col_right = st.columns([2, 1])

with col_left:
    df_mes = execute_query(
        "SELECT periodo, ingresos_totales, total_transacciones, ticket_promedio FROM v_ventas_por_mes ORDER BY periodo"
    )
    if not df_mes.empty:
        st.plotly_chart(ingresos_por_mes_chart(df_mes), use_container_width=True)
    else:
        st.info("No hay datos de ventas por mes aún.")

with col_right:
    df_cat = execute_query("""
        SELECT c.nombre as categoria, SUM(dv.subtotal) as ingresos
        FROM detalle_ventas dv
        JOIN productos p ON dv.producto_id = p.id
        JOIN categorias c ON p.categoria_id = c.id
        JOIN ventas v ON dv.venta_id = v.id AND v.estado = 'completada'
        GROUP BY c.nombre
        ORDER BY ingresos DESC
    """)
    if not df_cat.empty:
        st.plotly_chart(categorias_pie_chart(df_cat), use_container_width=True)

# ─── Segunda fila ─────────────────────────────────────────────────────────────
col_a, col_b = st.columns(2)

with col_a:
    df_suc = execute_query("SELECT sucursal, ciudad, region, total_ventas, ingresos, ticket_promedio FROM v_ventas_por_sucursal")
    if not df_suc.empty:
        st.plotly_chart(ventas_por_sucursal_chart(df_suc), use_container_width=True)

with col_b:
    df_prod = execute_query("SELECT producto, categoria, unidades_vendidas, ingresos FROM v_productos_top LIMIT 10")
    if not df_prod.empty:
        st.plotly_chart(productos_top_chart(df_prod, top_n=8), use_container_width=True)

# ─── Tabla de resumen mensual ─────────────────────────────────────────────────
st.divider()
st.markdown("### 📋 Resumen Mensual Detallado")

if not df_mes.empty:
    df_display = df_mes.copy()
    df_display['ingresos_totales'] = df_display['ingresos_totales'].apply(lambda x: f"${x:,.2f}")
    df_display['ticket_promedio']  = df_display['ticket_promedio'].apply(lambda x: f"${x:,.2f}")
    df_display.columns = ['Período', 'Ingresos', 'Transacciones', 'Ticket Promedio']
    st.dataframe(df_display, use_container_width=True, hide_index=True)
