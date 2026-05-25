# Anexo A - Capturas de la aplicación móvil

Las capturas siguientes muestran las pantallas principales de la aplicación AirVLC en sus dos plataformas objetivo, iOS y Android. La aplicación mantiene la misma identidad visual y la misma estructura funcional en ambos sistemas operativos, lo que es consecuencia directa de la elección de Flutter como tecnología de desarrollo multiplataforma.

## A.1 Mapa de Riesgo

![Figura A.1 - Mapa de Riesgo en iOS](docs/images/MapaIOS.png)

![Figura A.2 - Mapa de Riesgo en Android](docs/images/MapaAndroid.png)

El mapa de riesgo presenta las siete estaciones de la RVVCCA del municipio de València sobre un mapa interactivo basado en OpenStreetMap. Cada estación se muestra con un código de color que refleja el nivel de riesgo respecto a los umbrales de la Organización Mundial de la Salud. La persona usuaria puede filtrar por contaminante (PM2.5, NO2 u O3) y por horizonte temporal (ahora, mañana, pasado mañana o dentro de tres días).

## A.2 Serie temporal y predicción

![Figura A.3 - Serie temporal en iOS](docs/images/SerieTemporalIOS.png)

![Figura A.4 - Serie temporal en Android](docs/images/SerieTemporalAndroid.png)

La pantalla de serie temporal muestra para una estación seleccionada el histórico de las últimas setenta y dos horas junto a la predicción futura hasta setenta y dos horas vista. La aplicación informa explícitamente de la incertidumbre creciente con el horizonte temporal mediante un aviso de transparencia, lo que constituye uno de los compromisos metodológicos del proyecto.

## A.3 Asistente conversacional

![Figura A.5 - Chat en iOS](docs/images/ChatIOS.png)

![Figura A.6 - Chat en Android](docs/images/ChatAndroid.png)

El asistente conversacional permite preguntar al sistema en lenguaje natural y obtener respuestas estructuradas. La pantalla muestra ejemplos reales de conversaciones, en los que la persona usuaria pregunta por la estación con peor calidad del aire para un contaminante determinado y recibe un ranking acompañado de una recomendación personalizada en función de su perfil de salud.

<!-- pagebreak -->
