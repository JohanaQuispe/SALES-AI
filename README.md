# 📊 Sales AI Dashboard

Sistema de análisis de ventas con inteligencia artificial generativa.

## 🚀 Características

- **Base de datos SQL** con datos de ventas realistas (SQLite para desarrollo, compatible con SQL Server)
- **Dashboard interactivo** con métricas clave y gráficos
- **Chatbot con IA** que responde preguntas en lenguaje natural sobre las ventas
- **Análisis por sucursal, producto y período**

## 🛠️ Tecnologías

| Tecnología | Uso |
|---|---|
| Python 3.10+ | Backend y lógica |
| SQLite / SQL Server | Base de datos |
| Pandas | Procesamiento de datos |
| Streamlit | Dashboard web |
| OpenAI / Gemini API | Chatbot con IA |
| Plotly | Visualizaciones |

## 📁 Estructura del Proyecto

```
sales-ai-dashboard/
├── app.py                  # Punto de entrada principal
├── requirements.txt        # Dependencias
├── .env.example            # Variables de entorno de ejemplo
├── database/
│   ├── schema.sql          # Esquema de la base de datos
│   ├── seed_data.py        # Generador de datos de prueba
│   └── db_manager.py       # Manejador de conexiones DB
├── pages/
│   ├── 01_Dashboard.py     # Página de métricas
│   ├── 02_Ventas.py        # Análisis de ventas
│   ├── 03_Sucursales.py    # Análisis por sucursal
│   └── 04_Chatbot.py       # Chat con IA
├── components/
│   ├── charts.py           # Componentes de gráficos
│   ├── metrics.py          # Tarjetas de métricas
│   └── ai_engine.py        # Motor de IA para el chatbot
└── data/
    └── sales.db            # Base de datos SQLite (auto-generada)
```

## ⚙️ Instalación

### 1. Clonar el repositorio
```bash
git clone https://github.com/TU_USUARIO/sales-ai-dashboard.git
cd sales-ai-dashboard
```

### 2. Crear entorno virtual
```bash
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno
```bash
cp .env.example .env
# Edita .env con tu API key de OpenAI o Gemini
```

### 5. Inicializar la base de datos
```bash
python database/seed_data.py
```

### 6. Ejecutar la aplicación
```bash
streamlit run app.py
```

## 🔑 Variables de Entorno

```env
# Elige uno:
OPENAI_API_KEY=sk-...
GEMINI_API_KEY=AIza...

# Para SQL Server (opcional, por defecto usa SQLite)
SQL_SERVER_HOST=localhost
SQL_SERVER_DB=SalesDB
SQL_SERVER_USER=sa
SQL_SERVER_PASS=tu_password
```

## 💬 Ejemplos de preguntas al Chatbot

- *"¿Cuál fue el producto más vendido este mes?"*
- *"¿Qué mes tuvo más ingresos en 2024?"*
- *"¿Qué sucursal necesita atención urgente?"*
- *"Muéstrame el top 5 de vendedores"*
- *"¿Cómo van las ventas comparado al mes anterior?"*

## 📸 Screenshots

<img width="1874" height="832" alt="image" src="https://github.com/user-attachments/assets/018d30be-624e-43a8-b31a-381c2a761e91" />


## 📝 Licencia

MIT License - libre para uso personal y comercial.
