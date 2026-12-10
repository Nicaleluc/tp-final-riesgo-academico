# Defensa final — guion de 15 minutos

**Materia:** Desarrollo de Sistemas de Inteligencia Artificial (INA) · **Profesor:** MSc. Ángel Daniel Fuentes S.
**Defensa:** miércoles 10/12/2026, 19:00 · 15 min de exposición + 5 min de preguntas.
**Proyecto:** `Sistema_de_Riesgo_academico_IA_BASE_ANN/` — Nicolás Lucero.

> Este guion está armado con lo que el profesor pidió **textualmente** en la clase del 26/11
> (ver `checklist-observaciones-profesor.md`). La regla es suya: *"practiquen el orden, practiquen,
> practiquen"*. Leerlo una vez en voz alta y después cronometrarlo.
>
> La estructura sigue el esquema que ya funcionó en Práctica Profesionalizante I
> (`materiales/00 - Cursadas/12 - Práctica Profesionalizante I/TP FINAL/entrega/04-presentacion/guion.md`):
> correspondencia diapositiva ↔ idea, tiempos acumulados, un **mensaje por diapositiva**, preguntas
> anticipadas y checklist de ensayo.

---

## Estructura de la exposición (17 diapositivas, 15:00)

| # | Diapositiva | Idea central | Tiempo | Acumulado |
|---|---|---|---|---|
| 1 | Portada | quién soy, qué sistema presento | 0:40 | 0:40 |
| 2 | El problema | el abandono se detecta tarde; el sistema ordena a quién acompañar | 1:20 | 2:00 |
| 3 | El dataset | 4.424 estudiantes reales, tres clases desbalanceadas | 0:45 | 2:45 |
| 4 | Las variables | 13 de 36, y por qué se dejaron las otras | 0:45 | 3:30 |
| 5 | Preparación | split sin fuga; el mismo objeto viaja al backend | 1:30 | 5:00 |
| 6 | La red | 29 → 64 → 32 → 3, con ReLU y softmax justificadas | 1:15 | 6:15 |
| 7 | Entrenamiento | 300 épocas, cortó en 30; curvas sin sobreajuste | 1:15 | 7:30 |
| 8 | Resultados | 75,59 % y F1 macro 0,7147; recall por clase | 0:45 | 8:15 |
| 9 | La matriz | dónde se equivoca: la clase del medio | 0:30 | 8:45 |
| 10 | Comparación honesta | la red no gana en todo; gana en equilibrio | 0:45 | 9:30 |
| 11 | Los casos | los tres casos verificados + un dato inválido | 0:10 | 9:40 |
| — | **DEMO en vivo** | sistema funcionando, sin reentrenar | 2:50 | 12:30 |
| 12 | El sistema | flujo y contrato de la API | 0:30 | 13:00 |
| 13 | Estructura | dónde está cada cosa del proyecto | 0:20 | 13:20 |
| 14 | El modelo y su ruta | dónde se guarda y quién lo lee | 0:40 | 14:00 |
| 15 | Límites | lo que el sistema no hace | 0:30 | 14:30 |
| 16 | Conclusiones | tres ideas y una frase | 0:25 | 14:55 |
| 17 | ¿Preguntas? | cierre y gracias | 0:05 | 15:00 |

**Si el tiempo aprieta, en este orden:** 13 (estructura) → 12 (el sistema) → 4 (las variables, se
mencionan al pasar en la 3). **Nunca** se recortan la 6, la 7 ni la demo: son los criterios con más
peso.

**Mensaje de cada diapositiva (una línea, para no perder el hilo):**

1. "Vengo a mostrar un sistema que estima riesgo académico con una red neuronal y lo pone a funcionar."
2. "El dato existe; lo que falta es convertirlo en alerta a tiempo."
3. "Datos reales, desbalanceados: eso condiciona todas las decisiones."
4. "Elegí 13 variables y puedo decir por qué dejé cada una de las otras."
5. "Sin fuga de información: el preprocesamiento se ajusta solo con el train."
6. "La red es simple y cada decisión está justificada."
7. "No hay sobreajuste: las dos curvas se estabilizan juntas."
8. "Acierta 3 de cada 4 casos, con el detalle por clase."
9. "Se equivoca donde el problema es ambiguo, no donde importa."
10. "Contra el modelo de referencia, gana en equilibrio; lo digo yo primero."
11. "Estos son los casos que voy a probar y lo que va a responder."
12. "Del formulario a la respuesta: cada paso tiene un responsable."
13. "Todo está donde debe estar y lo puedo mostrar sin buscar."
14. "Un solo modelo, una sola ruta: se guarda acá y el backend lo lee de acá."
15. "Sé lo que el sistema no hace."
16. "Ciclo completo, decisión humana."
17. "Gracias; quedo para las preguntas."

