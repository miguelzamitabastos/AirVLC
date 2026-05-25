<div align="center">

# AirVLC

### Sistema inteligente de predicción y monitorización de la calidad del aire en València

**Modelo LSTM con atención + App multiplataforma + Asistente conversacional por voz**

[![License: MIT](https://img.shields.io/badge/Licencia-MIT-blue.svg)](LICENSE)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.20285645.svg)](https://doi.org/10.5281/zenodo.20285645)
[![Data License: CC BY 4.0](https://img.shields.io/badge/Datos-CC--BY--4.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Demo en YouTube](https://img.shields.io/badge/Demo-YouTube-red?logo=youtube)](https://youtu.be/13AB3dWDQJw)
[![Python 3.11](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![Flutter 3.x](https://img.shields.io/badge/Flutter-3.x-02569B.svg)](https://flutter.dev/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.x-FF6F00.svg)](https://www.tensorflow.org/)
[![CI](https://github.com/miguelzamitabastos/AirVLC/actions/workflows/tests.yml/badge.svg)](https://github.com/miguelzamitabastos/AirVLC/actions)

</div>

---

> **🟦 Resum en valencià.** AirVLC és un sistema de monitorització i predicció de la qualitat de l'aire a la ciutat de València que combina un model d'aprenentatge profund (LSTM amb atenció), una app mòbil multiplataforma (iOS i Android) i un assistent conversacional per veu. Utilitza les dades obertes oficials del Portal de Dades Obertes de l'Ajuntament de València i ofereix prediccions a 24, 48 i 72 hores per a tres contaminants crítics (PM₂.₅, NO₂, O₃) en les set estacions de la xarxa RVVCCA del municipi. Projecte presentat als **Premis de Dades Obertes i Periodisme de Dades de l'Ajuntament de València 2026** (categoria *Dades Obertes*).

**Recursos publicados**

- **Demo en vídeo**: [YouTube — AirVLC](https://youtu.be/13AB3dWDQJw)
- **Dataset preprocesado (Zenodo)**: [https://doi.org/10.5281/zenodo.20285645](https://doi.org/10.5281/zenodo.20285645)

---

## Tabla de contenidos

- [De qué va este proyecto](#de-qué-va-este-proyecto)
- [Capturas de la aplicación](#capturas-de-la-aplicación)
- [El hallazgo que dio forma al proyecto](#el-hallazgo-que-dio-forma-al-proyecto)
- [Casos de uso reales](#casos-de-uso-reales)
- [Arquitectura técnica](#arquitectura-técnica)
- [Resultados del modelo](#resultados-del-modelo)
- [Instalación y ejecución](#instalación-y-ejecución)
- [Estructura del repositorio](#estructura-del-repositorio)
- [API REST — endpoints](#api-rest--endpoints)
- [Cómo replicar el entrenamiento desde cero](#cómo-replicar-el-entrenamiento-desde-cero)
- [Limitaciones conocidas](#limitaciones-conocidas)
- [Fuentes de datos](#fuentes-de-datos)
- [Licencias y cita](#licencias-y-cita)
- [Autoría y contexto](#autoría-y-contexto)

---

## De qué va este proyecto

**AirVLC** es un sistema integral de predicción y monitorización de la calidad del aire para la ciudad de València. Combina ciencia de datos avanzada, ingeniería de software multiplataforma y diseño centrado en la persona usuaria para ofrecer información accionable sobre tres de los contaminantes con mayor impacto sanitario: PM₂.₅, NO₂ y O₃.

El sistema se construye sobre las siete estaciones canónicas de la **Red Valenciana de Vigilancia y Control de la Contaminación Atmosférica (RVVCCA)** ubicadas en el municipio de València: Francia, Molí del Sol, Pista de Silla, Puerto Moll Trans. Ponent, Puerto València, Puerto llit antic Túria y Universidad Politécnica. Para cada una, el modelo `LSTM-Attention-Multi` produce predicciones horarias a 24, 48 y 72 horas, validadas con un protocolo de **walk-forward cross-validation** que garantiza robustez temporal.

Más allá del rigor técnico, el proyecto está pensado para **transformar datos abiertos en utilidad cotidiana**: una persona con asma que vive en una zona determinada de la ciudad puede recibir alertas tempranas antes de una superación de umbral OMS; alguien que practica deporte al aire libre puede planificar su ruta usando el planificador integrado; cualquier ciudadano o ciudadana puede consultar el estado actual y previsto del aire mediante un mapa interactivo, una conversación por voz o una serie temporal explicada paso a paso.

---

## Capturas de la aplicación

La aplicación es **nativa multiplataforma (iOS + Android)** mediante Flutter, con interfaz unificada en castellano e icono coherente con la identidad visual de la ciudad.

<table>
  <thead>
    <tr>
      <th align="center">🗺️ Mapa de Riesgo</th>
      <th align="center">📈 Serie temporal y predicción</th>
      <th align="center">💬 Asistente conversacional</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td align="center"><img src="docs/images/MapaIOS.png" alt="Mapa de riesgo en iOS" width="240"/></td>
      <td align="center"><img src="docs/images/SerieTemporalIOS.png" alt="Serie temporal en iOS" width="240"/></td>
      <td align="center"><img src="docs/images/ChatIOS.png" alt="Chat en iOS" width="240"/></td>
    </tr>
    <tr>
      <td align="center"><sub><b>iOS</b></sub></td>
      <td align="center"><sub><b>iOS</b></sub></td>
      <td align="center"><sub><b>iOS</b></sub></td>
    </tr>
    <tr>
      <td align="center"><img src="docs/images/MapaAndroid.png" alt="Mapa de riesgo en Android" width="240"/></td>
      <td align="center"><img src="docs/images/SerieTemporalAndroid.png" alt="Serie temporal en Android" width="240"/></td>
      <td align="center"><img src="docs/images/ChatAndroid.png" alt="Chat en Android" width="240"/></td>
    </tr>
    <tr>
      <td align="center"><sub><b>Android</b></sub></td>
      <td align="center"><sub><b>Android</b></sub></td>
      <td align="center"><sub><b>Android</b></sub></td>
    </tr>
  </tbody>
</table>

**Lo que la app permite hacer**:

- Visualizar el riesgo actual y previsto en las 7 estaciones de la RVVCCA sobre un mapa interactivo de OpenStreetMap, filtrable por contaminante (PM₂.₅, NO₂, O₃) y horizonte (ahora / +24h / +48h / +72h).
- Consultar la serie temporal histórica (–72h) junto a la predicción futura (+72h) por estación y contaminante, con aviso explícito de incertidumbre.
- Conversar con el asistente AirVLC mediante texto o voz para preguntar dónde hay más contaminación, qué estación es más segura, si se puede salir a pasear, etc.
- Definir un **perfil de salud personal** (asma, embarazo, edad pediátrica, deportista) que adapta las recomendaciones.
- Configurar **alertas personalizadas** y recibir notificaciones cuando una estación supere los umbrales OMS.
- Planificar **rutas saludables** entre dos puntos minimizando exposición.

---

## El hallazgo que dio forma al proyecto

Durante la fase de exploración de datos del proyecto detectamos que el dataset oficial **"Datos horarios de calidad del aire desde 2016"** del Portal de Datos Abiertos del Ayuntamiento de València **lleva sin actualizarse desde el 31 de diciembre de 2021**. La ficha del propio dataset declara fecha de actualización 2022-03-31 y el fichero descargable se titula `rvvcca.-datos-horarios-valencia-2016-2021-curt-cas.csv`.

Esto plantea un problema real para cualquier sistema que pretenda predecir calidad del aire en tiempo real: sin datos posteriores a 2021, no es posible entrenar modelos que reflejen el régimen actual post-COVID (ZBE de València, recuperación del tráfico, cambios estacionales, episodios extraordinarios como DANAs o calimas saharianas).

**La solución de AirVLC**:

1. **Histórico 2016-2021** desde el Portal del Ayuntamiento de València (fuente primaria, datos abiertos oficiales).
2. **Tiempo real 2026+** mediante ingesta automatizada propia desde la API WFS de la Generalitat Valenciana (TerraMapas) + WAQI como redundancia para estaciones no cubiertas, ejecutada cada hora vía GitHub Actions y almacenada en MongoDB Atlas.
3. **Reconocimiento explícito del gap 2022-2025** como hallazgo del proyecto y propuesta de mejora para el Portal de Datos Abiertos.

Esta arquitectura convierte una limitación del dataset oficial en una contribución del proyecto: visibilizar el problema y construir la infraestructura de continuidad que el ecosistema de datos abiertos del municipio necesita.

---

## Casos de uso reales

| Persona usuaria | Necesidad | Lo que AirVLC le ofrece |
|---|---|---|
| **Persona con asma** que vive cerca de Pista de Silla | Saber si puede salir a hacer recados por la mañana sin riesgo | Notificación temprana cuando la previsión a 24h supera el umbral OMS de NO₂ + recomendación de cambio horario |
| **Familia con bebé** en zona centro | Decidir si llevar al bebé al parque | Consulta al chat por voz: "¿cómo estará el aire mañana por la tarde en Viveros?" → respuesta hablada |
| **Persona deportista** entrenando para una carrera | Elegir ruta de entrenamiento al amanecer | Planificador de rutas que evita las estaciones con peor previsión |
| **Personal docente** en colegio cerca de avenida principal | Decidir si abrir ventanas del aula | Mapa de riesgo en tiempo real + serie temporal para identificar ventanas óptimas |
| **Investigación / periodismo de datos** | Acceder a serie histórica fiable y predicciones reproducibles | API REST pública + dataset publicado en Zenodo con DOI + notebooks reproducibles |

---

## Arquitectura técnica

```mermaid
flowchart LR
    subgraph "Fuentes de datos"
        A1["Portal Datos Abiertos<br/>Ayto. València<br/>(2016-2021)"]
        A2["GVA RVVCCA<br/>(tiempo real)"]
        A3["WAQI<br/>(redundancia)"]
        A4["AEMET / OpenWeather<br/>(meteorología)"]
    end

    subgraph "Ingesta y almacenamiento"
        B1["GitHub Actions<br/>(cada hora)"]
        B2["MongoDB Atlas"]
        B3["Dataset maestro<br/>master_dataset_v2.csv"]
    end

    subgraph "Modelo ML"
        C1["LSTM-Attention<br/>Multitarget"]
        C2["Walk-forward CV<br/>5 folds"]
        C3["Tracker fiabilidad<br/>(R² en vivo)"]
    end

    subgraph "API y servicios"
        D1["Flask REST API<br/>v1 + v2"]
        D2["AWS Lex<br/>(NLU)"]
        D3["AWS Polly<br/>(TTS)"]
        D4["AWS Transcribe<br/>(STT)"]
    end

    subgraph "Frontend"
        E1["Flutter App<br/>iOS + Android"]
        E2["Kibana<br/>(dashboards)"]
    end

    A1 --> B3
    A2 --> B1 --> B2 --> B3
    A3 --> B1
    A4 --> B1
    B3 --> C1
    C1 --> C2
    C1 --> D1
    C3 --> D1
    D1 --> E1
    D2 --> E1
    D3 --> E1
    D4 --> E1
    B2 --> E2
```

**Stack tecnológico**:

| Capa | Tecnología |
|---|---|
| **Modelo ML** | Python 3.11, TensorFlow/Keras, scikit-learn, LSTM con atención de Bahdanau |
| **Backend** | Flask, Gunicorn, MongoDB Atlas |
| **App móvil** | Flutter (Dart), Riverpod, GoRouter, flutter_map |
| **Asistente conversacional** | AWS Lex (NLU), AWS Polly (TTS), AWS Transcribe (STT) |
| **Infraestructura** | Docker Compose, PostgreSQL, Elasticsearch + Kibana, Logstash |
| **CI/CD** | GitHub Actions (4 workflows: ingesta horaria, tests, lint, tests Flutter) |
| **Datos** | Portal Datos Abiertos Ajuntament de València, GVA RVVCCA, WAQI, AEMET, OpenWeather |

---

## Resultados del modelo

El modelo `LSTM-Attention-Multi` se ha validado mediante **walk-forward cross-validation** de 5 folds (expanding window por estación, escalado refit en cada fold para no contaminar con el futuro).

### Métricas de referencia (paso a 1 hora)

| Contaminante | R² medio | R² std | MAE (µg/m³) | RMSE (µg/m³) |
|---|---:|---:|---:|---:|
| PM₂.₅ | **0.8711** | ±0.0149 | 1.82 | 3.26 |
| NO₂ | **0.8336** | ±0.0058 | 4.40 | 6.66 |
| O₃ | **0.8922** | ±0.0039 | 6.18 | 8.88 |
| **Promedio** | **0.8656** | ±0.0082 | — | — |

→ Detalles, tablas por fold y gráficos en [`notebooks/12_walk_forward_cv.ipynb`](notebooks/12_walk_forward_cv.ipynb).

### Calidad de los datos

El [notebook EDA de calidad](notebooks/eda/) cuantifica la cobertura del histórico, el porcentaje de NaN por estación y contaminante, y el porcentaje de días que superan los umbrales OMS 2021:

- **NO₂**: 36 % de días superan el umbral diario OMS (25 µg/m³)
- **PM₂.₅**: 25 % de días superan el umbral diario OMS (15 µg/m³)
- **O₃**: 0.2 % de días superan el umbral diario OMS (100 µg/m³)

### Monitorización en producción

El sistema incluye un **tracker de fiabilidad** que cada hora compara las predicciones almacenadas en MongoDB con los valores reales que llegan posteriormente, calculando MAE y R² sobre ventana móvil de 7 días por (contaminante, horizonte). Ver [`src/ml/prediction_tracker.py`](src/ml/prediction_tracker.py).

---

## Instalación y ejecución

### Requisitos previos

- Docker + Docker Compose
- Python 3.11+ (para ejecución local sin Docker)
- Flutter 3.x (solo para compilar la app)
- Credenciales de MongoDB Atlas (o instancia local)
- Credenciales AWS (solo para asistente conversacional)

### Opción A — Stack completo con Docker

```bash
git clone https://github.com/miguelzamitabastos/AirVLC.git
cd AirVLC

# Configurar variables de entorno (ver .env.example)
cp .env.example .env

# Levantar todos los servicios
docker compose up -d

# Comprobar estado
curl http://localhost:5000/api/v2/health
```

Servicios disponibles tras `docker compose up`:

| Servicio | URL |
|---|---|
| API Flask (v1 + v2) | <http://localhost:5000> |
| Kibana (dashboards) | <http://localhost:5601> |
| Elasticsearch | <http://localhost:9200> |
| PostgreSQL | `localhost:5432` |

### Opción B — Solo la API en local

```bash
pip install -r requirements.txt
python -m src.api.app
```

### Opción C — Compilar la app Flutter

```bash
cd app
flutter pub get
flutter run                 # ejecuta en dispositivo conectado
flutter build apk           # genera APK para Android
flutter build ios           # genera para iOS (requiere Mac + Xcode)
```

**Probar alertas reales sin esperar contaminación alta en Valencia:** al comprobar reglas (al abrir «Mis alertas», refrescar o cada 15 min), la app sigue mostrando datos reales en las tarjetas pero trata como «contaminación alta» la estación indicada solo para disparar la notificación (mismo título y lógica que en producción).

```bash
flutter run --profile \
  --dart-define=AIRVLC_BASE_URL=http://127.0.0.1:5001 \
  --dart-define=AIRVLC_ALERT_SIM_STATION=Francia \
  --android-skip-build-dependency-validation
```

Sustituye `Francia` por una estación a la que tengas una regla activa (`Francia`, `Molí del Sol`, `Pista de Silla`, etc.).

Opcional: notificación directa tras N segundos sin pasar por el polling: `--dart-define=AIRVLC_ALERT_SIM_DELAY_SEC=15`.

Código: `app/lib/features/subscriptions/subscription_alert_simulation.dart`.

---

## Estructura del repositorio

```
AirVLC/
├── app/                          App Flutter (iOS + Android + Web + Linux)
│   ├── lib/
│   │   ├── core/                 Cliente API, voz, storage, notificaciones
│   │   └── features/             9 pantallas funcionales
│   └── test/                     Tests Flutter
├── src/
│   ├── api/                      API REST Flask (v1 + v2 multitarget)
│   ├── ingestion/                Clientes de GVA, WAQI, AEMET, OpenWeather
│   ├── ml/                       Pipelines de modelo, dataset, scalers, tracker
│   ├── scripts/                  Scripts CLI (ingesta, predicción, indexación)
│   └── services/                 Lex + Polly + Transcribe + orquestador chatbot
├── notebooks/                    Notebooks de exploración, entrenamiento y validación
│   ├── 11_v2_Colab_Multitarget.ipynb        ← Modelo final
│   ├── 12_walk_forward_cv.ipynb             ← Validación cross-temporal
│   └── eda/                                  ← EDA de calidad de datos
├── docker/                       Configuración Docker (Logstash, GPU compose)
├── tests/                        Tests Python (API + ingestion + ML)
├── docs/                         Documentación complementaria
│   └── images/                   Capturas e imágenes del README
├── .github/workflows/            GitHub Actions (ingesta, tests, lint)
├── docker-compose.yml            Orquestación de servicios
├── requirements.txt              Dependencias Python
├── CITATION.cff                  Información de cita
└── LICENSE                       Licencia MIT
```

### Guía rápida de notebooks

Los notebooks **principales del producto final** son:

- [`11_v2_Colab_Multitarget.ipynb`](notebooks/11_v2_Colab_Multitarget.ipynb) — Entrenamiento del modelo final `LSTM-Attention-Multi` con salida multitarget.
- [`12_walk_forward_cv.ipynb`](notebooks/12_walk_forward_cv.ipynb) — Validación walk-forward de 5 folds.
- [`eda/03_eda_quality.ipynb`](notebooks/eda/) — EDA de calidad: NaN, cobertura temporal, umbrales OMS, calibración del modelo.

Los notebooks **04 al 10** documentan la fase de experimentación (búsqueda de hiperparámetros, comparación de arquitecturas, ablation studies). Se conservan en el repositorio como **registro histórico del recorrido metodológico**.

---

## API REST — endpoints

API v2 (`/api/v2/...`) — la usada por la app:

| Endpoint | Método | Función |
|---|---|---|
| `/api/v2/health` | GET, HEAD | Comprobación de salud del servicio |
| `/api/v2/health/freshness` | GET | Antigüedad del último dato real disponible |
| `/api/v2/predict` | POST | Predicción multitarget (PM₂.₅, NO₂, O₃) |
| `/api/v2/risk` | POST | Clasificación de riesgo según umbrales OMS |
| `/api/v2/chat` | POST | Asistente conversacional (Lex + LSTM) |
| `/api/v2/profile/recommend` | POST | Recomendación personalizada por perfil de salud |
| `/api/v2/route` | POST | Planificador de ruta saludable |
| `/api/v2/map` | GET | Datos agregados para mapa de riesgo |
| `/api/v2/timeseries` | GET | Serie temporal histórica + predicción |
| `/api/v2/stations` | GET | Listado y metadatos de las 7 estaciones |
| `/api/v2/ranking` | GET | Ranking de estaciones por nivel de riesgo |

API v1 (`/api/v1/...`) — legacy, mantiene compatibilidad con clientes antiguos.

---

## Cómo replicar el entrenamiento desde cero

1. **Descargar el dataset histórico oficial** desde el Portal de Datos Abiertos del Ayuntamiento de València: <https://opendata.vlci.valencia.es/dataset/hourly-air-quality-data-since-2016>
2. **Ejecutar el pipeline de preparación**:
   ```bash
   python -m src.ml.prepare_colab_dataset_v2 \
          --input data/raw/rvvcca-2016-2021.csv \
          --output data/processed/master_dataset_colab_v2.csv
   ```
3. **Abrir el notebook de entrenamiento** [`notebooks/11_v2_Colab_Multitarget.ipynb`](notebooks/11_v2_Colab_Multitarget.ipynb) (recomendable Google Colab con GPU).
4. **Validar con walk-forward CV** ejecutando [`notebooks/12_walk_forward_cv.ipynb`](notebooks/12_walk_forward_cv.ipynb). Tiempo estimado: ~60 minutos en GPU T4.
5. **Análisis de calidad** con [`notebooks/eda/03_eda_quality.ipynb`](notebooks/eda/).

La semilla aleatoria utilizada es `SEED=42`. Los hiperparámetros del modelo final están documentados en la Model Card del proyecto.

---

## Limitaciones conocidas

Por **transparencia técnica** y respeto a las personas usuarias, declaramos explícitamente las limitaciones del sistema:

- **Gap 2022-2025 en el histórico oficial**: el modelo está entrenado con datos 2016-2021 porque el Portal de Datos Abiertos del Ayuntamiento no publica históricos horarios posteriores. La ingesta automatizada de GVA + WAQI aporta los datos de tiempo real 2026+, pero existe una discontinuidad documentada.
- **Predicción multi-paso recursiva**: la app muestra predicciones a 24h, 48h y 72h obtenidas por predicción recursiva. La precisión se degrada con el horizonte. La app comunica este hecho mediante el aviso explícito *"R²≈0.86. La precisión disminuye a mayor horizonte temporal"*.
- **AWS en cuenta educativa**: el asistente conversacional usa AWS Lex/Polly/Transcribe en una cuenta AWS Academy con **credenciales que caducan cada 3-4 horas**. En producción real requeriría migración a Free Tier o cuenta IAM permanente. La integración técnica es funcional y demostrable durante la ventana de credenciales activas.
- **Cobertura geográfica**: las 7 estaciones de la RVVCCA no cubren homogéneamente el área metropolitana. Barrios sin estación cercana requieren extrapolación con incertidumbre creciente.
- **No desplegado en tienda**: la app es **funcional y compilable** para iOS y Android, pero no se distribuye actualmente en App Store ni Google Play (el proyecto es académico, no comercial). La compilación local con `flutter build` produce un APK/IPA funcional.
- **Sin cuantificación de incertidumbre por intervalos**: las predicciones son valores puntuales, no intervalos de confianza. Identificada como mejora futura mediante modelos bayesianos o ensembles bootstrap.

---

## Fuentes de datos

Todas las fuentes utilizadas son **abiertas y atribuidas explícitamente**:

| Fuente | Licencia | Uso en el proyecto |
|---|---|---|
| **Portal de Datos Abiertos Ajuntament de València** ([opendata.vlci.valencia.es](https://opendata.vlci.valencia.es)) | CC-BY-4.0 | Dataset principal histórico RVVCCA 2016-2021 |
| **Generalitat Valenciana — RVVCCA WFS** ([mediambient.gva.es](https://mediambient.gva.es)) | Reutilización pública | Ingesta tiempo real 2026+ |
| **World Air Quality Index** ([waqi.info](https://waqi.info)) | API pública con token | Redundancia para estaciones no cubiertas por GVA |
| **AEMET OpenData** ([opendata.aemet.es](https://opendata.aemet.es)) | Reutilización pública con cita | Datos meteorológicos |
| **OpenWeatherMap** | Free Tier | Meteorología complementaria |

---

## Licencias y cita

- **Código**: [MIT License](LICENSE)
- **Datos derivados y modelos entrenados**: CC-BY-4.0
- **Dataset publicado**: [https://doi.org/10.5281/zenodo.20285645](https://doi.org/10.5281/zenodo.20285645) (Zenodo, CC-BY-4.0)
- **Demo del proyecto**: [https://youtu.be/13AB3dWDQJw](https://youtu.be/13AB3dWDQJw)

Si utilizas AirVLC en investigación o proyectos derivados, por favor cita el trabajo:

```bibtex
@software{crespi_airvlc_2026,
  author = {Crespí, Miguel Z. and AirVLC Project},
  title = {{AirVLC: Sistema de predicción y monitorización de calidad
          del aire para València}},
  year = {2026},
  url = {https://github.com/miguelzamitabastos/AirVLC},
  note = {Premis de Dades Obertes i Periodisme de Dades de l'Ajuntament
          de València 2026}
}
```

Ver [`CITATION.cff`](CITATION.cff) para formato Citation File Format.

---

## Autoría y contexto

**Autor**: Miguel Zamit Monsalve
**Centro**: Curso de Especialización en Inteligencia Artificial y Big Data — IES Abastos, València
**Curso**: 2025-2026

Este proyecto se desarrolla simultáneamente como:

1. **Trabajo Final de Máster** del programa de Máster en IA y Big Data.
2. **Candidatura a los Premios de Datos Abiertos y Periodismo de Datos del Ayuntamiento de València 2026**, en la categoría **Dades Obertes**.

### Agradecimientos

- Al **Ayuntamiento de València** por mantener el Portal de Datos Abiertos y promover la cultura de la transparencia mediante esta convocatoria de premios.
- A la **Generalitat Valenciana** y a la red **RVVCCA** por la operación continuada de las estaciones de medida.
- Al **claustro del IES Abastos** por la formación y el acompañamiento del proyecto.

---

<div align="center">

**¿Preguntas, sugerencias o colaboración?**
[Abrir issue](https://github.com/miguelzamitabastos/AirVLC/issues) · [Contacto](https://github.com/miguelzamitabastos)

*Hecho con 🧡 a la qualitat de l'aire de València.*

</div>