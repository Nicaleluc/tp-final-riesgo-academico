# Guion de la demo — Proyecto Final

**Entrega:** 26/11/2026 · **Peso:** 40 % (10 puntos son de presentación y funcionamiento)
**Autor:** Nicolás Lucero · **Sistema:** `Sistema_de_Riesgo_academico_IA_BASE_ANN/`

Los 10 puntos de "Presentación y funcionamiento final" se ganan mostrando el flujo completo, no
contando el código. La demo dura **5 a 7 minutos** y va en este orden: problema → dato → modelo →
sistema andando → límites.

---

## Antes de empezar (checklist de 2 minutos)

1. `cd backend` y `py -3.12 app.py`. Cuando aparece `Running on http://127.0.0.1:5000`, abrir el navegador.
2. Verificar que carga el formulario (si el modelo no existiera, la consola tira error al arrancar).
3. Tener abiertos en pestañas: el formulario, `modelo/grafico_entrenamiento.png` y `modelo/matriz_confusion.png`.
4. **No** correr `entrenamiento.py` durante la demo (tarda y no aporta en vivo).

Datos ya cargados = los **tres botones de ejemplo** debajo del formulario. Completar campos con los
mismos valores (ver tabla) tiene el mismo efecto; los botones solo evitan tipear en vivo.

---

## Caso 1 — Riesgo alto (botón "Ejemplo: riesgo alto")

| Campo | Valor |
|---|---|
| Edad · Carrera | 24 · 9500 |
| Nota admisión · previa | 110 · 120 |
| Beca · Deudor · Cuotas al día | No · Sí · No |
| 1er semestre | 6 inscriptas · **1 aprobada** · promedio 7,5 |
| 2do semestre | 6 inscriptas · **0 aprobadas** · promedio 0 |

**Resultado esperado:** `Riesgo académico alto (deserción)` — **95,68 %** (Dropout 95,68 / Enrolled 4,32 / Graduate 0,0)

> "Este es el perfil que el sistema tiene que detectar: deudor, cuotas impagas y prácticamente sin
> materias aprobadas. La red devuelve 95 % de probabilidad de abandono. En la institución esto
> dispara contacto inmediato y tutoría."

## Caso 2 — Riesgo medio (botón "Ejemplo: riesgo medio")

| Campo | Valor |
|---|---|
| Edad · Carrera | 18 · 9119 |
| Nota admisión · previa | 141 · 149 |
| Beca · Deudor · Cuotas al día | No · No · Sí |
| 1er semestre | 5 inscriptas · 2 aprobadas · promedio 11,67 |
| 2do semestre | 5 inscriptas · 2 aprobadas · promedio 12,5 |

**Resultado esperado:** `Riesgo académico medio (estudiante en curso)` — **88,18 %** (Dropout 11,26 / Enrolled 88,18 / Graduate 0,56)

> "Este es el caso interesante: no hay señales rojas, pero el rendimiento es mediocre y constante.
> El modelo lo ubica en la clase minoritaria, `Enrolled`, que es justamente la que se pierde entre
> 'va bien' y 'abandonó'. Es la franja donde conviene el seguimiento periódico."

## Caso 3 — Perfil favorable (botón "Ejemplo: perfil favorable")

| Campo | Valor |
|---|---|
| Edad · Carrera | 20 · 9238 |
| Nota admisión · previa | 118,3 · 120 |
| Beca · Deudor · Cuotas al día | Sí · No · Sí |
| 1er semestre | 11 inscriptas · **11 aprobadas** · promedio 12 |
| 2do semestre | 11 inscriptas · **11 aprobadas** · promedio 12,75 |

**Resultado esperado:** `Bajo riesgo académico (trayectoria de graduación)` — **98,34 %** (Dropout 0,76 / Enrolled 0,9 / Graduate 98,34)

> "Acá la señal es la aprobación plena: inscriptas = aprobadas en los dos semestres. El sistema no
> genera alerta, que es tan importante como detectar el riesgo: no gastar tutorías donde no hacen falta."

**Cierre del bloque:** los tres casos muestran las tres salidas del modelo y el reparto completo de
probabilidades (las barras), no solo la etiqueta.

## Caso 4 (opcional, 30 segundos) — el sistema rechaza datos imposibles

Poné **Edad = 999** y apretá "Predecir": aparece en rojo
`edad: 999 esta fuera del rango 17-70` y no hay predicción. Lo mismo con 20 materias aprobadas sobre 2
inscriptas (`aprobadas no puede superar a inscriptas`).

> "La API valida tipo, rango, coherencia entre materias y que la carrera exista en el dataset. Antes de
> integrar el modelo al servicio, el sistema se protege: un dato imposible no devuelve una predicción
> con 100 % de confianza."

También sirve mostrar `GET /health` en el navegador: estado, clases, rangos y carreras válidas.

---

## Recorrido técnico (2 minutos, con las imágenes abiertas)

1. **Dataset:** UCI 697, 4.424 estudiantes reales de una institución portuguesa, 36 variables, sin nulos.
   "Usé 13: 12 numéricas y la carrera. Dejé afuera nacionalidad, ocupación de los padres e indicadores
   macroeconómicos porque son iguales para todos los alumnos del mismo año y no discriminan."
