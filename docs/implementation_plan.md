### Diagrama de Arquitectura

```mermaid
graph TB
    subgraph "INGESTA DE DATOS"
        A[OpenData VLC<br/>API CKAN / CSV] -->|Logstash| B[Pipeline ETL]
        A2[Web Scraping<br/>OpenWeather / AEMET] -->|Python requests| B
        A3[GitHub Actions<br/>Ingesta horaria] -->|src/ingestion| B
    end
    
    subgraph "ALMACENAMIENTO"
        B --> C[(PostgreSQL<br/>Datos históricos)]
        B --> D[(MongoDB<br/>Datos semiestructurados)]
        B --> E[(Elasticsearch<br/>Indexación + búsqueda)]
    end
    
    subgraph "IA & ML"
        C --> G[Preprocesado<br/>Limpieza + Feature Engineering]
        G --> H[LSTM<br/>Predicción series temporales]
        G --> I[CNN 1D<br/>Detección de patrones]
        G --> J[Transformer / HuggingFace<br/>Clasificación de alertas]
    end
    
    subgraph "SERVICIOS"
        H --> K[Flask API<br/>Predicciones en tiempo real]
        I --> K
        J --> K
        K --> L[NLP/TTS<br/>Asistente por voz - AWS]
    end
    
    subgraph "VISUALIZACIÓN"
        E --> M[Kibana<br/>Dashboards analíticos]
        C --> N[Power BI<br/>Informes ejecutivos]
        K --> O[Web App<br/>Mapa interactivo]
    end
    
    subgraph "INFRAESTRUCTURA"
        P[Docker Compose<br/>Todo dockerizado]
        Q[GitHub Actions<br/>CI/CD]
    end
```

### Desglose por asignatura

| Asignatura | Tecnología | Qué se hace en el proyecto |
|-----------|-----------|---------------------------|
| **Programación IA** | Transformers (HuggingFace), LSTM, CNN | • Modelo LSTM para predicción de PM2.5/NO₂ a 24-48h<br/>• CNN 1D para detectar patrones de contaminación anómalos<br/>• Modelo HuggingFace (text-classification) para clasificar niveles de riesgo y generar alertas en lenguaje natural<br/>• VibeCoding: agente/skill que interprete los datos |
| **Big Data Aplicado** | Docker, ELK Stack, GitHub CI/CD, Web Scraping | • Docker Compose orquestando PostgreSQL + ELK (+ MongoDB Atlas)<br/>• Logstash pipeline para ingestar CSVs de calidad del aire<br/>• Kibana dashboards con mapas y series temporales<br/>• Web scraping de datos meteorológicos (OpenWeather o AEMET)<br/>• GitHub Actions: ingesta horaria, tests y lint |
| **Modelos de IA** | NLP, NLU, TTS, ASR (AWS) | • Generación automática de boletines de calidad del aire en lenguaje natural (NLG)<br/>• Text-to-Speech (AWS Polly) para leer alertas por voz<br/>• ASR (AWS Transcribe) para consultar el sistema por voz: *"¿Cómo está el aire en Russafa?"*<br/>• NLU para entender la intención del usuario |
| **Sistemas Aprendizaje Automático** | Preprocesado, métricas, FC, CNN | • EDA completo con visualización<br/>• Preprocesado: normalización, tratamiento de nulos, feature engineering (hora, día semana, estación del año)<br/>• Evaluación con métricas: MAE, RMSE, R², matrices de confusión para clasificación<br/>• Comparativa de modelos (FC vs LSTM vs CNN) |
| **Sistemas Big Data** | PostgreSQL, MongoDB, PowerBI, GitHub Actions | • PostgreSQL: almacenamiento relacional de series temporales históricas<br/>• MongoDB: almacenamiento de datos semiestructurados (predicciones, alertas, configuración)<br/>• PowerBI: dashboard ejecutivo con KPIs de calidad del aire<br/>• GitHub Actions: orquestación de ingesta periódica (GVA, WAQI, ML, tracker) |

---

## Objetivos del Proyecto

1. **Ingestar y almacenar** datos históricos de calidad del aire de València (2016–actualidad) desde OpenData, enriqueciéndolos con datos meteorológicos externos
2. **Analizar y visualizar** patrones de contaminación por estación, hora, día y estación del año mediante dashboards interactivos (Kibana + PowerBI)
3. **Entrenar modelos predictivos** (LSTM, CNN 1D) capaces de predecir niveles de PM2.5 y NO₂ a 24–48 horas vista
4. **Detectar anomalías** y clasificar niveles de riesgo usando modelos de HuggingFace
5. **Crear un asistente vocal** que informe sobre la calidad del aire actual y predicha mediante NLP + TTS/ASR (AWS)
6. **Desplegar** todo el sistema como microservicios dockerizados con CI/CD



