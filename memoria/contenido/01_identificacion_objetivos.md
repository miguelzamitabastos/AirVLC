# 1. Identificación y objetivos del proyecto

## 1.1 Identificación del proyecto

El proyecto presentado en esta memoria recibe el nombre de **AirVLC** y consiste en un sistema integral de monitorización y predicción de la calidad del aire de la ciudad de València. El proyecto se desarrolla en el marco del curso de especialización en Inteligencia Artificial y Big Data del IES Abastos, durante el curso académico 2025-2026, dentro del grupo 8IA, y se presenta de manera simultánea como Trabajo Final del Máster y como candidatura a los Premios de Datos Abiertos y Periodismo de Datos del Ajuntament de València 2026, en su categoría de Dades Obertes.

La tutela académica del proyecto corresponde a Vicent Pavel Tortosa Lorenzo, profesor del IES Abastos, quien ha realizado el seguimiento metodológico a lo largo del curso. La autoría es individual y recae en Miguel Zamit Monsalve.

El repositorio público del proyecto se encuentra disponible en `https://github.com/miguelzamitabastos/AirVLC_Proyecto`, donde se publica la totalidad del código fuente bajo licencia MIT y toda la documentación técnica complementaria. El dataset preprocesado utilizado en el entrenamiento del modelo se ha publicado en el repositorio académico Zenodo con el identificador persistente https://doi.org/10.5281/zenodo.20285646, bajo licencia Creative Commons Attribution 4.0 International, lo que garantiza la trazabilidad y la reutilización por parte de la comunidad científica y de la propia ciudadanía interesada.

## 1.2 Contexto y motivación

La calidad del aire urbano constituye uno de los principales determinantes ambientales de la salud pública. La Organización Mundial de la Salud sitúa a la contaminación atmosférica entre los factores de riesgo evitables con mayor impacto sobre la morbilidad respiratoria y cardiovascular en Europa. La exposición prolongada a partículas finas como el PM2.5 y a gases contaminantes como el dióxido de nitrógeno se asocia de manera directa a un mayor riesgo de enfermedades cardiovasculares, accidentes cerebrovasculares, cáncer de pulmón y agravamiento de patologías respiratorias crónicas como el asma. Por su parte, la exposición a niveles elevados de ozono troposférico afecta de manera particular a la población infantil, a las personas mayores y a quienes practican actividad física al aire libre.

En ciudades del tamaño y de las características de València, donde conviven a diario el tráfico rodado, la actividad portuaria, los episodios estivales de calima sahariana y las DANAs propias del clima mediterráneo, disponer de información predictiva accesible y comprensible para la ciudadanía deja de ser una aportación accesoria y se convierte en una necesidad social directa. La transformación de los datos abiertos municipales en herramientas útiles para la toma de decisiones cotidiana es, precisamente, una de las líneas estratégicas que persigue el Ajuntament de València a través de su Portal de Dades Obertes y de las convocatorias de premios a proyectos basados en estos datos.

El Ajuntament de València mantiene una red consolidada de medición de la calidad del aire, la **Red Valenciana de Vigilancia y Control de la Contaminación Atmosférica (RVVCCA)**, y publica el histórico horario de sus estaciones en su Portal de Datos Abiertos. Estos datos constituyen un activo público de gran valor que abre la puerta a iniciativas como la presente, orientadas a transformar la información pública en utilidad cotidiana mediante técnicas de aprendizaje profundo, ingeniería de datos y desarrollo de software multiplataforma.

Durante la fase de análisis exploratorio se identificó, no obstante, una limitación significativa: el dataset oficial *Datos horarios de calidad del aire desde 2016* del Portal de Datos Abiertos no se actualiza desde el 31 de diciembre de 2021. Lejos de descartar el proyecto, esta limitación se ha convertido en una de sus aportaciones diferenciales: AirVLC reconstruye el flujo de datos para el periodo 2022 en adelante mediante ingesta automatizada desde la API WFS de la Generalitat Valenciana y desde el agregador WAQI, y documenta el hallazgo como contribución al ecosistema municipal de datos abiertos.

## 1.3 Objetivos generales

Los objetivos generales que se plantearon al inicio del proyecto son los siguientes:

