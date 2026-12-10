"""Genera informe_final.pdf a partir de informe_final.md (ReportLab).

Uso:
    py -3.12 scripts/generar_informe_pdf.py

Soporta titulos, vinetas, tablas Markdown y referencias de imagen
`![texto](ruta.png)` relativas a la carpeta del proyecto.
"""

from __future__ import annotations

import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

BASE = Path(__file__).resolve().parent.parent
MD = BASE / "informe_final.md"
PDF = BASE / "informe_final.pdf"


def inline(texto: str) -> str:
    """Convierte marcas Markdown basicas a etiquetas que entiende ReportLab."""
    texto = texto.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    texto = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", texto)
    texto = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<i>\1</i>", texto)
    texto = re.sub(r"`(.+?)`", r'<font face="Courier">\1</font>', texto)
    texto = re.sub(r"\[(.+?)\]\((.+?)\)", r'<link href="\2">\1</link>', texto)
    return texto


def _es_separador(celdas: list[str]) -> bool:
    return bool(celdas) and all(re.fullmatch(r":?-{3,}:?", c) for c in celdas)


def _tabla(filas: list[list[str]], ancho: float, estilos) -> Table | None:
    if not filas:
        return None
    ncols = max(len(f) for f in filas)
    datos = []
    for idx, fila in enumerate(filas):
        fila = fila + [""] * (ncols - len(fila))
        celdas = []
        for celda in fila:
            estilo = estilos["th"] if idx == 0 else estilos["td"]
            celdas.append(Paragraph(inline(celda), estilo))
        datos.append(celdas)
    tabla = Table(datos, colWidths=[ancho / ncols] * ncols, repeatRows=1)
    tabla.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9aa7b4")),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8eef5")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    return tabla


