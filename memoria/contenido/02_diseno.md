# 2. Diseño del proyecto

## 2.1 Visión general de la arquitectura

AirVLC se ha diseñado siguiendo un patrón de **arquitectura por capas**, en el que cada capa cumple una responsabilidad específica y se comunica con la adyacente mediante interfaces bien definidas. Esta decisión arquitectónica obedece a varios principios:

- **Separación de responsabilidades**: cada componente se ocupa de un único aspecto del sistema (ingesta, almacenamiento, inteligencia, servicios o presentación), lo que facilita el mantenimiento y la evolución de cada parte de manera independiente.
- **Sustituibilidad**: si en el futuro se desea cambiar el motor de almacenamiento, el modelo predictivo o el cliente movil, basta con sustituir el componente correspondiente sin afectar al resto del sistema.
- **Reproducibilidad**: el sistema completo se orquesta mediante Docker Compose, lo que permite levantar una réplica funcional en cualquier máquina con un único comando.
- **Despliegue progresivo**: las capas inferiores pueden funcionar de manera independiente, lo que facilita el desarrollo iterativo, las pruebas y la depuración local.

El sistema se compone de **cinco capas**, descritas a continuación. La Figura 2.1 muestra una visión esquemática del conjunto.

![Figura 2.1 - Arquitectura por capas del sistema AirVLC](docs/images/arquitectura.png)

## 2.2 Capa de ingesta de datos

La capa de ingesta es responsable de la obtención sistemática de los datos primarios. Se han integrado cinco fuentes complementarias, cada una con un papel específico dentro del sistema:

- **Portal de Datos Abiertos del Ajuntament de València**, que actúa como fuente primaria histórica. Desde su plataforma CKAN VLCi se descarga el histórico completo del periodo 2016-2021 en formato CSV, con 449.026 registros horarios. Este es el dataset de partida utilizado para el entrenamiento y la validación del modelo.
- **RVVCCA de la Generalitat Valenciana**, accedida mediante su servicio cartográfico TerraMapas para la obtención del dato horario actualizado en producción. Esta fuente cubre el gap del Portal del Ajuntament (que no se actualiza desde el 31 de diciembre de 2021) y permite mantener el sistema operativo en tiempo real.
- **World Air Quality Index (WAQI)**, utilizada como redundancia para las estaciones no cubiertas por la API de la Generalitat o cuando ésta presenta indisponibilidad puntual.
- **AEMET OpenData**, fuente de los datos meteorológicos oficiales (temperatura, humedad relativa, velocidad del viento y precipitación).
- **OpenWeatherMap**, como complemento meteorológico de respaldo.

La ingesta automatizada en producción se realiza mediante un workflow de GitHub Actions configurado con periodicidad horaria, que ejecuta los clientes de ingesta correspondientes y deposita los registros en MongoDB Atlas. La orquestación local de los flujos, utilizada para pruebas y para escenarios de desarrollo, se apoya en Node-RED. La logica concreta de cada cliente se encuentra en el directorio `src/ingestion/` del repositorio.

## 2.3 Capa de almacenamiento políglota

El almacenamiento se ha resuelto siguiendo el patrón de **persistencia políglota**, en el que distintos tipos de datos se almacenan en el motor más adecuado a su naturaleza. La Tabla 2.1 resume el reparto.

**Tabla 2.1 - Motores de almacenamiento utilizados en AirVLC**

| Motor | Función dentro del sistema |
|---|---|
| PostgreSQL | Series temporales históricas y consultas analíticas estructuradas, donde la integridad referencial es deseable. |
| MongoDB Atlas | Predicciones del modelo, registros de alertas y datos semiestructurados procedentes de la ingesta en tiempo real, aprovechando su flexibilidad de esquema. |
| Elasticsearch | Indexación de los datos para búsqueda rápida y generación de dashboards interactivos en Kibana. |
| Redis | Capa de caché en memoria para acelerar las lecturas frecuentes desde la API y desde la aplicación móvil. |

Esta combinación permite que cada consulta llegue al motor que mejor la sirve, lo que se traduce en tiempos de respuesta más bajos en la aplicación y en una mejor experiencia para la persona usuaria.

## 2.4 Capa de inteligencia artificial

La capa de inteligencia artificial contiene los modelos de predicción y los pipelines de preprocesado. Se ha diseñado como un módulo independiente, alojado en `src/ml/`, con cuatro componentes principales:

- **Pipeline de preprocesado y feature engineering**, encargado de la limpieza de huecos cortos por interpolación lineal, la generación de características cíclicas para hora y mes, la flag específica del periodo de Fallas, los lags autorregresivos a una, tres, seis y veinticuatro horas, y las medias móviles a seis, doce y veinticuatro horas. La construcción del dataset definitivo se realiza mediante el script `prepare_colab_dataset_v2.py`.
- **Modelo de producción**, una red **LSTM con mecanismo de atención de Bahdanau y salida multitarget**. La arquitectura concreta y sus hiperparámetros se describen en detalle en el Capítulo 3.
- **Modelos comparativos**, que incluyen arquitecturas CNN-LSTM-Attention y Transformer Encoder. Estos modelos se utilizaron en la fase de experimentación para justificar la elección del modelo final mediante comparación directa.
- **Clasificación de niveles de riesgo**, basada en los umbrales de la Organización Mundial de la Salud y reforzada con modelos auxiliares de la librería HuggingFace Transformers para la generación de respuestas en lenguaje natural por parte del asistente.

