# Revisión del TP final contra las observaciones del profesor

**Fuente de las observaciones:** `GMT20261126-223150_Recording_1920x1080.mp4` (clase del 26/11, 81 min,
transcripción completa en `luna-studies/temp/transcripcion_final.txt`).
**Proyecto revisado:** `Sistema_de_Riesgo_academico_IA_BASE_ANN/`.
**Fecha de la revisión:** 10/12/2026 (el mismo día de la defensa).

> En esa clase cada alumno mostró su proyecto. El profesor no dio una devolución por escrito: dio
> **instrucciones de cómo tiene que ser la defensa** y **correcciones puntuales a cada uno**. Abajo
> está todo lo que dijo, traducido a un checklist con estado real.

Estados: **CUMPLE** (ya está en el proyecto) · **PARCIAL** (está a medias o falta la parte expositiva)
· **FALTA** (no existe).

---

## 1. Lo que el profesor dijo de *tu* presentación (26/11)

| # | Qué pasó en la clase | Estado hoy |
|---|---|---|
| 1 | **Elogió el `.bat`**: "yo hice un bat que hace todo el trabajo" → lo compartió por el chat y les dijo a los demás que lo usen: *"está súper genial para que ustedes nada más lo ejecuten y chao"*. | **CUMPLE** — `iniciar.bat` existe y levanta backend + navegador. Usalo como apertura de la demo. |
| 2 | **"Acá no preparé nada"** → pidió tener los datos de prueba anotados: *"no improvisen datos; tengan anotadito qué van a meter y qué va a responder el modelo"*. | **CUMPLE** — los 3 casos del `guion_demo.md` están verificados contra el modelo real (`95,68 % / 88,18 % / 98,34 %`, reproducidos el 10/12). En la clase improvisaste `sem2_inscriptas = 19` y dio **99,64 %**, un número que no estaba documentado. |
| 3 | **No supiste explicar cómo creaste la red**: *"¿cuántas capas colocó?, ¿cuántas neuronas?, ¿cuál fue la función de activación?"* → respondiste "lo prometo que lo voy a estudiar". | **CUMPLE en el proyecto / PARCIAL en el discurso** — está todo en `informe_final.md` §4.2; lo que faltaba era tenerlo en la boca. Va en el bloque 4 del guion. |
| 4 | **No supiste dónde el código guarda el modelo**: *"¿a dónde lo estás mandando guardar?"* → "buena pregunta, para estudiarla". | **CUMPLE** — `entrenamiento.py` línea 337-338: `ruta_modelo = BACKEND / "modelo_ia.h5"` + `modelo.save(ruta_modelo)`. |
| 5 | **Detectó dos modelos** (`.h5` y `.keras`) y un backend que leía uno y si no existía leía el otro: *"eso no va… vas a tener un único archivo"*. | **CUMPLE (corregido)** — `backend/app.py` hoy tiene `cargar_modelo()` con una sola ruta (`modelo_ia.h5`) y el entrenamiento exporta **un solo** archivo. Conviene decirlo en voz alta: "después de la clase saqué el respaldo". |
| 6 | Quedó marcado el punto débil general: **orden, vocabulario técnico y práctica previa**. | **FALTA la práctica** — el guion está armado; falta correrlo en voz alta y cronometrado. |

---

## 2. Checklist de la defensa (lo que pidió para todos)

