"""
app.py - API Flask del TP Final (Desarrollo de Sistemas de IA)

Carga los artefactos generados por `modelo/entrenamiento.py` y expone el modelo
de riesgo academico como servicio web:

    GET  /            -> formulario HTML (frontend/index.html)
    GET  /health      -> estado del sistema y clases del modelo
    POST /predict     -> recibe JSON, preprocesa, predice y devuelve la clase

El preprocesador (`preprocesador.joblib`) se guarda en el entrenamiento para que
produccion aplique exactamente la misma transformacion que vio el modelo.
Sin esto, la API escalaria distinto y la prediccion seria invalida.

Uso:
    cd backend
    py -3.12 app.py
    -> http://127.0.0.1:5000
"""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import tensorflow as tf
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

BASE = Path(__file__).resolve().parent          # .../backend
FRONTEND = BASE.parent / "frontend"             # .../frontend

# --- Campo del JSON -> como se llama la columna en el dataset -----------------
CAMPOS = {
    "edad": "edad",
    "nota_admision": "nota_admision",
    "nota_previa": "nota_previa",
    "beca": "beca",
    "deudor": "deudor",
    "cuotas_al_dia": "cuotas_al_dia",
    "sem1_inscriptas": "sem1_inscriptas",
    "sem1_aprobadas": "sem1_aprobadas",
    "sem1_promedio": "sem1_promedio",
    "sem2_inscriptas": "sem2_inscriptas",
    "sem2_aprobadas": "sem2_aprobadas",
    "sem2_promedio": "sem2_promedio",
    "carrera": "carrera",
}

# Rangos admitidos (tomados del dataset original: 17-70 años, notas 95-190, promedios hasta 18,9).
# Se deja margen en las notas y los promedios para no rechazar datos validos de otra cohorte.
RANGOS = {
    "edad": (17, 70),
    "nota_admision": (0, 200),
    "nota_previa": (0, 200),
    "beca": (0, 1),
    "deudor": (0, 1),
    "cuotas_al_dia": (0, 1),
    "sem1_inscriptas": (0, 30),
    "sem1_aprobadas": (0, 30),
    "sem1_promedio": (0, 20),
    "sem2_inscriptas": (0, 30),
    "sem2_aprobadas": (0, 30),
    "sem2_promedio": (0, 20),
}

# Interpretacion institucional de cada clase del modelo
NIVELES = {
    "Dropout": {
        "nivel": "alto",
        "etiqueta": "Riesgo académico alto (deserción)",
        "recomendacion": "Contactar al estudiante y activar tutoría / acompañamiento.",
    },
    "Enrolled": {
        "nivel": "medio",
        "etiqueta": "Riesgo académico medio (estudiante en curso)",
        "recomendacion": "Seguimiento periódico y refuerzo en las materias críticas.",
    },
    "Graduate": {
        "nivel": "bajo",
        "etiqueta": "Bajo riesgo académico (trayectoria de graduación)",
        "recomendacion": "Acompañamiento habitual. Sin alerta.",
    },
}

app = Flask(__name__)
app.json.ensure_ascii = False  # responder UTF-8 real: los acentos llegan bien al navegador
CORS(app)


# --- Carga de artefactos ------------------------------------------------------
def cargar_modelo():
    ruta = BASE / "modelo_ia.h5"
    return tf.keras.models.load_model(ruta)


modelo = cargar_modelo()
preprocesador = joblib.load(BASE / "preprocesador.joblib")
codificador = joblib.load(BASE / "codificador_target.joblib")
CLASES = [str(clase) for clase in codificador.classes_]

# Orden exacto de columnas con el que se ajusto el preprocesador
COLUMNAS_ENTRADA = [
    "edad",
    "nota_admision",
    "nota_previa",
    "beca",
    "deudor",
    "cuotas_al_dia",
    "sem1_inscriptas",
    "sem1_aprobadas",
    "sem1_promedio",
    "sem2_inscriptas",
    "sem2_aprobadas",
    "sem2_promedio",
    "carrera",
]

# Categorias de carrera que el modelo conoce: se leen del propio preprocesador
# (si entra un codigo fuera de esta lista, el one-hot quedaria en cero y la
# prediccion seria silenciosamente invalida).
CARRERAS = [int(c) for c in preprocesador.named_transformers_["cat"].categories_[0]]


