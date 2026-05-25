# Anexo B - Tablas detalladas de resultados

Este anexo recoge las tablas detalladas de resultados de la validación walk-forward que, por motivos de espacio, no se incluyen completas en el cuerpo principal de la memoria.

## B.1 Métricas walk-forward por fold

La Tabla B.1 desglosa las métricas por fold y por contaminante. El fichero fuente con todas las columnas auxiliares (tiempo de entrenamiento, mejor época, número de secuencias) se encuentra en `data/processed/walk_forward_results/walk_forward_per_fold.csv`.

**Tabla B.1 - Métricas walk-forward CV por fold y contaminante**

[REVISAR: rellenar esta tabla con el contenido del fichero `data/processed/walk_forward_results/walk_forward_per_fold.csv`. Estructura sugerida: fold, contaminante, MAE, RMSE, R², tiempo de entrenamiento, mejor época, secuencias de entrenamiento, secuencias de validación.]

| Fold | Contaminante | MAE | RMSE | R² |
|---|---|---:|---:|---:|
| 1 | PM2.5 | -- | -- | -- |
| 1 | NO2 | -- | -- | -- |
| 1 | O3 | -- | -- | -- |
| 2 | PM2.5 | -- | -- | -- |
| 2 | NO2 | -- | -- | -- |
| 2 | O3 | -- | -- | -- |
| 3 | PM2.5 | -- | -- | -- |
| 3 | NO2 | -- | -- | -- |
| 3 | O3 | -- | -- | -- |
| 4 | PM2.5 | -- | -- | -- |
| 4 | NO2 | -- | -- | -- |
| 4 | O3 | -- | -- | -- |
| 5 | PM2.5 | -- | -- | -- |
| 5 | NO2 | -- | -- | -- |
| 5 | O3 | -- | -- | -- |

## B.2 Métricas globales (resumen)

La Tabla B.2 reproduce las métricas globales agregadas, calculadas como media y desviación típica de los cinco folds.

**Tabla B.2 - Resumen agregado de la validación walk-forward**

| Contaminante | R² medio | R² std | MAE (µg/m³) | RMSE (µg/m³) |
|---|---:|---:|---:|---:|
| PM2.5 | 0,8711 | ± 0,0149 | 1,82 | 3,26 |
| NO2 | 0,8336 | ± 0,0058 | 4,40 | 6,66 |
| O3 | 0,8922 | ± 0,0039 | 6,18 | 8,88 |
| Promedio | 0,8656 | ± 0,0082 | -- | -- |

## B.3 Visualizaciones disponibles

Las siguientes figuras complementarias se encuentran en el repositorio del proyecto y se generan en el notebook `notebooks/12_walk_forward_cv.ipynb`:

- `walk_forward_r2_per_fold.png`: R² por fold y contaminante en barras agrupadas, con la referencia del split único.
- `walk_forward_loss_curves.png`: curvas de pérdida de entrenamiento y validación por fold.
- `walk_forward_pred_vs_real.png`: serie temporal de predicción frente a valor real para el fold cinco, sobre las primeras 168 horas del conjunto de validación.
- `model_calibration_curve.png`: curva de calibración por deciles del modelo.
- `model_residuals_analysis.png`: análisis de residuos del modelo.

<!-- pagebreak -->