2. **Preparación:** `StandardScaler` + `OneHotEncoder` dentro de un `ColumnTransformer` ajustado
   **solo con el 80 % de entrenamiento** y guardado en `preprocesador.joblib`. "Si la API escalara
   distinto que el entrenamiento, la predicción sería basura. Por eso el mismo objeto viaja al backend."
3. **Modelo:** MLP `29 → 64 → 32 → 3`. ReLU en las ocultas, softmax en la salida, `adam`,
   `sparse_categorical_crossentropy`, dos `Dropout(0.2)`, `EarlyStopping` (paciencia 15) y
   **pesos de clase balanceados**.
4. **Gráfico de entrenamiento:** "Las dos curvas bajan y se estabilizan juntas: no hay sobreajuste.
   Se detuvo en la época 30 de 200."
5. **Resultados:** accuracy 75,59 %, **F1 macro 0,7147**. "Contra una regresión logística con los
   mismos datos la exactitud es casi igual (75,93 %), pero el F1 macro sube de 0,6697 a 0,7147: la red
   no gana en aciertos totales, gana en equilibrio entre clases, sobre todo detectando `Enrolled`."
6. **Matriz de confusión:** "El error grande está en `Enrolled`: 23 se van a Dropout y 34 a Graduate.
   Es esperable, es una clase que por definición está en el medio. En un sistema de alerta prefiero ese
   error a no detectar un abandono: el recall de Dropout es 0,68."
7. **Integración:** JSON del formulario → `POST /predict` → el backend reconstruye el `DataFrame`,
   aplica el preprocesador guardado, `predict`, `argmax` → etiqueta + confianza + probabilidades.

---

## Preguntas probables y respuesta corta

| Pregunta | Respuesta |
|---|---|
| ¿Por qué una red neuronal y no otro modelo? | Datos tabulares no lineales con interacciones; y la consigna lo exige. La comparación honesta con logística está en el informe: gana en F1 macro y en `Enrolled`, no en exactitud. |
| **¿La red es mejor que la logística en todo?** | **No, y está escrito en el informe.** La red duplica el recall de `Enrolled` (0,64 vs 0,31) y sube el F1 macro (0,71 vs 0,67), pero la logística detecta más abandonos (recall `Dropout` 0,74 vs 0,68). Si el objetivo fuera solo detectar abandono, lo correcto no es cambiar de modelo sino bajar el umbral sobre la clase `Dropout`. |
| ¿Por qué 64 y 32 neuronas? | Dos capas ocultas alcanzan para interacciones de 29 entradas; más capacidad no mejoró validación y sí aumentó el sobreajuste. Es un tamaño estándar y verificable. |
| ¿Por qué softmax y no sigmoid? | Son tres clases excluyentes: softmax devuelve una distribución que suma 1, y eso permite mostrarle al usuario el reparto completo. |
| ¿Por qué `sparse_categorical_crossentropy`? | Las etiquetas son enteros (0,1,2); la versión `sparse` evita el one-hot del target. |
| ¿Qué pasa si el dataset está desbalanceado? | `compute_class_weight('balanced')`: sin eso la red ignora `Enrolled` (18 % del total). |
| ¿Cómo evitan overfitting? | `Dropout 0.2`, `EarlyStopping` sobre `val_loss` con `restore_best_weights` y validación separada del test. |
| ¿Cómo evitan fuga de información? | El `ColumnTransformer` se ajusta solo con train; test y producción usan `transform`. |
| ¿Qué pasa si entra un dato fuera de rango o falta un campo? | La API valida tipo, rango, coherencia (aprobadas ≤ inscriptas) y que la carrera exista: 400 con el detalle. Error interno: 500. |
| ¿Qué carrera es el código 9500? | El dataset de la UCI publica `Course` como código y no publica la tabla de equivalencias; no se inventó. El modelo la usa como categoría porque captura dificultad relativa entre programas. |
| ¿Cómo se reentrena? | `py -3.12 entrenamiento.py`, semilla 42: regenera dataset, gráficos, métricas y artefactos. |
| ¿Cuál es la limitación principal? | Un solo país e institución; las etiquetas son la situación final, no un momento intermedio; `Enrolled` es intrínsecamente ambigua. |
| ¿Reemplaza al tutor? | No: estima probabilidades. La decisión de intervenir es humana, y el sistema es una señal para priorizar recursos. |

---

## Si algo falla en vivo

- **La página no carga:** el servidor no arrancó. Mirar la consola del backend (falta `modelo_ia.h5` o
  el puerto 5000 está ocupado) y volver a `py -3.12 app.py`.
- **"No se pudo obtener la predicción":** el mensaje en rojo debajo del formulario indica si es 400
  (campo inválido) o 500 (modelo). Revisar la consola del backend.
- **El navegador bloquea el `fetch` abriendo el HTML desde `file://`:** abrir
  <http://127.0.0.1:5000> (la API sirve el frontend) en vez del archivo.
- **Plan B sin servidor:** mostrar `informe_final.pdf` (resultados y matriz) y las tres respuestas de
  los casos ya verificadas en este guion, explicando que la API se probó previamente.
