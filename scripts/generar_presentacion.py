# -*- coding: utf-8 -*-
"""Genera demo/presentacion-defensa.pptx (defensa final, 15 min).

Fuente de datos: modelo/metricas.json y modelo/*.png generados por entrenamiento.py.
Uso: py scripts/generar_presentacion.py
"""
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "demo" / "presentacion-defensa.pptx"

NAVY = RGBColor(0x1F, 0x2A, 0x44)
TEAL = RGBColor(0x2E, 0x9E, 0x8F)
GREY = RGBColor(0x4A, 0x55, 0x68)
LIGHT = RGBColor(0xF2, 0xF6, 0xF7)
DIV = RGBColor(0xD8, 0xE2, 0xE5)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RED = RGBColor(0xB4, 0x3F, 0x2F)
AMBER = RGBColor(0xB8, 0x7A, 0x1E)
FUENTE = "Segoe UI"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
ANCHO = 13.333
ALTO = 7.5


# --- helpers -----------------------------------------------------------------
def slide():
    return prs.slides.add_slide(prs.slide_layouts[6])


def rect(s, x, y, w, h, fill=None, line=None, forma=MSO_SHAPE.RECTANGLE):
    sh = s.shapes.add_shape(forma, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(1)
    sh.shadow.inherit = False
    return sh


def texto(s, x, y, w, h, contenido, tam=18, color=GREY, negrita=False, align=PP_ALIGN.LEFT,
          espacio=6, interlineado=1.0, fuente=FUENTE):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    if isinstance(contenido, str):
        contenido = [contenido]
    for i, linea in enumerate(contenido):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(espacio)
        p.line_spacing = interlineado
        run = p.add_run()
        run.text = linea
        run.font.size = Pt(tam)
        run.font.color.rgb = color
        run.font.bold = negrita
        run.font.name = fuente
    return tb


def vinietas(s, x, y, w, h, items, tam=17, color=GREY, bullet=TEAL):
    """items: lista de str o (str, nivel)."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    for i, item in enumerate(items):
        if isinstance(item, tuple):
            txt, nivel = item
        else:
            txt, nivel = item, 0
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(9 if nivel == 0 else 4)
        p.line_spacing = 1.0
        vb = p.add_run()
        vb.text = "▪  " if nivel == 0 else "–  "
        vb.font.size = Pt(tam)
        vb.font.color.rgb = bullet if nivel == 0 else GREY
        vb.font.name = FUENTE
        vr = p.add_run()
        vr.text = txt
        vr.font.size = Pt(tam if nivel == 0 else tam - 2)
        vr.font.color.rgb = color
        vr.font.name = FUENTE
        vr.font.bold = False
    return tb


def negrita_en(run):
    run.font.bold = True


def cabecera(s, titulo, bajada=None, numero=None):
    rect(s, 0, 0, ANCHO, 0.16, fill=NAVY)
    rect(s, 0.85, 0.72, 0.09, 0.62, fill=TEAL)
    texto(s, 1.1, 0.62, 10.3, 0.8, titulo, tam=30, color=NAVY, negrita=True)
    logo(s, 12.0, 0.5, 0.95)
    if bajada:
        texto(s, 1.1, 1.42, 11.0, 0.5, bajada, tam=15, color=GREY)
    if numero:
        texto(s, ANCHO - 1.2, 6.85, 0.7, 0.4, str(numero), tam=12, color=DIV, align=PP_ALIGN.RIGHT)


def pie(s, txt):
    texto(s, 0.85, 7.0, 11.6, 0.35, txt, tam=11, color=GREY)


def tabla(s, x, y, w, filas, anchos, tam=13, alto_fila=0.36, cabecera_primera=True):
    n = len(filas)
    shp = s.shapes.add_table(n, len(anchos), Inches(x), Inches(y), Inches(w), Inches(alto_fila * n))
    tbl = shp.table
    for j, ancho in enumerate(anchos):
        tbl.columns[j].width = Emu(int(Inches(w) * ancho))
    for i, fila in enumerate(filas):
        tbl.rows[i].height = Inches(alto_fila)
        for j, valor in enumerate(fila):
            celda = tbl.cell(i, j)
            celda.margin_left = Inches(0.08)
            celda.margin_right = Inches(0.06)
            celda.margin_top = Inches(0.02)
            celda.margin_bottom = Inches(0.02)
            celda.vertical_anchor = MSO_ANCHOR.MIDDLE
            celda.fill.solid()
            es_cab = cabecera_primera and i == 0
            celda.fill.fore_color.rgb = NAVY if es_cab else (WHITE if i % 2 else LIGHT)
            p = celda.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = str(valor)
            r.font.size = Pt(tam)
            r.font.name = FUENTE
            r.font.color.rgb = WHITE if es_cab else GREY
            r.font.bold = es_cab or (j == 0)
    return tbl


def caja_etiqueta(s, x, y, w, h, titulo, detalle, relleno=LIGHT, borde=TEAL, color_tit=NAVY):
    rect(s, x, y, w, h, fill=relleno, line=borde)
    texto(s, x + 0.1, y + 0.12, w - 0.2, 0.4, titulo, tam=16, color=color_tit, negrita=True,
          align=PP_ALIGN.CENTER)
    texto(s, x + 0.1, y + 0.55, w - 0.2, h - 0.65, detalle, tam=12, color=GREY,
          align=PP_ALIGN.CENTER, interlineado=0.95)


def flecha(s, x, y, w=0.35, h=0.26):
    sh = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = TEAL
    sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def imagen(s, ruta, x, y, w=None, h=None):
    return s.shapes.add_picture(str(ruta), Inches(x), Inches(y),
                                Inches(w) if w else None, Inches(h) if h else None)


LOGO = RAIZ / "frontend" / "logo-ina.png"


def logo(s, x, y, ancho, placa=False, relleno=WHITE, margen=0.09):
    """Pega el logo del instituto. Sobre fondo oscuro va con placa blanca atrás."""
    alto = ancho * 89 / 288
    if placa:
        rect(s, x - margen, y - margen, ancho + 2 * margen, alto + 2 * margen,
             fill=relleno, forma=MSO_SHAPE.ROUNDED_RECTANGLE)
    imagen(s, LOGO, x, y, w=ancho)


# --- 1. portada ---------------------------------------------------------------
s = slide()
rect(s, 0, 0, ANCHO, ALTO, fill=NAVY)
rect(s, 0.9, 2.55, 0.12, 1.9, fill=TEAL)
texto(s, 1.25, 1.55, 10.5, 0.5, "DESARROLLO DE SISTEMAS DE INTELIGENCIA ARTIFICIAL", tam=14,
      color=TEAL, negrita=True)
texto(s, 1.25, 2.5, 10.9, 1.5,
      ["Sistema web inteligente de riesgo", "académico con redes neuronales"], tam=40, color=WHITE,
      negrita=True, interlineado=1.05)
texto(s, 1.25, 4.85, 10.5, 1.2, [
    "Red neuronal con TensorFlow y Keras  ·  API Flask  ·  aplicación web",
    "Nicolás Lucero  ·  Defensa final  ·  10 de diciembre de 2026",
], tam=17, color=RGBColor(0xC7, 0xD2, 0xDC), espacio=8)
texto(s, 1.25, 6.55, 10.5, 0.4, "Instituto Nuevos Aires  ·  MSc. Ángel Daniel Fuentes S.", tam=13,
      color=TEAL)
logo(s, 10.35, 0.62, 2.3, placa=True)

# --- 2. problema --------------------------------------------------------------
s = slide()
cabecera(s, "El problema", "El abandono no ocurre de golpe: es una acumulación de señales", 2)
vinietas(s, 0.95, 2.25, 6.2, 4.2, [
    "La institución ya registra las notas, la deuda y la trayectoria de cada estudiante.",
    "Esos datos no se convierten en alerta: el riesgo se detecta cuando el estudiante ya se fue.",
    "El acompañamiento llega tarde y con recursos escasos.",
    "El sistema no reemplaza al tutor: ordena a quién llamar primero.",
], tam=17)
caja_etiqueta(s, 7.55, 2.25, 4.7, 4.1, "",
              ["Secretarías académicas", "priorizan tutorías", "",
               "Docentes y tutores", "reciben una señal objetiva", "",
               "Área de becas", "detecta beca + deuda", "",
               "Estudiantes", "acompañamiento temprano"], relleno=LIGHT, borde=None)
texto(s, 7.65, 2.3, 4.5, 0.4, "Quiénes lo usan", tam=16, color=NAVY, negrita=True)
pie(s, "Consigna del TP: justificación del problema y usuarios beneficiados")

# --- 3. dataset ---------------------------------------------------------------
s = slide()
cabecera(s, "El dataset", "Un dataset público: estudiantes reales de una universidad de Portugal", 3)
tabla(s, 0.95, 2.15, 6.5, [
    ["Dato", "Valor"],
    ["Institución", "1 universidad (Portugal)"],
    ["Registros", "4.424"],
    ["Variables originales", "36"],
    ["Valores faltantes", "0"],
    ["Variable objetivo", "Target (3 clases)"],
], [0.55, 0.45], tam=14, alto_fila=0.44)
tabla(s, 8.0, 2.15, 4.3, [
    ["Clase", "Casos", "%"],
    ["Graduado", "2.209", "49,9"],
    ["Deserción", "1.421", "32,1"],
    ["En curso", "794", "18,0"],
], [0.45, 0.3, 0.25], tam=14, alto_fila=0.5)
texto(s, 8.0, 4.3, 4.3, 1.3, ["Dataset desbalanceado:", "la clase minoritaria (18 %) es la que",
                               "después cuesta más detectar.",
                               "En el archivo: Dropout · Enrolled · Graduate"], tam=12.5, color=GREY, espacio=4)
rect(s, 0.95, 5.55, 11.4, 1.05, fill=LIGHT, line=None)
texto(s, 1.15, 5.68, 11.0, 0.9, [
    "Tipos de variables: continuas (notas, tasas), discretas (edad, materias) y categóricas "
    "codificadas (carrera, estado civil, modo de admisión).",
    "Origen: repositorio público de datasets de la Universidad de California en Irvine (UCI, número 697), "
    "donado por el Instituto Politécnico de Portalegre. Se llama «Predict students' dropout and academic success».",
], tam=13, color=GREY, espacio=8)
pie(s, "También disponible en Kaggle como «Students' Dropout and Academic Success»")

# --- 4. variables -------------------------------------------------------------
s = slide()
cabecera(s, "Variables usadas: 13 de 36", "Elegidas por relación con el abandono y por estar disponibles en un formulario real", 4)
tabla(s, 0.95, 2.2, 11.4, [
    ["Grupo", "Variables", "Por qué"],
    ["Trayectoria académica (6)", "Inscriptas, aprobadas y promedio de 1er y 2do semestre", "Es la señal más directa del abandono"],
    ["Base académica previa (2)", "Nota de admisión y nota previa", "Mide el punto de partida"],
    ["Riesgo socioeconómico (3)", "Beca, deudor, cuotas al día", "La deuda aparece como factor crítico"],
    ["Contexto (2)", "Edad y carrera", "Edad: estudiantes que trabajan. Carrera: dificultad relativa"],
], [0.26, 0.42, 0.32], tam=13, alto_fila=0.62)
rect(s, 0.95, 5.75, 11.4, 1.05, fill=LIGHT, line=None)
texto(s, 1.1, 5.87, 11.0, 0.9,
      "Dejadas afuera: indicadores macroeconómicos (son iguales para todos los estudiantes del año, "
      "no discriminan), nacionalidad y ocupación de los padres (aportan poco al caso individual). "
      "La carrera viene como número: el repositorio no publica qué código es cada carrera y no se inventaron los nombres.",
      tam=13, color=GREY, interlineado=1.0)

# --- 5. preparación -----------------------------------------------------------
s = slide()
cabecera(s, "Preparación de los datos", "Cada decisión evita un error clásico", 5)
vinietas(s, 0.95, 2.2, 6.6, 4.5, [
    "Normalización del CSV: venía con punto y coma y un tabulador en el nombre de una columna.",
    "Nulos: 0 verificados → no se imputó nada artificial.",
    "Objetivo codificado: Dropout 0, Enrolled 1, Graduate 2.",
    "Split 80/20 estratificado: 3.539 entrenamiento / 885 prueba.",
    "Escalado y codificación de la carrera dentro de un solo objeto, ajustado solo con el train.",
    "El mismo objeto viaja al backend (preprocesador.joblib).",
], tam=16)
caja_etiqueta(s, 7.9, 2.3, 4.3, 1.25, "3.539", "entrenamiento (80 %)", relleno=WHITE)
caja_etiqueta(s, 7.9, 3.75, 4.3, 1.25, "885", "prueba (20 %)", relleno=WHITE)
texto(s, 7.95, 5.25, 4.3, 1.0, "Si el escalado se ajustara con todo el dataset, habría fuga de "
      "información: el modelo vería el test antes de predecir.", tam=13, color=GREY, interlineado=1.0)

# El pedazo de código que sostiene la afirmación de arriba
rect(s, 0.95, 5.15, 6.4, 1.6, fill=LIGHT, line=DIV)
texto(s, 1.15, 5.28, 6.0, 1.4, [
    "prep = ColumnTransformer([",
    '    ("num", StandardScaler(), NUMERICAS),',
    '    ("cat", OneHotEncoder(), CATEGORICAS),',
    "])",
    "prep.fit(X_ent)   # se ajusta solo con train",
], tam=11, color=NAVY, espacio=1, fuente="Consolas")

# --- 6. arquitectura ----------------------------------------------------------
s = slide()
cabecera(s, "La red neuronal", "29 entradas → 64 → 32 → 3 clases (perceptrón multicapa)", 6)
caja_etiqueta(s, 0.9, 2.15, 2.5, 1.35, "Entrada · 29", "12 números escalados\n+ 17 columnas de la carrera")
flecha(s, 3.48, 2.7)
caja_etiqueta(s, 3.9, 2.15, 2.5, 1.35, "Oculta 1 · 64", "ReLU\nDropout 0,2")
flecha(s, 6.48, 2.7)
caja_etiqueta(s, 6.9, 2.15, 2.5, 1.35, "Oculta 2 · 32", "ReLU\nDropout 0,2")
flecha(s, 9.48, 2.7)
caja_etiqueta(s, 9.9, 2.15, 2.5, 1.35, "Salida · 3", "softmax\nsuma 1")
rect(s, 0.95, 3.82, 6.5, 1.95, fill=LIGHT, line=DIV)
texto(s, 1.15, 3.95, 6.1, 2.3, [
    "modelo = Sequential([",
    '    Dense(64, activation="relu", input_shape=(29,)),',
    "    Dropout(0.2),",
    '    Dense(32, activation="relu"),',
    "    Dropout(0.2),",
    '    Dense(3, activation="softmax"),',
    "])",
], tam=11, color=NAVY, espacio=1, fuente="Consolas")
tabla(s, 7.75, 3.82, 4.65, [
    ["Decisión", "Por qué"],
    ["ReLU", "Deja pasar positivos, anula negativos"],
    ["softmax", "Reparte en 3 clases, suma 1"],
    ["Adam", "Ajusta el paso del aprendizaje"],
    ["Pesos de clase", "Sin esto ignora «en curso»"],
], [0.42, 0.58], tam=10.5, alto_fila=0.62)

# --- 7. entrenamiento ---------------------------------------------------------
s = slide()
cabecera(s, "Entrenamiento: sin sobreajuste", "lotes de 32 · 20 % de los datos para validar · semilla fija · corte automático si deja de mejorar", 7)
imagen(s, RAIZ / "modelo" / "grafico_entrenamiento.png", 0.95, 2.15, w=6.9)
vinietas(s, 8.2, 2.3, 4.3, 2.6, [
    "Se detuvo en la época 30 de 300.",
    "Azul: entrenamiento. Naranja: validación.",
    "Bajan y se estabilizan juntas → no memoriza.",
    "La validación queda algo por encima porque Dropout está activo solo al entrenar: no es sobreajuste.",
], tam=13)
rect(s, 0.95, 5.1, 11.45, 1.3, fill=LIGHT, line=DIV)
texto(s, 1.15, 5.2, 11.0, 1.1, [
    'modelo.compile(optimizer="adam",',
    '               loss="sparse_categorical_crossentropy", metrics=["accuracy"])',
    "modelo.fit(X_ent, y_ent, epochs=300, batch_size=32, validation_split=0.2,",
    "           class_weight=pesos_clase, callbacks=[EarlyStopping(patience=15)])",
], tam=10.5, color=NAVY, espacio=3, fuente="Consolas")
pie(s, "El modelo se guarda al final del entrenamiento; en la defensa no se reentrena")

# --- 8. resultados ------------------------------------------------------------
s = slide()
cabecera(s, "Resultados sobre 885 casos de prueba", "Accuracy 75,59 % · F1 macro 0,7147", 8)
caja_etiqueta(s, 0.95, 2.2, 2.5, 1.2, "75,59 %", "exactitud (accuracy)", relleno=WHITE)
caja_etiqueta(s, 3.65, 2.2, 2.5, 1.2, "0,7147", "F1 macro", relleno=WHITE)
caja_etiqueta(s, 6.35, 2.2, 2.5, 1.2, "30", "épocas efectivas", relleno=WHITE)
tabla(s, 0.95, 3.85, 7.9, [
    ["Clase", "Precisión", "Recall", "F1", "Casos"],
    ["Deserción", "0,85", "0,68", "0,75", "284"],
    ["En curso", "0,47", "0,64", "0,54", "159"],
    ["Graduado", "0,85", "0,85", "0,85", "442"],
], [0.4, 0.2, 0.16, 0.13, 0.14], tam=14, alto_fila=0.45)
vinietas(s, 9.3, 3.85, 3.2, 2.3, [
    "«En curso» es la clase difícil: su frontera es difusa por definición.",
    "Precisión 0,47 = falsos positivos: algún graduado se marca 'en curso'.",
], tam=13)
rect(s, 0.95, 6.15, 11.4, 0.75, fill=LIGHT, line=None)
texto(s, 1.1, 6.25, 11.1, 0.6, "La exactitud sola engaña: el F1 macro y el recall por clase muestran que el modelo no es parejo entre las tres clases.", tam=13, color=GREY)

# --- 9. matriz de confusión ---------------------------------------------------
s = slide()
cabecera(s, "Dónde se equivoca", "Matriz de confusión — filas: real · columnas: predicho", 9)
imagen(s, RAIZ / "modelo" / "matriz_confusion.png", 0.95, 2.1, h=4.3)
vinietas(s, 7.4, 2.2, 5.1, 3.9, [
    "Deserción: 192 de 284 bien detectados (68 % de recall).",
    "En curso: 102 de 159; el error se reparte entre las dos clases vecinas.",
    "Graduado: 375 de 442.",
    "En un sistema de alerta, confundir un 'en curso' es preferible a no ver un abandono a tiempo.",
], tam=15)

# --- 10. comparación honesta --------------------------------------------------
s = slide()
cabecera(s, "Comparación honesta", "Contra un modelo de referencia (regresión logística), con los mismos datos", 10)
tabla(s, 0.95, 2.2, 11.4, [
    ["Métrica", "Red neuronal", "Modelo de referencia", "Quién gana"],
    ["Exactitud", "75,59 %", "75,93 %", "Empate técnico"],
    ["F1 macro", "0,7147", "0,6697", "La red"],
    ["Recall deserción", "0,68", "0,74", "La logística"],
    ["Recall en curso", "0,64", "0,31", "La red (casi el doble)"],
    ["Recall graduado", "0,85", "0,93", "La logística"],
], [0.3, 0.22, 0.28, 0.2], tam=14, alto_fila=0.52)
rect(s, 0.95, 5.85, 11.4, 0.95, fill=LIGHT, line=None)
texto(s, 1.1, 5.93, 11.1, 0.8,
      "La red no gana en todo: gana en equilibrio entre clases. Si el objetivo fuera solo detectar "
      "abandonos, lo correcto no es cambiar de modelo sino bajar el umbral de decisión sobre deserción, "
      "aceptando más falsas alarmas.", tam=13, color=GREY, interlineado=1.0)

# --- 11. casos de prueba ------------------------------------------------------
s = slide()
cabecera(s, "Los casos que voy a probar", "Datos del dataset, con el resultado ya verificado", 11)
tabla(s, 0.95, 2.2, 11.4, [
    ["Caso", "Perfil", "Resultado esperado"],
    ["1 · Riesgo alto", "Deudor, cuotas impagas, 1 de 6 materias aprobadas, 2º semestre sin actividad", "Deserción 95,68 %"],
    ["2 · Riesgo medio", "Sin deuda, 2 de 5 aprobadas en cada semestre, promedio 11,7 y 12,5", "En curso 88,18 %"],
    ["3 · Perfil favorable", "Con beca, 11 de 11 aprobadas en ambos semestres, promedio 12 y 12,75", "Graduado 98,34 %"],
    ["4 · Dato inválido", "Edad 999 (fuera del rango 17-70)", "400: rechaza, no predice"],
], [0.24, 0.52, 0.24], tam=13, alto_fila=0.72)
pie(s, "Los tres primeros están verificados contra el modelo el 10/12; el cuarto muestra la validación de la API")

# --- 12. flujo del sistema ----------------------------------------------------
s = slide()
cabecera(s, "El sistema, de punta a punta", "Formulario → API → preparación → modelo → respuesta en pantalla", 12)
caja_etiqueta(s, 0.85, 2.3, 2.2, 1.5, "Formulario", "HTML + CSS + JS\nmanda los datos")
flecha(s, 3.13, 2.9)
caja_etiqueta(s, 3.55, 2.3, 2.2, 1.5, "API Flask", "valida campos,\nrangos y coherencia")
flecha(s, 5.83, 2.9)
caja_etiqueta(s, 6.25, 2.3, 2.2, 1.5, "Preparación", "escala y codifica\nigual que al entrenar")
flecha(s, 8.53, 2.9)
caja_etiqueta(s, 8.95, 2.3, 2.0, 1.5, "Modelo", "elige la clase\nmás probable")
flecha(s, 11.03, 2.9)
caja_etiqueta(s, 11.45, 2.3, 1.7, 1.5, "Salida", "etiqueta +\n3 probabilidades")
vinietas(s, 0.95, 4.05, 11.4, 1.4, [
    "La API no predice con datos imposibles: devuelve el detalle del error (rango, coherencia, carrera inexistente).",
    "Tiene una ruta de estado que informa clases, rangos y carreras válidas; el frontend solo muestra la respuesta.",
], tam=14)
rect(s, 0.95, 5.15, 5.5, 1.7, fill=LIGHT, line=DIV)
texto(s, 1.1, 5.22, 5.2, 0.3, "POST /predict  (request)", tam=11, color=TEAL, negrita=True)
texto(s, 1.1, 5.5, 5.2, 1.3, [
    "{\"edad\": 24, \"carrera\": 9500,",
    " \"deudor\": 1, \"sem1_aprobadas\": 1,",
    " \"sem2_promedio\": 0, ...}",
], tam=10.5, color=NAVY, espacio=1, fuente="Consolas")
rect(s, 6.85, 5.15, 5.5, 1.7, fill=LIGHT, line=DIV)
texto(s, 7.0, 5.22, 5.2, 0.3, "Respuesta  (200)", tam=11, color=TEAL, negrita=True)
texto(s, 7.0, 5.5, 5.2, 1.3, [
    "'prediccion': Riesgo alto (deserción)",
    "'confianza': 95.68%",
    "'probabilidades': 95.68 / 4.32 / 0.0",
], tam=10.5, color=NAVY, espacio=1, fuente="Consolas")

# --- 13. estructura del proyecto ---------------------------------------------
s = slide()
cabecera(s, "Dónde está cada cosa", "Recorrido del código: 30 s el frontend, 40 s el backend, el resto el modelo", 13)
rect(s, 0.95, 2.15, 7.1, 3.25, fill=LIGHT, line=DIV)
texto(s, 1.2, 2.35, 6.7, 3.0, [
    "Sistema_de_Riesgo_academico_IA_BASE_ANN/",
    "├── frontend/   index.html · styles.css · app.js",
    "├── backend/    app.py · modelo_ia.h5",
    "│               preprocesador.joblib · codificador_target.joblib",
    "├── modelo/     entrenamiento.py · dataset_original.csv",
    "│               dataset.csv · metricas.json · 3 gráficos",
    "├── demo/       guion y casos verificados",
    "├── informe_final.md / .pdf",
    "└── iniciar.bat",
], tam=13, color=NAVY, espacio=7)
vinietas(s, 8.35, 2.3, 4.2, 4.2, [
    "frontend: estructura y comunicación, sin lógica del modelo.",
    "backend: la API y los artefactos que consume.",
    "modelo: el script que entrena, evalúa y exporta.",
    "iniciar.bat: levanta todo en un clic.",
], tam=14)
pie(s, "El recorrido se practica: nunca se busca un archivo en vivo")

# --- 14. dónde se guarda el modelo -------------------------------------------
s = slide()
cabecera(s, "Un solo modelo, una sola ruta", "La pregunta que quedó pendiente en la clase del 26/11", 14)
rect(s, 0.95, 2.2, 5.5, 2.85, fill=LIGHT, line=DIV)
texto(s, 1.15, 2.35, 5.1, 0.4, "modelo/entrenamiento.py  (bloque 8)", tam=13, color=TEAL, negrita=True)
texto(s, 1.15, 2.8, 5.1, 2.6, [
    "BACKEND = BASE.parent / \"backend\"",
    "",
    "ruta_modelo = BACKEND / \"modelo_ia.h5\"",
    "modelo.save(ruta_modelo)",
    "",
    "# verifica recargando y comparando",
    "modelo_cargado = load_model(ruta_modelo)",
], tam=14, color=NAVY, espacio=4)
rect(s, 6.9, 2.2, 5.5, 2.85, fill=LIGHT, line=DIV)
texto(s, 7.1, 2.35, 5.1, 0.4, "backend/app.py", tam=13, color=TEAL, negrita=True)
texto(s, 7.1, 2.8, 5.1, 2.6, [
    "def cargar_modelo():",
    "    ruta = BASE / \"modelo_ia.h5\"",
    "    return load_model(ruta)",
    "",
    "modelo = cargar_modelo()",
    "",
    "# /health: \"modelo\": \"modelo_ia.h5\"",
], tam=13, color=NAVY, espacio=3)
texto(s, 0.95, 5.3, 11.4, 0.9,
      "La ruta se calcula con Path(__file__): el modelo cae siempre en backend/, sin importar desde "
      "dónde se ejecute el script. Un único archivo, sin respaldos ni doble lectura.",
      tam=14, color=GREY)
rect(s, 0.95, 6.05, 11.45, 0.75, fill=LIGHT, line=None)
texto(s, 1.1, 6.15, 11.15, 0.6, "Después de la clase del 26/11 se sacó el respaldo que leía un segundo "
      "archivo (.keras): hoy hay un solo modelo entrenado y una sola ruta de lectura.", tam=13, color=GREY)

# --- 15. límites --------------------------------------------------------------
s = slide()
cabecera(s, "Límites", "Lo que el sistema no hace, dicho sin vueltas", 15)
vinietas(s, 0.95, 2.2, 5.5, 3.6, [
    "Un solo país e institución: los patrones no se trasladan sin reentrenar.",
    "Las etiquetas son la situación final, no un momento intermedio.",
    "«En curso» es ambiguo por definición y concentra el error.",
    "Depende de lo que se registra: deuda o promedios mal cargados degradan la alerta.",
], tam=15)
rect(s, 6.75, 2.2, 5.6, 3.6, fill=LIGHT, line=None)
texto(s, 6.95, 2.35, 5.2, 0.4, "Trabajo futuro", tam=16, color=NAVY, negrita=True)
vinietas(s, 6.95, 2.9, 5.2, 2.8, [
    "Árboles con class_weight y comparación sistemática.",
    "Importancia de variables (permutation_importance).",
    "Umbral según el costo real de cada error.",
    "Despliegue con autenticación y registro de intervenciones.",
], tam=14)
rect(s, 0.95, 5.95, 11.4, 0.85, fill=LIGHT, line=None)
texto(s, 1.1, 6.05, 11.1, 0.7, "No es un diagnóstico ni una decisión automática: es una señal para priorizar recursos humanos. Cada límite está escrito en el informe (§7), no es una concesión de último momento.", tam=13, color=GREY)

# --- 16. conclusiones ---------------------------------------------------------
s = slide()
cabecera(s, "Conclusiones", "Qué se cumplió, qué dio el modelo y qué no hace", 16)
vinietas(s, 0.95, 2.2, 6.4, 4.4, [
    "Se cumplió el ciclo completo: dataset real → preparación sin fuga → red neuronal → "
    "modelo exportado → API → aplicación web funcionando.",
    "El modelo acierta 3 de cada 4 casos (75,59 %) con F1 macro 0,71, y gana en equilibrio "
    "entre clases, no en exactitud.",
    "La decisión fue explícita: priorizar el F1 macro antes que el recall puro de deserción, "
    "y dejarlo escrito con su costo.",
], tam=16)
rect(s, 7.75, 2.2, 4.6, 3.4, fill=LIGHT, line=None)
texto(s, 7.95, 2.35, 4.2, 0.4, "En una frase", tam=16, color=NAVY, negrita=True)
texto(s, 7.95, 2.85, 4.2, 2.6, [
    "Con 13 datos que la institución ya registra, el sistema ordena a quién acompañar primero.",
    "",
    "El modelo estima probabilidades; la decisión de intervenir sigue siendo humana.",
], tam=14, color=GREY, espacio=10, interlineado=1.05)
pie(s, "Cierre de la exposición: 3 ideas, no un repaso de todo")

# --- 17. preguntas ------------------------------------------------------------
s = slide()
rect(s, 0, 0, ANCHO, ALTO, fill=NAVY)
rect(s, 1.0, 2.35, 0.12, 2.1, fill=TEAL)
texto(s, 1.35, 2.2, 10.8, 1.2, "¿Preguntas?", tam=52, color=WHITE, negrita=True)
texto(s, 1.35, 3.6, 10.6, 1.6, [
    "Gracias, profesor.",
], tam=24, color=TEAL, negrita=True)
texto(s, 1.35, 4.75, 10.6, 1.2, [
    "Sistema web de riesgo académico con redes neuronales  ·  Nicolás Lucero",
    "4.424 estudiantes · 13 predictoras · 75,59 % de exactitud · F1 macro 0,7147",
], tam=14, color=RGBColor(0xC7, 0xD2, 0xDC), espacio=6)
logo(s, 10.9, 6.25, 1.6, placa=True)

SALIDA.parent.mkdir(parents=True, exist_ok=True)
prs.save(SALIDA)
print("OK ->", SALIDA, "| diapositivas:", len(prs.slides.__iter__.__self__._sldIdLst))
