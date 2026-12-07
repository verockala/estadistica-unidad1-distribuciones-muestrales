"""
Genera la presentación de la defensa del Proyecto A (.pptx) y la exporta a PDF con PowerPoint.

Todos los números se leen de las tablas CSV del Proyecto A. Si existen las figuras de los
Proyectos B y C, se agregan diapositivas de respaldo para responder preguntas.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt
from scipy import stats

RAIZ = Path(__file__).resolve().parent.parent
DIR_A = RAIZ / "02_entregables" / "proyecto_A_media_TLC"
DIR_B = RAIZ / "02_entregables" / "proyecto_B_chi2_t_F"
DIR_C = RAIZ / "02_entregables" / "proyecto_C_binomial_tamano"
DIR_DEFENSA = RAIZ / "03_defensa"
DIR_RECURSOS = DIR_DEFENSA / "recursos"
SALIDA = DIR_DEFENSA / "Presentacion_Defensa_Proyecto_A.pptx"

# Paleta (coherente con los gráficos del proyecto)
NAVY = RGBColor(0x0B, 0x25, 0x45)
TINTA = RGBColor(0x19, 0x19, 0x19)
TINTA_2 = RGBColor(0x59, 0x59, 0x59)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)
AZUL = RGBColor(0x25, 0x7D, 0xE0)
NARANJA = RGBColor(0xC8, 0x4E, 0x12)        # naranja oscurecido para texto (contraste AA)
NARANJA_FONDO = RGBColor(0xFD, 0xEB, 0xE1)
AQUA = RGBColor(0x00, 0x7A, 0x63)           # aqua oscurecido para texto
AQUA_FONDO = RGBColor(0xE0, 0xF5, 0xF0)
AZUL_FONDO = RGBColor(0xE8, 0xF1, 0xFC)
GRIS_FONDO = RGBColor(0xF2, 0xF4, 0xF7)
HIELO = RGBColor(0xC9, 0xDB, 0xF2)

TITULOS, CUERPO, MATE = "Cambria", "Calibri", "Cambria Math"
ANCHO, ALTO = 13.333, 7.5
TOTAL_PRINCIPALES = 11


# ---------------------------------------------------------------------------
# Ayudantes de dibujo
# ---------------------------------------------------------------------------
def texto(slide, x, y, w, h, parrafos, tam=16, color=TINTA, fuente=CUERPO, negrita=False,
          alinear=PP_ALIGN.LEFT, ancla=MSO_ANCHOR.TOP, espacio_despues=6, nombre=None):
    """parrafos: str | list[str | list[tuple[str, dict]]]. Cada tupla: (texto, opciones del run)."""
    caja = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if nombre:
        caja.name = nombre
    marco = caja.text_frame
    marco.word_wrap = True
    marco.vertical_anchor = ancla
    for lado in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(marco, lado, 0)
    if isinstance(parrafos, str):
        parrafos = [parrafos]
    for i, par in enumerate(parrafos):
        p = marco.paragraphs[0] if i == 0 else marco.add_paragraph()
        p.alignment = alinear
        p.space_after = Pt(espacio_despues)
        trozos = [(par, {})] if isinstance(par, str) else par
        for contenido, opciones in trozos:
            run = p.add_run()
            run.text = contenido
            run.font.name = opciones.get("fuente", fuente)
            run.font.size = Pt(opciones.get("tam", tam))
            run.font.bold = opciones.get("negrita", negrita)
            run.font.italic = opciones.get("cursiva", False)
            run.font.color.rgb = opciones.get("color", color)
    return caja


def caja(slide, x, y, w, h, relleno, radio=0.06, nombre=None):
    forma = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    forma.adjustments[0] = radio
    forma.fill.solid()
    forma.fill.fore_color.rgb = relleno
    forma.line.fill.background()
    forma.shadow.inherit = False
    if nombre:
        forma.name = nombre
    return forma


def circulo(slide, x, y, d, etiqueta, relleno=NAVY, color=BLANCO, tam=16):
    forma = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    forma.fill.solid()
    forma.fill.fore_color.rgb = relleno
    forma.line.fill.background()
    forma.shadow.inherit = False
    marco = forma.text_frame
    for lado in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(marco, lado, 0)
    marco.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = marco.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = etiqueta
    run.font.name, run.font.size, run.font.bold = CUERPO, Pt(tam), True
    run.font.color.rgb = color
    return forma


def flecha(slide, x, y, w=0.45, h=0.36):
    forma = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    forma.fill.solid()
    forma.fill.fore_color.rgb = HIELO
    forma.line.fill.background()
    forma.shadow.inherit = False


def imagen(slide, ruta: Path, x, y, w=None, h=None):
    kwargs = {}
    if w is not None:
        kwargs["width"] = Inches(w)
    if h is not None:
        kwargs["height"] = Inches(h)
    return slide.shapes.add_picture(str(ruta), Inches(x), Inches(y), **kwargs)


def fondo(slide, color):
    relleno = slide.background.fill
    relleno.solid()
    relleno.fore_color.rgb = color


def encabezado(slide, kicker: str, titulo: str, subtitulo: str | None = None, oscuro=False):
    texto(slide, 0.6, 0.38, 12.1, 0.3, kicker.upper(), tam=12, negrita=True,
          color=HIELO if oscuro else NARANJA, nombre="Kicker")
    texto(slide, 0.6, 0.66, 12.1, 0.75, titulo, tam=34, negrita=True, fuente=TITULOS,
          color=BLANCO if oscuro else NAVY, nombre="Titulo")
    if subtitulo:
        texto(slide, 0.6, 1.42, 12.1, 0.45, subtitulo, tam=17, color=HIELO if oscuro else TINTA_2,
              nombre="Subtitulo")


def pie(slide, numero: int, oscuro=False, respaldo=False):
    color = HIELO if oscuro else TINTA_2
    texto(slide, 0.6, 7.02, 8, 0.3, "CA0701 · Unidad I · Proyecto A — Media muestral y TLC", tam=10, color=color)
    etiqueta = "Respaldo" if respaldo else f"{numero} / {TOTAL_PRINCIPALES}"
    texto(slide, 10.7, 7.02, 2.03, 0.3, etiqueta, tam=10, color=color, alinear=PP_ALIGN.RIGHT)


def notas(slide, contenido: str):
    slide.notes_slide.notes_text_frame.text = contenido


def chip(slide, x, y, etiqueta, relleno=GRIS_FONDO, color=TINTA, w=None):
    ancho = w or (0.25 + 0.095 * len(etiqueta))
    caja(slide, x, y, ancho, 0.42, relleno, radio=0.5)
    texto(slide, x, y, ancho, 0.42, etiqueta, tam=13, color=color, alinear=PP_ALIGN.CENTER,
          ancla=MSO_ANCHOR.MIDDLE, espacio_despues=0)
    return ancho


def dato(slide, x, y, w, valor, etiqueta, color_valor=NARANJA, relleno=NARANJA_FONDO, tam_valor=44, h=1.55):
    caja(slide, x, y, w, h, relleno)
    texto(slide, x + 0.25, y + 0.14, w - 0.5, 0.8, valor, tam=tam_valor, negrita=True, fuente=TITULOS,
          color=color_valor, espacio_despues=0)
    texto(slide, x + 0.25, y + h - 0.62, w - 0.5, 0.55, etiqueta, tam=13, color=TINTA, espacio_despues=0)


# ---------------------------------------------------------------------------
# Recurso: densidades de las dos poblaciones (diapositiva 2)
# ---------------------------------------------------------------------------
def figura_poblaciones() -> Path:
    DIR_RECURSOS.mkdir(parents=True, exist_ok=True)
    ruta = DIR_RECURSOS / "fig_poblaciones.png"
    plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#c2c2c2", "xtick.color": "#666666", "ytick.color": "#666666"})
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    y = np.linspace(-40, 450, 800)
    ax.plot(y, stats.norm.pdf(y, 100, 20), color="#257de0", linewidth=2.5, label="Normal N(100, 20²)")
    ax.plot(y, stats.expon.pdf(y, scale=100), color="#f47230", linewidth=2.5, label="Exponencial (media 100)")
    ax.axvline(100, color="#666666", linestyle=":", linewidth=1)
    ax.text(96, 0.0207, "μ = 100 ms", color="#444444", fontsize=10, ha="right")
    ax.set_xlabel("Latencia (ms)")
    ax.set_ylabel("Densidad")
    ax.grid(color="#e7e7e7", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="upper right")
    fig.tight_layout()
    fig.savefig(ruta, dpi=200)
    plt.close(fig)
    return ruta


# ---------------------------------------------------------------------------
# Diapositivas
# ---------------------------------------------------------------------------
def construir() -> Path:
    a1 = pd.read_csv(DIR_A / "tablas" / "tabla_A1_centro_dispersion.csv")
    a2 = pd.read_csv(DIR_A / "tablas" / "tabla_A2_colas.csv")
    a3 = pd.read_csv(DIR_A / "tablas" / "tabla_A3_forma.csv")
    a4 = pd.read_csv(DIR_A / "tablas" / "tabla_A4_efecto_B.csv")
    exp = a2[a2["Poblacion"] == "Exponencial"].set_index("n")
    p_normal = float(a2["P_normal_1_menos_Phi2"].iloc[0])
    razon = {n: exp.loc[n, "P_exacta"] / p_normal for n in exp.index}
    err_max = a1["Error_relativo_EE_pct"].abs().max()
    z_max = a2["z_MC_sim_vs_exacta"].abs().max()
    asim = a3[a3["Poblacion"] == "Exponencial"]["Asimetria_teorica"].tolist()
    p_exacta_25 = float(a4["P_exacta"].iloc[0])
    ee_mc_1k, ee_mc_100k = a4["EE_MC"].iloc[0], a4["EE_MC"].iloc[-1]

    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(ANCHO), Inches(ALTO)
    prs.core_properties.title = "Defensa Proyecto A — Media muestral y TLC"
    blanco = prs.slide_layouts[6]

    # 1. Portada ------------------------------------------------------------
    s = prs.slides.add_slide(blanco)
    fondo(s, NAVY)
    texto(s, 0.9, 1.25, 11.5, 0.4, "PROYECTO A · LABORATORIO DE CONFIABILIDAD DE UN SERVICIO", tam=14,
          negrita=True, color=HIELO)
    texto(s, 0.9, 1.8, 11.5, 2.0, "La media muestral y el Teorema del Límite Central", tam=48, negrita=True,
          fuente=TITULOS, color=BLANCO)
    texto(s, 0.9, 3.95, 11.5, 0.5, "¿Qué tan precisos y confiables son los estadísticos que resumen "
          "el rendimiento de un servicio computacional?", tam=19, color=HIELO, fuente=CUERPO)
    texto(s, 0.9, 5.45, 11.5, 1.2, [
        [("[Nombre y apellido]", {"negrita": True, "color": BLANCO, "tam": 18})],
        "Estadística Inferencial (CA0701) · Unidad I · Universidad de Carabobo, FaCyT · Diciembre de 2026",
    ], tam=14, color=HIELO)
    notas(s, "Buenos días. Voy a presentar el Proyecto A del laboratorio de confiabilidad. La pregunta guía "
             "es: ¿qué tan precisos y confiables son los estadísticos que resumen el rendimiento de un servicio? "
             "En este proyecto la respondo para la media de las latencias: cuánto varía, qué forma tiene y "
             "cuándo se puede confiar en la aproximación normal del TLC. (40 s)")

    # 2. La pregunta y las poblaciones ----------------------------------------
    s = prs.slides.add_slide(blanco)
    encabezado(s, "La pregunta", "¿Qué tan confiable es el promedio?",
               "Dos poblaciones de latencias con la misma media (100 ms) y distinta forma")
    texto(s, 0.6, 2.25, 5.3, 2.4, [
        "Si promediamos n mediciones del tiempo de respuesta:",
        [("1.  ", {"negrita": True, "color": NARANJA}), ("¿Cuánto varía el promedio?", {})],
        [("2.  ", {"negrita": True, "color": NARANJA}), ("¿Qué forma tiene su distribución?", {})],
        [("3.  ", {"negrita": True, "color": NARANJA}), ("¿Cuándo confiar en la aproximación normal?", {})],
    ], tam=18, espacio_despues=12)
    caja(s, 0.6, 4.85, 2.55, 1.85, AZUL_FONDO)
    texto(s, 0.8, 5.0, 2.2, 1.6, [
        [("Normal", {"negrita": True, "tam": 17, "color": NAVY})],
        "N(100, 20²)", "σ = 20 ms · simétrica",
    ], tam=14, espacio_despues=4)
    caja(s, 3.35, 4.85, 2.55, 1.85, NARANJA_FONDO)
    texto(s, 3.55, 5.0, 2.2, 1.6, [
        [("Exponencial", {"negrita": True, "tam": 17, "color": NAVY})],
        "media 100 ms", "σ = 100 ms · asimetría 2",
    ], tam=14, espacio_despues=4)
    imagen(s, figura_poblaciones(), 6.35, 2.2, w=6.4)
    texto(s, 6.35, 5.95, 6.4, 0.7, "Datos sintéticos: los parámetros verdaderos son conocidos, así que cada "
          "resultado se puede comparar con la teoría.", tam=13, color=TINTA_2)
    pie(s, 2)
    notas(s, "Simulé dos poblaciones de latencias con la misma media, 100 ms. Una es normal con σ = 20, simétrica. "
             "La otra es exponencial con media 100: en la exponencial σ es igual a la media, o sea 100, y tiene "
             "asimetría positiva, como los tiempos de espera reales. Los datos son sintéticos, así que los "
             "parámetros verdaderos son conocidos y puedo comparar contra la teoría.")

    # 3. Teoría -------------------------------------------------------------
    s = prs.slides.add_slide(blanco)
    encabezado(s, "Modelo", "Lo que dice la teoría",
               "Estadísticos: la media muestral Ȳ y su versión estandarizada Uₙ = (Ȳ − μ) / (σ/√n)")
    tarjetas = [
        (AZUL_FONDO, "Cualquier población iid", ["E(Ȳ) = μ", "EE(Ȳ) = σ/√n"], "No requiere normalidad"),
        (AQUA_FONDO, "Población normal · Teorema 7.1", ["Ȳ ~ N(μ, σ²/n)", "Uₙ ~ N(0, 1)"],
         "EXACTA para todo n"),
        (NARANJA_FONDO, "Otra población · TLC (Teo. 7.4)", ["Uₙ → N(0, 1)", "si 0 < σ² < ∞"],
         "APROXIMADA, para n grande"),
    ]
    for i, (relleno, cabeza, formulas, pie_tarjeta) in enumerate(tarjetas):
        x = 0.6 + i * 4.1
        caja(s, x, 2.2, 3.85, 3.1, relleno)
        texto(s, x + 0.3, 2.4, 3.3, 0.5, cabeza, tam=17, negrita=True, color=NAVY)
        texto(s, x + 0.3, 3.05, 3.3, 1.3, [[(f, {"fuente": MATE})] for f in formulas], tam=22,
              espacio_despues=6)
        texto(s, x + 0.3, 4.6, 3.3, 0.5, pie_tarjeta, tam=15, negrita=True,
              color=[AZUL, AQUA, NARANJA][i])
    texto(s, 0.6, 5.75, 1.6, 0.42, "Supuestos:", tam=16, negrita=True, color=NAVY, ancla=MSO_ANCHOR.MIDDLE)
    x = 2.0
    for etiqueta in ("Independencia (iid)", "Varianza finita", "Normalidad: solo en el Teorema 7.1"):
        x += chip(s, x, 5.75, etiqueta) + 0.2
    texto(s, 0.6, 6.4, 12.1, 0.45, "La normal admite latencias negativas con probabilidad Φ(−5) ≈ 3 × 10⁻⁷: "
          "no se recortan, porque cambiaría la ley.", tam=13, color=TINTA_2)
    pie(s, 3)
    notas(s, "Uso tres resultados. Para cualquier población iid, E(Ȳ) = μ y Var(Ȳ) = σ²/n: eso no requiere "
             "normalidad. Si la población es normal, Ȳ es normal exactamente (Teorema 7.1). Si no lo es, el TLC "
             "dice que Uₙ tiende a una N(0,1), pero es una aproximación. Supuestos: observaciones independientes "
             "e idénticamente distribuidas y varianza finita; sin varianza finita el TLC no aplica. La normal "
             "admite negativos con probabilidad despreciable y la consigna pide no recortarlos.")

    # 4. Método -------------------------------------------------------------
    s = prs.slides.add_slide(blanco)
    encabezado(s, "Método", "Experimento Monte Carlo",
               "Para cada población y cada n ∈ {5, 25, 100}")
    pasos = [
        ("Generar", "B = 20 000 muestras iid de tamaño n"),
        ("Calcular", "Ȳ y Uₙ en cada muestra"),
        ("Comparar", "con σ/√n, la normal y la Gamma exacta"),
        ("Medir", "el error de la simulación (EE_MC, z_MC)"),
    ]
    for i, (verbo, detalle) in enumerate(pasos):
        x = 0.6 + i * 3.18
        caja(s, x, 2.2, 2.7, 2.0, GRIS_FONDO)
        circulo(s, x + 0.25, 2.4, 0.55, str(i + 1))
        texto(s, x + 0.95, 2.47, 1.65, 0.45, verbo, tam=19, negrita=True, color=NAVY)
        texto(s, x + 0.25, 3.15, 2.25, 0.95, detalle, tam=15)
        if i < 3:
            flecha(s, x + 2.74, 3.02)
    caja(s, 0.6, 4.55, 7.3, 2.15, AZUL_FONDO)
    texto(s, 0.85, 4.7, 6.9, 2.0, [
        [("Error Monte Carlo de una probabilidad simulada r̂", {"negrita": True, "color": NAVY})],
        [("EE_MC = √( r̂ (1 − r̂) / B )", {"fuente": MATE, "tam": 20})],
        [("z_MC = (r̂ − P_exacta) / EE_MC", {"fuente": MATE, "tam": 20})],
        [("Si |z_MC| ≤ 2, la diferencia es azar de la simulación.", {"color": TINTA_2})],
    ], tam=15, espacio_despues=6)
    texto(s, 8.25, 4.6, 4.5, 0.4, "Herramientas", tam=16, negrita=True, color=NAVY)
    y = 5.1
    for fila in (("Python 3.12", "NumPy"), ("SciPy", "Matplotlib", "pandas"), ("Semilla 701",)):
        x = 8.25
        for etiqueta in fila:
            x += chip(s, x, y, etiqueta, relleno=AQUA_FONDO if etiqueta.startswith("Semilla") else GRIS_FONDO) + 0.15
        y += 0.55
    pie(s, 4)
    notas(s, "Para cada población y cada n generé B = 20 000 muestras, el doble del mínimo pedido. En cada muestra "
             "calculo Ȳ y Uₙ y comparo el EE teórico σ/√n con el empírico, la desviación estándar de las 20 000 "
             "medias. Toda probabilidad simulada tiene un error por la simulación misma, el error Monte Carlo. "
             "Para saber si la simulación concuerda con la teoría calculo z_MC; si |z_MC| ≤ 2 la diferencia es "
             "azar. Todo en Python con NumPy y SciPy, con semilla fija 701: se reproduce exactamente.")

    # 5. Resultado 1: EE ------------------------------------------------------
    s = prs.slides.add_slide(blanco)
    encabezado(s, "Resultado 1", "El error estándar es σ/√n",
               "Se cumple en las dos poblaciones: no hace falta normalidad")
    dato(s, 0.6, 2.2, 3.6, f"< {err_max:.1f} %", "diferencia EE empírico vs. teórico",
         color_valor=AQUA, relleno=AQUA_FONDO, h=1.45, tam_valor=40)
    dato(s, 0.6, 3.8, 3.6, "4 → 2 ms", "normal: n de 25 a 100", color_valor=NAVY, relleno=AZUL_FONDO,
         h=1.45, tam_valor=40)
    dato(s, 0.6, 5.4, 3.6, "20 → 10 ms", "exponencial: n de 25 a 100", color_valor=NAVY, relleno=AZUL_FONDO,
         h=1.45, tam_valor=40)
    filas = [["Población", "n", "EE teórico", "EE empírico"]] + [
        [r["Poblacion"], str(int(r["n"])), f"{r['EE_teorico']:.3f}", f"{r['EE_empirico']:.3f}"]
        for _, r in a1.iterrows()]
    tabla = s.shapes.add_table(len(filas), 4, Inches(4.75), Inches(2.2), Inches(7.95), Inches(3.6)).table
    for j, ancho in enumerate((2.6, 1.2, 2.05, 2.1)):
        tabla.columns[j].width = Inches(ancho)
    for i, fila in enumerate(filas):
        for j, valor in enumerate(fila):
            celda = tabla.cell(i, j)
            celda.fill.solid()
            celda.fill.fore_color.rgb = NAVY if i == 0 else (GRIS_FONDO if i % 2 == 0 else BLANCO)
            celda.margin_left = celda.margin_right = Inches(0.12)
            p = celda.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.RIGHT
            run = p.add_run()
            run.text = valor
            run.font.name, run.font.size = CUERPO, Pt(16)
            run.font.bold = i == 0
            run.font.color.rgb = BLANCO if i == 0 else TINTA
    caja(s, 4.75, 6.05, 7.95, 0.75, NARANJA_FONDO)
    texto(s, 5.0, 6.05, 7.5, 0.75, [[("Para reducir el error a la mitad hay que ", {}),
                                     ("cuadruplicar", {"negrita": True, "color": NARANJA}),
                                     (" las mediciones.", {})]], tam=18, ancla=MSO_ANCHOR.MIDDLE,
          espacio_despues=0)
    pie(s, 5)
    notas(s, f"En los seis escenarios el EE empírico difiere del teórico en menos de {err_max:.1f} %, y vale para "
             "las dos poblaciones: no hace falta normalidad para que EE = σ/√n. Al pasar de n = 25 a 100 el EE baja "
             "a la mitad: de 4 a 2 ms en la normal y de 20 a 10 en la exponencial. Para reducir el error a la "
             "mitad hay que cuadruplicar las mediciones. Supuesto: independencia; si las latencias estuvieran "
             "correlacionadas, Var(Ȳ) ya no sería σ²/n.")

    # 6. Resultado 2: forma de Ȳ ----------------------------------------------
    s = prs.slides.add_slide(blanco)
    encabezado(s, "Resultado 2", "La forma de Ȳ: exacta o aproximada",
               "Histogramas de las 20 000 medias con la normal N(μ, σ²/n) superpuesta")
    imagen(s, DIR_A / "figuras" / "figura_A1_medias.png", 0.6, 2.0, w=8.6)
    caja(s, 9.55, 2.1, 3.2, 2.05, AQUA_FONDO)
    texto(s, 9.8, 2.25, 2.75, 1.85, [
        [("Normal", {"negrita": True, "color": NAVY, "tam": 17})],
        "Coincide desde n = 5: la normalidad de Ȳ es exacta (Teorema 7.1).",
    ], tam=15)
    caja(s, 9.55, 4.35, 3.2, 2.45, NARANJA_FONDO)
    texto(s, 9.8, 4.5, 2.75, 2.2, [
        [("Exponencial", {"negrita": True, "color": NAVY, "tam": 17})],
        "Asimetría de Ȳ = 2/√n:",
        [(f"{asim[0]:.2f} → {asim[1]:.2f} → {asim[2]:.2f}", {"negrita": True, "color": NARANJA, "tam": 22})],
        "Se acerca a la normal, pero nunca llega.",
    ], tam=15)
    pie(s, 6)
    notas(s, "En la normal la campana teórica coincide con el histograma incluso con n = 5: es el Teorema 7.1. "
             "En la exponencial, con n = 5 Ȳ está claramente sesgada a la derecha. La asimetría de Ȳ es la de Y "
             f"dividida por √n: {asim[0]:.2f}, {asim[1]:.2f} y {asim[2]:.2f}. Se acerca a la normal, pero nunca "
             "llega a serlo.")

    # 7. Resultado 3: U_n ----------------------------------------------------
    s = prs.slides.add_slide(blanco)
    encabezado(s, "Resultado 3", "Uₙ en una escala común",
               "La línea punteada verde es la densidad exacta, obtenida de la Gamma(n, 100)")
    imagen(s, DIR_A / "figuras" / "figura_A2_estandarizadas.png", 0.6, 2.0, w=8.6)
    caja(s, 9.55, 2.1, 3.2, 4.7, GRIS_FONDO)
    texto(s, 9.8, 2.3, 2.75, 4.4, [
        [("¿Por qué la Gamma?", {"negrita": True, "color": NAVY, "tam": 17})],
        "La suma de n exponenciales iid de media 100 es Gamma(n, 100).",
        [("Lo que se ve", {"negrita": True, "color": NAVY, "tam": 17})],
        "La exacta sigue al histograma mejor que N(0, 1).",
        "La diferencia se concentra en las colas y se achica con n.",
    ], tam=15, espacio_despues=10)
    pie(s, 7)
    notas(s, "En la diapositiva todo está en la misma escala. La línea punteada es la densidad exacta, que obtuve "
             "de la Gamma porque la suma de exponenciales iid es Gamma(n, 100). La exacta sigue al histograma "
             "mejor que la N(0,1), y la diferencia se concentra en las colas.")

    # 8. Resultado 4: colas -------------------------------------------------
    s = prs.slides.add_slide(blanco)
    encabezado(s, "Resultado 4", "La normal subestima la cola derecha",
               "Exponencial: P(Uₙ > 2) exacta dividida por 1 − Φ(2) = 0.0228")
    for i, n in enumerate((5, 25, 100)):
        dato(s, 0.6 + i * 4.1, 2.2, 3.85, f"{razon[n]:.2f}×",
             f"con n = {n}: exacta {exp.loc[n, 'P_exacta']:.4f}", tam_valor=60, h=2.1)
    caja(s, 0.6, 4.65, 12.1, 1.0, AQUA_FONDO)
    texto(s, 0.9, 4.65, 11.6, 1.0, [[("Validación: ", {"negrita": True, "color": AQUA}),
                                      (f"|z_MC| ≤ {z_max:.2f} en los 6 escenarios → la simulación concuerda con "
                                       "la probabilidad exacta. Nada se eliminó.", {})]],
          tam=17, ancla=MSO_ANCHOR.MIDDLE, espacio_despues=0)
    texto(s, 0.6, 5.95, 12.1, 0.9, [[("El TLC converge más lento en las colas: ", {"negrita": True}),
                                      (f"con n = 100 la normal todavía subestima en {100 * (razon[100] - 1):.0f} %. "
                                       "La regla n > 30 no es una garantía.", {})]], tam=18)
    pie(s, 8)
    notas(s, f"Primero la validación: en los 6 casos |z_MC| ≤ {z_max:.2f}, la simulación concuerda con la teoría. En "
             "la normal con n = 5 salió z = −1.83, fluctuación esperable, reportada sin eliminarla. El hallazgo: en la "
             f"exponencial la probabilidad exacta de que Uₙ supere 2 es {razon[5]:.2f} veces la normal con n = 5, "
             f"{razon[25]:.2f} con n = 25 y todavía {razon[100]:.2f} con n = 100. El TLC funciona en el centro mucho "
             "antes que en las colas.")

    # 9. Resultado 5: n vs B ------------------------------------------------
    s = prs.slides.add_slide(blanco)
    encabezado(s, "Resultado 5", "n cambia la ley; B, la precisión",
               "Aumentar B no corrige el error de la aproximación normal: solo un n mayor lo reduce")
    imagen(s, DIR_A / "figuras" / "figura_A3_efecto_n_y_B.png", (ANCHO - 10.6) / 2, 1.95, w=10.6)
    caja(s, 0.6, 6.2, 5.95, 0.62, AZUL_FONDO)
    texto(s, 0.85, 6.2, 5.5, 0.62, [[("n: ", {"negrita": True, "color": NAVY}),
                                       ("cambia EE, forma y error del TLC", {})]], tam=16,
          ancla=MSO_ANCHOR.MIDDLE, espacio_despues=0)
    caja(s, 6.75, 6.2, 5.95, 0.62, AQUA_FONDO)
    texto(s, 7.0, 6.2, 5.5, 0.62, [[("B: ", {"negrita": True, "color": AQUA}),
                                      (f"EE_MC de {ee_mc_1k:.4f} a {ee_mc_100k:.4f} (÷10 = √100)", {})]],
          tam=16, ancla=MSO_ANCHOR.MIDDLE, espacio_despues=0)
    pie(s, 9)
    notas(s, "El ítem 5 pide separar n y B. n define qué se estudia: la ley de Ȳ; al crecer n la probabilidad exacta "
             "baja hacia 0.0228. B define con qué precisión se estima: con n = 25 fijo, al pasar de B = 1 000 a "
             f"100 000 el EE_MC baja de {ee_mc_1k:.4f} a {ee_mc_100k:.4f}, unas 10 veces. Y lo más importante: al "
             f"aumentar B la estimación converge a la exacta, {p_exacta_25:.4f}, no a 0.0228. Son dos errores "
             "distintos: el Monte Carlo y el de aproximación.")

    # 10. Limitaciones ------------------------------------------------------
    s = prs.slides.add_slide(blanco)
    encabezado(s, "Límites del modelo", "Limitaciones")
    items = [
        ("Datos sintéticos", "En un sistema real σ es desconocida y hay que estimarla: ahí aparece la t."),
        ("Independencia", "Latencias correlacionadas (picos de carga) invalidan Var(Ȳ) = σ²/n."),
        ("Modelos simples", "Con colas más pesadas o varianza infinita, el TLC necesita mucho más n o no aplica."),
        ("B finito", f"Cada probabilidad simulada tiene un error de ≈ ±{2 * a2['EE_MC'].max():.3f} (2·EE_MC)."),
    ]
    for i, (cabeza, detalle) in enumerate(items):
        x, y = 0.6 + (i % 2) * 6.15, 1.75 + (i // 2) * 2.55
        caja(s, x, y, 5.95, 2.3, GRIS_FONDO)
        circulo(s, x + 0.3, y + 0.3, 0.6, str(i + 1), relleno=NARANJA_FONDO, color=NARANJA, tam=18)
        texto(s, x + 1.1, y + 0.36, 4.6, 0.5, cabeza, tam=20, negrita=True, color=NAVY)
        texto(s, x + 1.1, y + 0.95, 4.55, 1.2, detalle, tam=16)
    pie(s, 10)
    notas(s, "Cuatro limitaciones. Uno: datos sintéticos; en un sistema real σ es desconocida y aparece la t. Dos: "
             "supuse independencia, y las latencias reales suelen estar correlacionadas. Tres: modelos simples; con "
             "colas más pesadas haría falta mucho más n. Cuatro: B es finito, cada probabilidad simulada tiene un "
             "error de alrededor de ±0.003.")

    # 11. Conclusiones ------------------------------------------------------
    s = prs.slides.add_slide(blanco)
    fondo(s, NAVY)
    encabezado(s, "Conclusión", "Qué nos llevamos", oscuro=True)
    conclusiones = [
        "E(Ȳ) = μ y EE = σ/√n se cumplen con o sin normalidad.",
        "Ȳ es normal exactamente solo si la población es normal.",
        "El TLC es bueno en el centro, pero subestima las colas.",
        "n controla la ley de Ȳ; B, la precisión de la simulación.",
    ]
    for i, frase in enumerate(conclusiones):
        y = 1.75 + i * 0.85
        circulo(s, 0.6, y, 0.55, str(i + 1), relleno=AZUL, tam=16)
        texto(s, 1.4, y, 11.2, 0.55, frase, tam=21, color=BLANCO, ancla=MSO_ANCHOR.MIDDLE, espacio_despues=0)
    caja(s, 0.6, 5.35, 12.1, 1.25, NARANJA_FONDO)
    texto(s, 0.95, 5.35, 11.5, 1.25, [[("Recomendación: ", {"negrita": True, "color": NARANJA}),
                                        ("para latencias asimétricas, calcular las probabilidades de cola con la "
                                         "distribución exacta o por simulación, no solo con la normal.", {})]],
          tam=19, ancla=MSO_ANCHOR.MIDDLE, espacio_despues=0)
    pie(s, 11, oscuro=True)
    notas(s, "En conclusión: el EE σ/√n se cumple con o sin normalidad; la normalidad de Ȳ es exacta solo si la "
             "población es normal; en poblaciones asimétricas el TLC es bueno en el centro pero subestima las colas; "
             "y n y B controlan cosas distintas. Recomendación: para latencias asimétricas, calcular las colas con la "
             "distribución exacta o por simulación. Muchas gracias; quedo a la espera de sus preguntas.")

    # Respaldo ----------------------------------------------------------------
    respaldo_proyecto(prs, blanco, DIR_B, "B", "Proyecto B · χ², t y F",
                      "Pivotes con sus leyes exactas bajo normalidad", "figura_B1_pivotes.png")
    respaldo_proyecto(prs, blanco, DIR_C, "C", "Proyecto C · Binomial y tamaño de muestra",
                      "Error de la aproximación normal según n y p", "figura_C2_errores.png")
    respaldo_herramientas(prs, blanco)

    prs.save(SALIDA)
    return SALIDA


def respaldo_proyecto(prs, blanco, carpeta: Path, letra: str, titulo: str, subtitulo: str, nombre_figura: str):
    ruta = carpeta / "figuras" / nombre_figura
    if not ruta.exists():
        return
    s = prs.slides.add_slide(blanco)
    encabezado(s, "Respaldo para preguntas", titulo, subtitulo)
    from PIL import Image
    with Image.open(ruta) as im:
        proporcion = im.height / im.width
    ancho = min(12.1, 4.75 / proporcion)
    imagen(s, ruta, (ANCHO - ancho) / 2, 2.0, w=ancho)
    texto(s, 0.6, 6.75, 12.1, 0.3, f"Detalle completo: Informe_Proyecto_{letra}.pdf", tam=11, color=TINTA_2)
    pie(s, 0, respaldo=True)


def respaldo_herramientas(prs, blanco):
    s = prs.slides.add_slide(blanco)
    encabezado(s, "Respaldo para preguntas", "Herramientas y librerías",
               "Todo el proyecto está en Python; cada número del informe sale del código")
    filas = [
        ("Python 3.12", "Lenguaje (la consigna acepta R o Python)"),
        ("NumPy", "Simulación: default_rng(701), normal, exponential, binomial"),
        ("SciPy (stats)", "Distribuciones exactas: norm, gamma, chi2, t, f, binom"),
        ("pandas", "Tablas de resultados en CSV"),
        ("Matplotlib", "Histogramas con las curvas teóricas superpuestas"),
        ("python-docx · Word", "Informe generado desde las tablas y exportado a PDF"),
        ("Claude Code (IA)", "Asistente para organizar, programar, revisar y redactar; resultados verificados"),
    ]
    for i, (nombre, uso) in enumerate(filas):
        y = 2.1 + i * 0.66
        caja(s, 0.6, y, 12.1, 0.56, GRIS_FONDO if i % 2 == 0 else BLANCO)
        texto(s, 0.85, y, 3.4, 0.56, nombre, tam=17, negrita=True, color=NAVY, ancla=MSO_ANCHOR.MIDDLE,
              espacio_despues=0)
        texto(s, 4.3, y, 8.2, 0.56, uso, tam=16, ancla=MSO_ANCHOR.MIDDLE, espacio_despues=0)
    pie(s, 0, respaldo=True)


def exportar_pdf(ruta_pptx: Path) -> Path:
    ruta_pdf = ruta_pptx.with_suffix(".pdf")
    script = (
        "$ErrorActionPreference = 'Stop'; "
        "$p = New-Object -ComObject PowerPoint.Application; "
        f"try {{ $d = $p.Presentations.Open('{ruta_pptx}', $true, $false, $false); "
        f"$d.SaveAs('{ruta_pdf}', 32); $d.Close() }} finally {{ $p.Quit() }}"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", script], check=True)
    return ruta_pdf


if __name__ == "__main__":
    ruta = construir()
    print("Presentación:", ruta)
    print("PDF de control:", exportar_pdf(ruta))
