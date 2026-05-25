# Imágenes necesarias para la memoria

Este documento lista todas las imágenes que se referencian (o se pueden referenciar) desde la memoria oficial del IES Abastos y desde la memoria-resumen del concurso. La idea es que tengas una checklist única y puedas ir cumpliendo casillas conforme vayas recopilando o generando los assets.

## Convenios generales

- **Formato**: PNG preferentemente, JPG aceptado.
- **Resolución mínima**: 1280 px en el lado mayor.
- **Modo de color**: RGB (no CMYK).
- **Orientación**: tal cual aparece en la app o el notebook (no rotar manualmente).
- **Compresión**: PNG sin pérdida o JPG calidad 90 % o superior.
- **Nombres de fichero**: minúsculas, separadores con guion bajo, sin tildes ni espacios.

El generador (`memoria/generador_memoria.py`) ya redimensiona automáticamente las imágenes en función de su aspect ratio (anchura máxima 14 cm, altura máxima 10 cm), así que no es necesario que las recortes manualmente para encajar.

---

## 1. Imágenes ya disponibles en el repositorio

Estas seis imágenes ya están comprometidas en `docs/images/` y se referencian desde el Anexo A de la memoria IES. No hace falta hacer nada con ellas.

| Pantalla | iOS | Android |
|---|---|---|
| Mapa de Riesgo | `docs/images/MapaIOS.png` | `docs/images/MapaAndroid.png` |
| Serie temporal | `docs/images/SerieTemporalIOS.png` | `docs/images/SerieTemporalAndroid.png` |
| Chat | `docs/images/ChatIOS.png` | `docs/images/ChatAndroid.png` |

---

## 2. Imágenes que necesitas APORTAR para la memoria IES (Anexo A)

Las seis del bloque anterior cubren las pantallas troncales (mapa, serie temporal, chat). El Anexo A queda cerrado con esas, así que **no hace falta más** para la memoria IES si la quieres entregar ya.

Si quieres enriquecer el Anexo A más adelante con pantallas adicionales, los assets recomendados son los siguientes (todos opcionales):

- `docs/images/DashboardIOS.png` y `docs/images/DashboardAndroid.png`: vista general de las 7 estaciones (pantalla `features/dashboard/`).
- `docs/images/ModoVozIOS.png` y `docs/images/ModoVozAndroid.png`: modo voz con AWS Polly (pantalla `features/voice_mode/`).
- `docs/images/RoutePlannerIOS.png` y `docs/images/RoutePlannerAndroid.png`: planificador de ruta saludable (pantalla `features/route_planner/`).
- `docs/images/PerfilIOS.png` y `docs/images/PerfilAndroid.png`: pantalla de perfil de salud (pantalla `features/profile/`).
- `docs/images/SuscripcionesIOS.png` y `docs/images/SuscripcionesAndroid.png`: alertas personalizadas (pantalla `features/subscriptions/`).
- `docs/images/CompararIOS.png` y `docs/images/CompararAndroid.png`: comparativa entre estaciones (pantalla `features/stations_compare/`).

---

## 3. Imágenes recomendadas para REFORZAR la memoria IES (cuerpo principal)

Las siguientes figuras refuerzan el cuerpo principal del documento. **No son obligatorias** porque ahora mismo no se referencian desde el texto, pero si las generas conviene añadirlas porque mejoran mucho la lectura. Las rutas son sugerencias.

### 3.1 Diagrama de arquitectura general

- **Ruta sugerida**: `docs/images/arquitectura.png`
- **Origen**: ya existe un diagrama Mermaid en `README.md` del repositorio (sección *Arquitectura técnica*). Puedes exportarlo como PNG con la herramienta web Mermaid Live Editor o con la extensión de Mermaid en Cursor / VS Code.
- **Dónde encaja**: Capítulo 2.1 (Visión general de la arquitectura) o como Figura 2.1 al inicio del Capítulo 2.

### 3.2 Diagrama del flujo de datos

- **Ruta sugerida**: `docs/images/flujo_datos.png`
- **Origen**: dibujado manualmente en draw.io / Excalidraw / Lucidchart. Cubrir: ingestas (RVVCCA + GVA + WAQI + AEMET) → preprocesado → MongoDB → modelo → API → app.
- **Dónde encaja**: Capítulo 2.6 (Flujo de datos).

### 3.3 Esquema del modelo LSTM-Attention-Multi

- **Ruta sugerida**: `docs/images/modelo_arquitectura.png`
- **Origen**: salida de `keras.utils.plot_model()` desde el notebook `notebooks/11_v2_Colab_Multitarget.ipynb`, o bien una versión dibujada manualmente del diagrama capas.
- **Dónde encaja**: Capítulo 3.3 (Modelo de aprendizaje profundo).

### 3.4 Gráfica de resultados walk-forward

- **Ruta sugerida**: `docs/images/walk_forward_r2.png`
- **Origen**: ya se genera en el notebook `notebooks/12_walk_forward_cv.ipynb`. Buscar el output `walk_forward_r2_per_fold.png`.
- **Dónde encaja**: Capítulo 3.4 (Validación walk-forward) o Capítulo 4.1 (Métricas del modelo).

### 3.5 Curvas de pérdida del entrenamiento

- **Ruta sugerida**: `docs/images/loss_curves.png`
- **Origen**: notebook `notebooks/12_walk_forward_cv.ipynb`, output `walk_forward_loss_curves.png`.
- **Dónde encaja**: Capítulo 3.3 (Modelo) como anexo gráfico, o Anexo B.

