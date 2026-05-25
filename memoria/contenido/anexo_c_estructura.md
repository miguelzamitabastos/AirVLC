# Anexo C - Estructura del repositorio

Para facilitar la navegación del repositorio público a las personas evaluadoras, se incluye a continuación una representación esquemática de su estructura principal.

```
AirVLC_Proyecto/
├── README.md                         Documentacion principal del proyecto
├── CITATION.cff                      Metadatos de citacion (incluye DOI Zenodo)
├── LICENSE                           Licencia MIT del codigo
├── requirements.txt                  Dependencias Python
├── docker-compose.yml                Orquestacion del stack completo
├── src/                              Codigo fuente Python
│   ├── api/                          API REST Flask v1 y v2
│   ├── ml/                           Pipeline de preprocesado, modelo y tracker
│   ├── ingestion/                    Clientes de ingesta (GVA, WAQI, AEMET, etc.)
│   ├── services/                     Orquestador chatbot (Lex, Polly, Transcribe)
│   └── scripts/                      Scripts CLI
├── app/                              Aplicacion movil Flutter
│   └── lib/
│       ├── core/                     Cliente API, voz, almacenamiento, notificaciones
│       └── features/                 Pantallas funcionales de la app
├── notebooks/                        Notebooks de exploracion, entrenamiento y validacion
│   ├── 11_v2_Colab_Multitarget.ipynb     Modelo final
│   ├── 12_walk_forward_cv.ipynb           Validacion temporal
│   └── eda/                                Analisis exploratorio
├── tests/                            Tests automatizados (pytest)
│   ├── api/
│   ├── ml/
│   └── ingestion/
├── docker/                           Configuracion Docker (Logstash, GPU)
├── .github/workflows/                4 workflows de GitHub Actions
│   ├── tests.yml                     Tests Python con cobertura
│   ├── flutter-tests.yml             Tests de widget Flutter
│   ├── lint.yml                      Analisis estatico (ruff, bandit)
│   └── ingesta.yml                   Cron horario (ingesta + prediccion + tracker)
├── docs/                             Documentacion tecnica complementaria
│   ├── architecture.md               Diagrama y explicacion de arquitectura
│   ├── data_sources.md               Detalle de fuentes de datos
│   ├── model_card.md                 Model Card siguiendo Mitchell et al. (2019)
│   ├── walk-forward.md               Detalle del protocolo de validacion
│   └── images/                       Capturas de la app y diagramas
├── memoria/                          Material de la memoria oficial IES Abastos
│   ├── generador_memoria.py          Generador python-docx
│   ├── contenido/                    Capitulos en Markdown
│   └── salida/                       Artefactos generados (.docx y PDF)
├── zenodo/                           Material de publicacion del dataset en Zenodo
│   ├── dataset_card.md
│   ├── metadata.json
│   ├── data_dictionary.csv
│   └── manifest.txt
└── data/                             Datos del proyecto (logs no versionados)
    └── logs/                         Logs de predicciones para el tracker
```

El detalle completo de cada carpeta y de cada modulo se encuentra documentado en los ficheros `README.md` y `docs/architecture.md` del propio repositorio.

<!-- pagebreak -->