| # | Observación del profesor (textual) | Estado | Dónde está / qué falta |
|---|---|---|---|
| 1 | *"Hay que hacer una presentación en PowerPoint"*. | **FALTA → generada** | `demo/presentacion-defensa.pptx` (17 diapos, generada el 10/12) y `demo/guion-por-diapositiva.docx` (qué decir en cada una). |
| 2 | Orden fijo: saludo → compartir pantalla → **preguntar si se ve bien** → PPT → demo → código. | **PARCIAL** | El `guion_demo.md` tenía orden problema→dato→modelo→sistema→límites, pero no el protocolo de Meet ni el PPT. Ahora está en `defensa-15min.md`, bloques 0 a 8. |
| 3 | *"15 minutos máximo, 15 o 16, y 5 minutos para preguntas"*; con 5 alumnos y sala de a uno. | **PARCIAL** | Presupuesto de tiempos por bloque en `defensa-15min.md` (cierra en 15:00) + tabla de preguntas probables. Falta el ensayo cronometrado. |
| 4 | *"El modelo no lo vas a volver a correr en plena presentación, se te va a consumir un tiempo valioso"*. | **CUMPLE** | `guion_demo.md` lo dice y `iniciar.bat` no entrena: solo levanta Flask. |
| 5 | Empezar por el dataset: origen, registros, variables, variable objetivo, predictoras usadas y por qué. | **CUMPLE en el informe / PARCIAL en el guion** | `informe_final.md` §3. En el guion es el bloque 2, con el dataset nombrado y no "el que venía". |
| 6 | El foco del código es el modelo: *"unos seis minutos explicando lo que sería el modelo"*. | **PARCIAL** | El `guion_demo.md` le daba 2 minutos al recorrido técnico. Ahora el bloque 4 (red) + bloque 7 (código del modelo) suman ~4 min y el resto se apoya en el sistema andando. |
| 7 | Vocabulario técnico: capas de entrada/ocultas/salida, neuronas, funciones de activación (qué devuelve cada una y para qué), optimizador y loss. | **CUMPLE** | `informe_final.md` §4.2 y bloque 4 del guion. **Ojo:** el profesor dijo en la clase que "ReLU devuelve un valor entre 0 y 1" — eso es incorrecto: ReLU es `max(0, x)`. La respuesta correcta es la del informe; no repitas el error del profesor. |
| 8 | *"Tiene que quedar claro dónde y cómo se guarda el modelo, y que el backend lea un único archivo"*. | **CUMPLE** | `entrenamiento.py` bloque 8 (`modelo.save(BACKEND / "modelo_ia.h5")`) y `app.py` (`load_model(BASE / "modelo_ia.h5")`). Se explica en el bloque 7. |
| 9 | *"Código sectorizado por bloques, con mayúsculas y asteriscos"*. | **CUMPLE** | `entrenamiento.py` tiene 8 bloques numerados con `titulo("1. CARGA DEL DATASET")` que imprime `=====` antes y después. |
| 10 | Carpetas ordenadas: `frontend` / `backend` / `modelo` / entrenamiento. | **CUMPLE** | Es exactamente la estructura del proyecto. |
| 11 | *"Los gráficos: qué significa la línea azul, la naranja, qué se refiere"*. | **CUMPLE** | Bloque 5 del guion: azul = entrenamiento, naranja = validación, y qué se vería si hubiera sobreajuste. |
| 12 | *"No se desgasten en HTML y CSS; lo que interesa es el backend y el modelo"*. | **CUMPLE** | Bloque 7: 30 s frontend, 40 s backend, 1 min el modelo. |
| 13 | *"Cuando usan otro dataset, eso tiene que estar especificado en el documento y en la presentación"*. | **CUMPLE** | Usaste el dataset sugerido (UCI 697), está declarado en portada, §3 y LEEME. |
| 14 | *"Documenten y súbanlo a su canal (GitHub)"*. | **PENDIENTE** | La carpeta **no es un repositorio git** (`No hay .git`). Sugerencia: subirlo después del final, no hoy. |
| 15 | *"Al archivo del dataset no lo llamen `dataset` a secas, sea específico"*. | **PARCIAL (menor)** | `modelo/dataset.csv` es genérico. **No lo renombres hoy**: toca `entrenamiento.py` (constante `NORMALIZADO`) y `LEEME.md`. Queda como mejora post-defensa. |
| 16 | *"Practiquen antes, practiquen, practiquen"*. | **PENDIENTE** | Ensayo completo una vez con reloj. Si querés, mandale el PPT al profesor por mail antes (lo ofreció en la clase). |

---

## 3. Lo que el proyecto ya tiene y conviene mostrar (no es observación, es munición)

- **`informe_final.md` / `.pdf`**: 7 páginas, con comparación honesta contra la línea base
  logística. Ese punto —"la red no gana en todo"— es lo que separa un trabajo de alumno de un
  trabajo defendible. No lo escondas: usalo.
- **Scripts reproducibles**: `entrenamiento.py` con semilla 42 regenera dataset normalizado,
  gráficos, métricas y artefactos. Si preguntan "¿esto lo puedo repetir?", la respuesta es sí.
- **Validación de entrada en la API**: rangos, coherencia (`aprobadas ≤ inscriptas`), carrera
  existente y 400 con detalle. Es el diferencial que casi ningún compañero mostró.
- **`/health`**: estado, clases, rangos y carreras válidas sin abrir el código.

---

## 4. Mapa de la consigna (las 5 etapas) a las diapositivas

La consigna del TP pide cinco etapas y dos entregables. Así queda cubierta en la defensa:

| Etapa de la consigna | Dónde se ve | Diapositivas |
|---|---|---|
| 1. Selección y análisis del dataset (origen, variables, target, tipos) | PPT + informe §3 | 3 y 4 |
| 2. Preparación (limpieza, nulos, categóricas, escalado, split) | PPT + código | 5 |
| 3. Construcción del modelo (capas, neuronas, activaciones, optimizador, loss) | PPT + `entrenamiento.py` bloque 4 | 6 |
| 4. Entrenamiento y evaluación (gráficos, métricas, exportación del `.h5`) | PPT + gráficos reales | 7, 8 y 9, y 14 |
| 5. Integración (formulario → API → modelo → respuesta) | demo en vivo | 11 y 12 |
| Entregable 1: sistema funcionando | demo con `iniciar.bat` | 11-14 |
| Entregable 2: documento técnico | `informe_final.pdf` | 16 (se menciona, no se muestra) |

**No existe un PowerPoint original del profesor**: el scaffold del TP traía `frontend/`, `backend/` y
`modelo/`, sin presentación, y los `.zip` de entrega no incluyen ningún `.pptx`. El deck se armó desde
cero siguiendo el orden que dictó en la clase del 26/11 y esta tabla.

---

## 5. Riesgos para hoy (y cómo se cubren)

| Riesgo | Cobertura |
|---|---|
| El navegador no carga a la primera | `iniciar.bat` espera 4 s; si falla, F5 y, si no, `cd backend` + `py -3.12 app.py`. |
| Se corta el compartir pantalla (le pasó a Lourdes) | Antes de empezar: "¿se ve bien?" y volver a compartir si hace falta. |
| Te preguntan por las activaciones | Bloque 4 + tabla de preguntas (`ReLU = max(0,x)`, softmax suma 1). |
| Te preguntan dónde se guarda el modelo | Bloque 7, con el archivo abierto en la línea exacta. |
| Te preguntan por qué la red no es mejor que la logística | Bloque 5: "no gana en exactitud, gana en F1 macro y en Enrolled; si el objetivo fuera solo abandono, bajo el umbral". |
| Se te va el tiempo | Los bloques 2, 3 y 5 tienen recortes marcados; el bloque 4 (modelo) no se recorta. |
