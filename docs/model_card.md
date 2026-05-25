# Model Card — LSTM-Attention-Multi (AirVLC)

> Documento de transparencia y rendición de cuentas del modelo de predicción de calidad del aire usado en el proyecto **AirVLC**. Estructurado siguiendo el formato propuesto por **Mitchell et al. (2019), "Model Cards for Model Reporting"** ([arXiv:1810.03993](https://arxiv.org/abs/1810.03993)).

---

## 1. Model Details (detalles del modelo)

- **Nombre del modelo**: `LSTM-Attention-Multi`
- **Versión**: v2.0 (producción)
- **Tipo**: Red neuronal recurrente con mecanismo de atención de Bahdanau, salida multi-target
- **Arquitectura**:
  - Capa de entrada: `(seq_len=24, n_features)` — 24 horas de contexto
  - LSTM(128, return_sequences=True) + Dropout(0.2)
  - LSTM(64, return_sequences=True) + Dropout(0.2)
  - Atención de Bahdanau (64 unidades) sobre las salidas del LSTM
  - Dense(32, activación ReLU)
  - Dense(3) — predicción simultánea de PM2.5, NO₂ y O₃
- **Función de pérdida**: MSE en espacio escalado (MinMax)
- **Optimizador**: Adam (`lr=1e-3`)
- **Regularización**: Dropout 0.2 + EarlyStopping (`patience=8`) + ReduceLROnPlateau (`patience=4`)
- **Hiperparámetros de entrenamiento**: `EPOCHS=60`, `BATCH=128`, `SEQ_LEN=24`
- **Framework**: TensorFlow / Keras
- **Notebook de entrenamiento**: `notebooks/11_v2_Colab_Multitarget.ipynb`
- **Notebook de validación temporal**: `notebooks/12_walk_forward_cv.ipynb`
- **Fecha de entrenamiento**: mayo de 2026
- **Autor del modelo**: Miguel Zamit Monsalve (Curso de Especialización en IA y Big Data, IES Abastos — València)
- **Licencia del modelo**: MIT (código) / CC-BY-4.0 (pesos y métricas)
- **Cita recomendada**: ver `CITATION.cff` en la raíz del repositorio.

---

## 2. Intended Use (uso previsto)

### Casos de uso principales

- Predicción horaria a 24h de las concentraciones de **PM2.5**, **NO₂** y **O₃** en 7 estaciones de la red RVVCCA (Red de Vigilancia y Control de Contaminación Atmosférica) del Ayuntamiento de València.
- Generación de alertas tempranas de riesgo para la ciudadanía cuando se prevé superación de umbrales OMS.
- Apoyo a la toma de decisiones públicas en materia de salud ambiental y movilidad urbana.

### Personas usuarias previstas

- Ciudadanía de València y área metropolitana (mediante app móvil y chatbot Lex/Polly).
- Personal técnico del Ayuntamiento (mediante dashboards Kibana).
- Investigación académica y periodismo de datos.

### Usos fuera del alcance

- **No** está diseñado para predicción en otras ciudades sin reentrenamiento con datos locales.
- **No** sustituye a las redes de medición oficial; sus predicciones son apoyo, no fuente regulatoria.
- **No** debe utilizarse como base única para diagnósticos médicos individuales.
- **No** está validado para horizontes de predicción superiores a 24 horas.

---

## 3. Training Data (datos de entrenamiento)

### Fuentes

- **Primaria**: Portal de Datos Abiertos del Ayuntamiento de València (`valencia.opendatasoft.com`), dataset RVVCCA — Red de Vigilancia y Control de Contaminación Atmosférica.
- **Redundancia operativa**: API de la Generalitat Valenciana (TerraMapas / GVA) para garantizar continuidad de la ingesta en producción.
- **Meteorología asociada**: variables horarias de temperatura, humedad relativa, velocidad de viento y precipitación.

### Volumen y cobertura

- **Filas**: ~192.000 registros horarios (dataset `master_dataset_colab_v2.csv`).
- **Estaciones (7)**: Francia, Molí del Sol, Pista de Silla, Puerto Moll Trans. Ponent, Puerto Valencia, Puerto llit antic Túria, Universidad Politécnica.
- **Ventana temporal**: 2016-01-01 → 2026-05 (~10 años de histórico).
- **Resolución**: horaria.

### Variables (features)

- **Contaminantes (targets y entradas autorregresivas)**: `pm25`, `no2`, `o3`.
- **Meteorología**: `temperatura`, `humedad_relativa`, `velocidad_viento`, `precipitacion`.
- **Calendario y estacionalidad**: `hora_del_dia`, `dia_de_la_semana`, `mes`, `is_weekend`, `is_fallas` (booleano específico para el periodo de Fallas de València).
- **Codificación cíclica**: `hora_sin`, `hora_cos`, `mes_sin`, `mes_cos`.
- **Lags**: `{pm25,no2,o3}_lag{1,3,6,24}` (concentración del contaminante 1, 3, 6 y 24 horas antes).
- **Medias móviles**: `{pm25,no2,o3}_rolling_{6h,12h,24h}`.

### Preprocesado

- Ordenación cronológica por estación.
- Imputación de huecos cortos por interpolación lineal en el script `prepare_colab_dataset_v2.py`.
- Las secuencias se construyen **respetando huecos temporales** mediante un umbral `max_gap_hours=1.0`: si entre dos pasos de tiempo consecutivos hay más de 1 h de salto, la secuencia se descarta.
- **MinMaxScaler ajustado únicamente con datos de entrenamiento** (en walk-forward, refit por fold; no contamina con el futuro).

---

## 4. Evaluation Data (datos de evaluación)

### Estrategia principal — Walk-forward Cross-Validation

Validación temporal con **5 folds en expanding window**, particionada por estación para evitar contaminación cruzada:

| Fold | Train (% del histórico) | Validación (% del histórico) |
|------|--------------------------|------------------------------|
| 1    | 0 % – 50 %               | 50 % – 60 %                  |
| 2    | 0 % – 60 %               | 60 % – 70 %                  |
| 3    | 0 % – 70 %               | 70 % – 80 %                  |
| 4    | 0 % – 80 %               | 80 % – 90 %                  |
| 5    | 0 % – 90 %               | 90 % – 100 %                 |

Dentro de cada fold se reserva el último 10 % del bloque de entrenamiento como conjunto de validación interna para `EarlyStopping`.

### Estrategia secundaria — División única (legacy)

Para comparabilidad con el reporte original del notebook `11_v2_Colab_Multitarget.ipynb`, se conserva la métrica con división cronológica 80 % / 10 % / 10 %.

---

## 5. Quantitative Analyses (resultados cuantitativos)

### Métricas globales — Walk-forward (media ± desviación entre 5 folds)

| Contaminante | R² medio | R² std    | MAE (µg/m³) | RMSE (µg/m³) | R² split único |
|--------------|----------|-----------|-------------|--------------|----------------|
| PM2.5        | 0.8711   | ± 0.0149  | 1.817       | 3.256        | 0.8571         |
| NO₂          | 0.8336   | ± 0.0058  | 4.396       | 6.664        | 0.8397         |
| O₃           | 0.8922   | ± 0.0039  | 6.183       | 8.883        | 0.8861         |

**R² medio entre los 3 contaminantes**: **0.8656 ± 0.0082**

**Lectura**: el modelo mantiene un rendimiento estable entre folds (la desviación máxima entre folds es de 0.015 en PM2.5). El R² walk-forward es coherente con el del split único, lo que descarta que la métrica original fuera artefacto de una división favorable de los datos.

### Métricas por fold

Disponibles en `data/processed/walk_forward_results/walk_forward_per_fold.csv` y en el README. Cada fila incluye: fold, contaminante, MAE, RMSE, R², tiempo de entrenamiento, mejor época, número de secuencias de train y test.

### Visualizaciones

- `walk_forward_r2_per_fold.png` — R² por fold y contaminante (barras agrupadas con referencia del split único)
- `walk_forward_loss_curves.png` — Curvas de pérdida de entrenamiento y validación por fold
- `walk_forward_pred_vs_real.png` — Serie temporal de predicción vs valor real (fold 5, primeras 168 h)
- `model_calibration_curve.png` — Curva de calibración por deciles (notebook `03_eda_quality.ipynb`)
- `model_residuals_analysis.png` — Análisis de residuos (notebook `03_eda_quality.ipynb`)

---

## 6. Ethical Considerations (consideraciones éticas)

### Impacto en salud pública

Las predicciones se utilizan para emitir alertas relacionadas con la calidad del aire y la salud respiratoria. Una **predicción falsamente baja** podría llevar a la población a no tomar precauciones cuando debería. Por ello:

- Las alertas se calibran con un margen de seguridad sobre los umbrales OMS, no en el límite exacto.
- El sistema **nunca sustituye** a las recomendaciones de las autoridades sanitarias.
- Las decisiones individuales (salir o no a hacer deporte, ventilar la casa) siguen siendo responsabilidad de la persona usuaria, informada con los datos del sistema.

### Sesgos en los datos

- **Sesgo geográfico**: las 7 estaciones de la RVVCCA no cubren homogéneamente el área metropolitana. Barrios sin estación cercana extrapolan desde la más próxima, con incertidumbre creciente con la distancia.
- **Sesgo temporal**: estaciones más recientes tienen menos histórico, lo que reduce su peso en folds tempranos del walk-forward.
- **Eventos atípicos**: las Fallas se modelan con `is_fallas`, pero otros eventos (huelgas de transporte, calimas saharianas excepcionales, episodios COVID) no tienen flag específico y se aprenden implícitamente.

### Privacidad

- El dataset utilizado es **público y abierto**, sin información personal.
- Las consultas al chatbot (voz y texto) no almacenan grabaciones de las personas usuarias más allá de la sesión activa.

### Equidad y lenguaje

- El sistema se ofrece en castellano y valenciano, y la documentación sigue las recomendaciones de lenguaje inclusivo y no sexista de las bases del concurso.

---

## 7. Caveats and Recommendations (limitaciones y recomendaciones)

### Limitaciones conocidas

- **Horizonte fijo de 24 h**: el modelo se entrena para predecir el siguiente paso temporal a partir de 24 h de contexto. Horizontes mayores requerirían reentreno o estrategia recursiva (con pérdida progresiva de precisión).
- **No modela tráfico explícitamente**: variables clave como aforo de calles, emisiones industriales o intensidad portuaria no están incluidas en el dataset actual. Se identifica como línea de trabajo futuro.
- **Dependencia de la cadena de imputación**: si la fuente primaria del Ayuntamiento falla y la redundancia de GVA también, las predicciones se degradan al usar más lags interpolados.
- **No interpretable a nivel de feature**: el mecanismo de atención da pesos sobre los pasos temporales pero no SHAP/permutation por feature. Está identificado como mejora.
- **Sin cuantificación de incertidumbre**: el modelo predice valor puntual, no intervalo. Para alertas críticas convendría una versión bayesiana o un ensemble con bootstrap.

### Recomendaciones para personas reutilizadoras

- **Para uso en otra ciudad**: reentrenar desde cero con datos locales. La arquitectura es portable, los pesos no.
- **Antes de desplegar en producción**: ejecutar siempre el walk-forward CV con los datos actualizados; no fiarse de un único split.
- **Si se añaden estaciones nuevas**: reentrenar incluyendo las nuevas series. El modelo aprende patrones específicos de cada estación.
- **Para mejoras de precisión**: las líneas más prometedoras identificadas son (a) añadir datos de tráfico y aforo, (b) experimentar con Temporal Fusion Transformer, (c) ensemble con modelos físicos (CHIMERE / CALIOPE).

### Plan de mantenimiento

- **Reentrenamiento programado**: cada 6 meses con el histórico actualizado.
- **Monitorización en producción**: drift detection sobre el MAE en ventana móvil de 7 días; alarma si MAE > 1.5× MAE del fold 5.
- **Revisión de la Model Card**: cada vez que se reentrene el modelo o cambie la arquitectura, se actualiza esta documentación.

---

## 8. Referencias

- Mitchell, M. et al. (2019). *Model Cards for Model Reporting.* [arXiv:1810.03993](https://arxiv.org/abs/1810.03993)
- Bahdanau, D., Cho, K., & Bengio, Y. (2015). *Neural Machine Translation by Jointly Learning to Align and Translate.* [arXiv:1409.0473](https://arxiv.org/abs/1409.0473)
- World Health Organization (2021). *WHO global air quality guidelines.* [Publicación oficial](https://www.who.int/publications/i/item/9789240034228)
- Hyndman, R. & Athanasopoulos, G. (2021). *Forecasting: Principles and Practice* (3rd ed.). Capítulo sobre validación walk-forward.
- Plantillas y ejemplos de Model Cards en Hugging Face: <https://huggingface.co/docs/hub/model-cards>

---

*Última actualización: mayo de 2026 — versión 1.0.*
