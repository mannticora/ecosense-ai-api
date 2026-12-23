# 🌱 EcoSense AI API

API REST que integra servicios de Azure AI y Claude en Amazon Bedrock para procesar reportes
ciudadanos y datos en tiempo real de calidad del aire en la Ciudad de
México, generando análisis de sentimiento, traducción automática,
análisis de imágenes y recomendaciones de salud mediante IA generativa.

Conectada como microservicio independiente con [CDMX Air Quality API](https://github.com/mannticora/cdmx-air-quality-api),
formando un pipeline completo: datos reales de estaciones de monitoreo →
procesamiento con IA → recomendaciones accionables para ciudadanos.

## 🚀 Demo en vivo

| Recurso | URL |
|---|---|
| Dashboard interactivo | [/dashboard](https://ecosense-api.yellowbay-011c71f1.southcentralus.azurecontainerapps.io/dashboard) |
| Documentación API (Swagger) | [/docs](https://ecosense-api.yellowbay-011c71f1.southcentralus.azurecontainerapps.io/docs) |
| API base | https://ecosense-api.yellowbay-011c71f1.southcentralus.azurecontainerapps.io |

## ☁️ De Azure a AWS

1. **Azure (primera versión):** todo el servicio corrió en Azure Container Apps, con créditos de estudiante y Azure OpenAI (gpt-5-mini).
2. **AWS (en curso):** en el código, las explicaciones ya usan Claude en Amazon Bedrock. Language, Translator y Vision siguen en Azure.
3. **Modelo de ozono (nuevo):** la carpeta [`ozone/`](ozone/) predice el ozono promedio del día siguiente y guarda el resultado en Amazon S3.

El demo de arriba es la versión de Azure. Los datos en vivo dependen de CDMX Air Quality API, que está pausada por ahora.

## 🧠 Servicios de IA integrados

| Servicio | Endpoint | Función |
|---|---|---|
| Azure AI Language | `POST /analyze/sentiment` | Análisis de sentimiento con score de confianza |
| Azure AI Translator | `POST /translate` | Traducción y detección automática de idioma |
| Azure Computer Vision | `POST /analyze/image` | Descripción y etiquetado de imágenes |
| Claude Haiku 5.5 en Amazon Bedrock | `POST /analyze/environmental` | Explicaciones y recomendaciones de salud |
| Orquestador multimodal | `POST /report/analyze` | Combina texto, traducción, sentimiento e imagen |
| Integración CDMX API | `GET /analyze/live-air-quality/{pollutant}` | Datos reales de monitoreo + análisis IA |
| Dashboard | `GET /dashboard` | Frontend interactivo dark mode |

## 🏗️ Arquitectura

CDMX Air Quality API (Railway) ──┐

↓

Cliente → FastAPI (Docker) → Azure Container Apps

↓

Azure AI Language / Translator / Vision + Amazon Bedrock (Claude)

↓

Dashboard interactivo (/dashboard)

Dos servicios independientes comunicándose vía HTTP — cada uno con
su propio ciclo de despliegue, manejo de errores y timeouts.

## 🎯 Decisiones de arquitectura

- **Microservicios independientes:** EcoSense y CDMX Air Quality API
  se comunican vía HTTP, con aislamiento de fallos (timeouts en
  llamadas externas para evitar cascada de fallos).
- **Selección de modelo por costo/latencia:** servicios especializados
  (Language, Translator, Vision) para tareas bien definidas; Claude
  en Bedrock reservado para razonamiento abierto donde se justifica el costo.
- **Seguridad por diseño:** autenticación por API key, secretos nunca
  en el repositorio, variables de entorno gestionadas por Azure Container Apps.
- **Pipeline reproducible:** Docker + Azure Container Registry + Azure
  Container Apps, con versionado explícito de imágenes (no `:latest` en producción).
- **Tests con mocks:** pytest simula servicios externos para mantener
  el CI/CD rápido, gratuito y determinístico.

## 🔐 Autenticación

Todos los endpoints (excepto `/` y `/dashboard`) requieren el header:

X-API-Key: <tu_api_key>

El dashboard pide la clave la primera vez y la guarda solo en esa pestaña del navegador.

## 🛠️ Stack técnico

- **Backend:** Python 3.12, FastAPI
- **IA:** Azure AI Language, Translator, Computer Vision, Claude en Amazon Bedrock
- **Containerización:** Docker + Azure Container Registry
- **Cloud:** Azure Container Apps (South Central US)
- **CI/CD:** GitHub Actions — tests automáticos en cada push
- **Testing:** pytest con mocks de servicios externos

## ⚙️ Correr localmente

```bash
git clone https://github.com/mannticora/ecosense-ai-api
cd ecosense-ai-api
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # Completa con tus credenciales de Azure
pip install "botocore[crt]"  # Necesario para usar aws login desde Python
aws login             # Credenciales de AWS para Bedrock
uvicorn main:app --reload
```

Abre `http://127.0.0.1:8000/dashboard` para el dashboard local.

## 🧪 Tests

```bash
pytest -v
```

## 🗺️ Roadmap

- Despliegue continuo (CD) automático vía GitHub Actions
- Autenticación basada en roles con JWT
- Pasar sentimiento, traducción e imágenes a servicios de AWS
- Publicar el servicio en AWS
- Visualización geográfica de reportes por zona de CDMX
- Alertas automáticas cuando los niveles de contaminantes superan límites OMS
