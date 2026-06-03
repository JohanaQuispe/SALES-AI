"""
Página 2: Análisis detallado de ventas
"""
import streamlit as st
import pandas as pd
from database.db_manager import execute_query
from components.charts import productos_top_chart, ticket_promedio_chart

st.set_page_config(page_title="Ventas | Sales AI", page_icon="💰", layout="wide")

st.markdown("# 💰 Análisis de Ventas")
st.markdown("Explora tendencias de ventas por período, producto y categoría.")
st.divider()

# ─── Filtros ─────────────────────────────────────────────────────────────────
col_f1, col_f2, col_f3 = st.columns(3)

# Obtener años disponibles
years_df = execute_query("SELECT DISTINCT anio FROM v_ventas_por_mes ORDER BY anio DESC")
years = years_df['anio'].tolist() if not years_df.empty else ["2024"]

with col_f1:
    selected_year = st.selectbox("📅 Año", years, index=0)

with col_f2:
    categorias_df = execute_query("SELECT nombre FROM categorias ORDER BY nombre")
    cats = ["Todas"] + categorias_df['nombre'].tolist()
    selected_cat = st.selectbox("🏷️ Categoría", cats)

with col_f3:
    top_n = st.slider("📦 Top N productos", 5, 20, 10)

st.markdown("<br>", unsafe_allow_html=True)

# ─── KPIs del año seleccionado ────────────────────────────────────────────────
year_kpis = execute_query(f"""
    SELECT 
        SUM(ingresos_totales) as ingresos,
        SUM(total_transacciones) as transacciones,
        AVG(ticket_promedio) as ticket,
        MAX(ingresos_totales) as mejor_mes_val
    FROM v_ventas_por_mes
    WHERE anio = '{selected_year}'
""")

if not year_kpis.empty and year_kpis.iloc[0]['ingresos']:
    row = year_kpis.iloc[0]
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.metric(f"💰 Ingresos {selected_year}", f"${row['ingresos']:,.0f}")
    with c2: st.metric("🛒 Transacciones", f"{row['transacciones']:,.0f}")
    with c3: st.metric("🎫 Ticket Promedio", f"${row['ticket']:,.0f}")
    with c4: st.metric("📈 Mejor Mes", f"${row['mejor_mes_val']:,.0f}")

# ─── Evolución mensual del año ────────────────────────────────────────────────
df_year = execute_query(f"""
    SELECT periodo, ingresos_totales, total_transacciones, ticket_promedio
    FROM v_ventas_por_mes
    WHERE anio = '{selected_year}'
    ORDER BY periodo
""")

if not df_year.empty:
    col_a, col_b = st.columns(2)
    with col_a:
        st.plotly_chart(ticket_promedio_chart(df_year), use_container_width=True)
    with col_b:
        import plotly.express as px
        fig = px.bar(
            df_year, x="periodo", y="total_transacciones",
            title=f"🛒 Transacciones Mensuales {selected_year}",
            color="total_transacciones",
            color_continuous_scale=["#1e1b4b", "#6366f1", "#a5b4fc"],
        )
        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e5e7eb"), coloraxis_showscale=False,
            margin=dict(l=20, r=20, t=50, b=20),
        )
        st.plotly_chart(fig, use_container_width=True)

st.divider()

# ─── Productos más vendidos ───────────────────────────────────────────────────
st.markdown("### 📦 Análisis de Productos")

if selected_cat == "Todas":
    df_prod = execute_query(f"""
        SELECT p.nombre as producto, c.nombre as categoria, 
            SUM(dv.cantidad) as unidades_vendidas,
            SUM(dv.subtotal) as ingresos,
            COUNT(DISTINCT dv.venta_id) as num_ventas
        FROM detalle_ventas dv
        JOIN productos p ON dv.producto_id = p.id
        JOIN categorias c ON p.categoria_id = c.id
        JOIN ventas v ON dv.venta_id = v.id AND v.estado='completada'
        WHERE strftime('%Y', v.fecha) = '{selected_year}'
        GROUP BY p.id, p.nombre, c.nombre
        ORDER BY unidades_vendidas DESC
        LIMIT {top_n}
    """)
else:
    df_prod = execute_query(f"""
        SELECT p.nombre as producto, c.nombre as categoria,
            SUM(dv.cantidad) as unidades_vendidas,
            SUM(dv.subtotal) as ingresos,
            COUNT(DISTINCT dv.venta_id) as num_ventas
        FROM detalle_ventas dv
        JOIN productos p ON dv.producto_id = p.id
        JOIN categorias c ON p.categoria_id = c.id AND c.nombre = '{selected_cat}'
        JOIN ventas v ON dv.venta_id = v.id AND v.estado='completada'
        WHERE strftime('%Y', v.fecha) = '{selected_year}'
        GROUP BY p.id, p.nombre, c.nombre
        ORDER BY unidades_vendidas DESC
        LIMIT {top_n}
    """)

col_chart, col_table = st.columns([1, 1])

with col_chart:
    if not df_prod.empty:
        st.plotly_chart(productos_top_chart(df_prod, top_n=top_n), use_container_width=True)
    else:
        st.info("No hay datos para los filtros seleccionados.")

with col_table:
    if not df_prod.empty:
        st.markdown(f"**Top {top_n} productos - {selected_year}**")
        df_table = df_prod.copy()
        df_table['ingresos'] = df_table['ingresos'].apply(lambda x: f"${x:,.2f}")
        df_table['unidades_vendidas'] = df_table['unidades_vendidas'].apply(lambda x: f"{int(x):,}")
        df_table.columns = ['Producto', 'Categoría', 'Unidades', 'Ingresos', 'N° Ventas']
        st.dataframe(df_table, use_container_width=True, hide_index=True, height=350)
