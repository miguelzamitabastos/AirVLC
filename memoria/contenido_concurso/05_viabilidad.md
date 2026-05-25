# 5. Viabilidad y calidad del tratamiento de datos

Este apartado responde al **criterio de viabilidad y calidad del tratamiento de datos** del concurso.

## 5.1 Validacion temporal rigurosa

Protocolo walk-forward cross-validation: 5 folds, expanding window por estacion, escalado `MinMaxScaler` reajustado en cada fold. Resultados agregados:

| Contaminante | R² medio | R² std | MAE (µg/m³) |
|---|---:|---:|---:|
| PM2.5 | 0,8711 | ± 0,0149 | 1,82 |
| NO2 | 0,8336 | ± 0,0058 | 4,40 |
| O3 | 0,8922 | ± 0,0039 | 6,18 |

La desviacion entre folds es inferior a 0,015 puntos de R², lo que descarta resultados artefacto de una particion favorable.

**Evidencia**: `notebooks/12_walk_forward_cv.ipynb`, `docs/walk-forward.md`.

## 5.2 Calidad y trazabilidad de los datos

- EDA documentado en `notebooks/eda/` (cobertura, NaN por estacion, superacion de umbrales OMS).
- Pipeline de preprocesado versionado: `src/ml/prepare_colab_dataset_v2.py`.
- Diccionario de datos y manifest en `zenodo/data_dictionary.csv` y `zenodo/manifest.txt`.

## 5.3 Monitorizacion continua

El tracker de fiabilidad (`src/ml/prediction_tracker.py`) calcula MAE, RMSE y R² sobre ventana movil de 7 dias comparando predicciones almacenadas con valores reales. Se ejecuta en el cron horario de GitHub Actions (`ingesta.yml`).

## 5.4 Model Card y documentacion tecnica

Model Card siguiendo Mitchell et al. (2019) en `docs/model_card.md`: arquitectura, limitaciones, metricas, uso previsto y riesgos conocidos.

## 5.5 Replicabilidad operativa

- **Docker Compose**: PostgreSQL, MongoDB, Redis, Elasticsearch, Kibana, Logstash, Node-RED y API en un solo comando.
- **CI/CD**: cuatro workflows (tests Python, tests Flutter, lint, ingesta horaria).
- **Tests automatizados**: `tests/api/`, `tests/ml/`, `tests/ingestion/`.

Cualquier persona evaluadora puede clonar el repositorio, configurar las variables de entorno documentadas y reproducir el entorno completo sin dependencias propietarias en el nucleo del sistema (salvo credenciales AWS para el asistente conversacional, documentadas como limitacion).
