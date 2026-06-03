"""
Sales AI Dashboard - Punto de entrada principal
Ejecutar: streamlit run app.py
"""
import streamlit as st
from pathlib import Path

# ─── Configuración de la página ──────────────────────────────────────────────
st.set_page_config(
    page_title="AI Retail Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── CSS Global ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Space+Mono&display=swap');

    /* Fondo oscuro elegante */
    .stApp {
        background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
        font-family: 'Inter', sans-serif;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: rgba(15, 12, 41, 0.95) !important;
        border-right: 1px solid rgba(99, 102, 241, 0.2);
    }

    /* Métricas */
    div[data-testid="metric-container"] {
        background: rgba(99, 102, 241, 0.08);
        border: 1px solid rgba(99, 102, 241, 0.25);
        border-radius: 12px;
        padding: 20px;
        backdrop-filter: blur(10px);
    }
    div[data-testid="metric-container"]:hover {
        border-color: rgba(99, 102, 241, 0.6);
        background: rgba(99, 102, 241, 0.12);
        transition: all 0.3s ease;
    }

    /* Encabezados */
    h1, h2, h3 { color: #e5e7eb !important; }
    h1 { font-size: 2rem !important; font-weight: 700 !important; }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(99, 102, 241, 0.05);
        border-radius: 10px;
        padding: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        color: #9ca3af !important;
        font-weight: 500;
    }
    .stTabs [aria-selected="true"] {
        background: rgba(99, 102, 241, 0.3) !important;
        color: #e5e7eb !important;
    }

    /* Inputs y select */
    .stSelectbox > div, .stTextInput > div {
        background: rgba(255,255,255,0.05) !important;
        border-color: rgba(99, 102, 241, 0.3) !important;
        border-radius: 8px !important;
        color: #e5e7eb !important;
    }

    /* Botones */
    .stButton > button {
        background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        padding: 10px 24px !important;
        transition: all 0.2s ease !important;
    }
    .stButton > button:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 8px 25px rgba(99, 102, 241, 0.4) !important;
    }

    /* Chat */
    .stChatMessage {
        background: rgba(99, 102, 241, 0.07) !important;
        border: 1px solid rgba(99, 102, 241, 0.15) !important;
        border-radius: 12px !important;
    }

    /* Tablas */
    .dataframe {
        background: transparent !important;
        color: #e5e7eb !important;
    }

    /* Scrollbar */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: rgba(99, 102, 241, 0.5); border-radius: 3px; }