## Calendario de Trabajo (4 semanas)

> [!NOTE]
> Calendario realista para 1 persona. Cada semana tiene un entregable claro.

### Semana 1 — Fundamentos (27 abril → 3 mayo)
| Día | Tarea |
|-----|-------|
| Dom 27 | Configurar repositorio GitHub + Docker Compose base (PostgreSQL + ELK) |
| Lun 28 | Descargar dataset calidad del aire + EDA inicial en Jupyter |
| Mar 29 | Diseñar esquema PostgreSQL + cargar datos históricos |
| Mié 30 | Configurar Logstash pipeline para ingestar CSV → Elasticsearch |
| Jue 1 | Web scraping de datos meteorológicos (OpenWeather API / AEMET) |
| Vie 2 | Almacenar datos meteorológicos en MongoDB + cruce con datos aire |
| Sáb 3 | GitHub Actions: workflow de ingesta periódica (`ingesta.yml`) |

**🎯 Entregable S1**: Infraestructura completa dockerizada + datos cargados en todas las BBDD

### Semana 2 — Inteligencia Artificial (4 mayo → 10 mayo)
| Día | Tarea |
|-----|-------|
| Dom 4 | Preprocesado completo: limpieza, normalización, feature engineering |
| Lun 5 | Entrenamiento modelo LSTM para predicción PM2.5 |
| Mar 6 | Entrenamiento modelo CNN 1D para detección de patrones |
| Mié 7 | Ajuste de hiperparámetros + evaluación métricas (MAE, RMSE, R²) |
| Jue 8 | Modelo HuggingFace: clasificación de niveles de riesgo |
| Vie 9 | Comparativa de modelos (FC vs LSTM vs CNN) + visualización resultados |
| Sáb 10 | API Flask: endpoints de predicción |

**🎯 Entregable S2**: Modelos entrenados + API Flask funcionando

### Semana 3 — Servicios y Visualización (11 mayo → 17 mayo)
| Día | Tarea |
|-----|-------|
| Dom 11 | Kibana: dashboards de calidad del aire (mapas, series temporales, alertas) |
| Lun 12 | PowerBI: informe ejecutivo con KPIs |
| Mar 13 | NLP: generación automática de boletines en lenguaje natural |
| Mié 14 | AWS Polly (TTS): lectura de alertas por voz |
| Jue 15 | AWS Transcribe (ASR): consulta por voz al sistema |
| Vie 16 | Integración NLU: intención del usuario → respuesta del sistema |
| Sáb 17 | GitHub Actions: CI/CD pipeline (tests + build Docker) |

**🎯 Entregable S3**: Sistema completo end-to-end funcionando

### Semana 4 — Documentación y Pulido (18 mayo → 25 mayo)
| Día | Tarea |
|-----|-------|
| Dom 18 | Redacción memoria: capítulos 1-2 (objetivos + diseño) |
| Lun 19 | Redacción memoria: capítulo 3 (desarrollo — ingesta + almacenamiento) |
| Mar 20 | Redacción memoria: capítulo 3 cont. (modelos IA + servicios) |
| Mié 21 | Redacción memoria: capítulo 4 (evaluación + resultados) |
| Jue 22 | Redacción memoria: capítulo 5 + referencias + anexos |
| Vie 23 | Revisión ortográfica + formato (Arial 11pt, márgenes, etc.) |
| Sáb 24 | Preparar presentación (10 min) + ensayo |
| **Dom 25** | **📤 ENTREGA MEMORIA** |

**🎯 Entregable S4**: Memoria completa + presentación + código empaquetado


## Fuentes de Datos

| Fuente | URL | Uso |
|--------|-----|-----|
| Calidad del Aire (principal) | [OpenData VLC](https://opendata.vlci.valencia.es/dataset/hourly-air-quality-data-since-2016) | Dataset principal — series temporales horarias |
| Estaciones contaminación (geolocalización) | [OpenData VLC](https://opendata.vlci.valencia.es/dataset/estacions-contaminacio-atmosferiques-estaciones-contaminacion-atmosfericas) | Ubicación geográfica de las estaciones |
| Datos meteorológicos | [OpenWeather API](https://openweathermap.org/api) o [AEMET OpenData](https://opendata.aemet.es/) | Enriquecimiento con datos meteo (web scraping) |
| Sensor de ruido Russafa | [OpenData VLC](https://opendata.vlci.valencia.es/dataset/t251234-daily) | Dato complementario para correlación ruido-contaminación |
| Emisiones GEI Valencia | [OpenData VLC](https://opendata.vlci.valencia.es/dataset/gei-emissions-data-in-valencia) | Contexto macro de emisiones |
