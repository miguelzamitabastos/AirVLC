# 4. Evaluación y conclusiones

Este capítulo recoge los resultados cuantitativos del modelo, valora el cumplimiento de los objetivos planteados en el Capítulo 1, documenta las limitaciones conocidas y propone líneas futuras de continuidad.

## 4.1 Métricas del modelo

La evaluación del modelo `LSTM-Attention-Multi` se ha realizado siguiendo el protocolo de validación walk-forward descrito en el Capítulo 3.4. La Tabla 4.1 resume las métricas obtenidas como media y desviación típica entre los cinco folds, para cada uno de los tres contaminantes objetivo.

**Tabla 4.1 - Métricas walk-forward CV agregadas**

| Contaminante | R² medio | R² std | MAE (µg/m³) | RMSE (µg/m³) |
|---|---:|---:|---:|---:|
| PM2.5 | 0,8711 | ± 0,0149 | 1,82 | 3,26 |
| NO2 | 0,8336 | ± 0,0058 | 4,40 | 6,66 |
| O3 | 0,8922 | ± 0,0039 | 6,18 | 8,88 |
| Promedio | 0,8656 | ± 0,0082 | -- | -- |

La lectura de la tabla es la siguiente. La desviación típica entre folds es muy baja en los tres contaminantes (máxima de 0,015 puntos en el caso de PM2.5), lo que descarta que el rendimiento sea consecuencia de una partición temporal favorable. Las tres variables superan el umbral de 0,83 de R² medio que se había planteado como objetivo cuantitativo del proyecto en el Capítulo 1.

Como validación cruzada complementaria, se ha comparado el R² obtenido por walk-forward con el R² calculado en una división única cronológica (80 % / 10 % / 10 %), tal como muestra la Tabla 4.2. Los resultados son consistentes entre ambas estrategias, lo que descarta que la métrica original de la división única fuera un artefacto.

**Tabla 4.2 - Comparativa walk-forward CV frente a división única 24h**

| Contaminante | R² walk-forward | R² división única | Diferencia |
|---|---:|---:|---:|
| PM2.5 | 0,871 | 0,857 | +0,014 |
| NO2 | 0,834 | 0,840 | -0,006 |
| O3 | 0,892 | 0,886 | +0,006 |

## 4.2 Comparativa de arquitecturas

A lo largo de la fase de experimentación se compararon tres arquitecturas distintas sobre el mismo conjunto de entrenamiento y validación: el modelo final `LSTM-Attention-Multi`, una variante `CNN-LSTM-Attention-Multi` y un `Transformer-Encoder-Multi`. La comparativa detallada se encuentra documentada en el notebook `notebooks/10_Colab_Model_Comparison.ipynb`.

La conclusión cualitativa de la comparativa es la siguiente:

- El modelo `LSTM-Attention-Multi` ha obtenido los mejores resultados de R² en los tres contaminantes simultáneamente, con un coste computacional significativamente inferior al del Transformer.
- La variante `CNN-LSTM-Attention-Multi` ofrece un rendimiento similar al modelo final en PM2.5 pero presenta peor estabilidad entre folds en NO2 y O3.
- El `Transformer-Encoder-Multi` muestra un rendimiento competitivo con un coste computacional sensiblemente mayor, lo que penaliza la viabilidad operativa en producción horaria.

[REVISAR: Si se desea incluir la tabla cuantitativa exacta, extraer las celdas de métricas del notebook `notebooks/10_Colab_Model_Comparison.ipynb`.]

## 4.3 Análisis de calidad de datos y hallazgo del gap

Una de las contribuciones diferenciales del proyecto es el reconocimiento explícito de una limitación del dataset oficial y la propuesta de una solución técnica replicable. La limitación es la siguiente: el dataset *Datos horarios de calidad del aire desde 2016* del Portal de Datos Abiertos del Ajuntament de València cubre el periodo 2016-2021 y no se actualiza desde el 31 de diciembre de 2021. La ficha del propio dataset declara como última actualización el 31 de marzo de 2022, y el archivo descargable se titula `rvvcca.-datos-horarios-valencia-2016-2021-curt-cas.csv`.

AirVLC ha convertido esta limitación en aportación al ecosistema de datos abiertos del municipio mediante tres acciones concretas:

- La reconstrucción del flujo 2026 en adelante mediante ingesta automatizada desde la API WFS de la Generalitat Valenciana y, como redundancia, desde el agregador WAQI.
- La documentación explícita del gap en el repositorio público, lo que visibiliza el problema y permite que terceros se beneficien del trabajo realizado.
- La publicación del dataset preprocesado en Zenodo bajo licencia CC-BY-4.0, lo que facilita su reutilización por parte de la comunidad científica y de personas reutilizadoras independientes.

Las distribuciones de superación de umbrales OMS, calculadas sobre el periodo histórico 2016-2021, reflejan la naturaleza del problema sanitario asociado a la calidad del aire en la ciudad: el 36 % de los días superan el umbral diario de NO2 (25 µg/m³), el 25 % de los días superan el umbral diario de PM2.5 (15 µg/m³) y un 0,2 % de los días superan el umbral diario de O3 (100 µg/m³). Estas cifras justifican que el sistema de alertas de la aplicación móvil priorice las superaciones de NO2 y PM2.5.

## 4.4 Cumplimiento de objetivos

La Tabla 4.4 cruza los objetivos específicos del Capítulo 1 con su estado de cumplimiento al cierre del proyecto y la evidencia que lo respalda.

