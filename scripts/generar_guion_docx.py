# -*- coding: utf-8 -*-
"""Genera demo/guion-por-diapositiva.docx: una tabla horizontal para imprimir.

Solo el cuadro: qué mostrás (columna chica, a la izquierda) y qué decís. Nada más.
Uso: py scripts/generar_guion_docx.py
"""
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "demo" / "guion-por-diapositiva.docx"

NAVY = RGBColor(0x1F, 0x2A, 0x44)
TEAL = RGBColor(0x1E, 0x7A, 0x6E)
GREY = RGBColor(0x4A, 0x55, 0x68)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)
FUENTE = "Segoe UI"

doc = Document()
sec = doc.sections[0]
sec.orientation = WD_ORIENT.LANDSCAPE
sec.page_width = Cm(29.7)
sec.page_height = Cm(21.0)
sec.top_margin = Cm(1.2)
sec.bottom_margin = Cm(1.0)
sec.left_margin = Cm(1.2)
sec.right_margin = Cm(1.2)

estilo = doc.styles["Normal"]
estilo.font.name = FUENTE
estilo.font.size = Pt(8.5)
estilo.font.color.rgb = GREY
estilo.paragraph_format.space_after = Pt(0)


def parrafo(texto="", tam=8.5, negrita=False, color=GREY, espacio=0):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(espacio)
    p.paragraph_format.space_before = Pt(0)
    r = p.add_run(texto)
    r.font.size = Pt(tam)
    r.font.bold = negrita
    r.font.color.rgb = color
    r.font.name = FUENTE
    return p


def sombrear(celda, hex_color):
    tcPr = celda._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def celda_texto(celda, texto, tam=8.5, negrita=False, color=GREY):
    celda.text = ""
    p = celda.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    r = p.add_run(texto)
    r.font.size = Pt(tam)
    r.font.bold = negrita
    r.font.color.rgb = color
    r.font.name = FUENTE


def formato_tabla(tabla, anchos, margen=60):
    """Ancho fijo real: tblW, gridCol y tcW de cada celda."""
    tabla.autofit = False
    tblPr = tabla._tbl.tblPr
    total = sum(int(w.twips) for w in anchos)
    ancho_tabla = OxmlElement("w:tblW")
    ancho_tabla.set(qn("w:w"), str(total))
    ancho_tabla.set(qn("w:type"), "dxa")
    tblPr.append(ancho_tabla)
    for i, ancho in enumerate(anchos):
        tabla.columns[i].width = ancho
    for fila in tabla.rows:
        for i, ancho in enumerate(anchos):
            fila.cells[i].width = ancho
    mar = OxmlElement("w:tblCellMar")
    for lado, valor in (("top", 25), ("left", margen), ("bottom", 25), ("right", margen)):
        el = OxmlElement(f"w:{lado}")
        el.set(qn("w:w"), str(valor))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tblPr.append(mar)