### 3.6 Predicción frente a real

- **Ruta sugerida**: `docs/images/pred_vs_real.png`
- **Origen**: notebook `notebooks/12_walk_forward_cv.ipynb`, output `walk_forward_pred_vs_real.png`.
- **Dónde encaja**: Capítulo 4.1 (Métricas del modelo) como evidencia visual del ajuste.

### 3.7 Análisis de calidad de datos (EDA)

- **Ruta sugerida**: `docs/images/eda_calidad_datos.png`
- **Origen**: notebook `notebooks/eda/*.ipynb`. Una gráfica del porcentaje de NaN por estación o de superación de umbrales OMS.
- **Dónde encaja**: Capítulo 3.2 (Análisis exploratorio).

### 3.8 Stack tecnológico (logos)

- **Ruta sugerida**: `docs/images/stack_logos.png`
- **Origen**: composición manual o uso de servicios como deps.dev / logoipsum. Mostrar logos de Python, Flask, Flutter, MongoDB, PostgreSQL, Docker, AWS y GitHub Actions.
- **Dónde encaja**: Capítulo 2.7 (Tecnologías empleadas).

---

## 4. Imágenes recomendadas para la MEMORIA-RESUMEN del CONCURSO

La memoria-resumen del concurso tiene un límite estricto de 8 a 10 páginas, por lo que solo conviene incluir 2 o 3 figuras como máximo. La selección sugerida es:

| Figura | Ruta sugerida | Justificación |
|---|---|---|
| Arquitectura general | `docs/images/arquitectura.png` | Comunica de un vistazo el alcance del sistema. |
| Walk-forward R² | `docs/images/walk_forward_r2.png` | Evidencia visual de la calidad técnica del modelo. |
| Mapa de Riesgo en la app | `docs/images/MapaIOS.png` | Evidencia de utilidad pública y aplicabilidad. |

---

## 5. Imágenes administrativas (logo, portada, etc.)

Estas imágenes son opcionales pero pueden enriquecer la portada o los encabezados del documento.

- **Logo del IES Abastos**: `memoria/imagenes/logo_ies_abastos.png`. Lo puedes descargar de la propia web del centro.
- **Logo del Ajuntament de València**: `memoria/imagenes/logo_ajuntament_valencia.png`. Descargable del Portal de Datos Abiertos o de la sede electrónica del Ajuntament.
- **Logo Premios Datos Abiertos 2026**: `memoria/imagenes/logo_premios_datos_abiertos.png` o `.svg`. Disponible en la página oficial del concurso.
- **Logo AirVLC**: `memoria/imagenes/logo_airvlc.png`. Si lo generas tú, mejor con fondo transparente.

Actualmente, la portada del documento es sólo texto. Si quieres incluir un logo en la portada, dilo y se modifica el generador `memoria/generador_memoria.py` para insertarlo.

---

## 6. Checklist rápida

Para llevar el control, marca con una X conforme las vayas teniendo.

### Mínimo imprescindible

- [x] `docs/images/MapaIOS.png`
- [x] `docs/images/MapaAndroid.png`
- [x] `docs/images/SerieTemporalIOS.png`
- [x] `docs/images/SerieTemporalAndroid.png`
- [x] `docs/images/ChatIOS.png`
- [x] `docs/images/ChatAndroid.png`

### Refuerzos opcionales del cuerpo

- [ ] `docs/images/arquitectura.png`
- [ ] `docs/images/flujo_datos.png`
- [ ] `docs/images/modelo_arquitectura.png`
- [ ] `docs/images/walk_forward_r2.png`
- [ ] `docs/images/loss_curves.png`
- [ ] `docs/images/pred_vs_real.png`
- [ ] `docs/images/eda_calidad_datos.png`
- [ ] `docs/images/stack_logos.png`

### Pantallas adicionales del Anexo A

- [ ] Dashboard iOS / Android
- [ ] Modo Voz iOS / Android
- [ ] Route Planner iOS / Android
- [ ] Perfil iOS / Android
- [ ] Suscripciones iOS / Android
- [ ] Comparativa de Estaciones iOS / Android

### Administrativas

- [ ] Logo IES Abastos
- [ ] Logo Ajuntament de València
- [ ] Logo Premios Datos Abiertos 2026
- [ ] Logo AirVLC

---

## 7. Cómo añadir una imagen nueva a la memoria

Si añades una imagen nueva, el flujo es el siguiente:

1. Guarda el fichero en `docs/images/<nombre_descriptivo>.png` (preferentemente) o en `memoria/imagenes/` si es específica de la memoria.
2. Abre el capítulo correspondiente en `memoria/contenido/<NN>_<nombre>.md`.
3. Inserta la imagen con la sintaxis Markdown estándar:

   ```
   ![Pie de figura descriptivo](docs/images/<nombre_descriptivo>.png)
   ```

4. Vuelve a compilar con:

   ```
   .venv/bin/python memoria/generador_memoria.py --modo ies --pdf
   ```

5. Abre el `.docx` generado en Word y, sobre el índice, clic derecho → *Actualizar campos* → *Actualizar toda la tabla* para que la nueva sección aparezca.

El generador resuelve las rutas en relación a la raíz del repositorio, por lo que no hace falta indicar la ruta absoluta del fichero.