def validar(datos: dict) -> list[str]:
    """Valida rangos y coherencia. Devuelve la lista de errores encontrados."""
    errores: list[str] = []

    for campo, (minimo, maximo) in RANGOS.items():
        valor = datos[campo]
        if not minimo <= valor <= maximo:
            errores.append(f"{campo}: {valor:g} esta fuera del rango {minimo}-{maximo}")

    carrera = int(datos["carrera"])
    if carrera not in CARRERAS:
        errores.append(f"carrera: el codigo {carrera} no existe en el dataset")

    for semestre in ("sem1", "sem2"):
        inscriptas = datos[f"{semestre}_inscriptas"]
        aprobadas = datos[f"{semestre}_aprobadas"]
        promedio = datos[f"{semestre}_promedio"]
        if aprobadas > inscriptas:
            errores.append(
                f"{semestre}: aprobadas ({aprobadas:g}) no puede superar a inscriptas ({inscriptas:g})"
            )
        if promedio > 0 and inscriptas == 0:
            errores.append(f"{semestre}: hay promedio pero no hay materias inscriptas")
        if promedio > 0 and aprobadas == 0:
            errores.append(f"{semestre}: hay promedio pero no hay materias aprobadas")

    return errores


# --- Frontend -----------------------------------------------------------------
@app.route("/", methods=["GET"])
def index():
    return send_from_directory(FRONTEND, "index.html")


@app.route("/<path:archivo>", methods=["GET"])
def estaticos(archivo):
    return send_from_directory(FRONTEND, archivo)


# --- Estado -------------------------------------------------------------------
@app.route("/health", methods=["GET"])
def health():
    return jsonify(
        {
            "estado": "ok",
            "modelo": "modelo_ia.h5",
            "clases": CLASES,
            "entrada_esperada": list(CAMPOS.keys()),
            "rangos": {campo: list(rango) for campo, rango in RANGOS.items()},
            "carreras_validas": CARRERAS,
        }
    )


# --- Prediccion ---------------------------------------------------------------
@app.route("/predict", methods=["POST"])
def predict():
    datos = request.get_json(silent=True)
    if not datos:
        return jsonify({"error": "El cuerpo debe ser un JSON con los datos del estudiante."}), 400

    faltantes = [campo for campo in CAMPOS if campo not in datos]
    if faltantes:
        return jsonify({"error": f"Faltan campos obligatorios: {faltantes}"}), 400

    try:
        # El formulario manda texto; la API convierte y valida.
        fila = {columna: [float(datos[campo])] for campo, columna in CAMPOS.items()}
    except (TypeError, ValueError):
        return jsonify({"error": "Todos los campos deben ser numericos."}), 400

    # Validacion de dominio: rangos y coherencia (un dato imposible no debe devolver
    # una prediccion con 100 % de confianza).
    problemas = validar({campo: float(datos[campo]) for campo in CAMPOS})
    if problemas:
        return (
            jsonify(
                {
                    "error": "Los datos no son validos para el modelo.",
                    "detalles": problemas,
                }
            ),
            400,
        )

    try:
        # El preprocesador se ajusto con un DataFrame: hay que respetar los nombres
        # y el orden de las columnas que vio durante el entrenamiento.
        entrada = pd.DataFrame(fila, columns=COLUMNAS_ENTRADA)
        entrada = preprocesador.transform(entrada).astype("float32")

        probabilidades = modelo.predict(entrada, verbose=0)[0]
        indice = int(np.argmax(probabilidades))
        clase = CLASES[indice]
        info = NIVELES.get(clase, {"nivel": "desconocido", "etiqueta": clase, "recomendacion": ""})

        return jsonify(
            {
                "prediccion": info["etiqueta"],
                "confianza": f"{round(float(probabilidades[indice]) * 100, 2)}%",
                "nivel_riesgo": info["nivel"],
                "recomendacion": info["recomendacion"],
                "detalle": {
                    "clase_modelo": indice,
                    "clase_original": clase,
                    "probabilidades": {
                        nombre: round(float(probabilidad) * 100, 2)
                        for nombre, probabilidad in zip(CLASES, probabilidades)
                    },
                },
            }
        )
    except Exception as error:  # noqa: BLE001 - devolvemos el detalle al cliente
        return jsonify({"error": f"Error al predecir: {error}"}), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
