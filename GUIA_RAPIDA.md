# 🚀 Guía Rápida - Despliegue en 10 minutos

## ✅ Paso 1: Obtener API Key de Gemini (2 minutos)

1. Ve a: https://aistudio.google.com/app/apikey
2. Inicia sesión con tu cuenta de Google
3. Click en "Create API Key"
4. Copia la key y guárdala (la necesitarás después)

✅ **Listo** - API key obtenida (GRATIS)

---

## ✅ Paso 2: Subir a GitHub (3 minutos)

### Opción A: Desde la Terminal

```bash
cd /Users/carlosalbertoromestant/Downloads/bigquery-chat-app

# Inicializar git
git init
git add .
git commit -m "Initial commit: BigQuery Chat App"

# Conectar con GitHub (reemplaza TU_USUARIO con tu usuario de GitHub)
git remote add origin https://github.com/TU_USUARIO/bigquery-chat-app.git
git branch -M main
git push -u origin main
```

### Opción B: Desde GitHub Desktop (más fácil)

1. Descarga [GitHub Desktop](https://desktop.github.com)
2. File > Add Local Repository
3. Selecciona la carpeta `bigquery-chat-app`
4. Publish repository
5. Marca como "Public"

✅ **Listo** - Código en GitHub

---

## ✅ Paso 3: Configurar Credenciales de Google Cloud (3 minutos)

### Obtener Service Account Key

```bash
# Listar service accounts disponibles
gcloud iam service-accounts list

# Si no tienes ninguna, crea una nueva
gcloud iam service-accounts create bigquery-chat \
  --display-name="BigQuery Chat App"

# Dale permisos de BigQuery
gcloud projects add-iam-policy-binding bi-data-science-pilots \
  --member="serviceAccount:bigquery-chat@bi-data-science-pilots.iam.gserviceaccount.com" \
  --role="roles/bigquery.user"

# Crear key
gcloud iam service-accounts keys create ~/bigquery-key.json \
  --iam-account=bigquery-chat@bi-data-science-pilots.iam.gserviceaccount.com

# Ver el contenido (cópialo, lo necesitarás)
cat ~/bigquery-key.json
```

✅ **Listo** - Credenciales obtenidas

---

## ✅ Paso 4: Desplegar en Streamlit Cloud (2 minutos)

1. Ve a: https://share.streamlit.io
2. Inicia sesión con GitHub
3. Click en "New app"
4. Configura:
   - **Repository:** `TU_USUARIO/bigquery-chat-app`
   - **Branch:** `main`
   - **Main file:** `app.py`

5. Click en **"Advanced settings"**

6. En la pestaña **"Secrets"**, pega esto (reemplaza con tus datos del paso 3):

```toml
[gcp_service_account]
type = "service_account"
project_id = "bi-data-science-pilots"
private_key_id = "COPIA_DE_TU_JSON"
private_key = "-----BEGIN PRIVATE KEY-----\nCOPIA_DE_TU_JSON\n-----END PRIVATE KEY-----\n"
client_email = "bigquery-chat@bi-data-science-pilots.iam.gserviceaccount.com"
client_id = "COPIA_DE_TU_JSON"
auth_uri = "https://accounts.google.com/o/oauth2/auth"
token_uri = "https://oauth2.googleapis.com/token"
auth_provider_x509_cert_url = "https://www.googleapis.com/oauth2/v1/certs"
client_x509_cert_url = "COPIA_DE_TU_JSON"
```

**TIP:** Abre el archivo `~/bigquery-key.json` y copia los valores correspondientes

7. Click en **"Deploy!"**

8. Espera 2-3 minutos ⏳

✅ **¡LISTO!** Tu app está en: `https://TU_APP.streamlit.app`

---

## ✅ Paso 5: Probar la App (1 minuto)

1. Abre la URL de tu app
2. En la barra lateral, pega tu **API Key de Gemini** (del Paso 1)
3. Haz una pregunta de prueba:
   ```
   ¿Cuántas filas tiene la tabla?
   ```
4. ¡Deberías ver los resultados!

✅ **Todo funciona** 🎉

---

## 🔗 Añadir a Looker Studio

1. Copia tu URL: `https://TU_APP.streamlit.app`

2. En Looker Studio:
   - Añade un **cuadro de texto**
   - Escribe: "💬 Pregunta a tus datos con IA"
   - Selecciona el texto y añade hipervínculo
   - Pega tu URL de Streamlit
   - Guarda

3. ¡Listo! Los usuarios pueden hacer click y chatear con los datos

---

## 🆘 Solución de Problemas Comunes

### Error: "Could not authenticate"
```bash
# Verifica que la service account tenga permisos
gcloud projects get-iam-policy bi-data-science-pilots \
  --flatten="bindings[].members" \
  --filter="bindings.members:bigquery-chat@*"
```

### Error: "API key not valid"
- Ve a https://aistudio.google.com/app/apikey
- Verifica que la key esté activa
- Genera una nueva si es necesario

### La app no inicia
- Ve a https://share.streamlit.io
- Click en tu app > "Manage app" > "Logs"
- Revisa el error en los logs

---

## 💡 Siguientes Pasos

Una vez que funcione:

1. **Personaliza colores** - Edita `.streamlit/config.toml`
2. **Añade ejemplos** - Edita la sidebar con preguntas comunes de tu negocio
3. **Comparte con tu equipo** - Envía la URL
4. **Monitorea uso** - Ve a AI Studio para ver el uso de Gemini API

---

## 📊 ¿Qué acabas de crear?

- ✅ Chat con IA para consultar BigQuery en lenguaje natural
- ✅ 100% Gratuito (Gemini + Streamlit Cloud)
- ✅ Visualizaciones automáticas
- ✅ Exportación de datos
- ✅ URL compartible para todo tu equipo

**Costo total: $0** 🎉

---

## 🤝 ¿Necesitas ayuda?

Si algo no funciona, revisa:
- [README.md](README.md) - Documentación completa
- [Streamlit Docs](https://docs.streamlit.io)
- [Gemini API Docs](https://ai.google.dev/docs)

¡Disfruta tu nueva herramienta! 🚀