---

## Antes de entrar a la sala (checklist de 3 minutos)

1. `iniciar.bat` **ya ejecutado**: ventana "TP Final - Backend" abierta y `http://127.0.0.1:5000`
   cargando el formulario. Si el navegador dice error, F5.
2. Pestañas abiertas y en este orden: (1) formulario, (2) `modelo/grafico_entrenamiento.png`,
   (3) `modelo/matriz_confusion.png`, (4) `modelo/entrenamiento.py`, (5) `backend/app.py`.
3. VS Code abierto en la carpeta del proyecto, con el árbol de carpetas visible (`frontend/`,
   `backend/`, `modelo/`).
4. `presentacion-defensa.pptx` abierta en modo presentación (o lista para compartir).
5. **No** correr `entrenamiento.py`. **No** improvisar datos: los tres casos de la demo ya están
   verificados (ver más abajo).
6. Cerrar notificaciones y el chat de Meet si molesta en pantalla.

---

## Bloque 0 · Apertura (0:00 – 0:40)

**Decís:**

> "Buenas noches, profesor. Soy Nicolás Lucero. Voy a mostrar un sistema web que estima el riesgo
> de abandono de un estudiante con una red neuronal, entrenada con datos reales, servida por una API
> en Flask y consumida desde una página web. ¿Se ve bien mi pantalla?"

Esperá el OK antes de arrancar. (El profesor lo pidió explícito para todos.)

**Mostrás:** nada todavía, solo la cara o la diapo 1.

---

## Bloque 1 · El problema (0:40 – 2:00) — diapo 2

**Decís:**

> "El abandono en el nivel superior no ocurre de golpe: es una acumulación de señales —materias
> aprobadas que caen, promedio que baja, deuda de matrícula— y las instituciones las tienen en sus
> sistemas, pero las detectan cuando el estudiante ya se fue.
> El sistema que armé toma esos datos que la institución **ya registra** y devuelve tres
> situaciones: riesgo alto (deserción), riesgo medio (cursando) y bajo riesgo (trayectoria de
> graduación).
> No reemplaza al tutor: ordena a quién conviene llamar primero. Lo usan secretarías académicas,
> tutores y el área de becas."

**Por qué así:** el profesor evaluó "justificación del problema y usuarios beneficiados" (está en
la consigna, 40 % de la nota).

---

## Bloque 2 · El dataset (2:00 – 3:30) — diapos 3 y 4

**Decís:**

> "Trabajé con un dataset público: **4.424 estudiantes reales de una universidad de Portugal**, con
> **36 variables** y sin valores faltantes. Se llama *Predict students' dropout and academic success* y
> sale del repositorio de datasets de la Universidad de California en Irvine, que lo identifica con el
> número 697.
> La variable objetivo, `Target`, tiene tres clases y está desbalanceada: **deserción 1.421 (32,1 %)**,
> **en curso 794 (18 %)** y **graduado 2.209 (49,9 %)**. En el archivo figuran como `Dropout`,
> `Enrolled` y `Graduate`. Ese desbalance condiciona todo lo que viene después.
> De las 36 columnas usé **13**: las 6 de trayectoria (materias inscriptas, aprobadas y promedio de
> cada semestre), las 2 notas de ingreso, las 3 socioeconómicas (beca, deudor, cuotas al día) y
> edad más carrera.
> Dejé afuera los indicadores macroeconómicos —desempleo, inflación, PIB— porque **son iguales para
> todos los estudiantes del mismo año: no discriminan entre una persona y otra**. También dejé
> afuera nacionalidad y ocupación de los padres, que aportan poco al caso individual.
> La carrera viene como código numérico y la UCI no publica la tabla de equivalencias: la usé como
> categoría y decidí **no inventar** los nombres de los cursos."

