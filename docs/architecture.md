# Arquitectura de AirVLC

## Vision general

AirVLC sigue un patron de **arquitectura por capas** con cinco niveles de responsabilidad:

```
+---------------------------------------------------------------+
|                   CAPA DE VISUALIZACION                       |
|   Flutter App (iOS + Android)  |  Kibana  |  Power BI         |
+---------------------------------------------------------------+
                              |
+---------------------------------------------------------------+
|                    CAPA DE SERVICIOS                          |
|   Flask REST API v1/v2  |  AWS Lex/Polly/Transcribe          |
+---------------------------------------------------------------+
                              |
+---------------------------------------------------------------+
|               CAPA DE INTELIGENCIA ARTIFICIAL                 |
|   LSTM-Attention-Multi  |  Pipeline preprocesado              |
|   Modelos comparativos  |  Clasificacion riesgo OMS           |
+---------------------------------------------------------------+
                              |
+---------------------------------------------------------------+
|              CAPA DE ALMACENAMIENTO POLIGLOTA                 |
|   PostgreSQL  |  MongoDB Atlas  |  Elasticsearch   |
+---------------------------------------------------------------+
                              |
+---------------------------------------------------------------+
|                  CAPA DE INGESTA DE DATOS                     |
|   Portal Ajuntament (historico 2016-2021)                     |
|   GVA RVVCCA WFS (tiempo real)                                |
|   WAQI (redundancia)                                          |
|   AEMET / OpenWeatherMap (meteorologia)                       |
|   GitHub Actions (cron horario)                               |
+---------------------------------------------------------------+
```

## Principios de diseno

1. **Separacion de responsabilidades**: cada capa cumple una unica funcion.
2. **Sustituibilidad**: cualquier componente puede reemplazarse sin afectar al resto.
3. **Reproducibilidad**: todo el stack se orquesta con Docker Compose.
4. **Despliegue progresivo**: las capas inferiores funcionan de forma independiente.

## Flujo de datos

1. **Captura horaria**: GitHub Actions ejecuta los clientes de ingesta cada hora.
2. **Validacion y limpieza**: deteccion de valores fuera de rango, imputacion de huecos cortos.
3. **Persistencia**: registro en MongoDB Atlas con metadatos de calidad.
4. **Prediccion**: modelo LSTM-Attention-Multi genera predicciones a 24/48/72h.
5. **Verificacion**: tracker de fiabilidad compara predicciones con valores reales.
6. **Exposicion**: API REST sirve resultados a la app movil y dashboards.

## Mapa de componentes por carpeta

| Carpeta | Capa | Contenido |
|---|---|---|
| `src/ingestion/` | Ingesta | Clientes GVA, WAQI, AEMET, OpenWeather |
| `src/ml/` | IA | Modelo, preprocesado, tracker, scalers |
| `src/api/` | Servicios | Flask REST API v1 + v2 |
| `src/services/` | Servicios | Orquestador chatbot (Lex, Polly, Transcribe) |
| `app/lib/` | Visualizacion | App Flutter multiplataforma |
| `docker/` | Infraestructura | Configuracion Docker, Logstash |
| `.github/workflows/` | CI/CD | 4 workflows (tests, lint, flutter, ingesta) |

## Almacenamiento poliglota

| Motor | Uso |
|---|---|
| PostgreSQL | Series temporales historicas, consultas analiticas |
| MongoDB Atlas | Predicciones, alertas, datos semiestructurados en tiempo real |
| Elasticsearch | Indexacion para busqueda y dashboards Kibana |
