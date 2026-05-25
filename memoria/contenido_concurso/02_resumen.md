# 2. Resumen ejecutivo

AirVLC es un sistema integral que combina un modelo de aprendizaje profundo (LSTM con atencion de Bahdanau y salida multitarget), una aplicacion movil multiplataforma en Flutter, un asistente conversacional por texto y voz (AWS Lex, Polly y Transcribe) y una infraestructura de datos poliglota orquestada con Docker Compose.

El proyecto se apoya en datos abiertos del Ajuntament de Valencia y de la Generalitat Valenciana. Su aportacion principal no es solo predecir la calidad del aire, sino **documentar y mitigar un gap critico**: el dataset oficial horario del portal municipal no se actualiza desde el 31 de diciembre de 2021. AirVLC reconstruye el flujo en tiempo real mediante ingesta automatizada (GVA + WAQI + AEMET), publica el dataset preprocesado en Zenodo y ofrece una herramienta ciudadana accesible.

La validacion del modelo sigue un protocolo de walk-forward cross-validation (5 folds, expanding window por estacion), con R² medio de 0,866 sobre los tres contaminantes. Un componente de monitorizacion continua (*tracker de fiabilidad*) compara predicciones y valores reales en produccion para detectar deriva del modelo.

El codigo, la documentacion y el dataset son reutilizables por terceros bajo licencias abiertas (MIT y CC-BY-4.0).
