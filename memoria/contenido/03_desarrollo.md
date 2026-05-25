# 3. Desarrollo del proyecto

En este capítulo se describe cómo se ha implementado cada una de las partes diseñadas en el capítulo anterior. El recorrido sigue el mismo orden lógico que el flujo de procesamiento del dato, desde la ingesta inicial hasta la integración continua y el despliegue, pasando por el análisis exploratorio, el modelo predictivo, la validación temporal, la API, la aplicación móvil, el asistente conversacional y la monitorización en producción.

## 3.1 Ingesta y preparación de datos

La ingesta de datos en AirVLC se ha resuelto con un esquema multicapa que combina una fuente histórica oficial con varias fuentes complementarias en tiempo real.

La **fuente histórica primaria** es el dataset *Datos horarios de calidad del aire desde 2016* del Portal de Datos Abiertos del Ajuntament de València, accesible a través de su plataforma CKAN VLCi. Se trata de un fichero CSV de 449.026 registros horarios que cubre todas las estaciones del municipio entre 2016 y 2021, con todas las variables de contaminación, meteorología y metadatos asociados. Este fichero constituye la base de entrenamiento y validación del modelo predictivo, y es el dato que da soporte al análisis exploratorio del Capítulo 3.2.

Durante la fase de exploración se identificó que **el dataset oficial no se actualiza desde el 31 de diciembre de 2021**, hecho declarado en la ficha del propio dataset (última actualización 2022-03-31) y reflejado en el nombre del fichero descargable, que se titula `rvvcca.-datos-horarios-valencia-2016-2021-curt-cas.csv`. Este hallazgo se documenta con detalle en el Capítulo 4 y constituye una de las aportaciones diferenciales del proyecto.

Para resolver la falta de actualización en producción, AirVLC ha implementado clientes propios contra fuentes complementarias:

- El cliente `gva_rvvcca_csv_client.py`, alojado en `src/ingestion/`, obtiene el dato horario actualizado directamente desde el servicio cartográfico TerraMapas de la Generalitat Valenciana, que opera la misma red de estaciones.
- El cliente `waqi_client.py` actúa como redundancia y cubre los casos en los que la API de la Generalitat presenta indisponibilidad puntual.
- Los clientes meteorológicos `aemet_client.py` y `openweather_client.py` aportan las variables ambientales necesarias para alimentar el modelo cuando se opera fuera del periodo histórico.

El **pipeline de preparación de datos** se ha implementado en el script `src/ml/prepare_colab_dataset_v2.py`, que realiza las siguientes transformaciones sobre el dato bruto:

- Ordenación cronológica estricta por estación.
- Imputación de huecos cortos por interpolación lineal cuando la distancia entre dos lecturas consecutivas no supera la hora. Los huecos largos no se rellenan: las secuencias que los atraviesan se descartan.
- Generación de features cíclicas para hora y mes mediante codificación seno-coseno.
- Generación de la flag binaria `is_fallas`, que marca con valor uno los registros que caen dentro del periodo oficial de Fallas de València.
- Construcción de lags autorregresivos a una, tres, seis y veinticuatro horas para los tres contaminantes objetivo.
- Construcción de medias móviles a seis, doce y veinticuatro horas para los tres contaminantes objetivo.

Finalmente, sobre la red de la RVVCCA se han seleccionado las **siete estaciones canónicas** del término municipal de València que se utilizan en el modelo: Francia, Molí del Sol, Pista de Silla, Puerto Moll Trans. Ponent, Puerto València, Puerto llit antic Túria y Universidad Politécnica.

## 3.2 Análisis exploratorio

El análisis exploratorio de datos se ha realizado en el notebook `notebooks/eda/03_eda_quality.ipynb`, ejecutable de manera independiente y publicado en el repositorio. Su objetivo es triple: caracterizar la distribución de los contaminantes, evaluar la calidad y cobertura temporal de las estaciones, y detectar de manera explícita el gap del dataset oficial.

En el análisis de **distribución de los tres contaminantes** se han representado los histogramas correspondientes a PM2.5, NO2 y O3, junto con los umbrales recomendados por la Organización Mundial de la Salud. Las cifras obtenidas son las siguientes:

- El **36,17 %** de los días registrados superan el umbral OMS de NO2.
- El **24,70 %** de los días registrados superan el umbral OMS de PM2.5.
- El **0,23 %** de los días registrados superan el umbral OMS de O3.

