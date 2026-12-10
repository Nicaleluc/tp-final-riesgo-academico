"""
entrenamiento.py - TP Final - Desarrollo de Sistemas de Inteligencia Artificial
Instituto Nuevos Aires - Tecnicatura Superior en Ciencia de Datos e IA

Sistema Web Inteligente para la Prediccion de Riesgo Academico con Redes Neuronales.

Que hace este script, en orden:
  1. Carga el dataset real (UCI 697: "Predict students' dropout and academic success").
  2. Limpia los nombres de columna y genera `dataset.csv` normalizado.
  3. Hace el analisis exploratorio minimo (registros, variables, nulos, distribucion del target).
  4. Prepara los datos: 12 variables numericas (StandardScaler) + carrera (OneHotEncoder),
     ajustando el preprocesador SOLO con el conjunto de entrenamiento (sin fuga de informacion).
  5. Construye y entrena una red neuronal densa (MLP) con TensorFlow / Keras.
  6. Grafica la evolucion del error y la exactitud por epoca.
  7. Evalua sobre el conjunto de prueba: accuracy, F1 macro, reporte por clase y matriz de confusion.
  8. Compara contra una linea base (regresion logistica con los mismos datos).
  9. Exporta modelo_ia.h5, preprocesador.joblib, codificador_target.joblib y metricas.json
     a la carpeta `backend/`, listos para que los consuma la API Flask.

Uso:
    cd modelo
    py -3.12 entrenamiento.py

Requiere Python 3.12 (TensorFlow todavia no publica wheels para 3.13/3.14).
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

# Silenciar logs de TensorFlow y fijar orden de operaciones reproducible.
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")

import joblib
import matplotlib

matplotlib.use("Agg")  # backend sin ventana: guardamos PNG en disco
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, OneHotEncoder, StandardScaler
from sklearn.utils.class_weight import compute_class_weight

# ---------------------------------------------------------------------------
# Configuracion
# ---------------------------------------------------------------------------
SEMILLA = 42
# Nombres de clase para los graficos: el dataset viene en ingles y metricas.json
# conserva las claves originales (Dropout / Enrolled / Graduate).
ETIQUETAS = {"Dropout": "Deserción", "Enrolled": "En curso", "Graduate": "Graduado"}
BASE = Path(__file__).resolve().parent          # .../modelo
BACKEND = BASE.parent / "backend"               # .../backend
ORIGINAL = BASE / "dataset_original.csv"
NORMALIZADO = BASE / "dataset.csv"

# 12 variables numericas + 1 categorica (carrera) = 13 predictoras
NUMERICAS = [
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
]
CATEGORICAS = ["carrera"]
OBJETIVO = "Target"

# Mapa: nombre del dataset original (UCI 697) -> nombre normalizado usado en todo el proyecto
RENOMBRE = {
    "Age at enrollment": "edad",
    "Admission grade": "nota_admision",
    "Previous qualification (grade)": "nota_previa",
    "Scholarship holder": "beca",
    "Debtor": "deudor",
    "Tuition fees up to date": "cuotas_al_dia",
    "Curricular units 1st sem (enrolled)": "sem1_inscriptas",
    "Curricular units 1st sem (approved)": "sem1_aprobadas",
    "Curricular units 1st sem (grade)": "sem1_promedio",
    "Curricular units 2nd sem (enrolled)": "sem2_inscriptas",
    "Curricular units 2nd sem (approved)": "sem2_aprobadas",
    "Curricular units 2nd sem (grade)": "sem2_promedio",
    "Course": "carrera",
    "Target": OBJETIVO,
}


def titulo(texto: str) -> None:
    print("\n" + "=" * 78)
    print(texto)
    print("=" * 78)


# ---------------------------------------------------------------------------
# 1. Carga del dataset
# ---------------------------------------------------------------------------
titulo("1. CARGA DEL DATASET")

if not ORIGINAL.exists():
    sys.exit(f"No se encontro el dataset original: {ORIGINAL}")

# El CSV de la UCI viene separado por punto y coma y trae un tabulador oculto
# dentro del nombre de la columna "Daytime/evening attendance".
df_original = pd.read_csv(ORIGINAL, sep=";", encoding="utf-8")
df_original.columns = [c.replace("\t", "").strip() for c in df_original.columns]

print(f"Archivo      : {ORIGINAL.name}")
print(f"Registros    : {df_original.shape[0]}")
print(f"Columnas     : {df_original.shape[1]}")
print(f"Valores nulos: {int(df_original.isnull().sum().sum())}")

# ---------------------------------------------------------------------------
# 2. Normalizacion del dataset
# ---------------------------------------------------------------------------
titulo("2. NORMALIZACION Y ANALISIS EXPLORATORIO")

faltantes = [c for c in RENOMBRE if c not in df_original.columns]
if faltantes:
    sys.exit(f"Faltan columnas esperadas en el dataset: {faltantes}")

df = df_original.rename(columns=RENOMBRE)[NUMERICAS + CATEGORICAS + [OBJETIVO]].copy()
df.to_csv(NORMALIZADO, index=False, encoding="utf-8")
print(f"Dataset normalizado generado: {NORMALIZADO.name} ({df.shape[0]} x {df.shape[1]})")

conteo = df[OBJETIVO].value_counts()
print("\nDistribucion de la variable objetivo (Target):")
for clase, cantidad in conteo.items():
    print(f"  {clase:<10} {cantidad:>6} registros  ({cantidad / len(df) * 100:5.1f} %)")

print("\nTipos de variables usadas como predictoras:")
for col in NUMERICAS:
    print(f"  numerica    {col:<18} {df[col].dtype}")
for col in CATEGORICAS:
    print(f"  categorica  {col:<18} {df[col].nunique()} categorias")

nulos = int(df.isnull().sum().sum())
print(f"\nValores faltantes luego de la seleccion: {nulos}")
if nulos:
    print("Se imputan con la mediana (numericas) / moda (categoricas).")
    for col in NUMERICAS:
        df[col] = df[col].fillna(df[col].median())
    for col in CATEGORICAS:
        df[col] = df[col].fillna(df[col].mode()[0])

# Grafico de distribucion del target
fig, ax = plt.subplots(figsize=(6, 4))
colores = {"Dropout": "#c0392b", "Enrolled": "#e67e22", "Graduate": "#27ae60"}
barras = ax.bar(conteo.index, conteo.values, color=[colores.get(c, "#7f8c8d") for c in conteo.index])
ax.bar_label(barras, fmt="%d", padding=2)
ax.set_xticks(range(len(conteo)))
ax.set_xticklabels([ETIQUETAS.get(c, c) for c in conteo.index])
ax.set_title("Distribucion de la variable objetivo (dataset completo)")
ax.set_ylabel("Cantidad de estudiantes")
ax.set_xlabel("Situacion academica")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(BASE / "distribucion_target.png", dpi=120)
plt.close(fig)

# ---------------------------------------------------------------------------
# 3. Preparacion: X / y, codificacion y split
# ---------------------------------------------------------------------------
titulo("3. PREPARACION DE DATOS")

X = df[NUMERICAS + CATEGORICAS]
codificador = LabelEncoder()
y = codificador.fit_transform(df[OBJETIVO])
clases = list(codificador.classes_)
print("Codificacion del target:", {clase: int(i) for i, clase in enumerate(clases)})

X_ent, X_prue, y_ent, y_prue = train_test_split(
    X, y, test_size=0.20, stratify=y, random_state=SEMILLA
)
print(f"Entrenamiento: {len(X_ent)} registros | Prueba: {len(X_prue)} registros")

# El ColumnTransformer se ajusta SOLO con entrenamiento: evitar fuga de informacion.
preprocesador = ColumnTransformer(
    [
        ("num", StandardScaler(), NUMERICAS),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAS),
    ]
)
X_ent_p = preprocesador.fit_transform(X_ent).astype("float32")
X_prue_p = preprocesador.transform(X_prue).astype("float32")
print(f"Dimension de entrada de la red: {X_ent_p.shape[1]} valores "
      f"({len(NUMERICAS)} numericas escaladas + {X_ent_p.shape[1] - len(NUMERICAS)} dummies de carrera)")

# Pesos de clase: el dataset esta desbalanceado y sin esto la red ignora la clase minoritaria.
pesos = compute_class_weight(class_weight="balanced", classes=np.unique(y_ent), y=y_ent)
pesos_clase = {int(i): float(p) for i, p in zip(np.unique(y_ent), pesos)}
print("Pesos de clase aplicados:", {clases[k]: round(v, 3) for k, v in pesos_clase.items()})

# ---------------------------------------------------------------------------
# 4. Construccion del modelo
# ---------------------------------------------------------------------------
titulo("4. CONSTRUCCION DE LA RED NEURONAL")

tf.keras.utils.set_random_seed(SEMILLA)

modelo = tf.keras.Sequential(
    [
        tf.keras.Input(shape=(X_ent_p.shape[1],), name="entrada"),
        tf.keras.layers.Dense(64, activation="relu", name="oculta_1"),
        tf.keras.layers.Dropout(0.20, name="dropout_1"),
        tf.keras.layers.Dense(32, activation="relu", name="oculta_2"),
        tf.keras.layers.Dropout(0.20, name="dropout_2"),
        tf.keras.layers.Dense(len(clases), activation="softmax", name="salida"),
    ],
    name="riesgo_academico_ann",
)

modelo.compile(
    optimizer="adam",
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"],
)
modelo.summary()

# ---------------------------------------------------------------------------
# 5. Entrenamiento
# ---------------------------------------------------------------------------
titulo("5. ENTRENAMIENTO")

detener_temprano = tf.keras.callbacks.EarlyStopping(
    monitor="val_loss", patience=15, restore_best_weights=True, verbose=1
)

historial = modelo.fit(
    X_ent_p,
    y_ent,
    validation_split=0.20,
    epochs=300,
    batch_size=32,
    class_weight=pesos_clase,
    callbacks=[detener_temprano],
    verbose=2,
)

epocas = len(historial.history["loss"])
print(f"\nEpocas entrenadas antes de detenerse: {epocas}")

# Grafico: perdida y exactitud por epoca (entrenamiento vs validacion)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4))
ax1.plot(historial.history["loss"], label="Entrenamiento", color="#2c3e50")
ax1.plot(historial.history["val_loss"], label="Validacion", color="#e74c3c")
ax1.set_title("Evolucion de la perdida (loss)")
ax1.set_xlabel("Epoca")
ax1.set_ylabel("Perdida")
ax1.legend()
ax1.grid(alpha=0.3)

ax2.plot(historial.history["accuracy"], label="Entrenamiento", color="#2c3e50")
ax2.plot(historial.history["val_accuracy"], label="Validacion", color="#e74c3c")
ax2.set_title("Evolucion de la exactitud (accuracy)")
ax2.set_xlabel("Epoca")
ax2.set_ylabel("Exactitud")
ax2.legend()
ax2.grid(alpha=0.3)
fig.suptitle("Entrenamiento de la red neuronal - Riesgo academico")
fig.tight_layout()
fig.savefig(BASE / "grafico_entrenamiento.png", dpi=120)
plt.close(fig)
print("Graficos guardados: grafico_entrenamiento.png")

# ---------------------------------------------------------------------------
# 6. Evaluacion
# ---------------------------------------------------------------------------
titulo("6. EVALUACION SOBRE EL CONJUNTO DE PRUEBA")

probabilidades = modelo.predict(X_prue_p, verbose=0)
y_pred = np.argmax(probabilidades, axis=1)

exactitud = accuracy_score(y_prue, y_pred)
f1_macro = f1_score(y_prue, y_pred, average="macro")
reporte = classification_report(y_prue, y_pred, target_names=clases, digits=4, zero_division=0)
matriz = confusion_matrix(y_prue, y_pred)

print(f"Accuracy global : {exactitud:.4f}  ({exactitud * 100:.2f} %)")
print(f"F1 macro        : {f1_macro:.4f}")
print("\nReporte por clase:\n")
print(reporte)

reporte_dict = classification_report(
    y_prue, y_pred, target_names=clases, output_dict=True, zero_division=0
)

# Matriz de confusion
fig, ax = plt.subplots(figsize=(5.5, 5))
ConfusionMatrixDisplay(
    matriz, display_labels=[ETIQUETAS.get(c, c) for c in clases]
).plot(ax=ax, cmap="Blues", colorbar=False)
ax.set_title("Matriz de confusion - conjunto de prueba")
ax.set_xlabel("Predicho")
ax.set_ylabel("Real")
fig.tight_layout()
fig.savefig(BASE / "matriz_confusion.png", dpi=120)
plt.close(fig)

# ---------------------------------------------------------------------------
# 7. Linea base: regresion logistica con los mismos datos
# ---------------------------------------------------------------------------
titulo("7. LINEA BASE (REGRESION LOGISTICA)")

base = LogisticRegression(max_iter=2000, random_state=SEMILLA)
base.fit(X_ent_p, y_ent)
pred_base = base.predict(X_prue_p)
exactitud_base = accuracy_score(y_prue, pred_base)
f1_base = f1_score(y_prue, pred_base, average="macro")
print(f"Accuracy : {exactitud_base:.4f}  ({exactitud_base * 100:.2f} %)")
print(f"F1 macro : {f1_base:.4f}")
reporte_base = classification_report(
    y_prue, pred_base, target_names=clases, output_dict=True, zero_division=0
)
print("\nReporte por clase de la linea base:\n")
print(classification_report(y_prue, pred_base, target_names=clases, digits=4, zero_division=0))
print("Comparacion de recall por clase (red vs linea base):")
for clase in clases:
    print(f"  {clase:<10} red {reporte_dict[clase]['recall']:.3f}  |  base {reporte_base[clase]['recall']:.3f}")

# ---------------------------------------------------------------------------
# 8. Exportacion de artefactos para la API
# ---------------------------------------------------------------------------
titulo("8. EXPORTACION DEL MODELO Y ARTEFACTOS")

BACKEND.mkdir(exist_ok=True)
ruta_modelo = BACKEND / "modelo_ia.h5"
modelo.save(ruta_modelo)
print(f"Modelo guardado: {ruta_modelo.name}")

joblib.dump(preprocesador, BACKEND / "preprocesador.joblib")
joblib.dump(codificador, BACKEND / "codificador_target.joblib")
print("Guardados: preprocesador.joblib, codificador_target.joblib")

# Verificacion: el modelo exportado debe predecir lo mismo que en memoria.
modelo_cargado = tf.keras.models.load_model(ruta_modelo)
salida_verificacion = modelo_cargado.predict(X_prue_p[:20], verbose=0)
coincide = np.array_equal(np.argmax(salida_verificacion, axis=1), y_pred[:20])
print(f"Verificacion de round-trip del modelo exportado: {'OK' if coincide else 'FALLO'}")

# ---------------------------------------------------------------------------
# 9. metricas.json
# ---------------------------------------------------------------------------
metricas = {
    "accuracy": round(float(exactitud), 4),
    "f1_macro": round(float(f1_macro), 4),
    "registros_totales": int(len(df)),
    "registros_entrenamiento": int(len(X_ent)),
    "registros_prueba": int(len(X_prue)),
    "clases": clases,
    "distribucion_clases": {str(k): int(v) for k, v in conteo.items()},
    "reporte_por_clase": {
        clase: {
            "precision": round(reporte_dict[clase]["precision"], 4),
            "recall": round(reporte_dict[clase]["recall"], 4),
            "f1": round(reporte_dict[clase]["f1-score"], 4),
            "support": int(reporte_dict[clase]["support"]),
        }
        for clase in clases
    },
    "matriz_confusion": matriz.tolist(),
    "linea_base_regresion_logistica": {
        "accuracy": round(float(exactitud_base), 4),
        "f1_macro": round(float(f1_base), 4),
        "reporte_por_clase": {
            clase: {
                "precision": round(reporte_base[clase]["precision"], 4),
                "recall": round(reporte_base[clase]["recall"], 4),
                "f1": round(reporte_base[clase]["f1-score"], 4),
            }
            for clase in clases
        },
        "matriz_confusion": confusion_matrix(y_prue, pred_base).tolist(),
    },
    "arquitectura": {
        "entrada": int(X_ent_p.shape[1]),
        "capas_ocultas": [64, 32],
        "dropout": 0.2,
        "salida": len(clases),
        "optimizador": "adam",
        "loss": "sparse_categorical_crossentropy",
    },
    "epocas_entrenadas": int(epocas),
    "valores_faltantes": nulos,
    "semilla": SEMILLA,
    "version_tensorflow": tf.__version__,
    "version_sklearn": __import__("sklearn").__version__,
    "version_pandas": pd.__version__,
}
with open(BASE / "metricas.json", "w", encoding="utf-8") as archivo:
    json.dump(metricas, archivo, indent=2, ensure_ascii=False)
print("Guardado: metricas.json")

titulo("LISTO")
print(f"Artefactos en {BACKEND}")
print("Levantar la API con:  cd ..\\backend  &&  py -3.12 app.py")