**Mostrás:** diapo 3 (tabla de clases) y diapo 4 (tabla de variables).

**No digas:** "usé el dataset que venía". Usá el nombre del dataset, la fuente y los números.

---

## Bloque 3 · Preparación de los datos (3:30 – 5:00) — diapo 5

**Decís:**

> "La preparación tiene cuatro decisiones y cada una evita un error clásico.
> Uno: el archivo original viene separado por punto y coma y con un tabulador escondido en el
> nombre de una columna; lo normalicé y generé un CSV limpio.
> Dos: verifiqué nulos —no hay— así que no inventé imputaciones.
> Tres: el objetivo lo codifiqué con `LabelEncoder`: Dropout = 0, Enrolled = 1, Graduate = 2.
> Cuatro, la más importante: separé 80/20 **con estratificación** —3.539 de entrenamiento y 885 de
> prueba, conservando la proporción de las tres clases— y metí el escalado y la codificación de la
> carrera en un solo objeto, un `ColumnTransformer`, que se ajusta **solo con el 80 % de entrenamiento**.
> Ese objeto se guarda en `preprocesador.joblib` y viaja al backend. Si el backend escalara distinto
> que el entrenamiento, la predicción sería basura: por eso es el mismo objeto, no una copia."

**Por qué así:** fuga de información y reproducibilidad son las dos preguntas técnicas más probables.

---

## Bloque 4 · La red neuronal (5:00 – 7:30) — diapos 6 y 7