Estas cifras revelan que el principal problema sanitario asociado a la calidad del aire de València se concentra en NO2 y en PM2.5, mientras que el ozono troposférico mantiene niveles globalmente aceptables. Esta información ha guiado el diseño del sistema de alertas y la prioridad de los avisos personalizados de la aplicación móvil.

En el análisis de **cobertura temporal por estación** se ha generado un mapa de calor que representa, para cada estación, el porcentaje de horas con dato disponible a lo largo del periodo cubierto. Los resultados son heterogéneos: la estación de Universidad Politécnica supera el 99 % de cobertura, lo que la convierte en la más fiable; en el extremo opuesto, la estación de Puerto València presenta solo un 4,9 % de cobertura, por su incorporación tardía a la red de medición. Esta heterogeneidad se ha tenido en cuenta a la hora de construir las secuencias de entrada del modelo, ya que las estaciones con menor cobertura aportan menos información a los primeros folds de la validación walk-forward.

Por último, el análisis ha permitido **detectar visualmente el gap 2022-2025** en el calendario de cobertura: la representación temporal muestra de manera inequívoca un corte limpio el 31 de diciembre de 2021, sin registros posteriores en la fuente del Ajuntament. Esta detección, que en una memoria académica podría haberse quedado en una nota a pie de página, se ha convertido en una de las aportaciones del proyecto, tal como se describe en el Capítulo 4.

## 3.3 Modelo de aprendizaje profundo

El modelo predictivo elegido para AirVLC es una red neuronal recurrente con mecanismo de atención y salida multitarget, identificada en el código como `LSTM-Attention-Multi`. Su entrenamiento se documenta en el notebook `notebooks/11_v2_Colab_Multitarget.ipynb`, y el resumen exhaustivo de su comportamiento se encuentra en el documento `docs/model_card.md`, redactado siguiendo el formato propuesto por Mitchell et al. (2019) en *Model Cards for Model Reporting*.

### Arquitectura

El modelo recibe como entrada una secuencia de 24 horas con N features por paso temporal (contaminantes objetivo en sus distintos lags, medias móviles, variables meteorológicas y codificación cíclica del calendario). La arquitectura concreta se desglosa a continuación:

- Capa de entrada de forma `(seq_len = 24, n_features)`.
- Primera capa LSTM de 128 unidades con `return_sequences = True`, seguida de un Dropout de 0,2 para regularización.
- Segunda capa LSTM de 64 unidades con `return_sequences = True`, seguida de un Dropout de 0,2.
- Capa de atención de Bahdanau con 64 unidades, que pondera los pasos temporales según su relevancia para la predicción.
- Capa Dense de 32 unidades con activación ReLU.
- Capa Dense final de 3 unidades, que produce la salida multitarget simultánea para PM2.5, NO2 y O3.

La salida multitarget permite que el modelo aproveche las **correlaciones químicas y temporales** entre los tres contaminantes durante el entrenamiento, lo que en la práctica se traduce en un mejor rendimiento global respecto a entrenar tres modelos individuales independientes.

### Hiperparámetros y protocolo de entrenamiento

Los hiperparámetros utilizados en el entrenamiento son los siguientes:

- Optimizador Adam con tasa de aprendizaje inicial `1e-3`.
- Función de pérdida MSE evaluada sobre el espacio escalado mediante `MinMaxScaler`.
- Tamaño de batch igual a 128.
- Número máximo de épocas igual a 60.
- Mecanismo de `EarlyStopping` con paciencia de 8 épocas sobre la métrica de validación.
- Mecanismo de `ReduceLROnPlateau` con paciencia de 4 épocas y factor de reducción 0,5.
- Semilla aleatoria fijada a 42 en todos los marcos (NumPy, TensorFlow y Python `random`) para garantizar la reproducibilidad.

El `MinMaxScaler` se ajusta exclusivamente con datos de entrenamiento de cada fold, sin contaminación con el futuro: esto es especialmente relevante en la validación walk-forward, donde el scaler se reajusta en cada fold y se serializa para su uso posterior en producción.

### Decisiones de diseño

A lo largo de la fase de experimentación se evaluaron varias alternativas arquitectónicas, todas ellas documentadas en notebooks específicos del repositorio. Las decisiones clave se justifican brevemente a continuación:

- **LSTM frente a Transformer**: se eligió la arquitectura recurrente porque, con el volumen de datos disponible (del orden de cientos de miles de registros), las redes LSTM ofrecen mejor rendimiento por época y un coste computacional inferior al de los Transformers, que requieren conjuntos de datos significativamente más grandes para desplegar su potencial.
- **Atención de Bahdanau frente a atención multi-cabeza**: la atención de Bahdanau ofrece una interpretabilidad razonable sobre qué pasos temporales pesan más en cada predicción, sin la complejidad y el coste computacional de la atención multi-cabeza de los Transformers.
- **Salida multitarget frente a modelos independientes**: la salida conjunta sobre los tres contaminantes permite aprovechar las correlaciones cruzadas entre PM2.5, NO2 y O3, que comparten dinámica atmosférica y dependen de variables meteorológicas comunes.

La comparativa cuantitativa frente a otras arquitecturas (CNN-LSTM-Attention y Transformer-Encoder) se presenta en el Capítulo 4.2.

## 3.4 Validación walk-forward

La validación temporal del modelo es uno de los aspectos en los que se ha puesto un mayor énfasis metodológico. La razón es sencilla: una división aleatoria de los datos en una serie temporal contamina el conjunto de validación con información del futuro, lo que produce métricas optimistas que no reflejan el rendimiento real en producción.

Para evitar este problema, se ha implementado un protocolo de **validación walk-forward cross-validation con expanding window**, particionado por estación para evitar la contaminación cruzada entre series. El protocolo concreto se describe a continuación:

- Se han definido **cinco folds**, donde el conjunto de entrenamiento crece progresivamente y la ventana de validación se desplaza hacia el futuro.
- El primer fold entrena con el 50 % inicial del histórico y valida con el siguiente 10 %; el segundo entrena con el 60 % inicial y valida con el siguiente 10 %; y así sucesivamente hasta el quinto fold, que entrena con el 90 % inicial y valida con el último 10 %.
- Dentro de cada bloque de entrenamiento se reserva el último 10 % como conjunto de validación interna para el mecanismo `EarlyStopping`, sin contaminar nunca el conjunto de validación principal del fold.
- El escalado `MinMaxScaler` se **reajusta en cada fold** con los datos de entrenamiento correspondientes, garantizando que ningún parámetro de normalización se entrene con datos futuros.
- La partición se hace **por estación**, lo que evita que las secuencias de una misma estación queden mezcladas entre train y validación.

El protocolo se implementa en el notebook `notebooks/12_walk_forward_cv.ipynb`. Los resultados obtenidos son consistentes entre folds, con una desviación típica entre folds inferior a 0,015 puntos de R² en los tres contaminantes, lo que descarta que el rendimiento sea consecuencia de una partición favorable de los datos. La Tabla 3.1 resume las métricas agregadas; el detalle por fold se encuentra en el Anexo B.

**Tabla 3.1 - Resultados de la validación walk-forward CV (5 folds, expanding window por estación)**

| Contaminante | R² medio | R² std | MAE (µg/m³) | RMSE (µg/m³) |
|---|---:|---:|---:|---:|
| PM2.5 | 0,8711 | ± 0,0149 | 1,82 | 3,26 |
| NO2 | 0,8336 | ± 0,0058 | 4,40 | 6,66 |
| O3 | 0,8922 | ± 0,0039 | 6,18 | 8,88 |
| Promedio | 0,8656 | ± 0,0082 | -- | -- |

Para validar la robustez del modelo se ha realizado además una comparación con la estrategia de división única cronológica (80 % / 10 % / 10 %) utilizada en la versión legacy. Los R² obtenidos son coherentes (0,857 PM2.5, 0,840 NO2, 0,886 O3 en el split único), lo que confirma que las métricas del walk-forward no son artefacto de la nueva metodología.

## 3.5 API REST

La API REST de AirVLC se ha implementado en Flask y se ha estructurado en dos versiones. La versión `v1` legacy mantiene los endpoints originales con salida de un único target, conservada por compatibilidad con clientes externos que pudieran haber consumido la API durante la fase de experimentación. La versión `v2`, que es la utilizada actualmente por la aplicación móvil y por los dashboards, expone los servicios sobre el modelo multitarget definitivo.

La Tabla 3.2 enumera los endpoints públicos principales de la versión `v2`, agrupados por funcionalidad.

**Tabla 3.2 - Endpoints públicos de la API REST v2**