def main() -> None:
    lineas = MD.read_text(encoding="utf-8").splitlines()

    hoja = getSampleStyleSheet()
    cuerpo = ParagraphStyle(
        "Cuerpo", parent=hoja["BodyText"], fontName="Helvetica", fontSize=10,
        leading=12.5, spaceAfter=4, alignment=TA_LEFT,
    )
    titulo = ParagraphStyle(
        "Titulo1", parent=hoja["Title"], fontName="Helvetica-Bold", fontSize=17,
        leading=20, spaceAfter=10,
    )
    h2 = ParagraphStyle(
        "H2", parent=hoja["Heading2"], fontName="Helvetica-Bold", fontSize=13,
        leading=15, spaceBefore=9, spaceAfter=4, textColor=colors.HexColor("#1f3a5f"),
    )
    h3 = ParagraphStyle(
        "H3", parent=hoja["Heading3"], fontName="Helvetica-Bold", fontSize=11,
        leading=13, spaceBefore=6, spaceAfter=3,
    )
    vineta = ParagraphStyle(
        "Vineta", parent=cuerpo, leftIndent=14, bulletIndent=4, spaceAfter=3,
    )
    epigrafe = ParagraphStyle(
        "Epigrafe", parent=cuerpo, fontName="Helvetica-Oblique", fontSize=8.5,
        leading=10, textColor=colors.HexColor("#5b6b7c"), spaceAfter=6,
    )
    estilos_tabla = {
        "th": ParagraphStyle("TH", parent=cuerpo, fontName="Helvetica-Bold",
                             fontSize=8.5, leading=10, spaceAfter=0),
        "td": ParagraphStyle("TD", parent=cuerpo, fontName="Helvetica",
                             fontSize=8.5, leading=10, spaceAfter=0),
    }

    doc = SimpleDocTemplate(
        str(PDF), pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm, topMargin=1.8 * cm, bottomMargin=1.8 * cm,
        title="Proyecto Final - Sistema Web Inteligente de Riesgo Academico",
        author="Nicolas Lucero",
    )
    historia: list = []
    tabla_filas: list[list[str]] = []

    # --- Caratula -------------------------------------------------------------
    institucion = ParagraphStyle(
        "Institucion", parent=cuerpo, fontName="Helvetica-Bold", fontSize=13,
        leading=16, alignment=1, spaceAfter=2,
    )
    carrera = ParagraphStyle(
        "Carrera", parent=cuerpo, fontName="Helvetica", fontSize=10.5,
        leading=13, alignment=1, textColor=colors.HexColor("#5b6b7c"),
    )
    titulo_tapa = ParagraphStyle(
        "TituloTapa", parent=titulo, fontSize=21, leading=26, alignment=1,
        spaceBefore=18, spaceAfter=6,
    )
    subtitulo_tapa = ParagraphStyle(
        "SubtituloTapa", parent=cuerpo, fontName="Helvetica-Oblique", fontSize=12,
        leading=15, alignment=1, textColor=colors.HexColor("#1f3a5f"),
    )
    dato_tapa = ParagraphStyle(
        "DatoTapa", parent=cuerpo, fontSize=10, leading=14,
    )

    historia.append(Spacer(1, 5.2 * cm))
    historia.append(Paragraph("INSTITUTO NUEVOS AIRES", institucion))
    historia.append(Paragraph(
        "Tecnicatura Superior en Ciencia de Datos e Inteligencia Artificial", carrera))
    historia.append(Spacer(1, 0.5 * cm))
    historia.append(Table([[""]], colWidths=[6 * cm], rowHeights=[2],
                          style=TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.8,
                                             colors.HexColor("#1f3a5f"))])))
    historia.append(Paragraph(
        "Sistema Web Inteligente para la Predicción<br/>de Riesgo Académico con Redes Neuronales",
        titulo_tapa))
    historia.append(Paragraph(
        "Proyecto Final — Desarrollo de Sistemas de Inteligencia Artificial",
        subtitulo_tapa))
    historia.append(Spacer(1, 2.2 * cm))
    datos_tapa = [
        ["Docente", "MSc. Ángel Daniel Fuentes S."],
        ["Autor", "Nicolás Lucero"],
        ["Modalidad", "Individual"],
        ["Fecha de entrega", "26 de noviembre de 2026"],
        ["Stack", "Python 3.12 · TensorFlow/Keras 2.21 · Flask · HTML/CSS/JS"],
        ["Dataset", "Predict students' dropout and academic success (UCI 697)"],
    ]
    tabla_tapa = Table(
        [[Paragraph(inline(fila[0]),ParagraphStyle("k",parent=cuerpo,fontName="Helvetica-Bold",fontSize=9.5,leading=13)),
          Paragraph(inline(fila[1]),ParagraphStyle("v",parent=cuerpo,fontSize=9.5,leading=13))]
         for fila in datos_tapa],
        colWidths=[4.2 * cm, doc.width - 4.2 * cm],
    )
    tabla_tapa.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
    ]))
    historia.append(tabla_tapa)
    historia.append(PageBreak())

    def volcar_tabla() -> None:
        nonlocal tabla_filas
        if not tabla_filas:
            return
        filas = []
        for fila in tabla_filas:
            celdas = [c.strip() for c in fila.strip().strip("|").split("|")]
            if _es_separador(celdas):
                continue
            filas.append(celdas)
        t = _tabla(filas, doc.width, estilos_tabla)
        if t is not None:
            historia.append(KeepTogether([Spacer(1, 3), t, Spacer(1, 5)]))
        tabla_filas = []

    for linea in lineas:
        s = linea.strip()

        if s.startswith("|"):
            tabla_filas.append(s)
            continue
        volcar_tabla()

        if not s:
            historia.append(Spacer(1, 3))
            continue

        # Imagen: ![texto](ruta)
        imagen = re.fullmatch(r"!\[(.*?)\]\((.+?)\)", s)
        if imagen:
            ruta = (BASE / imagen.group(2)).resolve()
            if ruta.exists():
                figura = Image(str(ruta))
                ancho = min(doc.width, 14 * cm)
                alto = figura.imageHeight * (ancho / figura.imageWidth)
                alto_max = 9 * cm
                if alto > alto_max:  # respetar la proporcion pero no desbordar la pagina
                    alto = alto_max
                    ancho = figura.imageWidth * (alto / figura.imageHeight)
                figura.drawWidth = ancho
                figura.drawHeight = alto
                historia.append(KeepTogether([
                    Spacer(1, 4),
                    figura,
                    Paragraph(inline(imagen.group(1)), epigrafe),
                ]))
            continue

        if s.startswith("# "):
            historia.append(Paragraph(inline(s[2:]), titulo))
        elif s.startswith("## "):
            historia.append(Paragraph(inline(s[3:]), h2))
        elif s.startswith("### "):
            historia.append(Paragraph(inline(s[4:]), h3))
        elif s.startswith("- "):
            historia.append(Paragraph(inline(s[2:]), vineta, bulletText="•"))
        elif s == "---":
            historia.append(Spacer(1, 5))
        else:
            historia.append(Paragraph(inline(s), cuerpo))
    volcar_tabla()

    def pie(canvas, documento) -> None:
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)
        canvas.drawString(1.8 * cm, 0.9 * cm,
                          "Proyecto Final — Desarrollo de Sistemas de IA — Nicolás Lucero")
        canvas.drawRightString(A4[0] - 1.8 * cm, 0.9 * cm, f"Página {documento.page}")
        canvas.restoreState()

    doc.build(historia, onFirstPage=pie, onLaterPages=pie)
    print(f"PDF generado: {PDF}")


if __name__ == "__main__":
    main()