## 2.5 Capa de servicios

La capa de servicios expone la inteligencia del sistema al exterior y se compone de tres bloques:

- **API REST Flask** organizada en dos versiones: una versión `v1` legacy de un único target, conservada por compatibilidad, y una versión `v2` multitarget actual que es la utilizada por la aplicación móvil. Los endpoints concretos se enumeran en el capítulo de desarrollo.
- **Servicios de procesamiento del lenguaje natural sobre AWS**: Lex para la comprensión de intenciones, Polly para la síntesis de voz y Transcribe para el reconocimiento del habla. Esta combinación permite ofrecer un modo de interacción manos libres, accesible tanto para personas con dificultades visuales como para quienes prefieran prescindir del teclado.
- **Sistema de notificaciones**, basado en suscripciones personalizables que disparan avisos cuando una estación supera los umbrales de la OMS para los contaminantes que la persona usuaria haya elegido vigilar.

## 2.6 Capa de visualización y consumo

La capa final acerca la información a las personas usuarias mediante tres canales complementarios:

- **Aplicación móvil multiplataforma** desarrollada en Flutter, compilable tanto para iOS como para Android desde una única base de código. La aplicación incluye mapa interactivo, serie temporal, asistente conversacional, perfil de salud y planificador de rutas, entre otras funcionalidades.
- **Dashboards analíticos en Kibana**, orientados a un perfil técnico y a la administración pública, que permiten explorar el histórico, comparar estaciones y monitorizar la frescura del dato.
- **Informes ejecutivos en Power BI**, complementarios para la difusión de resultados a una audiencia menos técnica.

## 2.7 Flujo de procesamiento de datos

El flujo de procesamiento del dato sigue una secuencia bien definida, que se detalla a continuación:

1. **Captura horaria** de los valores de las estaciones por parte del workflow de GitHub Actions.
2. **Validación y limpieza** del dato recibido, que incluye la detección de valores fuera de rango y la imputación de huecos cortos por interpolación lineal cuando la distancia entre dos lecturas no supera la hora.
3. **Persistencia** del dato en MongoDB Atlas, junto con los metadatos de calidad asociados (fuente, marca temporal de ingesta, indicador de imputación).
4. **Generación de predicciones** mediante el modelo LSTM-Attention-Multi, alimentado con las últimas veinticuatro horas reales como contexto, para los horizontes de veinticuatro, cuarenta y ocho y setenta y dos horas.
5. **Verificación posterior** entre las predicciones realizadas y los valores reales que llegan en las horas siguientes, mediante el componente de monitorización de fiabilidad descrito en la sección 3.8.
6. **Exposición** del resultado a la aplicación móvil y a los dashboards a través de la API REST.

Este flujo se ejecuta de manera continua y sin intervención manual, lo que constituye uno de los pilares de la propuesta de AirVLC: la sostenibilidad operativa con coste de mantenimiento mínimo.

## 2.8 Tecnologías utilizadas

La selección de tecnologías ha priorizado el uso de herramientas abiertas, ampliamente documentadas y reconocidas en la industria. La Tabla 2.2 sintetiza las elecciones realizadas, agrupadas por categoría funcional.

**Tabla 2.2 - Tecnologías utilizadas en AirVLC**

| Categoría | Tecnologías |
|---|---|
| Lenguajes | Python 3.11, Dart 3.x (Flutter 3.x), SQL, JavaScript |
| Aprendizaje profundo | TensorFlow / Keras, scikit-learn |
| Procesamiento del lenguaje natural | HuggingFace Transformers, AWS Lex, AWS Polly, AWS Transcribe |
| Backend | Flask, REST API v1 y v2, Pydantic, gunicorn |
| Bases de datos | PostgreSQL, MongoDB Atlas, Elasticsearch, Redis |
| Visualización | Kibana, Power BI, Flutter (frontend) |
| Orquestación | Node-RED, Docker Compose |
| Integración continua | GitHub Actions, pytest, ruff, bandit |
| Fuentes de datos | OpenData VLCi (CKAN), RVVCCA, WAQI, AEMET, OpenWeatherMap |

Todas las tecnologías indicadas son gratuitas o disponen de planes gratuitos para desarrollo, lo que garantiza la replicabilidad por terceros sin coste de licencia. Las únicas dependencias con coste potencial son los servicios gestionados de AWS y MongoDB Atlas, ambos sustituibles por alternativas autohospedadas si una persona reutilizadora prefiere evitar la dependencia de servicios cloud.

<!-- pagebreak -->