| Endpoint | Método | Función |
|---|---|---|
| `/api/v2/health` | GET / HEAD | Estado general del servicio (vivo o no). |
| `/api/v2/health/freshness` | GET | Frescura del último dato ingestado por estación. |
| `/api/v2/predict` | POST | Predicción multitarget a 24, 48 y 72 horas para una estación. |
| `/api/v2/risk` | POST | Clasificación del nivel de riesgo OMS por estación y horizonte. |
| `/api/v2/chat` | POST | Conversación con el asistente AirVLC. |
| `/api/v2/profile/recommend` | POST | Recomendación personalizada según el perfil de salud. |
| `/api/v2/route` | POST | Planificador de ruta saludable entre dos puntos. |
| `/api/v2/map` | GET | Datos consolidados para el mapa de riesgo. |
| `/api/v2/timeseries` | GET | Serie temporal histórica más predicción por estación. |
| `/api/v2/stations` | GET | Catálogo de estaciones con metadatos. |
| `/api/v2/ranking` | GET | Ranking de estaciones por calidad del aire. |

La gestión de errores de la API se ha resuelto con esquemas Pydantic que validan tanto la entrada como la salida de cada endpoint, lo que permite devolver respuestas estandarizadas en caso de petición malformada. La cobertura de tests automatizados de la API se mantiene en la carpeta `tests/api/` del repositorio, y se ejecuta en cada push del workflow `tests.yml` descrito en la sección 3.9.

## 3.6 Aplicación móvil multiplataforma

La aplicación móvil se ha desarrollado con **Flutter**, lo que permite mantener una única base de código en Dart que compila de manera nativa tanto para iOS como para Android. Esta decisión técnica reduce el coste de mantenimiento a la mitad respecto a un desarrollo nativo separado para cada plataforma, sin penalizar el rendimiento ni la experiencia de la persona usuaria.

La estructura del código fuente de la aplicación se organiza en dos grandes bloques dentro de `app/lib/`:

- El paquete `core/` contiene los componentes transversales: cliente HTTP de la API, gestión de la voz, almacenamiento local de preferencias, sistema de notificaciones y modelos de datos.
- El paquete `features/` contiene una carpeta por cada pantalla funcional de la aplicación, con la lógica de presentación, la gestión del estado y los widgets asociados.

La aplicación implementa las siguientes pantallas, descritas en la Tabla 3.3.

**Tabla 3.3 - Pantallas funcionales de la aplicación móvil**

| Pantalla | Carpeta | Propósito |
|---|---|---|
| Dashboard | `features/dashboard/` | Vista general del estado actual de las siete estaciones. |
| Mapa de Riesgo | `features/map/` | Mapa interactivo OpenStreetMap con filtros por contaminante y horizonte. |
| Serie temporal | `features/timeseries/` | Histórico de las últimas 72 horas más predicción futura. |
| Chat | `features/chat/` | Conversación textual con el asistente AirVLC. |
| Modo Voz | `features/voice_mode/` | Interacción manos libres mediante AWS Polly y Transcribe. |
| Perfil de Salud | `features/profile/` | Configuración personalizada (asma, embarazo, deportista, etc.). |
| Onboarding | `features/profile/onboarding_screen.dart` | Tutorial inicial. |
| Route Planner | `features/route_planner/` | Planificador de rutas saludables entre dos puntos. |
| Comparativa de Estaciones | `features/stations_compare/` | Análisis comparativo entre estaciones. |
| Suscripciones | `features/subscriptions/` | Configuración de alertas personalizadas y notificaciones. |

La gestión del estado de la aplicación se ha resuelto con **Riverpod**, una librería de gestión reactiva ampliamente utilizada en el ecosistema Flutter. La navegación entre pantallas se ha implementado con **GoRouter**, que permite definir las rutas de manera declarativa y gestionar correctamente el botón de retroceso del sistema. Las notificaciones locales programables aprovechan el plugin nativo de Flutter para Android e iOS, sin dependencia de servicios externos.

Las capturas de las pantallas más representativas se recogen en el Anexo A.

## 3.7 Asistente conversacional

El asistente conversacional de AirVLC permite interactuar con el sistema mediante texto y voz, ofreciendo una alternativa accesible a las interfaces tradicionales basadas en mapas y gráficos. La arquitectura del asistente se apoya en tres servicios de Amazon Web Services:

- **AWS Lex** se utiliza para la comprensión del lenguaje natural. Lex identifica la intención de la persona usuaria (por ejemplo, *consultar mejor estación*, *consultar peor estación por contaminante*, *recomendar actividad según perfil*) y extrae los parámetros relevantes de la petición (contaminante, horizonte, estación, perfil de salud).
- **AWS Polly** se encarga de la síntesis de voz para devolver las respuestas en formato audio cuando la persona usuaria utiliza el modo voz de la aplicación.
- **AWS Transcribe** realiza el reconocimiento del habla, transcribiendo a texto la entrada por micrófono antes de pasarla a Lex.

