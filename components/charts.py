"""
Componentes de gráficos para el dashboard.
"""
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

COLORS = {
    "primary":   "#6366f1",
    "secondary": "#8b5cf6",
    "success":   "#10b981",
    "warning":   "#f59e0b",
    "danger":    "#ef4444",
    "palette":   ["#6366f1", "#8b5cf6", "#10b981", "#f59e0b", "#ef4444", "#3b82f6"],
}


def ingresos_por_mes_chart(df: pd.DataFrame) -> go.Figure:
    """Gráfico de línea: ingresos mensuales."""
    fig = px.area(
        df, x="periodo", y="ingresos_totales",
        title="📈 Ingresos Mensuales",
        labels={"periodo": "Período", "ingresos_totales": "Ingresos (MXN)"},
        color_discrete_sequence=[COLORS["primary"]],
    )
    fig.update_traces(fill='tozeroy', line_color=COLORS["primary"])
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=False),
        yaxis=dict(gridcolor="#1f2937"),
        font=dict(color="#e5e7eb"),
        title_font_size=16,
        margin=dict(l=20, r=20, t=50, b=20),
    )
    return fig


def ventas_por_sucursal_chart(df: pd.DataFrame) -> go.Figure:
    """Gráfico de barras horizontales: ventas por sucursal."""
    df_sorted = df.sort_values("ingresos", ascending=True)
    fig = px.bar(
        df_sorted, x="ingresos", y="sucursal", orientation='h',
        title="🏪 Ingresos por Sucursal",
        labels={"ingresos": "Ingresos (MXN)", "sucursal": "Sucursal"},
        color="ingresos",
        color_continuous_scale=["#1e1b4b", "#4f46e5", "#a5b4fc"],
    )
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e5e7eb"),
        title_font_size=16,
        coloraxis_showscale=False,
        margin=dict(l=20, r=20, t=50, b=20),
        yaxis=dict(gridcolor="#1f2937"),
    )
    return fig


def productos_top_chart(df: pd.DataFrame, top_n: int = 10) -> go.Figure:
    """Gráfico de barras: top productos por unidades vendidas."""
    df_top = df.head(top_n).sort_values("unidades_vendidas", ascending=True)
    fig = px.bar(
        df_top, x="unidades_vendidas", y="producto", orientation='h',
        title=f"📦 Top {top_n} Productos Más Vendidos",
        labels={"unidades_vendidas": "Unidades Vendidas", "producto": "Producto"},
        color="ingresos",
        color_continuous_scale=["#064e3b", "#10b981", "#6ee7b7"],
        text="unidades_vendidas",
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e5e7eb"),
        title_font_size=16,
        coloraxis_showscale=False,
        margin=dict(l=20, r=40, t=50, b=20),
        height=max(300, top_n * 35),
    )
    return fig


def categorias_pie_chart(df: pd.DataFrame) -> go.Figure:
    """Gráfico de dona: distribución por categoría."""
    fig = px.pie(
        df, values="ingresos", names="categoria",
        title="🏷️ Ingresos por Categoría",
        hole=0.45,
        color_discrete_sequence=COLORS["palette"],
    )
    fig.update_traces(
        textposition='inside', textinfo='percent+label',
        marker=dict(line=dict(color='#111827', width=2))
    )
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e5e7eb"),
        title_font_size=16,
        showlegend=True,
        legend=dict(bgcolor="rgba(0,0,0,0)"),
        margin=dict(l=20, r=20, t=50, b=20),
    )
    return fig


def ticket_promedio_chart(df: pd.DataFrame) -> go.Figure:
    """Gráfico de línea: ticket promedio mensual."""
    fig = px.line(
        df, x="periodo", y="ticket_promedio",
        title="🎫 Ticket Promedio Mensual",
        labels={"periodo": "Período", "ticket_promedio": "Ticket Promedio (MXN)"},
        markers=True,
        color_discrete_sequence=[COLORS["warning"]],
    )
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=False),
        yaxis=dict(gridcolor="#1f2937"),
        font=dict(color="#e5e7eb"),
        title_font_size=16,
        margin=dict(l=20, r=20, t=50, b=20),
    )
    return fig


def heatmap_ventas_semana(df: pd.DataFrame) -> go.Figure:
    """Heatmap: ventas por día de semana y hora (si hay datos suficientes)."""
    dias = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
    fig = go.Figure(data=go.Heatmap(
        z=df.values if hasattr(df, 'values') else [[0]],
        x=list(range(7)),
        y=list(range(24)),
        colorscale=[[0, "#1e1b4b"], [0.5, "#4f46e5"], [1, "#a5b4fc"]],
        showscale=True,
    ))
    fig.update_layout(
        title="🕐 Distribución de Ventas por Día/Hora",
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e5e7eb"),
        title_font_size=16,
    )
    return fig


def vendedores_bar_chart(df: pd.DataFrame) -> go.Figure:
    """Gráfico de barras: top vendedores."""
    df_top = df.head(10).sort_values("ingresos_generados", ascending=True)
    fig = px.bar(
        df_top, x="ingresos_generados", y="vendedor", orientation='h',
        title="🏆 Top Vendedores por Ingresos",
        labels={"ingresos_generados": "Ingresos (MXN)", "vendedor": "Vendedor"},
        color="total_ventas",
        color_continuous_scale=["#1e3a5f", "#3b82f6", "#93c5fd"],
        text_auto=".2s",
    )
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e5e7eb"),
        title_font_size=16,
        coloraxis_showscale=False,
        margin=dict(l=20, r=40, t=50, b=20),
        height=400,
    )
    return fig
