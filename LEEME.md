# Proyecto Final — Sistema Web Inteligente de Riesgo Académico (ANN)

Desarrollo de Sistemas de Inteligencia Artificial — Instituto Nuevos Aires
Red neuronal (TensorFlow/Keras) + API Flask + frontend web.

**Entrega:** 26/11/2026 · **Peso:** 40 % de la nota final · Modalidad grupal.

## Estructura

```text
Sistema_de_Riesgo_academico_IA_BASE_ANN/
├── modelo/
│   ├── dataset_original.csv        # dataset UCI 697 tal cual se descarga
│   ├── dataset.csv                 # dataset normalizado (generado)
│   ├── entrenamiento.py            # EDA + preparación + entrenamiento + evaluación + exportación
│   ├── metricas.json               # resultados del entrenamiento (generado)
│   ├── grafico_entrenamiento.png   # loss y accuracy por época (generado)
│   ├── matriz_confusion.png        # (generado)
│   └── distribucion_target.png     # (generado)
├── backend/
│   ├── app.py                      # API Flask (/predict, /health) + sirve el frontend
│   ├── modelo_ia.h5                # red entrenada (formato .h5, pedido por la consigna) (generado)
│   ├── preprocesador.joblib        # scaler + one-hot ajustados con train (generado)
│   ├── codificador_target.joblib   # orden de las clases (generado)
│   └── requerimientos.txt
├── frontend/
│   ├── index.html
│   ├── styles.css
│   ├── app.js
│   └── logo-ina.png                # logo del instituto
├── scripts/
│   ├── generar_informe_pdf.py      # informe_final.md -> informe_final.pdf
│   └── generar_presentacion.py     # demo/presentacion-defensa.pptx
├── demo/
│   ├── guion_demo.md               # 3 casos verificados + qué decir en la presentación
│   ├── defensa-15min.md            # guion completo de la defensa (15 min + preguntas)
│   ├── checklist-observaciones-profesor.md  # revisión contra la clase del 26/11
│   ├── guion-por-diapositiva.docx  # una hoja: qué decir en cada paso
│   └── presentacion-defensa.pptx   # diapositivas de la defensa (17)
├── iniciar.bat                     # levanta el backend y abre el navegador
├── informe_final.md                # documento técnico (carátula + 7 páginas)
├── informe_final.pdf
└── LEEME.md
```

## Requisitos

Python **3.12** (TensorFlow no publica wheels para 3.13/3.14 todavía).

```bat
py -3.12 -m pip install -r backend/requerimientos.txt
```

## Cómo correrlo

Camino corto (Windows): doble clic en **`iniciar.bat`**. Levanta el backend,
espera 4 segundos y abre el navegador en <http://127.0.0.1:5000>.

Camino manual (equivale a lo mismo):

1. Entrenar el modelo (opcional si ya están los artefactos en `backend/`):

```bat
cd modelo
py -3.12 entrenamiento.py
```

El script reescribe `dataset.csv`, los tres gráficos, `metricas.json` y los
artefactos de `backend/` (`modelo_ia.h5`, `preprocesador.joblib`,
`codificador_target.joblib`). Semilla fija 42: el resultado es reproducible.

2. Levantar API + frontend:

```bat
cd backend
py -3.12 app.py
```

3. Abrir <http://127.0.0.1:5000>.

También se puede abrir `frontend/index.html` directo (la API tiene CORS y el JS
detecta `file://` para apuntar a `http://127.0.0.1:5000`).

## API

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/` | Formulario HTML |
| GET | `/health` | Estado, clases, rangos admitidos y carreras válidas |
| POST | `/predict` | Recibe JSON y devuelve predicción + confianza + probabilidades |

Campos del JSON de `/predict`:

```json
{
  "edad": 24,
  "carrera": 9500,
  "nota_admision": 110,
  "nota_previa": 120,
  "beca": 0,
  "deudor": 1,
  "cuotas_al_dia": 0,
  "sem1_inscriptas": 6,
  "sem1_aprobadas": 1,
  "sem1_promedio": 7.5,
  "sem2_inscriptas": 6,
  "sem2_aprobadas": 0,
  "sem2_promedio": 0
}
```

Respuesta:

```json
{
  "prediccion": "Riesgo académico alto (deserción)",
  "confianza": "95.68%",
  "nivel_riesgo": "alto",
  "recomendacion": "Contactar al estudiante y activar tutoría / acompañamiento.",
  "detalle": {
    "clase_modelo": 0,
    "clase_original": "Dropout",
    "probabilidades": {"Dropout": 95.68, "Enrolled": 4.32, "Graduate": 0.0}
  }
}
```

Si falta un campo responde **400**; si un valor no es numérico, **400**; si falla
la predicción, **500** con el detalle.

### Validación de entrada (400)

La API no predice con datos imposibles: devuelve `400` y el detalle de cada
problema en `detalles[]`.

| Regla | Ejemplo rechazado |
|---|---|
| Todos los campos presentes | falta `sem2_promedio` |
| Valor numérico | `edad: "abc"` |
| Rango: edad 17-70 · notas 0-200 · promedios 0-20 · materias 0-30 | `edad: 999` |
| Beca, deudor y cuotas al día: solo 0 o 1 | `beca: 3` |
| Carrera existente (17 códigos del dataset) | `carrera: 12345` |
| Aprobadas ≤ inscriptas, por semestre | 20 aprobadas de 2 |
| Hay promedio ⟹ hay inscriptas y aprobadas | promedio 15 con 0 aprobadas |

## Dataset

**Predict students' dropout and academic success** (UCI ML Repository, ID 697;
publicado en Kaggle como `mahwiz/students-dropout-and-academic-success-dataset`).

- 4.424 registros, 36 variables, sin valores faltantes.
- Variable objetivo `Target`: `Dropout` (1.421), `Enrolled` (794), `Graduate` (2.209).
- Origen: <https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success>
- Se usan 13 predictoras: 12 numéricas + `carrera` (17 categorías, one-hot).

## Modelo

MLP denso: `Input(29)` → `Dense(64, relu)` → `Dropout(0.2)` → `Dense(32, relu)`
→ `Dropout(0.2)` → `Dense(3, softmax)`. Optimizador `adam`, loss
`sparse_categorical_crossentropy`, `EarlyStopping` sobre `val_loss` (paciencia 15),
pesos de clase balanceados.

Resultados (885 casos de prueba): **accuracy 75,59 %**, **F1 macro 0,7147**,
línea base de regresión logística 75,93 % / 0,6697. Por clase, la red gana en
`Enrolled` (recall 0,64 vs 0,31) y la logística gana en `Dropout` (0,74 vs 0,68):
el detalle y la lectura están en `informe_final.md` y en `modelo/metricas.json`.

## Regenerar el informe y las diapositivas

```bat
py -3.12 scripts/generar_informe_pdf.py
py scripts/generar_presentacion.py
```

## Defensa final (10/12/2026)

`demo/defensa-15min.md` es el guion de lo que se dice, con tiempos por bloque; `demo/checklist-observaciones-profesor.md`
revisa el proyecto contra lo que el profesor pidió en la clase del 26/11; `demo/presentacion-defensa.pptx`
son las 14 diapositivas. La demo va con `iniciar.bat` y los tres casos de `demo/guion_demo.md`
(verificados contra el modelo: 95,68 % / 88,18 % / 98,34 %).
