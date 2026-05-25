# 3. Originalidad e innovacion

Este apartado responde al **criterio de originalidad e innovacion** del concurso.

## 3.1 Hallazgo del gap 2022-2025 en datos abiertos

Durante el analisis exploratorio se detecto que el dataset *Datos horarios de calidad del aire desde 2016* del Portal de Datos Abiertos del Ajuntament de Valencia no incorpora registros posteriores al 31 de diciembre de 2021. En lugar de ocultar esta limitacion, el proyecto la documenta de forma explicita y propone una solucion tecnica replicable:

- Ingesta horaria automatizada desde la API WFS de la Generalitat Valenciana (fuente primaria) y desde WAQI (redundancia).
- Reconstruccion del flujo 2026 en adelante en MongoDB (`aire_realtime`).
- Publicacion del dataset maestro preprocesado en Zenodo para reutilizacion comunitaria.

**Evidencia**: `docs/data_sources.md`, `src/ingestion/gva_rvvcca_csv_client.py`, workflow `.github/workflows/ingesta.yml`.

## 3.2 Modelo LSTM-Attention multitarget

Se ha desarrollado un modelo `LSTM-Attention-Multi` que predice simultaneamente PM2.5, NO2 y O3 a partir de 24 horas de contexto, con mecanismo de atencion de Bahdanau. La validacion temporal usa walk-forward CV (no particion aleatoria), evitando contaminacion con informacion del futuro.

**Evidencia**: `notebooks/11_v2_Colab_Multitarget.ipynb`, `notebooks/12_walk_forward_cv.ipynb`, `docs/model_card.md`.

| Contaminante | R² medio (walk-forward) |
|---|---:|
| PM2.5 | 0,871 |
| NO2 | 0,834 |
| O3 | 0,892 |

## 3.3 Asistente conversacional multimodal

Integracion de AWS Lex (comprension del lenguaje), Polly (sintesis de voz) y Transcribe (reconocimiento del habla) mediante el orquestador `src/services/chatbot_orchestrator_v2.py`. Permite consultar la calidad del aire en lenguaje natural y recibir recomendaciones adaptadas al perfil de salud de la persona usuaria.

## 3.4 Tracker de fiabilidad en produccion

Componente poco habitual en proyectos academicos: compara predicciones historicas (`predictions_history`) con valores reales (`aire_realtime`) y acumula metricas en `prediction_accuracy` con ventana movil de siete dias. Cierra el ciclo prediccion-comprobacion-deteccion de deriva.

**Evidencia**: `src/ml/prediction_tracker.py`.

## 3.5 Arquitectura poliglota integrada

Ingesta multi-fuente, almacenamiento en PostgreSQL, MongoDB, Redis y Elasticsearch, visualizacion en Kibana, orquestacion con Node-RED y exposicion mediante API REST v2 y app Flutter (`docker compose up -d`). Capturas de la app en `docs/images/` y Anexo A de la memoria IES.
