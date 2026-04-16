# 💬 Chat Analytics - BigQuery

Aplicación de chat con IA que permite hacer consultas en lenguaje natural a BigQuery y obtener análisis automáticos.

## 🌟 Características

- ✅ **Chat en lenguaje natural** - Pregunta en español sobre tus datos
- ✅ **Conversión automática a SQL** - Gemini AI genera el SQL
- ✅ **Visualizaciones automáticas** - Gráficos interactivos con Plotly
- ✅ **Exportación de datos** - Descarga resultados en CSV
- ✅ **100% Gratuito** - Usa Gemini API (gratis) + Streamlit Cloud (gratis)

## 📋 Requisitos Previos

1. **API Key de Gemini** (Gratis)
   - Ve a [Google AI Studio](https://aistudio.google.com/app/apikey)
   - Crea una API key (gratis, 60 requests/minuto)

2. **Cuenta de GitHub** (Gratis)
   - Si no tienes, créala en [github.com](https://github.com)

3. **Acceso a BigQuery**
   - Ya debes tener credenciales configuradas en tu Google Cloud

## 🚀 Despliegue en Streamlit Cloud (GRATIS)

### Paso 1: Subir a GitHub

1. Ve a [GitHub](https://github.com) y crea un nuevo repositorio:
   - Nombre: `bigquery-chat-app` (o el que prefieras)
   - Visibilidad: **Public** (necesario para Streamlit Cloud gratis)
   - NO inicialices con README

2. Sube los archivos desde tu terminal:

```bash
cd /Users/carlosalbertoromestant/Downloads/bigquery-chat-app

# Inicializar git
git init
git add .
git commit -m "Initial commit: BigQuery Chat App"

# Conectar con tu repo de GitHub (reemplaza TU_USUARIO)
git remote add origin https://github.com/TU_USUARIO/bigquery-chat-app.git
git branch -M main
git push -u origin main
```

### Paso 2: Desplegar en Streamlit Cloud

1. Ve a [share.streamlit.io](https://share.streamlit.io)

2. Inicia sesión con GitHub

3. Click en "New app"

4. Configura:
   - **Repository:** `TU_USUARIO/bigquery-chat-app`
   - **Branch:** `main`
   - **Main file path:** `app.py`

5. Click en "Advanced settings" y añade tus **Secrets**:

```toml
# En la sección de Secrets, pega esto:

# Credenciales de Google Cloud (BigQuery)
# Copia EXACTAMENTE el contenido de tu archivo de credenciales JSON
# que usaste para configurar gcloud

[gcp_service_account]
type = "service_account"
project_id = "bi-data-science-pilots"
private_key_id = "TU_PRIVATE_KEY_ID"
private_key = "-----BEGIN PRIVATE KEY-----\nTU_PRIVATE_KEY\n-----END PRIVATE KEY-----\n"
client_email = "TU_SERVICE_ACCOUNT_EMAIL"
client_id = "TU_CLIENT_ID"
auth_uri = "https://accounts.google.com/o/oauth2/auth"
token_uri = "https://oauth2.googleapis.com/token"
auth_provider_x509_cert_url = "https://www.googleapis.com/oauth2/v1/certs"
client_x509_cert_url = "TU_CERT_URL"
```

**IMPORTANTE:** Para obtener estas credenciales:

```bash
# Crea una service account key (si no tienes una)
gcloud iam service-accounts keys create key.json \
  --iam-account=TU_SERVICE_ACCOUNT@bi-data-science-pilots.iam.gserviceaccount.com

# Muestra el contenido
cat key.json
```

Copia TODO el contenido del archivo JSON y formatealo en el formato TOML de arriba.

6. Click en "Deploy!"

7. **¡Listo!** En 2-3 minutos tendrás tu URL:
   - `https://TU_APP.streamlit.app`

## 🔧 Configuración Alternativa (Sin Service Account)

Si prefieres usar Application Default Credentials:

1. En Streamlit Cloud, en Advanced Settings > Secrets, añade solo:

```toml
GOOGLE_APPLICATION_CREDENTIALS = "gcp-key.json"
```

2. Crea el archivo `gcp-key.json` en tu repo con tus credenciales de service account

**NOTA:** NO subas credenciales directamente al repo público. Usa secrets de Streamlit.

## 📝 Uso de la Aplicación

1. Accede a tu URL de Streamlit

2. En la barra lateral, ingresa tu **API Key de Gemini**

3. Escribe preguntas en español, por ejemplo:
   - "¿Cuántas ventas hubo en marzo?"
   - "Dame las 5 provincias con más conversiones"
   - "Compara ARPU entre ORANGE y JAZZTEL"
   - "¿Cuál es la tasa de apertura de emails por marca?"

4. La app automáticamente:
   - Convierte tu pregunta a SQL
   - Ejecuta la query en BigQuery
   - Muestra los resultados en tabla
   - Genera gráficos (si aplica)
   - Te da una explicación en lenguaje natural

5. Puedes descargar los resultados en CSV

## 🔗 Integración con Looker Studio

Para añadir un enlace en tu dashboard de Looker:

1. Copia tu URL de Streamlit: `https://TU_APP.streamlit.app`

2. En Looker Studio:
   - Añade un **Text box** o **Botón**
   - Pon el texto: "💬 Chat con IA"
   - Añade un hipervínculo a tu URL de Streamlit

3. ¡Listo! Los usuarios pueden hacer click y chatear con los datos

## 🧪 Prueba Local (Opcional)

Si quieres probar antes de desplegar:

```bash
# Instalar dependencias
pip install -r requirements.txt

# Configurar credenciales de Google Cloud
export GOOGLE_APPLICATION_CREDENTIALS="path/to/tu/credentials.json"

# Ejecutar app
streamlit run app.py
```

Abre tu navegador en `http://localhost:8501`

## 💡 Ejemplos de Preguntas

### Marketing
- "¿Cuál es la tasa de apertura de emails por marca?"
- "Dame las campañas con mejor CTR"
- "Muestra los bounces por categoría"

### Ventas
- "¿Qué producto se vendió más en febrero?"
- "Compara ventas de TERMINALES vs OTT"
- "Top 10 provincias por ventas"

### Customer Analytics
- "¿Cuál es el ARPU promedio por segmento?"
- "Muestra la tasa de churn a 90 días"
- "Clientes con mayor margen"

### Geográfico
- "Distribución de ventas por comunidad autónoma"
- "Provincias con menor conversión"
- "Mapa de calor de clientes por ciudad"

## 🛠️ Personalización

### Cambiar colores
Edita `.streamlit/config.toml`:

```toml
[theme]
primaryColor = "#FF6B6B"  # Cambia este color
backgroundColor = "#ffffff"
```

### Añadir más visualizaciones
Edita la función `auto_visualize()` en `app.py`

### Cambiar el modelo de IA
Edita línea 64 en `app.py`:

```python
model = genai.GenerativeModel('gemini-1.5-flash')  # Más rápido
# o
model = genai.GenerativeModel('gemini-1.5-pro')    # Más preciso
```

## ❓ Solución de Problemas

### Error: "Could not find Application Default Credentials"
- Verifica que configuraste los secrets correctamente en Streamlit Cloud

### Error: "API key not valid"
- Verifica tu API key de Gemini en [AI Studio](https://aistudio.google.com/app/apikey)

### Error: "Access Denied" en BigQuery
- Verifica que la service account tenga permisos de lectura en BigQuery
- Ejecuta: `gcloud projects add-iam-policy-binding bi-data-science-pilots --member="serviceAccount:TU_SA" --role="roles/bigquery.user"`

### La app es muy lenta
- Cambia a `gemini-1.5-flash` (más rápido pero menos preciso)
- Reduce el límite de filas en las queries

## 📊 Límites Gratuitos

- **Gemini API:** 60 requests/minuto, 1500/día
- **Streamlit Cloud:** 1GB RAM, sin límite de usuarios
- **BigQuery:** Sigue tu cuota normal de Google Cloud

## 🤝 Soporte

¿Necesitas ayuda? 
- Revisa la [documentación de Streamlit](https://docs.streamlit.io)
- Chequea [Gemini API docs](https://ai.google.dev/docs)

## 📄 Licencia

MIT License - Libre para uso comercial y personal

---

**¡Disfruta tu Chat Analytics! 🎉**
