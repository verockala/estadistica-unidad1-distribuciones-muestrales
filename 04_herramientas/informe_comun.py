"""
Utilidades comunes para generar los informes (.docx) y exportarlos a PDF.

Uso interno: NO forma parte de los entregables. Cada informe_X.py lee las
tablas CSV que produce el código del proyecto, de modo que todos los números
del informe salen del código y no se escriben a mano.

Requisitos: python-docx; Microsoft Word (solo para exportar a PDF).
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

RAIZ = Path(__file__).resolve().parent.parent
FUENTE = "Calibri"
FUENTE_MATE = "Cambria Math"
AZUL_TITULO = RGBColor(0x0F, 0x4A, 0x96)
GRIS = RGBColor(0x59, 0x59, 0x59)
FONDO_ENCABEZADO = "DCE9F9"


# ---------------------------------------------------------------------------
# Documento y estilos
# ---------------------------------------------------------------------------
def _fuente_estilo(estilo, tam: float, negrita: bool = False, color: RGBColor | None = None) -> None:
    estilo.font.name = FUENTE
    estilo.font.size = Pt(tam)
    estilo.font.bold = negrita
    if color is not None:
        estilo.font.color.rgb = color
    rpr = estilo.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for atributo in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(atributo), FUENTE)


def crear_documento() -> Document:
    doc = Document()
    seccion = doc.sections[0]
    seccion.page_width, seccion.page_height = Cm(21.59), Cm(27.94)  # Carta
    for lado in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(seccion, lado, Cm(2.5))
    seccion.different_first_page_header_footer = True  # sin número en la portada

    normal = doc.styles["Normal"]
    _fuente_estilo(normal, 11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15

    for nombre, tam in (("Heading 1", 14), ("Heading 2", 12)):
        estilo = doc.styles[nombre]
        _fuente_estilo(estilo, tam, negrita=True, color=AZUL_TITULO)
        estilo.font.italic = False
        estilo.paragraph_format.space_before = Pt(12 if nombre == "Heading 1" else 8)
        estilo.paragraph_format.space_after = Pt(4)
        estilo.paragraph_format.keep_with_next = True

    for nombre in ("List Bullet", "List Number"):
        estilo = doc.styles[nombre]
        _fuente_estilo(estilo, 11)
        estilo.paragraph_format.space_after = Pt(2)

    _numero_de_pagina(seccion)
    return doc


def _numero_de_pagina(seccion) -> None:
    parrafo = seccion.footer.paragraphs[0]
    parrafo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = parrafo.add_run()
    for tipo, texto in (("begin", None), (None, "PAGE"), ("end", None)):
        if tipo:
            campo = OxmlElement("w:fldChar")
            campo.set(qn("w:fldCharType"), tipo)
            run._r.append(campo)
        else:
            instr = OxmlElement("w:instrText")
            instr.set(qn("xml:space"), "preserve")
            instr.text = texto
            run._r.append(instr)
    run.font.size = Pt(9)
    run.font.color.rgb = GRIS


# ---------------------------------------------------------------------------
# Bloques de contenido
# ---------------------------------------------------------------------------
_PATRON = re.compile(r"(\*\*.+?\*\*|\*.+?\*)")


def _agregar_texto(parrafo, texto: str, tam: float | None = None) -> None:
    """Admite **negrita** y *cursiva* dentro del texto."""
    for trozo in _PATRON.split(texto):
        if not trozo:
            continue
        if trozo.startswith("**") and trozo.endswith("**"):
            run = parrafo.add_run(trozo[2:-2])
            run.bold = True
        elif trozo.startswith("*") and trozo.endswith("*"):
            run = parrafo.add_run(trozo[1:-1])
            run.italic = True
        else:
            run = parrafo.add_run(trozo)
        if tam:
            run.font.size = Pt(tam)


def titulo(doc, texto: str, nivel: int = 1) -> None:
    doc.add_heading(texto, level=nivel)


def parrafo(doc, texto: str, justificado: bool = True):
    p = doc.add_paragraph()
    _agregar_texto(p, texto)
    if justificado:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return p


def vinetas(doc, items: list[str], numerada: bool = False) -> None:
    for item in items:
        p = doc.add_paragraph(style="List Number" if numerada else "List Bullet")
        _agregar_texto(p, item)


def ecuacion(doc, texto: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(texto)
    run.font.name = FUENTE_MATE
    run._r.get_or_add_rPr().get_or_add_rFonts().set(qn("w:hAnsi"), FUENTE_MATE)
    run.font.size = Pt(11)


def nota(doc, texto: str) -> None:
    p = doc.add_paragraph()
    _agregar_texto(p, texto, tam=9)
    for run in p.runs:
        run.font.color.rgb = GRIS
    p.paragraph_format.space_after = Pt(8)


def salto_de_pagina(doc) -> None:
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def _leyenda(doc, etiqueta: str, texto: str, antes: bool) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if not antes else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(4 if antes else 2)
    p.paragraph_format.space_after = Pt(2 if antes else 10)
    p.paragraph_format.keep_with_next = antes
    run = p.add_run(f"{etiqueta}. ")
    run.bold = True
    run.font.size = Pt(9.5)
    _agregar_texto(p, texto, tam=9.5)


def figura(doc, ruta: Path, etiqueta: str, leyenda: str, ancho_cm: float = 16.0) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0  # con 1.15 la imagen ocupa 15 % más de alto
    p.add_run().add_picture(str(ruta), width=Cm(ancho_cm))
    _leyenda(doc, etiqueta, leyenda, antes=False)


def _sombrear(celda, color_hex: str) -> None:
    tcpr = celda._tc.get_or_add_tcPr()
    sombra = OxmlElement("w:shd")
    sombra.set(qn("w:val"), "clear")
    sombra.set(qn("w:color"), "auto")
    sombra.set(qn("w:fill"), color_hex)
    tcpr.append(sombra)


def tabla(doc, encabezados: list[str], filas: list[list[str]], etiqueta: str, leyenda: str,
          anchos_cm: list[float] | None = None, tam: float = 9) -> None:
    """Tabla con leyenda arriba, encabezado sombreado y columnas numéricas alineadas a la derecha."""
    _leyenda(doc, etiqueta, leyenda, antes=True)
    t = doc.add_table(rows=1 + len(filas), cols=len(encabezados))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER

    def escribir(celda, texto: str, negrita: bool, alinear_derecha: bool) -> None:
        celda.text = ""
        p = celda.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if alinear_derecha else WD_ALIGN_PARAGRAPH.LEFT
        _agregar_texto(p, texto, tam=tam)
        for run in p.runs:
            run.bold = run.bold or negrita

    def es_numero(texto: str) -> bool:
        return bool(re.fullmatch(r"[−\-+]?[\d\s.,]+%?|[−\-+]?\d+(\.\d+)?\s*[×x]\s*10.*", texto.strip()))

    for j, encabezado in enumerate(encabezados):
        celda = t.rows[0].cells[j]
        escribir(celda, encabezado, True, False)
        _sombrear(celda, FONDO_ENCABEZADO)
    encabezado_repetido = OxmlElement("w:tblHeader")
    encabezado_repetido.set(qn("w:val"), "true")
    t.rows[0]._tr.get_or_add_trPr().append(encabezado_repetido)

    for i, fila in enumerate(filas, start=1):
        for j, valor in enumerate(fila):
            escribir(t.rows[i].cells[j], valor, False, es_numero(valor))

    if anchos_cm:
        for fila in t.rows:
            for j, ancho in enumerate(anchos_cm):
                fila.cells[j].width = Cm(ancho)

    # La tabla no se parte entre páginas: cada fila (menos la última) queda unida a la siguiente
    for fila in t.rows[:-1]:
        for celda in fila.cells:
            for p in celda.paragraphs:
                p.paragraph_format.keep_with_next = True
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


# ---------------------------------------------------------------------------
# Portada, referencias y anexo comunes
# ---------------------------------------------------------------------------
def portada(doc, titulo_proyecto: str, subtitulo: str) -> None:
    def linea(texto: str, tam: float, negrita: bool = False, espacio: float = 4, color=None) -> None:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(espacio)
        run = p.add_run(texto)
        run.font.size = Pt(tam)
        run.bold = negrita
        if color is not None:
            run.font.color.rgb = color

    linea("Universidad de Carabobo", 13, True)
    linea("Facultad Experimental de Ciencias y Tecnología (FaCyT)", 11)
    linea("Departamento de Matemática · Licenciatura en Computación", 11)
    linea("Estadística Inferencial (CA0701) · Unidad I", 11, espacio=110)
    linea(titulo_proyecto, 20, True, 8, AZUL_TITULO)
    linea(subtitulo, 13, espacio=120, color=GRIS)
    linea("Integrante(s): [Nombre y apellido] — C.I. [número]", 11)
    linea("[Nombre y apellido] — C.I. [número]", 11)
    linea("Profesor(a): [Nombre del profesor]", 11, espacio=60)
    linea("Valencia, diciembre de 2026", 11)
    salto_de_pagina(doc)


REFERENCIAS = [
    "Wackerly, D. D., Mendenhall, W. y Scheaffer, R. L. (2010). *Estadística matemática con aplicaciones* "
    "(7.ª ed.). Cengage Learning. Capítulo 7, pp. 346–386.",
    "Universidad de Carabobo, FaCyT. *CA0701 — Unidad I: Distribuciones muestrales y el teorema del límite "
    "central* (material de clase).",
    "Harris, C. R. et al. (2020). Array programming with NumPy. *Nature*, 585, 357–362.",
    "Virtanen, P. et al. (2020). SciPy 1.0: fundamental algorithms for scientific computing in Python. "
    "*Nature Methods*, 17, 261–272.",
    "Hunter, J. D. (2007). Matplotlib: a 2D graphics environment. *Computing in Science & Engineering*, "
    "9(3), 90–95.",
]


def referencias(doc) -> None:
    titulo(doc, "Referencias")
    # Página nueva sin párrafo vacío: un salto suelto al pie de página generaba una hoja en blanco
    doc.paragraphs[-1].paragraph_format.page_break_before = True
    for ref in REFERENCIAS:
        p = parrafo(doc, ref, justificado=False)
        p.paragraph_format.left_indent = Cm(0.75)
        p.paragraph_format.first_line_indent = Cm(-0.75)


def leer_metadatos(ruta: Path) -> dict[str, str]:
    datos = {}
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if ":" in linea:
            clave, valor = linea.split(":", 1)
            datos[clave.strip()] = valor.strip()
    return datos


def anexo_reproducibilidad(doc, script: str, metadatos: dict[str, str], salidas: list[str]) -> None:
    titulo(doc, "Anexo. Reproducibilidad y herramientas utilizadas")
    parrafo(doc, f"**Ejecución.** Desde la carpeta *codigo* del proyecto se ejecuta *python {script}*. "
                 "El programa regenera todas las tablas (CSV) y figuras (PNG) usadas en este informe.")
    vinetas(doc, [
        f"**Semilla:** {metadatos.get('Semilla', '—')}.",
        f"**Python** {metadatos.get('Python', '—')} · **NumPy** {metadatos.get('NumPy', '—')} · "
        f"**SciPy** {metadatos.get('SciPy', '—')} · **pandas** {metadatos.get('pandas', '—')} · "
        f"**Matplotlib** {metadatos.get('Matplotlib', '—')}.",
        "**Salidas:** " + "; ".join(salidas) + ".",
    ])
    parrafo(doc, "**Uso de herramientas.** La simulación se programó en Python: NumPy generó las muestras "
                 "aleatorias, SciPy aportó las distribuciones exactas (normal, gamma, ji cuadrada, t, F, "
                 "binomial), pandas organizó las tablas y Matplotlib produjo los gráficos. Se utilizó el "
                 "asistente de inteligencia artificial Claude Code (Anthropic) como apoyo para organizar la "
                 "consigna, programar y revisar el código y redactar el informe. Los modelos, los resultados "
                 "y su interpretación fueron verificados por el/los autor(es), que se hacen responsables de "
                 "su contenido.")


# ---------------------------------------------------------------------------
# Formato de números
# ---------------------------------------------------------------------------
def f(valor: float, decimales: int = 4) -> str:
    """Número con punto decimal y signo menos tipográfico."""
    texto = f"{valor:.{decimales}f}"
    return texto.replace("-", "−")


def entero(valor: int) -> str:
    return f"{int(valor):,}".replace(",", " ")  # espacio duro: "1 000" no se parte


# ---------------------------------------------------------------------------
# Guardado y exportación a PDF (Microsoft Word vía COM)
# ---------------------------------------------------------------------------
def guardar_y_exportar(doc, ruta_docx: Path) -> Path:
    ruta_docx.parent.mkdir(parents=True, exist_ok=True)
    doc.save(ruta_docx)
    ruta_pdf = ruta_docx.with_suffix(".pdf")
    script = (
        "$ErrorActionPreference = 'Stop'; "
        "$w = New-Object -ComObject Word.Application; $w.Visible = $false; "
        f"try {{ $d = $w.Documents.Open('{ruta_docx}', $false, $true); "
        f"$d.ExportAsFixedFormat('{ruta_pdf}', 17); $d.Close($false) }} "
        "finally { $w.Quit() }"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", script], check=True)
    return ruta_pdf


def contar_paginas_pdf(ruta_pdf: Path) -> int:
    datos = ruta_pdf.read_bytes()
    return len(re.findall(rb"/Type\s*/Page[^s]", datos))