La orquestación entre estos tres servicios y la lógica de negocio del sistema se ha implementado en el script `src/services/chatbot_orchestrator_v2.py`. Este orquestador es responsable de recibir la intención reconocida por Lex, consultar la API REST interna para obtener las predicciones necesarias, componer la respuesta en lenguaje natural y entregarla al cliente, ya sea en texto puro o sintetizada como audio por Polly.

Un ejemplo de conversación real procesada por el asistente es el siguiente:

> "¿Dónde hay más PM2.5 ahora mismo?" → respuesta estructurada con un *top* de las tres estaciones con mayor concentración, una indicación del nivel respecto al umbral OMS y, si la persona usuaria tiene un perfil de salud cargado, una recomendación adaptada (por ejemplo, "se desaconseja la actividad deportiva al aire libre durante las próximas dos horas en zonas próximas a Pista de Silla").

La principal limitación operativa del asistente reside en la cuenta de AWS utilizada. Por las restricciones del entorno académico, el proyecto se ha desarrollado sobre una cuenta de AWS Academy cuyas credenciales caducan cada tres o cuatro horas. En una migración a producción real, se sustituirían por una cuenta IAM permanente con roles delimitados a los servicios estrictamente necesarios.

## 3.8 Monitorización en producción

Una de las contribuciones diferenciales de AirVLC es la **monitorización continua de la fiabilidad del modelo** mediante un componente propio denominado *tracker de fiabilidad*. La motivación es directa: cualquier modelo predictivo desplegado en producción se enfrenta al **deriva de datos** (*data drift*), es decir, a un cambio progresivo en la distribución de los datos de entrada que degrada la calidad de las predicciones sin que el sistema lo detecte automáticamente.

El tracker se ha implementado en el script `src/ml/prediction_tracker.py` y se integra en el flujo horario de la siguiente manera:

1. Cada hora, la API actualiza la caché `predictions_cache` (último valor por estación y horizonte) y el script de predicción registra el histórico en `predictions_history`, con el timestamp de emisión y el horizonte de cada predicción.
2. Cuando llegan los valores reales en `aire_realtime`, el tracker compara cada predicción del histórico con el valor observado y calcula el error (MAE, RMSE, R²) para esa combinación de horizonte y contaminante.
3. Las métricas calculadas se acumulan en la colección `prediction_accuracy` con una ventana móvil de siete días, lo que permite vigilar la fiabilidad del modelo de manera continua y detectar drift.

La integración del tracker en producción se realiza a través del workflow horario `ingesta.yml` de GitHub Actions, que ejecuta tanto la ingesta de nuevos datos como la comprobación retroactiva de las predicciones pendientes. De esta manera, la detección de drift queda automatizada sin necesidad de intervención manual.

Este componente cierra el ciclo predicción-comprobación-ajuste y constituye una de las aportaciones del proyecto al criterio de viabilidad y calidad del tratamiento de datos de las bases del concurso.

## 3.9 Integración continua y despliegue

La integración continua se ha resuelto con cuatro workflows de **GitHub Actions**, descritos en la Tabla 3.4. Cada workflow se ejecuta automáticamente en los eventos correspondientes (push, pull request o cron horario, según el caso).

**Tabla 3.4 - Workflows de GitHub Actions**

| Workflow | Propósito |
|---|---|
| `tests.yml` | Ejecución de tests Python (`pytest`) con cobertura, en cada push y pull request. |
| `flutter-tests.yml` | Ejecución de tests de widget de Flutter sobre la aplicación móvil. |
| `lint.yml` | Análisis estático con `ruff` y `bandit` para detectar problemas de estilo y vulnerabilidades. |
| `ingesta.yml` | Cron horario que ejecuta la ingesta de nuevos datos, la generación de predicciones y la actualización del tracker de fiabilidad. |

El **despliegue del stack** se ha resuelto con Docker Compose. El fichero `docker-compose.yml` situado en la raíz del repositorio orquesta todos los servicios necesarios: PostgreSQL para el histórico relacional, MongoDB para los datos semiestructurados, Redis para la caché, Elasticsearch para la indexación, Kibana para los dashboards, Logstash para la ingesta hacia Elasticsearch y Node-RED para la orquestación de flujos locales.

Con esta orquestación, cualquier persona que desee replicar el sistema completo en su máquina puede hacerlo con un único comando:

```
docker compose up -d
```

Esta replicabilidad sin fricción es una de las garantías metodológicas del proyecto y un argumento directo a favor del criterio de viabilidad de las bases del concurso.

<!-- pagebreak -->
