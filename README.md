# Sistema web inteligente de riesgo académico — red neuronal + API + web

Trabajo final de **Desarrollo de Sistemas de Inteligencia Artificial** (Instituto Nuevos Aires,
Tecnicatura Superior en Ciencia de Datos e IA).

El sistema estima, a partir de datos que una institución educativa ya registra, si la situación de un
estudiante tiende a la deserción, a la continuidad con riesgo o a la graduación. Integra el ciclo
completo: dataset real → preparación → red neuronal (TensorFlow y Keras) → modelo exportado → API
Flask → interfaz web.

**Dataset:** *Predict students' dropout and academic success* (repositorio de la UCI, número 697;
4.424 estudiantes, 36 variables, sin valores faltantes).

**Resultados** sobre 885 casos de prueba: exactitud **75,59 %**, F1 macro **0,7147**. Contra una
regresión logística con el mismo preprocesamiento la red gana en equilibrio entre clases, no en
exactitud (está en `modelo/metricas.json`).

## Cómo correrlo

Requiere **Python 3.12** (TensorFlow todavía no publica wheels para 3.13/3.14). En VS Code, elegí ese
intérprete con *Python: Select Interpreter*: si queda el 3.14, el `import tensorflow as tf` aparece
marcado como error aunque el código esté bien.

```bat
py -3.12 -m pip install -r backend/requerimientos.txt
iniciar.bat
```

`iniciar.bat` levanta la API, espera cuatro segundos y abre <http://127.0.0.1:5000>.

Para reentrenar (regenera el modelo, los gráficos y las métricas con semilla fija 42):

```bat
cd modelo
py -3.12 entrenamiento.py
```

## Estructura

```text
├── frontend/   index.html · styles.css · app.js (formulario y resultados)
├── backend/    app.py (API Flask) + modelo_ia.h5, preprocesador.joblib y codificador_target.joblib
├── modelo/     entrenamiento.py, dataset, métricas y los tres gráficos
├── iniciar.bat
└── LEEME.md
```

El detalle de instalación, de la API y del modelo está en [LEEME.md](LEEME.md).

## API

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/` | Formulario |
| GET | `/health` | Estado, clases, rangos y carreras válidas |
| POST | `/predict` | Recibe el JSON del formulario y devuelve etiqueta, confianza y las tres probabilidades |

Los datos inválidos se rechazan con `400` y el detalle por campo: el sistema no predice con datos
imposibles.