# --- contenido ----------------------------------------------------------------
FILAS = [
    ("1", "Diapo 1 · portada", "«Buenas noches, profesor. Soy Nicolás Lucero. Voy a mostrar un sistema que estima el riesgo de abandono "
     "de un estudiante con una red neuronal, servido por una API y consumido desde la web. ¿Se ve bien mi pantalla?»"),
    ("2", "Diapo 2 · el problema", "El abandono no ocurre de golpe: es una acumulación de señales. La institución ya las registra, "
     "pero no las convierte en alerta. El sistema ordena a quién llamar primero; no reemplaza al tutor."),
    ("3", "Diapo 3 · el dataset", "Es un dataset público: 4.424 estudiantes reales de una universidad de Portugal, 36 variables y sin "
     "datos faltantes. Tres clases desbalanceadas: 32 %, 18 % y 50 %. Ese desbalance condiciona todo lo que viene."),
    ("4", "Diapo 4 · las variables", "Usé 13 de 36: trayectoria de los dos semestres, notas de ingreso, beca/deuda, edad y carrera. "
     "Afuera los indicadores macro: son iguales para todos, no discriminan."),
    ("5", "Diapo 5 · preparación", "Separo 80 % para entrenar (3.539) y 20 % para probar (885). El escalado y la codificación de la "
     "carrera se ajustan solo con el train, para no filtrar el test. Ese mismo objeto viaja al backend."),
    ("6", "Diapo 6 · la red", "Entran 29 valores: 12 números y 17 columnas que representan la carrera. Dos capas ocultas de 64 y 32 "
     "neuronas con ReLU, y una salida de 3 con softmax. ReLU deja pasar los positivos y anula los negativos; softmax reparte la "
     "probabilidad entre las tres clases y suma 1."),
    ("7", "Diapo 7 · entrenamiento", "Dejé 300 vueltas de entrenamiento y el corte automático paró en la 30. Azul entrena, naranja "
     "valida: bajan y se estabilizan juntas, así que no hay sobreajuste. La validación queda arriba porque Dropout está activo al entrenar."),
    ("8", "Diapo 8 · resultados", "75,59 % de exactitud y F1 macro 0,7147 sobre los 885 casos. Recall por clase: 0,68 en deserción, "
     "0,64 en curso, 0,85 en graduado."),
    ("9", "Diapo 9 · la matriz", "El error grande está en «en curso»: 23 se van a deserción y 34 a graduado. Es la clase del medio: en "
     "un sistema de alerta, ese error es preferible a no ver un abandono."),
    ("10", "Diapo 10 · comparación", "Contra un modelo de referencia (regresión logística): misma exactitud, y ese modelo detecta más "
     "abandonos (0,74 vs 0,68). La red gana en equilibrio: F1 macro y casi duplica «en curso»."),
    ("11", "Diapo 11 · los casos", "«Estos son los tres casos que voy a probar, con el resultado ya verificado, y un dato inválido para "
     "mostrar la validación.»"),
    ("—", "Navegador ya abierto", "Doble clic en iniciar.bat: «no reentreno: el modelo ya está entrenado y guardado; esto solo levanta "
     "el backend»."),
    ("—", "Navegador · botón riesgo alto", "Predecir → deserción 95,68 %. «Deudor, cuotas impagas, 1 de 6 aprobadas: contacto "
     "inmediato y tutoría.»"),
    ("—", "Navegador · botón riesgo medio", "Predecir → en curso 88,18 %. «Sin señales rojas, rendimiento mediocre y constante: "
     "seguimiento periódico.»"),
    ("—", "Navegador · botón favorable", "Predecir → graduado 98,34 %. «No alertar también es un resultado: no gastar tutorías donde "
     "no hacen falta.»"),
    ("—", "Navegador · edad 999", "Predecir → «edad: 999 está fuera del rango 17-70». «El sistema se protege antes de predecir.»"),
    ("12", "Diapo 12 · el sistema", "El formulario manda los datos, la API los valida, aplica la misma preparación del entrenamiento, "
     "pide la predicción y devuelve la etiqueta con las tres probabilidades."),
    ("13", "Diapo 13 · estructura", "«frontend, backend y modelo. El HTML y el CSS no los explico; lo que importa es el backend y el "
     "modelo.»"),
    ("14", "Diapo 14 · el modelo y su ruta", "El script está en 8 bloques: la red se arma en el 4, se entrena en el 5, se evalúa en el 6 "
     "y se exporta en el 8 con modelo.save(backend/modelo_ia.h5). El backend lee ese único archivo."),
    ("15", "Diapo 15 · límites", "Un solo país e institución; las etiquetas son la situación final; «en curso» es ambiguo. El modelo "
     "estima probabilidades: la decisión de intervenir es humana."),
    ("16", "Diapo 16 · conclusiones", "Tres ideas: se cumplió el ciclo completo; 75,59 % y F1 macro 0,71 con el aporte en el equilibrio "
     "entre clases; la prioridad por el F1 macro fue una decisión explícita."),
    ("17", "Diapo 17 · preguntas", "«Gracias, profesor. Quedo a disposición para las preguntas.»"),
]

parrafo("DEFENSA FINAL · DESARROLLO DE SISTEMAS DE IA — qué mostrás y qué decís", tam=9, negrita=True, color=TEAL, espacio=1)
parrafo("Sistema de riesgo académico con redes neuronales · Nicolás Lucero · 10/12/2026 · 15 min + 5 de preguntas",
        tam=8, espacio=4)

tabla = doc.add_table(rows=1, cols=3)
tabla.style = "Table Grid"
tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
anchos = [Cm(0.9), Cm(3.4), Cm(22.8)]

for i, texto in enumerate(["#", "Qué mostrás", "Qué decís (en criollo, sin leer)"]):
    celda = tabla.rows[0].cells[i]
    celda_texto(celda, texto, tam=8.2, negrita=True, color=BLANCO)
    sombrear(celda, "1F2A44")

for numero, mostras, decis in FILAS:
    fila = tabla.add_row()
    celda_texto(fila.cells[0], numero, tam=8.2, negrita=True, color=NAVY)
    celda_texto(fila.cells[1], mostras, tam=8.2)
    celda_texto(fila.cells[2], decis, tam=8.5)

formato_tabla(tabla, anchos)

# Word abre el archivo sin el cartel "Modo de compatibilidad"
ajustes = doc.settings.element
compat = ajustes.find(qn("w:compat"))
if compat is None:
    compat = OxmlElement("w:compat")
    ajustes.append(compat)
modo = None
for hijo in compat.findall(qn("w:compatSetting")):
    if hijo.get(qn("w:name")) == "compatibilityMode":
        modo = hijo
if modo is None:
    modo = OxmlElement("w:compatSetting")
    modo.set(qn("w:name"), "compatibilityMode")
    modo.set(qn("w:uri"), "http://schemas.microsoft.com/office/word")
    compat.append(modo)
modo.set(qn("w:val"), "15")

SALIDA.parent.mkdir(parents=True, exist_ok=True)
doc.save(SALIDA)
print("OK ->", SALIDA, "| filas:", len(FILAS))
