# AirVLC Dataset -- Dataset preprocesado de calidad del aire de Valencia (2016-2021)

## Resumen

Dataset horario preprocesado de calidad del aire de la ciudad de Valencia, derivado del historico oficial publicado por el Ajuntament de Valencia en su Portal de Datos Abiertos. El dataset incorpora ingenieria de caracteristicas (features ciclicas, lags, rolling means) listas para alimentar modelos de aprendizaje profundo de prediccion de series temporales.

## Citacion

Si utilizas este dataset, por favor cita:

```bibtex
@dataset{zamit_airvlc_dataset_2026,
  author       = {Zamit Monsalve, Miguel},
  title        = {{AirVLC Dataset: Calidad del aire de Valencia (2016-2021), preprocesado para prediccion multitarget}},
  year         = {2026},
  publisher    = {Zenodo},
  version      = {1.0.0},
  doi          = {10.5281/zenodo.20285646},
  url          = {https://doi.org/10.5281/zenodo.20285646}
}
```

## Origen de los datos

- **Fuente primaria**: Portal de Datos Abiertos del Ajuntament de Valencia (`https://opendata.vlci.valencia.es/dataset/hourly-air-quality-data-since-2016`).
- **Licencia original**: Creative Commons Attribution (CC-BY).
- **Cobertura temporal**: 2016-01-01 a 2021-12-31 (declarado por el dataset original como ultima actualizacion 2022-03-31).
- **Frecuencia**: horaria.

## Variables del dataset

### Contaminantes (targets)

| Variable | Descripcion | Unidad |
|---|---|---|
| `pm25` | Material particulado fino | ug/m3 |
| `no2` | Dioxido de nitrogeno | ug/m3 |
| `o3` | Ozono troposferico | ug/m3 |

### Meteorologia

| Variable | Descripcion | Unidad |
|---|---|---|
| `temperatura` | Temperatura ambiente | C |
| `humedad_relativa` | Humedad relativa | % |
| `velocidad_viento` | Velocidad del viento | m/s |
| `precipitacion` | Precipitacion | mm/h |

### Calendario y estacionalidad

| Variable | Descripcion |
|---|---|
| `hora_del_dia` | Hora (0-23) |
| `dia_de_la_semana` | Dia de la semana (0=lunes) |
| `mes` | Mes (1-12) |
| `is_weekend` | 1 si sabado o domingo |
| `is_fallas` | 1 si fecha cae dentro del periodo de Fallas |
| `hora_sin`, `hora_cos` | Codificacion ciclica de la hora |
| `mes_sin`, `mes_cos` | Codificacion ciclica del mes |

### Features autorregresivos

| Variable | Descripcion |
|---|---|
| `{pm25,no2,o3}_lag{1,3,6,24}` | Concentracion 1/3/6/24h antes |
| `{pm25,no2,o3}_rolling_{6,12,24}h` | Media movil de 6/12/24h |

### Estacion

| Variable | Descripcion |
|---|---|
| `station_name` | Nombre de la estacion de la RVVCCA |
| `fecha` | Timestamp horario (zona UTC+1) |

## Estaciones incluidas

- Francia
- Moli del Sol
- Pista de Silla
- Puerto Moll Trans. Ponent
- Puerto Valencia
- Puerto llit antic Turia
- Universidad Politecnica

## Volumen del dataset

- **Filas totales**: ~192.000 registros horarios
- **Cobertura temporal real**: 2016-01-02 a 2021-12-31 (con gaps documentados por estacion)
- **Numero de estaciones**: 7

## Limitaciones conocidas

- **Gap 2022-2025**: el dataset oficial del Ajuntament no se actualiza mas alla del 31/12/2021. Este dataset preprocesado cubre por tanto unicamente hasta esa fecha.
- **Cobertura desigual entre estaciones**: estaciones como "Puerto Valencia" tienen solo ~5% de cobertura por su incorporacion tardia a la red.
- **Imputacion**: los huecos cortos (<1h) se han imputado por interpolacion lineal. Los huecos largos no se rellenan.

## Reproducibilidad

El pipeline completo de preparacion esta disponible en el repositorio publico de AirVLC: <https://github.com/miguelzamitabastos/AirVLC>.

Script clave: `src/ml/prepare_colab_dataset_v2.py`.

## Licencia

Este dataset derivado se distribuye bajo licencia **Creative Commons Attribution 4.0 International (CC-BY-4.0)**, manteniendo la licencia original de la fuente.

## Contacto

Miguel Zamit Monsalve -- GitHub `@miguelzamitabastos`
