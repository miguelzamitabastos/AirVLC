# Anexo D - Mapeo con los criterios del concurso

Este anexo se proporciona como apoyo a la candidatura paralela del proyecto a los Premios de Datos Abiertos y Periodismo de Datos del Ajuntament de València 2026. Su función es cruzar de manera explícita los criterios oficiales de valoración del concurso con las evidencias técnicas y documentales presentes en este proyecto.

La Tabla D.1 resume el mapeo. Las evidencias citadas son rutas a ficheros del repositorio público o a secciones del cuerpo principal de esta memoria.

**Tabla D.1 - Criterios del concurso frente a evidencias del proyecto**

| Criterio del concurso | Evidencia en AirVLC |
|---|---|
| Uso de datos abiertos del Ajuntament de València | Dataset *Datos horarios de calidad del aire desde 2016* del Portal de Datos Abiertos, integrado en la base histórica del proyecto. |
| Aporte original o ampliación del dataset | Ingesta automatizada complementaria desde la API WFS de la Generalitat Valenciana y desde WAQI para reconstruir el flujo posterior a 2021, publicada como dataset en Zenodo. |
| Calidad técnica del tratamiento de datos | Pipeline de preprocesado documentado (`src/ml/prepare_colab_dataset_v2.py`), validación walk-forward CV con cinco folds y tracker de fiabilidad en producción (`src/ml/prediction_tracker.py`). |
| Transparencia y trazabilidad | Repositorio público en GitHub con licencia MIT, Model Card siguiendo el estándar de Mitchell et al. (2019), DOI persistente en Zenodo para el dataset y documentación de las limitaciones en el Capítulo 4.5. |
| Utilidad pública y aplicabilidad | Aplicación móvil multiplataforma con casos de uso ciudadanos concretos: alertas personalizadas, planificador de rutas saludables, asistente conversacional accesible. |
| Viabilidad y replicabilidad | Orquestación completa con Docker Compose (`docker compose up -d`), CI/CD con cuatro workflows de GitHub Actions y tests automatizados. |
| Innovación tecnológica | Combinación de LSTM con atención de Bahdanau para predicción multitarget, integración nativa con tres servicios de AWS para conversación multimodal y monitorización continua del drift del modelo en producción. |
| Comunicación y accesibilidad | Asistente conversacional con entrada y salida por voz mediante AWS Polly y AWS Transcribe, aplicación móvil compilable para iOS y Android con la misma base de código. |
| Cumplimiento del marco legal | Licencias compatibles (MIT para el código y CC-BY-4.0 para el dataset), respeto del *Open Data Charter* y trazabilidad de las fuentes originales. |

La memoria-resumen específica para el concurso, redactada conforme al límite de páginas establecido en las bases oficiales, se entrega como documento independiente.
