# Sistema Web Inteligente para la Predicción de Riesgo Académico con Redes Neuronales

**Instituto Nuevos Aires** — Tecnicatura Superior en Ciencia de Datos e Inteligencia Artificial
**Materia:** Desarrollo de Sistemas de Inteligencia Artificial
**Docente:** MSc. Ángel Daniel Fuentes S.
**Modalidad:** entrega individual · **Entrega:** 26/11/2026
**Autor:** Nicolás Lucero

**Sistema:** `Sistema_de_Riesgo_academico_IA_BASE_ANN/`
**Dataset:** [Predict students' dropout and academic success — UCI ML Repository (ID 697)](https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success) · publicado también en Kaggle como `mahwiz/students-dropout-and-academic-success-dataset`

---

## 1. Introducción

El abandono de los estudios superiores es uno de los problemas con mayor impacto social y económico dentro del sistema educativo. Cuando un estudiante deja la carrera, no solo pierde años de formación: la institución pierde matrícula, el Estado pierde inversión educativa y el estudiante ve afectadas sus oportunidades laborales. La dificultad central es que el abandono no ocurre de golpe: es el resultado de una acumulación de señales que suelen estar disponibles mucho antes de que la decisión se concrete, como la caída en la cantidad de materias aprobadas, el promedio descendente, la deuda de matrícula o la falta de acompañamiento.

Este proyecto construye un **sistema web inteligente** que estima, a partir de datos históricos del estudiante, si su situación académica tiende al abandono, a la continuidad con riesgo o a la graduación. El sistema integra el ciclo completo de un producto basado en inteligencia artificial: datos reales, preparación, una red neuronal artificial desarrollada con TensorFlow y Keras, una API Flask que expone el modelo y una interfaz web que lo consume. El objetivo no es solo obtener una métrica alta, sino demostrar que el modelo puede ponerse en funcionamiento y usarse como herramienta de decisión.

## 2. Justificación del problema

**Situación actual.** Las instituciones suelen detectar el riesgo cuando el estudiante ya abandonó o cuando el rendimiento es crítico. Los sistemas de gestión registran las notas y la asistencia, pero rara vez transforman esos registros en una alerta temprana. La consecuencia es que el acompañamiento llega tarde y con pocos recursos asignados.

**Propuesta.** Un clasificador de tres clases entrenado con trayectorias académicas reales que permite priorizar la intervención:

| Salida del modelo | Interpretación institucional |
|---|---|
| Riesgo alto (deserción) | Contacto inmediato, tutoría y revisión de situación socioeconómica |
| Riesgo medio (cursando) | Seguimiento periódico y refuerzo en materias críticas |
| Bajo riesgo (graduado) | Acompañamiento habitual |

**Usuarios beneficiados.**

- **Autoridades y secretarías académicas:** asignan recursos de tutoría donde hay mayor probabilidad de abandono.
- **Docentes y tutores:** reciben una señal objetiva para iniciar una conversación con el estudiante, antes de que el problema sea irreversible.
- **Estudiantes:** acceden a un acompañamiento temprano y a una devolución concreta sobre qué variables están afectando su trayectoria.
- **Áreas de bienestar y becas:** identifican estudiantes con beca y deuda simultáneas, que son el perfil de mayor vulnerabilidad.

El modelo **no reemplaza la decisión humana**: la complementa con una estimación probabilística explicable a partir de variables que la institución ya registra.

## 3. Descripción del dataset

**Nombre:** *Predict students' dropout and academic success*.
**Fuente:** UCI Machine Learning Repository (ID 697), donado por el Instituto Politécnico de Portalegre (Portugal). Es el mismo conjunto publicado en Kaggle como *Students' Dropout and Academic Success*.

**Características principales:**

- **4.424 registros**, **36 variables predictoras** y **1 variable objetivo**.
- **Sin valores faltantes** (verificado en el entrenamiento).
- La variable objetivo `Target` tiene tres clases, con distribución **desbalanceada**:

| Clase (`Target`) | Registros | Porcentaje |
|---|---:|---:|
| `Dropout` (abandono) | 1.421 | 32,1 % |
| `Enrolled` (cursando) | 794 | 18,0 % |
| `Graduate` (graduado) | 2.209 | 49,9 % |

**Tipos de variables.** El dataset combina variables continuas (notas, tasas macroeconómicas), discretas (edad, cantidad de materias) y categóricas codificadas (carrera, estado civil, modo de admisión, ocupación de los padres).

**Sobre la variable `carrera`.** El dataset publica la carrera como un **código numérico** (33, 171, 8014, …, 9991; 17 valores) sin tabla de equivalencias: el repositorio de la UCI no publica el nombre de cada curso y se decidió **no inventar** esa correspondencia. El modelo la usa como categoría (one-hot) porque captura la dificultad relativa de cada programa. La interfaz advierte al usuario que se trata de un código del dataset original.

**Variables seleccionadas para el modelo (13).** Se eligieron por dos criterios: relación con el abandono y disponibilidad en un formulario real.

| Grupo | Variables | Justificación |
|---|---|---|
| Trayectoria académica | Materias inscriptas, aprobadas y promedio de 1er y 2do semestre (6) | Es la señal más directa: aprobar poco y con bajo promedio anticipa el abandono |
| Base académica previa | Nota de admisión y nota de calificación previa (2) | Mide el punto de partida del estudiante |
| Riesgo socioeconómico | Beca, deudor, cuotas al día (3) | La deuda de matrícula aparece en la literatura como factor crítico |
| Contexto | Edad al inscribirse y carrera (2) | La edad se asocia a estudiantes que trabajan; la carrera captura dificultad relativa |

**Variables excluidas.** Se dejaron fuera identificadores y codificaciones de alta cardinalidad (estado civil, modo y orden de admisión, nacionalidad, calificaciones y ocupaciones de los padres) y los indicadores macroeconómicos del país (desempleo, inflación, PIB). Motivos: aportan poco al caso individual, son difíciles de explicar en la interfaz y en el caso de los indicadores macroeconómicos son iguales para todos los estudiantes de un mismo año, por lo que no discriminan entre ellos.

## 4. Metodología

### 4.1. Preparación de los datos

1. **Normalización del archivo:** el CSV original viene separado por punto y coma y con un tabulador oculto en el nombre de una columna; se estandarizaron los nombres y se generó `dataset.csv`.
2. **Verificación de nulos:** no se encontraron valores faltantes, por lo que no fue necesario imputar.
3. **Codificación del objetivo:** `LabelEncoder` transforma `Dropout → 0`, `Enrolled → 1`, `Graduate → 2`.
4. **Preprocesamiento con `ColumnTransformer`:** `StandardScaler` para las 12 variables numéricas y `OneHotEncoder(handle_unknown="ignore")` para la carrera (17 categorías).
5. **Separación train/test:** 80/20 con `stratify=y`, lo que da **3.539 registros de entrenamiento** y **885 de prueba** conservando la proporción de las tres clases.
6. **Prevención de fuga de información:** el `ColumnTransformer` se ajusta **solo con el conjunto de entrenamiento** y luego se aplica a la prueba. El mismo objeto se guarda (`preprocesador.joblib`) para que la API repita exactamente la misma transformación en producción.

### 4.2. Arquitectura de la red neuronal

Red **MLP (perceptrón multicapa)** densa, adecuada para datos tabulares:

| Capa | Configuración | Función |
|---|---|---|
| Entrada | 29 valores (12 numéricas escaladas + 17 dummies de carrera) | Datos del estudiante |
| Oculta 1 | `Dense(64, activation="relu")` | Aprende combinaciones no lineales de las variables |
| Regularización | `Dropout(0.20)` | Apaga 20 % de las neuronas por paso: evita memorizar |
| Oculta 2 | `Dense(32, activation="relu")` | Representación más compacta |
| Regularización | `Dropout(0.20)` | Refuerza la generalización |
| Salida | `Dense(3, activation="softmax")` | Probabilidad de cada una de las tres clases |

**Decisiones justificadas:**

- **ReLU en las capas ocultas:** convergencia rápida y sin saturación, a diferencia de sigmoide o tanh.
- **Softmax en la salida:** el problema es multiclase excluyente; la suma de probabilidades es 1 y permite mostrar al usuario el reparto completo de riesgo.
- **Optimizador `adam`:** ajusta la tasa de aprendizaje por parámetro; es la opción recomendada para la mayoría de los casos.
- **Loss `sparse_categorical_crossentropy`:** correcta para clasificación multiclase con etiquetas enteras.
- **`EarlyStopping` sobre `val_loss` (paciencia 15, restaurando los mejores pesos):** el entrenamiento se corta solo cuando deja de mejorar; en la corrida final se detuvo en la **época 30** de 200 posibles.
- **Pesos de clase balanceados (`compute_class_weight`):** al ser un dataset desbalanceado, sin este ajuste la red tiende a ignorar la clase minoritaria (`Enrolled`). Con los pesos, la clase que representa el 18 % del dataset obtiene un recall real.

### 4.3. Entrenamiento

El entrenamiento se ejecuta con `batch_size = 32` y `validation_split = 0.20` (una porción del conjunto de entrenamiento se reserva para monitorear la generalización). El script genera dos gráficos: la evolución de la **pérdida** y de la **exactitud** por época, tanto en entrenamiento como en validación. Ambas curvas descienden y se estabilizan sin separarse, lo que indica que el `Dropout` y el `EarlyStopping` controlaron el sobreajuste.

**Entorno de ejecución:** Python 3.12, TensorFlow 2.21.0, scikit-learn 1.9.1 y pandas 3.1.1, con semilla fija (`random_state = 42` y `tf.keras.utils.set_random_seed(42)`) para que el resultado sea reproducible.

## 5. Resultados

Sobre los 885 registros de prueba:

| Métrica | Valor |
|---|---:|
| Accuracy | **75,59 %** |
| F1 macro | **0,7147** |
| Épocas entrenadas | 30 |
| Línea base (regresión logística, mismos datos) — accuracy | 75,93 % |
| Línea base — F1 macro | 0,6697 |

**Reporte por clase — red vs. línea base:**

| Clase | Recall red | Recall base | F1 red | F1 base |
|---|---:|---:|---:|---:|
| `Dropout` | 0,68 | **0,74** | 0,75 | 0,76 |
| `Enrolled` | **0,64** | 0,31 | **0,54** | 0,39 |
| `Graduate` | 0,85 | **0,93** | 0,85 | 0,86 |
| **Macro** | 0,72 | 0,70 | **0,71** | 0,67 |

**Reporte por clase:**

| Clase | Precisión | Recall | F1 |
|---|---:|---:|---:|
| `Dropout` | 0,85 | 0,68 | 0,75 |
| `Enrolled` | 0,47 | 0,64 | 0,54 |
| `Graduate` | 0,85 | 0,85 | 0,85 |

**Matriz de confusión (885 casos de prueba)** — filas: clase real; columnas: clase predicha:

| Real \ Predicho | `Dropout` | `Enrolled` | `Graduate` |
|---|---:|---:|---:|
| `Dropout` (284) | **192** | 59 | 33 |
| `Enrolled` (159) | 23 | **102** | 34 |
| `Graduate` (442) | 10 | 57 | **375** |

**Lectura de los resultados.**

- La red **acierta 3 de cada 4 casos** (75,59 %) y su **F1 macro es 0,7147**, mejor que el de la línea base (0,6697).
- **La comparación honesta con la regresión logística tiene dos caras.** La exactitud global es prácticamente la misma (75,59 % vs 75,93 %) y, si se mira **solo la clase `Dropout`, la logística detecta más abandonos: recall 0,74 contra 0,68**. La red, en cambio, casi duplica la detección de `Enrolled` (0,64 vs 0,31) y sube el F1 macro. Es decir: **la red no domina al modelo lineal en todo; gana en equilibrio entre clases y pierde siete puntos de recall en la clase de mayor interés**.
- Por qué la red gana en `Enrolled`: los pesos de clase balanceados fuerzan a prestar atención a la clase minoritaria (18 % del dataset). La logística, sin ese ajuste, la sacrifica: de 159 estudiantes realmente en curso solo reconoce 50 y manda 64 a `Graduate` y 45 a `Dropout`.
- **`Enrolled` sigue siendo la clase difícil** para ambos modelos: su frontera con `Dropout` y `Graduate` es difusa por definición (un estudiante activo puede terminar en cualquiera de las dos). La precisión de 0,47 de la red indica falsos positivos: algunos graduados se clasifican como "en curso". En un sistema de alerta temprana ese error es preferible a no detectar a tiempo.
- **Decisión de diseño y su costo.** Se priorizó el F1 macro (que premia no abandonar la clase minoritaria) sobre el recall puro de `Dropout`. Si el objetivo institucional fuera **exclusivamente** maximizar la detección de abandono, la alternativa correcta no es cambiar de modelo sino **bajar el umbral de decisión** sobre la probabilidad de `Dropout` (o subir su peso de clase), aceptando más falsas alarmas. Queda planteado como trabajo futuro porque cambia el criterio de negocio, no el código.

**Evidencia gráfica del entrenamiento y la evaluación.** Las tres figuras se regeneran con cada corrida de `modelo/entrenamiento.py`:

- `modelo/distribucion_target.png`: reparto de las tres clases en el dataset completo (desbalanceo a la vista).
- `modelo/grafico_entrenamiento.png`: pérdida y exactitud por época, entrenamiento contra validación.
- `modelo/matriz_confusion.png`: matriz de confusión sobre los 885 casos de prueba.

![Figura 1. Evolución de la pérdida y la exactitud por época (azul: entrenamiento, rojo: validación).](modelo/grafico_entrenamiento.png)

![Figura 2. Matriz de confusión sobre el conjunto de prueba.](modelo/matriz_confusion.png)

## 6. Integración del sistema

El sistema completo funciona en tres capas:

1. **Modelo:** `modelo_ia.h5` (red entrenada), `preprocesador.joblib` y `codificador_target.joblib`.
2. **API Flask (`backend/app.py`):** carga los tres artefactos y expone `POST /predict`. Recibe un JSON con los datos del estudiante, **valida cada campo (tipo, rango y coherencia)** y solo entonces reconstruye el `DataFrame` con los nombres de columna del dataset, aplica el preprocesamiento guardado, ejecuta `model.predict`, toma `argmax` y devuelve la etiqueta, la confianza, el nivel de riesgo, una recomendación y el detalle de probabilidades por clase.

   **Validación implementada** (devuelve **400** con el detalle de cada problema, en vez de predecir con datos imposibles):

   | Regla | Ejemplo rechazado |
   |---|---|
   | Campo obligatorio presente | falta `sem2_promedio` |
   | Valor numérico | `edad: "abc"` |
   | Rango por variable | `edad: 999`, `sem1_promedio: -7,5` |
   | Beca, deudor y cuotas al día son 0/1 | `beca: 3` |
   | Carrera existente en el dataset | `carrera: 12345` |
   | Aprobadas ≤ inscriptas (por semestre) | 20 aprobadas de 2 inscriptas |
   | Hay promedio ⟹ hay inscriptas y aprobadas | promedio 15 con 0 aprobadas |

   `GET /health` informa el estado, las clases, los rangos admitidos y las carreras válidas; `GET /` sirve el formulario. Los errores inesperados devuelven 500 con el detalle.
3. **Frontend (`frontend/`):** formulario HTML con secciones de datos generales, situación socioeconómica y rendimiento por semestre, más tres botones de ejemplo precargados (riesgo alto, riesgo medio y perfil favorable) que completan el formulario con casos ya verificados. El JavaScript usa `async/await` con `try/catch`, envía el JSON por `fetch` y muestra el resultado con el color del nivel de riesgo, la confianza y barras de probabilidad por clase.

**Prueba de funcionamiento (verificada sobre la API real):**

| Caso | Datos | Resultado |
|---|---|---|
| Perfil de riesgo | 24 años, sin beca, deudor, cuotas impagas, 1 materia aprobada de 6, sin actividad en el 2º semestre | **Riesgo alto — 95,68 %** `Dropout` |
| Perfil intermedio | 18 años, sin beca, sin deuda, 2 de 5 aprobadas en cada semestre, promedio 11,7 y 12,5 | **Riesgo medio — 88,18 %** `Enrolled` |
| Perfil favorable | 20 años, con beca, sin deuda, 11/11 aprobadas en cada semestre, promedio 12 y 12,75 | **Bajo riesgo — 98,34 %** `Graduate` |

## 7. Conclusiones

El proyecto cumplió el ciclo completo exigido: **dataset real → preparación → red neuronal → entrenamiento → exportación → API → aplicación web funcionando**. Las tres etapas críticas quedaron resueltas: el preprocesamiento se ajusta solo con entrenamiento (sin fuga de información), el modelo se exporta junto con el preprocesador para que producción replique exactamente la misma transformación y la interfaz consume la predicción sin lógica duplicada.

**Sobre el modelo.** La red alcanza un **75,6 % de exactitud** y un **F1 macro de 0,71**, con un **68 % de recall en abandono** (la línea base logística llega a 0,74 en esa clase). El resultado demuestra que con 13 variables disponibles antes de que el estudiante abandone es posible construir una alerta temprana útil. El aporte de la red frente a un modelo lineal no está en la exactitud sino en el **equilibrio entre clases**: sube el F1 macro de 0,67 a 0,71 y duplica la detección de estudiantes en curso. La contracara, asumida explícitamente, es que pierde siete puntos de recall en `Dropout`: si el objetivo fuera únicamente detectar abandonos, conviene ajustar el umbral de decisión sobre esa clase antes que cambiar de arquitectura.

**Limitaciones.**

- El dataset es de una sola institución portuguesa; los patrones pueden no transferirse sin reentrenar.
- Las etiquetas describen la situación final del estudiante, no un momento intermedio: el modelo estima *hacia dónde va* la trayectoria con los datos de ambos semestres.
- La clase `Enrolled` es intrínsecamente ambigua y concentra la mayor parte del error.
- La interpretación de la salida y la decisión de intervenir siguen siendo humanas: el sistema estima probabilidades, no dictamina.

**Trabajo futuro.** Probar arquitecturas alternativas (árboles con `class_weight`, comparación sistemática), analizar la importancia de variables con `permutation_importance`, ajustar el umbral de decisión según el costo real de cada error, y desplegar el sistema con autenticación y registro de las intervenciones para medir su efecto sobre el abandono real.

---

**Reproducibilidad.** `modelo/entrenamiento.py` regenera el dataset normalizado, los gráficos, el modelo y las métricas con un solo comando (`py -3.12 entrenamiento.py`, semilla 42). `backend/app.py` levanta la API y el frontend en <http://127.0.0.1:5000>.
