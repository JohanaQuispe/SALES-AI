"""
Página 3: Análisis por sucursal y vendedores
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from database.db_manager import execute_query
from components.charts import ventas_por_sucursal_chart, vendedores_bar_chart

st.set_page_config(page_title="Sucursales | Sales AI", page_icon="🏪", layout="wide")

st.markdown("# 🏪 Análisis por Sucursal")
st.markdown("Desempeño por sucursal, región y equipo de ventas.")
st.divider()
 
# ─── Datos de sucursales ──────────────────────────────────────────────────────
df_suc = execute_query("""
    SELECT s.id, s.nombre as sucursal, s.ciudad, s.region, s.gerente,
    COALESCE(vs.total_ventas, 0) as total_ventas,
    COALESCE(vs.ingresos, 0) as ingresos,
    COALESCE(vs.ticket_promedio, 0) as ticket_promedio
    FROM sucursales s
    LEFT JOIN v_ventas_por_sucursal vs ON s.nombre = vs.sucursal
    ORDER BY ingresos DESC
""")

# ─── Ranking de sucursales ────────────────────────────────────────────────────
st.markdown("### 🏆 Ranking de Sucursales")

if not df_suc.empty:
    for i, row in df_suc.iterrows():
        rank = list(df_suc.index).index(i) + 1
        icon = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else "📍"
        alert = "⚠️" if rank == len(df_suc) else ""
        
        with st.container():
            col1, col2, col3, col4, col5 = st.columns([0.5, 2, 1.5, 1.5, 1.5])
            with col1: st.markdown(f"**{icon}**")
            with col2: st.markdown(f"**{row['sucursal']}** {alert}\n\n_{row['ciudad']} · {row['region']}_")
            with col3: st.metric("Ingresos", f"${row['ingresos']:,.0f}")
            with col4: st.metric("Ventas", f"{row['total_ventas']:,}")
            with col5: st.metric("Ticket", f"${row['ticket_promedio']:,.0f}")
        
        if rank < len(df_suc):
            st.markdown("---")

st.markdown("<br>", unsafe_allow_html=True)

# ─── Gráfico comparativo ──────────────────────────────────────────────────────
col_a, col_b = st.columns(2)

with col_a:
    if not df_suc.empty:
        st.plotly_chart(ventas_por_sucursal_chart(df_suc), use_container_width=True)

with col_b:
    # Comparación por región
    df_region = execute_query("""
        SELECT s.region, COUNT(v.id) as total_ventas, COALESCE(SUM(v.total), 0) as ingresos
        FROM sucursales s
        LEFT JOIN ventas v ON s.id = v.sucursal_id AND v.estado='completada'
        GROUP BY s.region
        ORDER BY ingresos DESC
    """)
    if not df_region.empty:
        fig = px.pie(
            df_region, values="ingresos", names="region",
            title="🗺️ Ingresos por Región",
            hole=0.4,
            color_discrete_sequence=["#6366f1", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6"],
        )
        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e5e7eb"), title_font_size=16,
        )
        st.plotly_chart(fig, use_container_width=True)

# ─── Análisis de sucursal específica ─────────────────────────────────────────
st.divider()
st.markdown("### 🔍 Detalle por Sucursal")

sucursales_list = df_suc['sucursal'].tolist() if not df_suc.empty else []
selected_suc = st.selectbox("Selecciona una sucursal", sucursales_list)

if selected_suc:
    suc_id = df_suc[df_suc['sucursal'] == selected_suc]['id'].values[0]
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Vendedores de esta sucursal
        st.markdown(f"**👥 Equipo de Ventas - {selected_suc}**")
        df_vend = execute_query(f"""
            SELECT vr.vendedor, vr.total_ventas, vr.ingresos_generados, vr.ticket_promedio
            FROM v_vendedores_rendimiento vr
            JOIN vendedores v ON vr.vendedor = (v.nombre || ' ' || v.apellido)
            WHERE v.sucursal_id = {suc_id}
            ORDER BY vr.ingresos_generados DESC
        """)
        if not df_vend.empty:
            df_show = df_vend.copy()
            df_show['ingresos_generados'] = df_show['ingresos_generados'].apply(lambda x: f"${x:,.0f}")
            df_show['ticket_promedio'] = df_show['ticket_promedio'].apply(lambda x: f"${x:,.0f}")
            df_show.columns = ['Vendedor', 'Ventas', 'Ingresos', 'Ticket Prom.']
            st.dataframe(df_show, use_container_width=True, hide_index=True)
    
    with col2:
        # Evolución mensual de esta sucursal
        df_suc_mes = execute_query(f"""
            SELECT strftime('%Y-%m', fecha) as periodo, SUM(total) as ingresos
            FROM ventas
            WHERE sucursal_id = {suc_id} AND estado='completada'
            GROUP BY strftime('%Y-%m', fecha)
            ORDER BY periodo DESC
            LIMIT 12
        """)
        if not df_suc_mes.empty:
            df_suc_mes = df_suc_mes.sort_values("periodo")
            fig = px.bar(
                df_suc_mes, x="periodo", y="ingresos",
                title=f"📈 Ingresos Mensuales - {selected_suc}",
                color="ingresos",
                color_continuous_scale=["#1e1b4b", "#6366f1", "#a5b4fc"],
            )
            fig.update_layout(
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#e5e7eb"), coloraxis_showscale=False,
                margin=dict(l=20, r=20, t=50, b=20),
            )
            st.plotly_chart(fig, use_container_width=True)

# ─── Top vendedores global ────────────────────────────────────────────────────
st.divider()
st.markdown("### 🏆 Top 10 Vendedores (Global)")

df_vend_global = execute_query(
    "SELECT vendedor, sucursal, total_ventas, ingresos_generados, ticket_promedio FROM v_vendedores_rendimiento LIMIT 10"
)
if not df_vend_global.empty:
    col_chart, col_tbl = st.columns([1, 1])
    with col_chart:
        st.plotly_chart(vendedores_bar_chart(df_vend_global), use_container_width=True)
    with col_tbl:
        df_show = df_vend_global.copy()
        df_show['ingresos_generados'] = df_show['ingresos_generados'].apply(lambda x: f"${x:,.0f}")
        df_show['ticket_promedio'] = df_show['ticket_promedio'].apply(lambda x: f"${x:,.0f}")
        df_show.columns = ['Vendedor', 'Sucursal', 'Ventas', 'Ingresos', 'Ticket']
        st.dataframe(df_show, use_container_width=True, hide_index=True)
