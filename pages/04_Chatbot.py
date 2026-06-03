"""
Página 4: Chatbot con IA para análisis de ventas en lenguaje natural
"""
import streamlit as st
from components.ai_engine import process_chat_message

st.set_page_config(page_title="Chatbot IA | Sales AI", page_icon="🤖", layout="wide")

st.markdown("# 🤖 Chatbot de Ventas con IA")
st.markdown("Haz preguntas en lenguaje natural sobre tus datos de ventas.")
st.divider()

# ─── Preguntas sugeridas ──────────────────────────────────────────────────────
st.markdown("### 💡 Preguntas sugeridas")

PREGUNTAS = [
    "¿Cuál fue el producto más vendido?",
    "¿Qué mes tuvo más ingresos?",
    "¿Qué sucursal necesita atención?",
    "Muéstrame el top 5 de vendedores",
    "¿Cuál es el ticket promedio por sucursal?",
    "¿Qué categoría genera más ingresos?",
]

cols = st.columns(3)
for i, pregunta in enumerate(PREGUNTAS):
    with cols[i % 3]:
        if st.button(f"💬 {pregunta}", key=f"btn_{i}", use_container_width=True):
            st.session_state.chat_input = pregunta

st.divider()

# ─── Inicializar historial ────────────────────────────────────────────────────
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
    st.session_state.api_history = []

# ─── Mostrar historial de chat ────────────────────────────────────────────────
st.markdown("### 💬 Conversación")

chat_container = st.container()

with chat_container:
    if not st.session_state.chat_history:
        st.markdown("""
        <div style='text-align:center; padding: 40px; color: #6b7280;'>
            <div style='font-size: 3rem; margin-bottom: 12px;'>🤖</div>
            <p>¡Hola! Soy tu asistente de análisis de ventas.<br>
            Puedes preguntarme sobre productos, sucursales, vendedores y tendencias.</p>
        </div>
        """, unsafe_allow_html=True)
    
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"], avatar="🤖" if msg["role"] == "assistant" else "👤"):
            st.markdown(msg["content"])
            if "dataframe" in msg and msg["dataframe"] is not None:
                df = msg["dataframe"]
                if not df.empty and len(df.columns) > 0:
                    # Formatear números
                    df_display = df.copy()
                    for col in df_display.select_dtypes(include=['float64']).columns:
                        if any(kw in col.lower() for kw in ['ingreso', 'total', 'precio', 'subtotal', 'promedio']):
                            df_display[col] = df_display[col].apply(lambda x: f"${x:,.2f}")
                        else:
                            df_display[col] = df_display[col].apply(lambda x: f"{x:,.2f}")
                    st.dataframe(df_display, use_container_width=True, hide_index=True)

# ─── Input del usuario ────────────────────────────────────────────────────────
user_input = st.chat_input("Pregunta sobre tus ventas...")

# Manejar botones de preguntas sugeridas
if "chat_input" in st.session_state and st.session_state.chat_input:
    user_input = st.session_state.chat_input
    st.session_state.chat_input = None

if user_input:
    # Mostrar mensaje del usuario
    st.session_state.chat_history.append({"role": "user", "content": user_input})
    st.session_state.api_history.append({"role": "user", "content": user_input})
    
    with st.spinner("🧠 Analizando datos..."):
        respuesta, df_result = process_chat_message(user_input, st.session_state.api_history)
    
    # Guardar respuesta
    st.session_state.chat_history.append({
        "role": "assistant",
        "content": respuesta,
        "dataframe": df_result
    })
    st.session_state.api_history.append({
        "role": "assistant",
        "content": respuesta
    })
    
    st.rerun()

# ─── Controles ────────────────────────────────────────────────────────────────
col1, col2, col3 = st.columns([1, 1, 4])
with col1:
    if st.button("🗑️ Limpiar chat", use_container_width=True):
        st.session_state.chat_history = []
        st.session_state.api_history = []
        st.rerun()

with col2:
    if st.button("📋 Ver SQL", use_container_width=True):
        st.info("💡 El chatbot genera SQL automáticamente. Activa el modo debug en `.env` para ver las queries.")

# ─── Info de configuración ────────────────────────────────────────────────────
with st.expander("⚙️ Configuración del Chatbot"):
    import os
    from dotenv import load_dotenv
    load_dotenv()
    
    provider = os.getenv("AI_PROVIDER", "openai")
    openai_key = os.getenv("OPENAI_API_KEY", "")
    gemini_key = os.getenv("GEMINI_API_KEY", "")
    
    st.markdown(f"**Proveedor activo:** `{provider}`")
    
    if openai_key and openai_key.startswith("sk-"):
        st.success("✅ OpenAI API Key configurada")
    else:
        st.warning("⚠️ OpenAI API Key no configurada")
    
    if gemini_key and gemini_key.startswith("AIza"):
        st.success("✅ Gemini API Key configurada")
    else:
        st.warning("⚠️ Gemini API Key no configurada")
    
    st.markdown("""
    **Para configurar:**
    1. Copia `.env.example` a `.env`
    2. Agrega tu API key
    3. Reinicia la aplicación con `streamlit run app.py`
    """)