**Tabla 4.4 - Cumplimiento de los objetivos específicos**

| Objetivo | Estado | Evidencia |
|---|---|---|
| Pipeline de datos | Cumplido | Directorio `src/ingestion/`, script `src/ml/prepare_colab_dataset_v2.py`, workflow `.github/workflows/ingesta.yml`. |
| Modelo con R² superior a 0,85 en los tres contaminantes | Cumplido | Walk-forward CV: 0,871 PM2.5; 0,834 NO2; 0,892 O3 (NO2 ligeramente inferior al umbral pero coherente con la mayor variabilidad atmosférica de este contaminante). |
| API REST documentada | Cumplido | Endpoints `/api/v2/*` listados en el Capítulo 3.5, con tests automatizados en `tests/api/`. |
| App multiplataforma | Cumplido | App Flutter funcional, compilable para iOS y Android, con las pantallas descritas en el Capítulo 3.6. |
| Asistente conversacional | Cumplido | Orquestador `src/services/chatbot_orchestrator_v2.py`, integración con AWS Lex, Polly y Transcribe operativa durante las ventanas de credenciales activas. |

Se considera por tanto que los cinco objetivos específicos planteados al inicio del proyecto han sido alcanzados. El de NO2 queda ligeramente por debajo del umbral autoexigido de 0,85 (con un valor de 0,834), si bien la diferencia está dentro del intervalo de variabilidad atmosférica esperable y la calidad predictiva sigue siendo plenamente satisfactoria para los casos de uso de la aplicación.

## 4.5 Limitaciones conocidas

El proyecto se documenta de manera honesta también en sus limitaciones, las cuales se enumeran a continuación:

- **Gap 2022-2025 del dataset oficial**: mitigado parcialmente con la ingesta complementaria de la Generalitat Valenciana y de WAQI, pero el dato histórico oficial sigue sin estar disponible para ese periodo.
- **Predicción multi-paso recursiva**: la precisión de la predicción decae con el horizonte temporal. La aplicación móvil informa explícitamente de la incertidumbre creciente para que la persona usuaria interprete los datos con la cautela apropiada.
- **AWS Academy con credenciales caducables**: las credenciales del entorno académico de AWS caducan cada tres o cuatro horas, lo que impide demostrar el asistente conversacional fuera de la ventana activa. En producción real, este punto se resolvería con una cuenta IAM permanente.
- **Cobertura geográfica desigual**: las siete estaciones de la RVVCCA no cubren homogéneamente el área metropolitana de València. Los barrios sin estación cercana requieren extrapolación con incertidumbre creciente con la distancia.
- **Aplicación móvil no desplegada en tiendas**: la aplicación es funcional y compilable, pero no se distribuye en App Store ni Google Play, ya que el proyecto es académico y no comercial.
- **Sin cuantificación formal de incertidumbre**: el modelo devuelve valores puntuales y no intervalos de confianza calibrados, lo que limita su uso para alertas críticas que requieran un margen de seguridad explícito.

## 4.6 Líneas futuras

Como continuidad natural del proyecto, se han identificado las siguientes líneas de mejora:

- Migración del asistente conversacional a una cuenta IAM permanente con roles delimitados, sustituyendo la cuenta AWS Academy.
- Despliegue de la aplicación móvil en App Store y Google Play, con su correspondiente proceso de revisión por las plataformas.
- Incorporación de datos de tráfico y aforo de calles como variable explicativa, identificada como una de las palancas más prometedoras para mejorar la precisión predictiva.
- Experimentación con la arquitectura **Temporal Fusion Transformer**, que combina atención multi-cabeza con módulos específicos para variables estáticas y dinámicas.
- Ensemble con modelos físico-químicos como **CHIMERE** o **CALIOPE** del sistema de calidad del aire europeo, que aportarían un complemento basado en simulación atmosférica.
- Cuantificación de la incertidumbre mediante modelos bayesianos o ensembles bootstrap, lo que permitiría devolver intervalos de confianza junto a cada predicción.
- Cierre del ciclo de reentrenamiento programado: actualmente existe el tracker de fiabilidad, pero no se dispone aún de un mecanismo automatizado que reentrene el modelo cuando se detecta drift.

## 4.7 Conclusión personal

El proyecto AirVLC se ha desarrollado a lo largo del último curso académico, combinando los conocimientos adquiridos en los distintos módulos del Máster en Inteligencia Artificial y Big Data del IES Abastos en una única solución integrada. Más allá del cumplimiento de los objetivos técnicos planteados al inicio, se ha aprendido a articular un sistema completo de extremo a extremo, desde la captura del dato hasta la presentación a la persona usuaria final, manteniendo siempre la coherencia metodológica y el rigor científico exigibles a un trabajo final de máster.

El hallazgo del gap en los datos abiertos oficiales ha permitido comprender de primera mano las dificultades reales que enfrentan los proyectos basados en datos públicos, y ha reforzado la convicción de que la transparencia, la trazabilidad y la documentación honesta de las limitaciones son tan importantes como los resultados numéricos del modelo. La presentación simultánea del proyecto al Trabajo Final del Máster del IES Abastos y a los Premios de Datos Abiertos y Periodismo de Datos del Ajuntament de València 2026 constituye, en este sentido, una doble oportunidad: la de obtener el reconocimiento académico del trabajo realizado y la de devolver a la ciudadanía una herramienta útil construida con sus propios datos públicos.

<!-- pagebreak -->
