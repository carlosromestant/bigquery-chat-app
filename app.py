import streamlit as st
import google.generativeai as genai
from google.cloud import bigquery
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import os
import json
from google.oauth2 import service_account

# Configurar credenciales de Google Cloud
# Intenta usar secrets de Streamlit Cloud primero, luego credenciales locales
try:
    # En Streamlit Cloud
    if "gcp_service_account" in st.secrets:
        credentials = service_account.Credentials.from_service_account_info(
            st.secrets["gcp_service_account"]
        )
        # Configurar cliente de BigQuery con estas credenciales
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "streamlit-secrets"
except Exception as e:
    # En local, usa Application Default Credentials
    credentials = None

# Configuración de la página
st.set_page_config(
    page_title="Chat Analytics - BigQuery",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personalizado
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1f77b4;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .chat-message {
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left: 5px solid #2196f3;
    }
    .assistant-message {
        background-color: #f5f5f5;
        border-left: 5px solid #4caf50;
    }
    .stButton>button {
        width: 100%;
        border-radius: 0.5rem;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# Configuración de la tabla de BigQuery
PROJECT_ID = "bi-data-science-pilots"
DATASET_ID = "CAMPAIGNS_DASHBOARDS"
TABLE_ID = "DASHBOARD_CARTERIZACION"
FULL_TABLE_ID = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"

# Inicialización de session_state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'query_history' not in st.session_state:
    st.session_state.query_history = []

# Sidebar
with st.sidebar:
    st.image("https://www.gstatic.com/lamda/images/gemini_sparkle_v002_d4735304ff6292a690345.svg", width=50)
    st.title("⚙️ Configuración")

    gemini_api_key = st.text_input(
        "API Key de Gemini",
        type="password",
        help="Obtén tu API key en https://aistudio.google.com/app/apikey"
    )

    st.divider()

    st.subheader("📊 Información de la Tabla")
    st.write(f"**Proyecto:** {PROJECT_ID}")
    st.write(f"**Dataset:** {DATASET_ID}")
    st.write(f"**Tabla:** {TABLE_ID}")

    st.divider()

    st.subheader("💡 Ejemplos de preguntas")
    st.markdown("""
    - ¿Cuántas ventas hubo en marzo?
    - Dame las 5 marcas con mejor tasa de apertura
    - Compara el ARPU entre ORANGE y JAZZTEL
    - ¿Cuál es la provincia con más conversiones?
    - Muestra las ventas por canal
    """)

    st.divider()

    if st.button("🗑️ Limpiar conversación"):
        st.session_state.messages = []
        st.session_state.query_history = []
        st.rerun()

# Header principal
st.markdown('<p class="main-header">💬 Chat Analytics - BigQuery</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Pregunta en lenguaje natural y obtén análisis de tus datos</p>', unsafe_allow_html=True)

# Función para configurar Gemini
def setup_gemini(api_key):
    genai.configure(api_key=api_key)
    # Usar el nombre completo del modelo para v1beta
    model = genai.GenerativeModel('models/gemini-1.5-flash-latest')
    return model

# Función para obtener el esquema de la tabla
@st.cache_data(ttl=3600)
def get_table_schema():
    """Obtiene el esquema de la tabla de BigQuery"""
    try:
        # Usar credenciales de Streamlit si están disponibles
        if credentials:
            client = bigquery.Client(credentials=credentials, project=PROJECT_ID)
        else:
            client = bigquery.Client(project=PROJECT_ID)

        table = client.get_table(FULL_TABLE_ID)

        schema_text = "Columnas disponibles:\n"
        for field in table.schema[:50]:  # Primeras 50 columnas para no saturar
            schema_text += f"- {field.name} ({field.field_type})\n"

        return schema_text
    except Exception as e:
        return f"Error obteniendo esquema: {str(e)}"

# Función para generar SQL con Gemini
def generate_sql(model, question, schema):
    """Convierte pregunta en lenguaje natural a SQL"""
    prompt = f"""Eres un experto en BigQuery SQL. Tu tarea es convertir preguntas en español a queries SQL válidas.

TABLA: `{FULL_TABLE_ID}`

{schema}

REGLAS IMPORTANTES:
1. Usa SOLO columnas que existan en el esquema
2. Usa backticks para el nombre de la tabla completo
3. LIMITA los resultados a máximo 1000 filas con LIMIT
4. Para fechas, usa funciones de BigQuery como DATE(), TIMESTAMP(), etc.
5. NO uses comentarios en el SQL
6. Devuelve SOLO el query SQL, sin explicaciones adicionales
7. Si la pregunta no es clara, genera un query básico de exploración

PREGUNTA DEL USUARIO: {question}

SQL:"""

    try:
        response = model.generate_content(prompt)
        sql = response.text.strip()

        # Limpiar el SQL
        sql = sql.replace('```sql', '').replace('```', '').strip()

        # Asegurar que tenga LIMIT
        if 'LIMIT' not in sql.upper():
            sql += '\nLIMIT 1000'

        return sql
    except Exception as e:
        return f"Error generando SQL: {str(e)}"

# Función para ejecutar query en BigQuery
def execute_query(sql):
    """Ejecuta query en BigQuery y retorna DataFrame"""
    try:
        # Usar credenciales de Streamlit si están disponibles
        if credentials:
            client = bigquery.Client(credentials=credentials, project=PROJECT_ID)
        else:
            client = bigquery.Client(project=PROJECT_ID)

        df = client.query(sql).to_dataframe()
        return df, None
    except Exception as e:
        return None, str(e)

# Función para generar visualización automática
def auto_visualize(df):
    """Genera visualización automática basada en el DataFrame"""
    if df is None or df.empty:
        return None

    # Si tiene 2 columnas y la segunda es numérica
    if len(df.columns) == 2:
        col1, col2 = df.columns
        if pd.api.types.is_numeric_dtype(df[col2]):
            # Gráfico de barras
            fig = px.bar(df, x=col1, y=col2,
                        title=f"{col2} por {col1}",
                        color=col2,
                        color_continuous_scale='Blues')
            fig.update_layout(height=400)
            return fig

    # Si tiene columnas numéricas
    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    if len(numeric_cols) > 0:
        if len(df) <= 20:
            # Gráfico de barras para pocas filas
            fig = px.bar(df, x=df.columns[0], y=numeric_cols[0],
                        title=f"Distribución de {numeric_cols[0]}",
                        color=numeric_cols[0],
                        color_continuous_scale='Viridis')
            fig.update_layout(height=400)
            return fig

    return None

# Función para generar explicación de resultados
def explain_results(model, question, df):
    """Genera una explicación en lenguaje natural de los resultados"""
    if df is None or df.empty:
        return "No se encontraron resultados para tu pregunta."

    # Crear resumen de los datos
    summary = f"Encontré {len(df)} registros.\n\n"

    if len(df) <= 10:
        summary += "Aquí están todos los resultados:\n"
        summary += df.to_string(index=False)
    else:
        summary += "Aquí están los primeros 10 resultados:\n"
        summary += df.head(10).to_string(index=False)

    prompt = f"""Basándote en estos resultados de la consulta, proporciona un breve resumen en español (máximo 3-4 líneas) que responda a la pregunta del usuario.

PREGUNTA: {question}

RESULTADOS:
{summary}

RESUMEN:"""

    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except:
        return "Datos obtenidos correctamente."

# Mostrar historial de mensajes
for message in st.session_state.messages:
    with st.container():
        if message["role"] == "user":
            st.markdown(f'<div class="chat-message user-message"><strong>🙋 Tú:</strong><br>{message["content"]}</div>',
                       unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="chat-message assistant-message"><strong>🤖 Asistente:</strong><br>{message["content"]}</div>',
                       unsafe_allow_html=True)
            if "dataframe" in message and message["dataframe"] is not None:
                st.dataframe(message["dataframe"], use_container_width=True)

                # Botón de descarga
                csv = message["dataframe"].to_csv(index=False)
                st.download_button(
                    label="📥 Descargar CSV",
                    data=csv,
                    file_name=f"resultados_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )

            if "chart" in message and message["chart"] is not None:
                st.plotly_chart(message["chart"], use_container_width=True)

            if "sql" in message:
                with st.expander("🔍 Ver SQL generado"):
                    st.code(message["sql"], language="sql")

# Input del usuario
if gemini_api_key:
    user_question = st.chat_input("Escribe tu pregunta sobre los datos...")

    if user_question:
        # Añadir pregunta del usuario
        st.session_state.messages.append({"role": "user", "content": user_question})

        with st.spinner("🤔 Pensando..."):
            # Configurar Gemini
            model = setup_gemini(gemini_api_key)

            # Obtener esquema
            schema = get_table_schema()

            # Generar SQL
            sql = generate_sql(model, user_question, schema)

            if sql.startswith("Error"):
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"❌ {sql}"
                })
            else:
                # Ejecutar query
                df, error = execute_query(sql)

                if error:
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": f"❌ Error ejecutando la consulta: {error}",
                        "sql": sql
                    })
                else:
                    # Generar explicación
                    explanation = explain_results(model, user_question, df)

                    # Generar visualización
                    chart = auto_visualize(df)

                    # Añadir respuesta
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": f"✅ {explanation}",
                        "dataframe": df,
                        "chart": chart,
                        "sql": sql
                    })

                    # Guardar en historial
                    st.session_state.query_history.append({
                        "timestamp": datetime.now(),
                        "question": user_question,
                        "sql": sql,
                        "rows": len(df)
                    })

        st.rerun()

else:
    st.warning("⚠️ Por favor, ingresa tu API Key de Gemini en la barra lateral para comenzar.")
    st.info("""
    ### 🚀 Cómo obtener tu API Key de Gemini (GRATIS):

    1. Ve a [Google AI Studio](https://aistudio.google.com/app/apikey)
    2. Inicia sesión con tu cuenta de Google
    3. Haz click en "Create API Key"
    4. Copia la key y pégala en la barra lateral

    ✅ Es completamente gratuito (60 requests/minuto)
    """)

# Footer
st.divider()
st.caption(f"💡 Chat Analytics powered by Gemini AI & BigQuery | {len(st.session_state.query_history)} consultas realizadas")