> **Este es el bloque que el profesor pidió cuidar** ("unos seis minutos explicando lo que sería el
> modelo"). Si hay que recortar tiempo, se recorta la demo, no este bloque.

**Decís:**

> "La red es un perceptrón multicapa: varias capas de neuronas conectadas, que es lo que corresponde a
> datos tabulares.
> La **capa de entrada tiene 29 valores**: las 12 variables numéricas escaladas más 17 columnas
> que representan la carrera.
> Después vienen **dos capas ocultas: 64 y 32 neuronas**, las dos con **ReLU**. ReLU devuelve el
> valor tal cual si es positivo y cero si es negativo, o sea `max(0, x)`: es la que converge rápido
> y no se satura, a diferencia de sigmoide o tanh.
> Entre capa y capa puse **Dropout de 0,2**: apaga el 20 % de las neuronas en cada paso para que la
> red no memorice.
> La **capa de salida tiene 3 neuronas con softmax**, porque son tres clases excluyentes: softmax
> devuelve una distribución que suma 1 y eso me permite mostrarle al usuario el reparto completo
> —95,68 % de abandono, 4,32 % en curso— y no solo la etiqueta ganadora.
> El optimizador es **Adam** —ajusta la tasa de aprendizaje por parámetro— y la función de error es la
> **entropía cruzada** (`sparse_categorical_crossentropy`), que es la correcta para clasificar en tres
> clases con etiquetas enteras.
> Dos protecciones más: **EarlyStopping** sobre la pérdida de validación con paciencia 15, que
> devuelve los mejores pesos, y **pesos de clase balanceados**. Sin los pesos, la red ignora
> «en curso», que es el 18 % del dataset, y el modelo se vuelve inútil justo en la franja que hay
> que vigilar."

**Mostrás:** diapo 6 (diagrama de la arquitectura) y diapo 7 (tabla "decisión → por qué").

**Si te pregunta "¿por qué 64 y 32?":**
> "Es ensayo y error con validación: dos capas alcanzan para interacciones de 29 entradas y más
> capacidad no mejoró la validación, solo aumentó el sobreajuste. Lo verifiqué con la curva de
> validación."

---

## Bloque 5 · Entrenamiento y resultados (7:30 – 9:30) — diapos 8, 9 y 10

**Decís:**

> "Entrené en lotes de 32, con el 20 % del train reservado para validación y semilla fija 42, así que el
> resultado es reproducible. De 300 épocas posibles, **EarlyStopping cortó en la 30**: las dos
> curvas —entrenamiento y validación— bajan y se estabilizan juntas, que es la señal de que no hay
> sobreajuste. La línea azul es entrenamiento y la naranja es validación; si la naranja empezara a
> subir mientras la azul baja, ahí sí habría sobreajuste.
> **Ojo con una cosa que se ve raro:** la validación aparece un poco por encima del entrenamiento.
> Eso no es trampa ni fuga: el Dropout está activo durante el entrenamiento y apagado al validar, así
> que la red rinde mejor en la validación. El sobreajuste se vería exactamente al revés."

**Mostrás:** `grafico_entrenamiento.png` (diapo 8).

**Después:**

> "Sobre los 885 casos de prueba: **exactitud 75,59 %** y **F1 macro 0,7147**.
> Por clase: deserción detecta el 68 % (F1 0,75), en curso el 64 % (F1 0,54) y graduado el 85 %
> (F1 0,85).
> Y acá viene la parte honesta: comparé contra una **regresión logística con los mismos datos y el
> mismo preprocesamiento**. La exactitud es prácticamente igual —75,93 % contra 75,59 %— y si miro
> solo la clase deserción, **la logística detecta más abandonos: recall 0,74 contra 0,68**.
> La red no gana en todo. Gana en equilibrio: sube el F1 macro de 0,67 a 0,71 y **casi duplica la
> detección de «en curso»**, de 0,31 a 0,64. Si el objetivo fuera exclusivamente cazar abandonos, la
> respuesta correcta no es cambiar de modelo sino **bajar el umbral de decisión sobre deserción**,
> aceptando más falsas alarmas. Eso quedó planteado como trabajo futuro porque cambia el criterio de
> negocio, no el código."

**Mostrás:** diapo 8 (métricas), diapo 9 (matriz de confusión) y diapo 10 (comparación con la línea base).

**Lectura de la matriz (si te la piden):**

> "El error grande está en «en curso»: 23 se van a deserción y 34 a graduado. Es esperable, es la clase
> que por definición está en el medio: un estudiante activo puede terminar en cualquiera de las dos.
> En un sistema de alerta prefiero ese error a no detectar un abandono a tiempo."

---

## Bloque 6 · El sistema andando (9:30 – 12:30) — diapo 11

**Decís, mientras abrís la terminal:**

> "Paso a mostrarlo funcionando. Como no tiene sentido reentrenar en vivo —tarda y ya está
> entrenado— armé un `iniciar.bat` que levanta el backend y abre el navegador."

**Mostrás:** doble clic en `iniciar.bat` (o la ventana ya abierta) → navegador en
`http://127.0.0.1:5000`.

> "El formulario pide los 13 datos. Los tres botones de ejemplo cargan casos reales del dataset que
> ya verifiqué, para no improvisar números."

### Caso 1 — riesgo alto (botón "Ejemplo: riesgo alto")

| Campo | Valor |
|---|---|
| Edad · Carrera | 24 · 9500 |
| Nota admisión · previa | 110 · 120 |
| Beca · Deudor · Cuotas al día | No · Sí · No |
| 1er semestre | 6 inscriptas · **1 aprobada** · promedio 7,5 |
| 2do semestre | 6 inscriptas · **0 aprobadas** · promedio 0 |

**Resultado: `Riesgo académico alto (deserción)` — 95,68 %** (deserción 95,68 / en curso 4,32 / graduado 0)

**Decís:**
> "Deudor, cuotas impagas y una sola materia aprobada de seis: la red devuelve 95,68 % de
> probabilidad de abandono. En la institución esto dispara contacto inmediato y tutoría."

### Caso 2 — riesgo medio (botón "Ejemplo: riesgo medio")

| Campo | Valor |
|---|---|
| Edad · Carrera | 18 · 9119 |
| Nota admisión · previa | 141 · 149 |
| Beca · Deudor · Cuotas al día | No · No · Sí |
| 1er semestre | 5 inscriptas · 2 aprobadas · promedio 11,67 |
| 2do semestre | 5 inscriptas · 2 aprobadas · promedio 12,5 |

**Resultado: `Riesgo académico medio (estudiante en curso)` — 88,18 %** (deserción 11,26 / en curso 88,18 / graduado 0,56)

**Decís:**
> "Este es el caso interesante: no hay señales rojas, pero el rendimiento es mediocre y constante.
> El modelo lo ubica en la clase minoritaria, «en curso». Ahí conviene seguimiento periódico."

### Caso 3 — perfil favorable (botón "Ejemplo: perfil favorable")

| Campo | Valor |
|---|---|
| Edad · Carrera | 20 · 9238 |
| Nota admisión · previa | 118,3 · 120 |
| Beca · Deudor · Cuotas al día | Sí · No · Sí |
| 1er semestre | 11 inscriptas · **11 aprobadas** · promedio 12 |
| 2do semestre | 11 inscriptas · **11 aprobadas** · promedio 12,75 |

**Resultado: `Bajo riesgo académico (trayectoria de graduación)` — 98,34 %** (deserción 0,76 / en curso 0,9 / graduado 98,34)

**Decís:**
> "Acá la señal es aprobación plena: inscriptas igual a aprobadas en los dos semestres. El sistema
> **no** genera alerta, y eso es tan importante como detectar el riesgo: no gastar tutorías donde no
> hacen falta."

### Cierre del bloque (30 s) — validación

Poné **Edad = 999** y apretá "Predecir".

**Decís:**
> "El sistema rechaza datos imposibles antes de predecir: 'edad: 999 está fuera del rango 17-70'.
> Valida tipo, rango, coherencia entre materias y que la carrera exista en el dataset. Un dato
> imposible no devuelve una predicción con 100 % de confianza."

**Opcional si sobra tiempo:** abrir `http://127.0.0.1:5000/health` (estado, clases, rangos y carreras válidas).

### Si preguntan "¿qué datos cambian la salida?" (regla simple, verificada)

Decís:

> "El modelo mira tres cosas, en este orden. Uno: si debe plata. Dos: cuántas materias aprueba de las
> que cursa. Tres: si el segundo semestre tiene actividad. El promedio solo no mueve la clase."

| Situación | Salida |
|---|---|
| Con deuda (deudor = Sí) | **Alto**, incluso aprobando casi todo |
| Sin deuda, aprueba **0 a 2 de 6** | **Alto** (85 % / 78 % / 63 %) |
| Sin deuda, aprueba **3 o 4 de 6** | **Medio** (53 % / 62 %) |
| Sin deuda, aprueba **5 o 6 de 6** | **Bajo** (69 % / 91 %) |
| Segundo semestre sin actividad | **Alto**, aunque el primero venga bien |
| Aprueba 4 de 6 y sube el promedio de 4 a 12 | **Sigue medio**: el promedio no cambia la clase |

Los porcentajes salen de correr el modelo con esos perfiles (10/12/2026). Dicen "riesgo alto / medio /
bajo" sin hablar de números: esa tabla es para vos, no para leerla en voz alta.

---

## Bloque 7 · El código (12:30 – 14:00) — diapos 13 y 14

**Orden exacto que pidió el profesor:** frontend 30 s → backend 40 s → **el modelo** 1 min → dónde se guarda.

**Decís, mostrando el árbol de carpetas:**

> "El proyecto está dividido en tres carpetas: `frontend` con la página, `backend` con la API y
> `modelo` con el entrenamiento y los resultados."

**Frontend (30 s):**

> "`index.html` y `styles.css` son la estructura y el estilo del formulario. Lo que importa es
> `app.js`: es el que arma el JSON, lo manda con `fetch` al backend y pinta la respuesta con el
> color del nivel de riesgo y las barras de probabilidad. Ahí no hay lógica del modelo: solo
> comunicación."

**Backend (40 s):**

> "`app.py` es Flask. Al arrancar carga tres artefactos: el modelo, el preprocesador y el
> codificador de clases. Expone tres rutas: `/` sirve el formulario, `/health` informa estado y
> rangos, y `/predict` recibe el JSON, valida, reconstruye el DataFrame con el orden de columnas
> exacto del entrenamiento, aplica el preprocesador guardado, llama a `predict`, toma la clase más probable y
> devuelve etiqueta, confianza, nivel, recomendación y el detalle de las tres probabilidades."

**El modelo (1 min) — acá te tenés que lucir:**

> "`modelo/entrenamiento.py` está sectorizado en ocho bloques numerados: carga del dataset,
> normalización y análisis exploratorio, preparación, construcción de la red, entrenamiento,
> evaluación, línea base y exportación.
> La red se arma en el bloque 4 con `Sequential`: `Dense(64, relu)` → `Dropout(0,2)` →
> `Dense(32, relu)` → `Dropout(0,2)` → `Dense(3, softmax)`.
> En el bloque 5 está el `fit` con EarlyStopping y los pesos de clase, y en el 6 la evaluación con
> `classification_report` y la matriz de confusión.
> Y en el bloque 8, la exportación: **`modelo.save(BACKEND / "modelo_ia.h5")`**. La ruta se calcula
> con `Path(__file__)`, así que sin importar desde dónde se corra, el archivo se guarda siempre en
> `backend/`. El backend después lo lee con `tf.keras.models.load_model(BASE / "modelo_ia.h5")`.
> **Un solo archivo, una sola ruta, sin fallbacks.** Después de la clase saqué el respaldo que leía
> un segundo archivo: el sistema genera un único modelo y lo lee de un único lugar."

> Cerrá el bloque con esta frase, que es el resumen que él quiere escuchar:
> **"El modelo se guarda en esta carpeta con este nombre, el backend lee ese archivo y eso es lo que
> ustedes vieron funcionando."**

---

## Bloque 8 · Límites, conclusiones y cierre (14:00 – 15:00) — diapos 15, 16 y 17

**Límites (diapo 15) — decís:**

> "Tres límites, para no vender de más. Uno: el dataset es de una sola institución portuguesa; los
> patrones no se trasladan sin reentrenar. Dos: las etiquetas describen la situación final del
> estudiante, no un momento intermedio, así que el modelo estima hacia dónde va la trayectoria con
> datos de los dos semestres. Tres: «en curso» es ambiguo por definición y concentra el error.
> Como trabajo futuro: probar árboles con `class_weight`, medir importancia de variables con
> `permutation_importance`, ajustar el umbral según el costo real de cada error y desplegarlo con
> autenticación y registro de intervenciones, para medir si realmente baja el abandono."

**Conclusiones (diapo 16) — decís:**

> "Para cerrar, tres ideas. Una: se cumplió el ciclo completo, de dato real a aplicación funcionando,
> con el preprocesamiento ajustado solo con entrenamiento. Dos: el modelo acierta tres de cada cuatro
> casos, 75,59 %, con F1 macro 0,71, y su aporte no está en la exactitud sino en el equilibrio entre
> clases. Tres: la decisión de priorizar el F1 macro antes que el recall puro de abandono fue
> explícita y está escrita en el informe con su costo.
> En una frase: con 13 datos que la institución ya registra, el sistema ordena a quién acompañar
> primero. Y algo que el sistema no hace: no decide. Estima probabilidades; la decisión de intervenir
> sigue siendo humana."

**¿Preguntas? (diapo 17) — decís:**

> "Gracias, profesor. Quedo a disposición para las preguntas."

**Cerrá ahí.** No agregues nada después: la diapo de preguntas ya tiene los números clave
(4.424 registros · 13 predictoras · 75,59 % · F1 macro 0,7147) por si necesitás mirarlos.

---

## Preguntas probables (los 5 minutos que siguen)

| Pregunta | Respuesta corta |
|---|---|
| ¿Cuántas capas y neuronas tiene tu red? | Entrada 29 (12 numéricas + 17 dummies de carrera), dos ocultas de 64 y 32 con ReLU, salida de 3 con softmax. Dropout 0,2 entre capas. |
| ¿Qué devuelve ReLU y por qué la elegiste? | `max(0, x)`: el valor si es positivo, cero si es negativo. Converge rápido y no se satura como sigmoide o tanh. |
| ¿Qué devuelve softmax? | Una distribución de probabilidad entre las tres clases que suma 1: por eso puedo mostrar el reparto completo. |
| ¿Por qué no sigmoid en la salida? | Porque el problema es multiclase excluyente; sigmoid es para binario o multilabel. |
| ¿Por qué `sparse_categorical_crossentropy`? | Etiquetas enteras (0,1,2); `sparse` evita el one-hot del target. |
| ¿Dónde se guarda el modelo y quién lo lee? | `entrenamiento.py` lo guarda en `backend/modelo_ia.h5` con `modelo.save()`; `app.py` lo carga con `load_model()` al arrancar. Un único archivo. |
| ¿Por qué la red no es mejor que la logística? | En exactitud es igual y pierde recall en deserción; gana F1 macro y duplica el recall de «en curso». Está escrito así en el informe. |
| ¿Cómo evitan el sobreajuste? | Dropout 0,2, EarlyStopping sobre `val_loss` con restauración de los mejores pesos, validación separada del test y solo 30 épocas efectivas. |
| ¿Por qué la validación da mejor que el entrenamiento? | Porque el Dropout está activo al entrenar y apagado al validar. No es fuga ni sobreajuste: el sobreajuste es lo contrario (validación empeorando). |
| ¿Cómo evitan fuga de información? | El `ColumnTransformer` se ajusta solo con train; test y producción usan `transform` con el objeto guardado. |
| ¿Qué hace si falta un campo o el dato no cierra? | HTTP 400 con el detalle por campo; error inesperado, 500 con el detalle. |
| ¿Por qué la confianza es tan alta en algunos casos? | Porque son perfiles extremos del dataset (deudor + sin materias aprobadas). El caso medio es el que el modelo duda, y ahí muestra 11 % de deserción. |
| ¿Keras es otro framework? | No: Keras es la API de alto nivel que viene dentro de TensorFlow desde la versión 2. En el código se ve `tf.keras`: es un solo framework. |
| ¿Qué significa el código 9500 de carrera? | Es un código del dataset; la UCI no publica equivalencias y no se inventó. El modelo lo usa como categoría. |

---

## Cosas que NO hacer (el profesor las marcó en la clase)

1. **No reentrenar en vivo.** "Se te va a consumir un tiempo valioso."
2. **No improvisar datos de prueba.** "Tengan anotadito los datos que van a meter y sepan qué va a responder."
3. **No titubear buscando archivos.** Practicá el recorrido: "acá tengo el HTML, acá el CSS, acá el backend, acá el modelo".
4. **No expliques HTML/CSS al detalle.** "No nos va a interesar mucho; lo que sí nos interesa es el backend y el modelo."
5. **No leas la diapo.** El PPT es apoyo; la explicación va en el orden problema → dato → modelo → sistema → límites.
6. **No digas "lo hizo la IA" ni "no lo entiendo".** Ese fue exactamente el punto débil que quedó expuesto el 26/11.

---

## Checklist de ensayo (la parte que no se resuelve con archivos)

- [ ] Dos ensayos completos con reloj, apuntando a **14:30–15:00**.
- [ ] Practicar el **Alt+Tab** en el orden de los cuatro cambios de pantalla.
- [ ] Probar `iniciar.bat` en la máquina y en la red donde va a correr la defensa.
- [ ] Tener a mano los **tres casos impresos** con su resultado esperado.
- [ ] Tener capturas de respaldo: formulario con resultado, matriz de confusión, curvas de entrenamiento (si falla el navegador, se explica con las capturas).
- [ ] Verificar que las cifras de la presentación coincidan con `metricas.json` y el informe.
- [ ] Preparar una respuesta de 30 segundos para cada pregunta de la tabla.
- [ ] Cerrar notificaciones, el celular y el chat de Meet.

---

## Repaso de números (una sola tarjeta para tener al lado)

```
Dataset UCI 697 · 4.424 × 36 · sin nulos
Target: deserción 1.421 (32,1%) · en curso 794 (18,0%) · graduado 2.209 (49,9%)
(dataset: Dropout · Enrolled · Graduate)
13 predictoras → 29 entradas · train 3.539 / test 885 (80/20 estratificado)
Red: 29 → 64(relu) → Dropout .2 → 32(relu) → Dropout .2 → 3(softmax)
Adam · sparse_categorical_crossentropy · batch 32 · EarlyStopping(val_loss, 15) · semilla 42
30 épocas efectivas de 300
Accuracy 75,59% · F1 macro 0,7147   (logística: 75,93% · 0,6697)
Recall deserción 0,68 (log. 0,74) · en curso 0,64 (log. 0,31) · graduado 0,85 (log. 0,93)
Demo: 95,68% deserción · 88,18% en curso · 98,34% graduado
Modelo: backend/modelo_ia.h5 (único)
```