</style>
""", unsafe_allow_html=True)


# ─── Verificar base de datos ──────────────────────────────────────────────────
def check_database():
    """Verifica que la base de datos existe, si no la crea automáticamente."""
    db_path = Path("data/sales.db")
    if not db_path.exists():
        with st.spinner("🔧 Inicializando base de datos por primera vez..."):
            import subprocess
            result = subprocess.run(
                ["python", "database/seed_data.py"],
                capture_output=True, text=True
            )
            if result.returncode != 0:
                st.error(f"Error creando la DB: {result.stderr}")
                st.stop()
        st.success("✅ Base de datos creada exitosamente")
        st.rerun()


# ─── Sidebar ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 20px 0;'>
        <div style='font-size: 3rem;'>📊</div>
        <h2 style='color: #a5b4fc; margin: 8px 0 4px;'>Retail Analytics AI</h2>
        <p style='color: #6b7280; font-size: 0.85rem; margin: 0;'>Dashboard de Ventas con IA</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.divider()
    
    st.markdown("### 🧭 Navegación")
    st.markdown("""
    Usa el menú de páginas de Streamlit para navegar:
    - **📊 Dashboard** — Métricas generales
    - **💰 Ventas** — Análisis de ventas
    - **🏪 Sucursales** — Por sucursal
    - **🤖 Chatbot** — Preguntas con IA
    """)
    
    st.divider()
    
    # Estado de la API
    from dotenv import load_dotenv
    import os
    load_dotenv()
    
    openai_key = os.getenv("OPENAI_API_KEY", "")
    groq_key = os.getenv("GROQ_API_KEY", "")
    
    st.markdown("### 🔑 Estado de IA")
    if openai_key and len(openai_key) > 10:
        st.success("✅ OpenAI conectado")
    elif groq_key and len(groq_key) > 10:
        st.success("✅ Groq conectado")
    else:
        st.warning("⚠️ Sin API key configurada\n\nEl chatbot usará respuestas básicas.")
    
    st.divider()
    st.caption("© 2024 Sales AI Dashboard")


# ─── Página principal ─────────────────────────────────────────────────────────
check_database()

st.markdown("""
<div style='text-align: center; padding: 60px 20px;'>
    <div style='font-size: 5rem; margin-bottom: 16px;'>📊</div>
    <h1 style='font-size: 2.5rem; font-weight: 800; 
            background: linear-gradient(135deg, #a5b4fc, #34d399);
            -webkit-background-clip: text; -webkit-text-fill-color: transparent;
            margin-bottom: 16px;'>
        AI Retail Analytics Dashboard
    </h1>
    <p style='color: #9ca3af; font-size: 1.15rem; max-width: 600px; margin: 0 auto 32px;'>
        Sistema de análisis de ventas con inteligencia artificial generativa.
        Explora métricas, tendencias y obtén respuestas en lenguaje natural.
    </p>
    <div style='display: flex; gap: 16px; justify-content: center; flex-wrap: wrap;'>
        <span style='background: rgba(99,102,241,0.15); border: 1px solid rgba(99,102,241,0.3);
                    color: #a5b4fc; padding: 8px 20px; border-radius: 20px; font-size: 0.9rem;'>
            🗃️ SQL + Pandas
        </span>
        <span style='background: rgba(16,185,129,0.15); border: 1px solid rgba(16,185,129,0.3);
                    color: #6ee7b7; padding: 8px 20px; border-radius: 20px; font-size: 0.9rem;'>
            📈 Plotly Charts
        </span>
        <span style='background: rgba(139,92,246,0.15); border: 1px solid rgba(139,92,246,0.3);
                    color: #c4b5fd; padding: 8px 20px; border-radius: 20px; font-size: 0.9rem;'>
            🤖 IA Generativa
        </span>
    </div>
</div>
""", unsafe_allow_html=True)

# KPIs rápidos en la página principal
try:
    from database.db_manager import get_kpis
    kpis = get_kpis()
    
    st.divider()
    st.markdown("### ⚡ Resumen Rápido")
    
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("💰 Ingresos Totales", f"${kpis['total_ingresos']:,.0f}")
    with c2:
        st.metric("📦 Total Ventas", f"{kpis['total_ventas']:,}")
    with c3:
        st.metric("🎫 Ticket Promedio", f"${kpis['ticket_promedio']:,.0f}")
    with c4:
        st.metric("🏆 Mejor Mes", kpis['mejor_mes'])
    
    st.markdown(f"""
    <div style='background: rgba(99,102,241,0.07); border: 1px solid rgba(99,102,241,0.2);
                border-radius: 12px; padding: 20px; margin-top: 16px;'>
        <p style='color: #9ca3af; margin: 0;'>
            📦 <strong style='color: #a5b4fc;'>Producto estrella:</strong> {kpis['top_producto']} &nbsp;|&nbsp;
            ⚠️ <strong style='color: #fbbf24;'>Sucursal a revisar:</strong> {kpis['sucursal_baja']}
        </p>
    </div>
    """, unsafe_allow_html=True)

except Exception as e:
    st.info("📊 Navega a las páginas del menú lateral para ver el análisis completo.")

st.markdown("""
<div style='text-align: center; margin-top: 40px; color: #6b7280; font-size: 0.85rem;'>
    👈 Usa el menú lateral para navegar entre secciones
</div>
""", unsafe_allow_html=True)