"""
Motor de IA para el chatbot de ventas.
Soporta OpenAI y Google Gemini (via REST, compatible con todos los formatos de key).
"""
from groq import Groq
import os
import json
import urllib.request
import urllib.error
import pandas as pd
from dotenv import load_dotenv
from database.db_manager import execute_query, get_schema_summary

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)
AI_PROVIDER = os.getenv("AI_PROVIDER", "gemini")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

SYSTEM_PROMPT = f"""Tu tarea es generar una consulta SQL válida para responder la pregunta del usuario.
                    No inventes resultados ni menciones valores específicos que no conozcas.
                    La respuesta debe indicar qué información será consultada.

ESQUEMA DE LA BASE DE DATOS:
{get_schema_summary()}

INSTRUCCIONES:
1. Cuando el usuario haga una pregunta sobre ventas, genera una consulta SQL válida para SQLite.
2. Analiza los resultados y proporciona una respuesta clara y útil en español.
3. Incluye números específicos, porcentajes y tendencias cuando sea relevante.
4. Si la pregunta no está relacionada con ventas, redirige amablemente al usuario.
5. Sé conciso pero informativo. Usa emojis ocasionalmente para hacer la respuesta más visual.

FORMATO DE RESPUESTA:
Responde SIEMPRE en formato JSON con esta estructura:
{{
  "sql": "SELECT ... (consulta SQL a ejecutar, o null si no se necesita)",
  "respuesta": "Tu análisis y respuesta en lenguaje natural",
  "tipo": "texto|tabla|grafico"
}}

EJEMPLOS DE PREGUNTAS Y SQL:
- "¿Cuál fue el producto más vendido?" → SELECT producto, unidades_vendidas FROM v_productos_top LIMIT 1
- "¿Qué mes tuvo más ingresos?" → SELECT periodo, ingresos_totales FROM v_ventas_por_mes ORDER BY ingresos_totales DESC LIMIT 1
- "¿Qué sucursal necesita atención?" → SELECT sucursal, ingresos FROM v_ventas_por_sucursal ORDER BY ingresos ASC LIMIT 3
- "Top 5 vendedores" → SELECT vendedor, sucursal, ingresos_generados FROM v_vendedores_rendimiento LIMIT 5
"""


def query_groq(user_message: str, history: list) -> dict:
    """Consulta Groq."""

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    for msg in history[-6:]:
        messages.append({
            "role": msg["role"],
            "content": msg["content"]
        })

    messages.append({
        "role": "user",
        "content": user_message
    })

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        temperature=0.3,
        response_format={"type": "json_object"}
    )

    content = response.choices[0].message.content

    return json.loads(content)


def query_openai(user_message: str, history: list) -> dict:
    """Consulta la API de OpenAI."""
    from openai import OpenAI
    client = OpenAI(api_key=OPENAI_API_KEY)
    
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for msg in history[-6:]:
        messages.append(msg)
    messages.append({"role": "user", "content": user_message})
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        temperature=0.3,
        response_format={"type": "json_object"}
    )
    
    content = response.choices[0].message.content
    return json.loads(content)


def process_chat_message(user_message: str, history: list) -> tuple:
    """
    Procesa un mensaje del chatbot.
    Returns: (respuesta_texto, dataframe_opcional)
    """
    try:
        result = None
        
        GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

        if GROQ_API_KEY and len(GROQ_API_KEY) > 10:
            result = query_groq(user_message, history)
        elif OPENAI_API_KEY and len(OPENAI_API_KEY) > 10:
            result = query_openai(user_message, history)
        else:
            return _fallback_response(user_message), None
        
        sql = result.get("sql")
        respuesta = result.get("respuesta", "No pude procesar tu pregunta.")
        if os.getenv("DEBUG", "false").lower() == "true":
            print("\n========== SQL GENERADO ==========")
            print(sql)
            print("==================================\n")
        
        df = None
        if sql and sql.strip().upper().startswith("SELECT"):
            try:
                df = execute_query(sql)
            except Exception as e:
                respuesta += f"\n\n⚠️ *No se pudo ejecutar la consulta: {str(e)[:100]}*"
        
        return respuesta, df

    except urllib.error.HTTPError as e:
        body = e.read().decode()
        return f"❌ Error de API ({e.code}): {body[:300]}", None
    except Exception as e:
        return f"❌ Error: {str(e)}", None


def _fallback_response(user_message: str) -> str:
    """Respuesta de fallback sin API configurada."""
    msg = user_message.lower()
    
    if "producto" in msg and any(w in msg for w in ["más", "top", "mejor"]):
        try:
            df = execute_query("SELECT producto, unidades_vendidas, ingresos FROM v_productos_top LIMIT 3")
            if not df.empty:
                top = df.iloc[0]
                return (f"📦 **Producto más vendido:** {top['producto']}\n"
                        f"- Unidades: {int(top['unidades_vendidas']):,}\n"
                        f"- Ingresos: ${top['ingresos']:,.2f}")
        except:
            pass
    
    if "mes" in msg and any(w in msg for w in ["ingreso", "venta"]):
        try:
            df = execute_query("SELECT periodo, ingresos_totales FROM v_ventas_por_mes ORDER BY ingresos_totales DESC LIMIT 1")
            if not df.empty:
                row = df.iloc[0]
                return f"📅 **Mejor mes:** {row['periodo']}\n- Ingresos: ${row['ingresos_totales']:,.2f}"
        except:
            pass
    
    if "sucursal" in msg and any(w in msg for w in ["atención", "baja", "peor"]):
        try:
            df = execute_query("SELECT sucursal, ciudad, ingresos FROM v_ventas_por_sucursal ORDER BY ingresos ASC LIMIT 1")
            if not df.empty:
                row = df.iloc[0]
                return f"🏪 **Sucursal con menor rendimiento:** {row['sucursal']} ({row['ciudad']})\n- Ingresos: ${row['ingresos']:,.2f}"
        except:
            pass
    
    return ("🤖 Para usar el chatbot con IA necesitas configurar una API key en el archivo `.env`.\n\n"
            "Agrega:\n```\nGEMINI_API_KEY=tu_key_aqui\nAI_PROVIDER=gemini\n```")