1. Demostrar que las técnicas de inteligencia artificial aplicadas a datos abiertos municipales pueden generar valor público real, anticipando episodios de mala calidad del aire y facilitando la toma de decisiones individuales y colectivas.
2. Construir un sistema reproducible y verificable de extremo a extremo, basado íntegramente en datos públicos, que pueda servir como referencia metodológica para futuros proyectos de smart cities en el ámbito de la calidad ambiental.
3. Ofrecer a la ciudadanía de València una herramienta accesible que comunique información compleja en lenguaje comprensible, mediante visualizaciones interactivas, alertas personalizadas y diálogo por voz.

## 1.4 Objetivos específicos

A partir de los objetivos generales, se han concretado los siguientes objetivos específicos, agrupados en cinco bloques funcionales:

1. **Construcción de un pipeline de datos**: se persigue ingerir, limpiar, enriquecer y almacenar los datos horarios de las estaciones de la RVVCCA correspondientes al municipio de València, integrando fuentes complementarias para garantizar la frescura de la información en producción y la cobertura del periodo histórico para el entrenamiento de los modelos.
2. **Desarrollo de un modelo de aprendizaje profundo**: se busca entrenar y validar una red neuronal capaz de predecir niveles horarios de PM2.5, NO2 y O3 a 24, 48 y 72 horas vista, alcanzando coeficientes de determinación superiores a 0,85 en los tres contaminantes objetivo y manteniendo la robustez temporal mediante validación walk-forward.
3. **Construcción de una API REST**: se plantea exponer las predicciones y los datos derivados mediante un servicio web documentado y versionado, accesible desde cualquier cliente y orientado tanto al consumo por parte de la aplicación móvil como al uso por parte de terceros que deseen integrar AirVLC en sus propias herramientas.
4. **Construcción de una aplicación móvil multiplataforma**: se persigue ofrecer una interfaz nativa para iOS y Android, con perfil de salud personalizable, alertas configurables, modo de voz, planificador de rutas saludables y comparativa de estaciones, todo ello construido sobre una única base de código.
5. **Integración de un asistente conversacional**: se plantea permitir la interacción mediante texto y voz a partir de los servicios de procesamiento del lenguaje natural de AWS (Lex, Polly y Transcribe), facilitando el acceso a la información a las personas con dificultades de visión o que prefieran prescindir de las interfaces tradicionales.

A estos cinco objetivos específicos se añaden dos objetivos transversales de carácter metodológico: la **publicación reproducible del dataset preprocesado** en Zenodo con un identificador persistente, y la **monitorización continua de la fiabilidad del modelo en producción** mediante un tracker propio que compara las predicciones generadas con los valores reales que se observan en las horas posteriores.

## 1.5 Alcance del proyecto

El proyecto cubre el ciclo completo desde la ingesta del dato primario hasta la presentación de la información a la persona usuaria final. Quedan, por tanto, dentro del alcance del proyecto:

- Las siete estaciones canónicas de la RVVCCA situadas en el municipio de València: Francia, Molí del Sol, Pista de Silla, Puerto Moll Trans. Ponent, Puerto València, Puerto llit antic Túria y Universidad Politécnica.
- Los tres contaminantes de mayor impacto sanitario seleccionados como variables objetivo del modelo: PM2.5, NO2 y O3.
- La predicción horaria a horizontes de 24, 48 y 72 horas para cada combinación de estación y contaminante.
- Una aplicación móvil funcional compilable tanto para iOS como para Android, con todas las pantallas descritas en el capítulo de desarrollo.
- Un asistente conversacional integrado con los servicios de procesamiento del lenguaje natural de AWS.
- Una infraestructura desplegable de manera reproducible en local mediante Docker Compose, que orquesta los servicios de bases de datos, búsqueda, caché y orquestación de flujos.

Quedan, por el contrario, fuera del alcance del proyecto en su versión académica, identificándose como líneas futuras:

- El despliegue de la aplicación móvil en las tiendas oficiales App Store y Google Play.
- La cobertura geográfica del área metropolitana de València más allá del término municipal.
- La incorporación de contaminantes secundarios como dióxido de azufre, monóxido de carbono o compuestos orgánicos volátiles.
- La integración con modelos físico-químicos de calidad del aire como CHIMERE o CALIOPE.
- La cuantificación formal de la incertidumbre asociada a cada predicción mediante intervalos de confianza calibrados.

Estas líneas futuras se desarrollan en mayor detalle en el capítulo de evaluación y conclusiones.

<!-- pagebreak -->
