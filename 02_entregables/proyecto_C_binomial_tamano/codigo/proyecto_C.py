"""
Proyecto C — Aproximación normal a la binomial y decisión de muestreo
Estadística Inferencial (CA0701) · Unidad I · Universidad de Carabobo, FaCyT

Consigna (diapositiva 60):
  Modele el número de fallos con Y ~ Bin(n, p) para p en {.02, .10, .50}
  y n en {25, 100, 500}.
  1. Para cada par, use k = ceil(np + sqrt(np(1 - p))).
  2. Calcule P(Y >= k) exacta, normal sin corrección, normal con corrección
     y por simulación (B >= 10 000).
  3. Tabule errores absolutos respecto de la exacta y verifique el criterio
     de §7.5.
  4. Grafique el error según n para cada p; discuta casos en que la
     corrección no garantiza mejora.
  5. Diseñe un tamaño n para estimar una media normal con sigma = 20 y
     tolerancia d = 4 ms con probabilidad al menos .95; compruebe por
     simulación.

Ejecución (desde cualquier carpeta):
    python proyecto_C.py

Salidas:
    ../tablas/tabla_C1_probabilidades.csv
    ../tablas/tabla_C2_errores_criterio.csv
    ../tablas/tabla_C3_tamano_muestra.csv
    ../tablas/tabla_C4_exploracion_k.csv
    ../tablas/metadatos_C.txt
    ../figuras/figura_C1_binomial_vs_normal.png
    ../figuras/figura_C2_errores.png
    ../figuras/figura_C3_tamano_muestra.png
"""

from __future__ import annotations

import math
import platform
import sys
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # sin ventana: solo guarda archivos

import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import numpy as np
import pandas as pd
import scipy
from scipy import stats

# ---------------------------------------------------------------------------
# 1. Configuración del experimento (todo lo que hay que reportar)
# ---------------------------------------------------------------------------
SEMILLA = 701                       # misma semilla que usa el material del curso
B = 20_000                          # repeticiones Monte Carlo (consigna: B >= 10 000)
PROBABILIDADES = (0.02, 0.10, 0.50) # probabilidad de fallo p de cada solicitud
TAMANOS = (25, 100, 500)            # número de solicitudes n

# Ítem 5: diseño del tamaño de muestra para una media normal
MU = 100.0                          # media verdadera de la latencia (ms)
SIGMA = 20.0                        # desviación estándar conocida (ms)
TOLERANCIA = 4.0                    # d: error máximo admitido (ms)
NIVEL = 0.95                        # probabilidad mínima de cumplir la tolerancia
B_DISENO = 100_000                  # más réplicas: hay que distinguir probabilidades cercanas a .95
N_CURVA = (40, 60, 80, 90, 96, 97, 100, 120, 140)

BASE = Path(__file__).resolve().parent.parent
DIR_TABLAS = BASE / "tablas"
DIR_FIGURAS = BASE / "figuras"

# Paleta validada. Orden fijo por p: azul = .02, naranja = .10, aqua = .50
AZUL, NARANJA, AQUA = "#257de0", "#f47230", "#00b894"
COLOR_P = {0.02: AZUL, 0.10: NARANJA, 0.50: AQUA}
TINTA, TINTA_2, REJILLA, EJE = "#191919", "#666666", "#e7e7e7", "#c2c2c2"


# ---------------------------------------------------------------------------
# 2. Funciones del modelo
# ---------------------------------------------------------------------------
def calcular_k(n: int, p: float) -> int:
    """k = ceil(np + sqrt(np(1 - p))): media más una desviación, redondeada hacia arriba.

    Protección de punto flotante: en 4 de los 9 pares el valor np + sqrt(npq) es un
    entero exacto (k = 4, 13, 15 y 55). Un error de redondeo mínimo (p. ej. 13.000000000000002)
    haría que ceil devolviera k + 1. Por eso se redondea a 9 decimales antes de aplicar ceil.
    """
    x = n * p + math.sqrt(n * p * (1 - p))
    return math.ceil(round(x, 9))


def prob_exacta(k: int, n: int, p: float) -> float:
    """P(Y >= k) = 1 - P(Y <= k - 1). OJO: binom.sf(k) sería P(Y > k)."""
    return float(stats.binom.sf(k - 1, n, p))


def prob_normal(k: int, n: int, p: float, correccion: bool) -> float:
    """Aproximación W ~ N(np, npq). Con corrección de continuidad: Y >= k  ->  W >= k - 0.5."""
    media = n * p
    desv = math.sqrt(n * p * (1 - p))
    corte = k - 0.5 if correccion else k
    return float(stats.norm.sf(corte, loc=media, scale=desv))


def umbral_criterio(p: float) -> float:
    """Criterio del libro (§7.5): la aproximación es apropiada si n > 9·máx(p, q)/mín(p, q).

    Se redondea a 9 decimales: en punto flotante 9·0.9/0.1 = 80.99999999999999, y con ese
    valor n = 81 "cumpliría" n > umbral cuando el umbral verdadero es exactamente 81.
    """
    q = 1 - p
    return round(9 * max(p, q) / min(p, q), 9)


def ee_monte_carlo(r: float, b: int) -> float:
    """Error estándar Monte Carlo de una probabilidad simulada: sqrt(r(1 - r)/B)."""
    return float(np.sqrt(r * (1 - r) / b))


def prob_tolerancia_teorica(n: int) -> float:
    """P(|Ybar - mu| <= d) = 2·Phi(d·sqrt(n)/sigma) - 1 para una población normal."""
    return float(2 * stats.norm.cdf(TOLERANCIA * math.sqrt(n) / SIGMA) - 1)


# ---------------------------------------------------------------------------
# 3. Estilo de gráficos (idéntico al Proyecto A)
# ---------------------------------------------------------------------------
def aplicar_estilo() -> None:
    plt.rcParams.update({
        "figure.dpi": 110,
        "savefig.dpi": 200,
        "font.size": 9,
        "axes.titlesize": 10,
        "axes.labelsize": 9,
        "axes.edgecolor": EJE,
        "axes.labelcolor": TINTA,
        "axes.titlecolor": TINTA,
        "axes.grid": True,
        "grid.color": REJILLA,
        "grid.linewidth": 0.6,
        "axes.axisbelow": True,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "xtick.color": TINTA_2,
        "ytick.color": TINTA_2,
        "legend.frameon": False,
        "legend.fontsize": 9,
    })


# ---------------------------------------------------------------------------
# 4. Ítems 1 a 3: probabilidades, errores y criterio
# ---------------------------------------------------------------------------
def probabilidades_binomiales(rng: np.random.Generator) -> tuple[pd.DataFrame, pd.DataFrame]:
    filas_c1, filas_c2 = [], []
    for p in PROBABILIDADES:
        for n in TAMANOS:
            k = calcular_k(n, p)
            exacta = prob_exacta(k, n, p)
            sin_cc = prob_normal(k, n, p, correccion=False)
            con_cc = prob_normal(k, n, p, correccion=True)

            # Simulación: B conteos de fallos, cada uno con n solicitudes independientes
            conteos = rng.binomial(n, p, size=B)
            simulada = float(np.mean(conteos >= k))
            ee_mc = ee_monte_carlo(simulada, B)

            filas_c1.append({
                "p": p,
                "n": n,
                "np": n * p,
                "Desv_npq": math.sqrt(n * p * (1 - p)),
                "k": k,
                "P_exacta": exacta,
                "P_normal_sin_correccion": sin_cc,
                "P_normal_con_correccion": con_cc,
                "P_simulada": simulada,
                "EE_MC": ee_mc,
                "z_MC_sim_vs_exacta": (simulada - exacta) / ee_mc if ee_mc > 0 else float("nan"),
            })

            umbral = umbral_criterio(p)
            error_sin = abs(sin_cc - exacta)
            error_con = abs(con_cc - exacta)
            filas_c2.append({
                "p": p,
                "n": n,
                "k": k,
                "Umbral_criterio": umbral,
                "Cumple_criterio": "Sí" if n > umbral else "No",
                "Error_abs_sin_correccion": error_sin,
                "Error_abs_con_correccion": error_con,
                "Error_rel_sin_correccion_pct": 100 * error_sin / exacta,
                "Error_rel_con_correccion_pct": 100 * error_con / exacta,
                "Correccion_mejora": "Sí" if error_con < error_sin else "No",
            })
    return pd.DataFrame(filas_c1), pd.DataFrame(filas_c2)


def explorar_todos_los_k() -> pd.DataFrame:
    """Ítem 4 ampliado: ¿la corrección mejora para CUALQUIER k, no solo para k = ceil(np + sd)?

    Se recorren todos los k = 1..n y se comparan los errores absolutos de P(Y >= k).
    Se excluyen los k con P exacta < 1e-4 o > 1 - 1e-4: ahí ambas aproximaciones dan
    prácticamente 0 o 1 y el "empate" no es informativo.
    """
    filas = []
    for p in PROBABILIDADES:
        for n in TAMANOS:
            media, desv = n * p, math.sqrt(n * p * (1 - p))
            ks = np.arange(1, n + 1)
            exacta = stats.binom.sf(ks - 1, n, p)
            err_sin = np.abs(stats.norm.sf(ks, media, desv) - exacta)
            err_con = np.abs(stats.norm.sf(ks - 0.5, media, desv) - exacta)
            util = (exacta >= 1e-4) & (exacta <= 1 - 1e-4)
            no_mejora = util & (err_con >= err_sin)
            filas.append({
                "p": p,
                "n": n,
                "k_evaluados": int(util.sum()),
                "k_correccion_no_mejora": int(no_mejora.sum()),
                "Valores_k_no_mejora": " ".join(str(k) for k in ks[no_mejora]) or "—",
                "Error_abs_max_sin_correccion": float(err_sin[util].max()),
                "Error_abs_max_con_correccion": float(err_con[util].max()),
            })
    return pd.DataFrame(filas)


# ---------------------------------------------------------------------------
# 5. Ítem 5: diseño del tamaño de muestra y verificación por simulación
# ---------------------------------------------------------------------------
def tamano_muestra(rng: np.random.Generator) -> tuple[pd.DataFrame, dict]:
    z = float(stats.norm.ppf(1 - (1 - NIVEL) / 2))
    n_real = (z * SIGMA / TOLERANCIA) ** 2
    n_disenado = math.ceil(n_real)  # siempre hacia arriba
    diseno = {"z": z, "n_real": n_real, "n_disenado": n_disenado}

    filas = []
    for n in N_CURVA:
        # Se generan las muestras completas (no se usa la ley de Ybar: eso sería circular)
        medias = rng.normal(loc=MU, scale=SIGMA, size=(B_DISENO, n)).mean(axis=1)
        simulada = float(np.mean(np.abs(medias - MU) <= TOLERANCIA))
        teorica = prob_tolerancia_teorica(n)
        ee_mc = ee_monte_carlo(simulada, B_DISENO)
        filas.append({
            "n": n,
            "P_teorica": teorica,
            "P_simulada": simulada,
            "EE_MC": ee_mc,
            "z_MC_sim_vs_teorica": (simulada - teorica) / ee_mc,
            "Cumple_095_teorica": "Sí" if teorica >= NIVEL else "No",
            "Es_n_disenado": "Sí" if n == n_disenado else "No",
        })
    return pd.DataFrame(filas), diseno


# ---------------------------------------------------------------------------
# 6. Figuras
# ---------------------------------------------------------------------------
def figura_binomial_vs_normal(tabla_c1: pd.DataFrame, tabla_c2: pd.DataFrame) -> Path:
    fig, ejes = plt.subplots(3, 3, figsize=(10, 7.6))
    for i, p in enumerate(PROBABILIDADES):
        for j, n in enumerate(TAMANOS):
            ax = ejes[i, j]
            fila = tabla_c1[(tabla_c1["p"] == p) & (tabla_c1["n"] == n)].iloc[0]
            cumple = tabla_c2[(tabla_c2["p"] == p) & (tabla_c2["n"] == n)].iloc[0]["Cumple_criterio"]
            media, desv, k = fila["np"], fila["Desv_npq"], int(fila["k"])

            lo = math.floor(media - 4.5 * desv)
            hi = math.ceil(media + 4.5 * desv)
            y = np.arange(max(lo, 0), hi + 1)
            masas = stats.binom.pmf(y, n, p)
            evento = y >= k
            ancho = 1.0
            ax.bar(y[~evento], masas[~evento], width=ancho, color=AZUL, alpha=0.30,
                   edgecolor="white", linewidth=0.4, label="Masa binomial P(Y = y)")
            ax.bar(y[evento], masas[evento], width=ancho, color=AZUL, alpha=0.85,
                   edgecolor="white", linewidth=0.4, label="Evento Y ≥ k")
            x = np.linspace(lo - 0.5, hi + 0.5, 500)
            ax.plot(x, stats.norm.pdf(x, media, desv), color=NARANJA, linewidth=2,
                    label="Normal aproximante N(np, npq)")
            # Parte de la normal que cae fuera del soporte (conteos negativos): imposible en la binomial
            x_neg = x[x <= -0.5]
            if x_neg.size:
                ax.fill_between(x_neg, stats.norm.pdf(x_neg, media, desv), color=NARANJA, alpha=0.30,
                                linewidth=0, label="Masa normal en y < 0 (fuera del soporte)")
            ax.xaxis.set_major_locator(MaxNLocator(integer=True, nbins=6))
            ax.axvline(k - 0.5, color=TINTA_2, linewidth=1, linestyle=":")
            ax.axvline(0 - 0.5, color=EJE, linewidth=0.8)
            ax.set_xlim(lo - 0.5, hi + 0.5)
            ax.set_title(f"p = {p:.2f} · n = {n} · k = {k}")
            ax.text(0.98, 0.95, f"Criterio §7.5: {cumple.lower()}", transform=ax.transAxes,
                    ha="right", va="top", fontsize=8, color=TINTA_2)
            if j == 0:
                ax.set_ylabel("Masa / densidad")
            if i == 2:
                ax.set_xlabel("Número de fallos y")
    manejadores, etiquetas = ejes[0, 0].get_legend_handles_labels()
    manejadores.append(plt.Line2D([], [], color=TINTA_2, linewidth=1, linestyle=":"))
    etiquetas.append("Límite corregido k − 0.5")
    fig.legend(manejadores, etiquetas, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.935))
    ruta = DIR_FIGURAS / "figura_C1_binomial_vs_normal.png"
    fig.savefig(ruta, bbox_inches="tight")
    plt.close(fig)
    return ruta


def figura_errores(tabla_c2: pd.DataFrame) -> Path:
    fig, (ax_abs, ax_rel) = plt.subplots(1, 2, figsize=(10, 3.9))
    for p in PROBABILIDADES:
        datos = tabla_c2[tabla_c2["p"] == p]
        color = COLOR_P[p]
        for ax, col_sin, col_con in (
            (ax_abs, "Error_abs_sin_correccion", "Error_abs_con_correccion"),
            (ax_rel, "Error_rel_sin_correccion_pct", "Error_rel_con_correccion_pct"),
        ):
            ax.plot(datos["n"], datos[col_sin], color=color, linewidth=2, marker="o", markersize=6,
                    label=f"p = {p:.2f}, sin corrección")
            ax.plot(datos["n"], datos[col_con], color=color, linewidth=2, marker="s", markersize=6,
                    linestyle="--", label=f"p = {p:.2f}, con corrección")
    for ax in (ax_abs, ax_rel):
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xticks(list(TAMANOS))
        ax.set_xticklabels([str(n) for n in TAMANOS])
        ax.minorticks_off()
        ax.set_xlabel("Número de solicitudes n (escala log)")
    ax_abs.set_ylabel("|aproximación − exacta| (escala log)")
    ax_abs.set_title("(a) Error absoluto de P(Y ≥ k)")
    ax_rel.set_ylabel("Error relativo (%) (escala log)")
    ax_rel.set_title("(b) Error relativo a la probabilidad exacta")
    manejadores, etiquetas = ax_abs.get_legend_handles_labels()
    fig.legend(manejadores, etiquetas, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.02))
    fig.tight_layout(rect=(0, 0, 1, 0.86))
    ruta = DIR_FIGURAS / "figura_C2_errores.png"
    fig.savefig(ruta, bbox_inches="tight")
    plt.close(fig)
    return ruta


def figura_tamano_muestra(tabla_c3: pd.DataFrame, diseno: dict) -> Path:
    fig, (ax_pan, ax_zoom) = plt.subplots(1, 2, figsize=(10, 3.8))
    n_disenado = diseno["n_disenado"]

    # (a) Panorama
    n_cont = np.arange(30, 151)
    ax_pan.plot(n_cont, [prob_tolerancia_teorica(int(n)) for n in n_cont], color=AQUA, linewidth=2,
                label=r"Teórica $2\Phi(d\sqrt{n}/\sigma)-1$")
    ax_pan.errorbar(tabla_c3["n"], tabla_c3["P_simulada"], yerr=1.96 * tabla_c3["EE_MC"], fmt="o",
                    color=AZUL, markersize=5, capsize=3, linewidth=1.2,
                    label=f"Simulación ± 1.96·EE_MC (B = {B_DISENO:,})".replace(",", " "))
    ax_pan.axhline(NIVEL, color=NARANJA, linewidth=2, linestyle="--", label="Objetivo 0.95")
    ax_pan.axvline(n_disenado, color=TINTA_2, linewidth=1, linestyle=":")
    ax_pan.text(n_disenado + 2, 0.82, f"n = {n_disenado}", color=TINTA_2, fontsize=8)
    ax_pan.set_xlabel("Tamaño de muestra n")
    ax_pan.set_ylabel(r"$P(|\bar{Y}-\mu| \leq 4)$")
    ax_pan.set_title("(a) Probabilidad de cumplir la tolerancia d = 4 ms")
    ax_pan.legend(loc="lower right")

    # (b) Zoom alrededor de n = 96 y 97
    n_ent = np.arange(90, 104)
    ax_zoom.plot(n_ent, [prob_tolerancia_teorica(int(n)) for n in n_ent], color=AQUA, linewidth=2,
                 marker="o", markersize=4, label="Teórica (n entero)")
    zoom = tabla_c3[tabla_c3["n"].isin([90, 96, 97, 100])]
    ax_zoom.errorbar(zoom["n"], zoom["P_simulada"], yerr=1.96 * zoom["EE_MC"], fmt="o", color=AZUL,
                     markersize=6, capsize=3, linewidth=1.2, label="Simulación ± 1.96·EE_MC")
    ax_zoom.axhline(NIVEL, color=NARANJA, linewidth=2, linestyle="--", label="Objetivo 0.95")
    ax_zoom.axvline(diseno["n_real"], color=TINTA_2, linewidth=1, linestyle=":")
    ax_zoom.text(diseno["n_real"] - 0.3, 0.9568, f"n mínimo real = {diseno['n_real']:.2f}",
                 color=TINTA_2, fontsize=8, ha="right")
    ax_zoom.set_xticks(list(range(90, 104, 2)) + [97])
    ax_zoom.set_xlabel("Tamaño de muestra n")
    ax_zoom.set_title("(b) Zoom: n = 96 no alcanza 0.95 en teoría; n = 97 sí")
    ax_zoom.legend(loc="lower right")

    fig.tight_layout()
    ruta = DIR_FIGURAS / "figura_C3_tamano_muestra.png"
    fig.savefig(ruta, bbox_inches="tight")
    plt.close(fig)
    return ruta


# ---------------------------------------------------------------------------
# 7. Programa principal
# ---------------------------------------------------------------------------
def guardar_metadatos(diseno: dict) -> Path:
    ruta = DIR_TABLAS / "metadatos_C.txt"
    lineas = [
        "Proyecto C — metadatos de ejecución",
        f"Fecha de ejecución : {datetime.now():%Y-%m-%d %H:%M}",
        f"Semilla            : {SEMILLA} (numpy.random.default_rng)",
        f"Repeticiones B     : {B}",
        f"B diseño de n      : {B_DISENO}",
        f"Probabilidades p   : {PROBABILIDADES}",
        f"Tamaños n          : {TAMANOS}",
        f"Diseño de n        : sigma = {SIGMA}, d = {TOLERANCIA}, nivel = {NIVEL}, "
        f"z = {diseno['z']:.5f}, n real = {diseno['n_real']:.4f}, n = {diseno['n_disenado']}",
        f"n verificados      : {N_CURVA}",
        f"Python             : {sys.version.split()[0]}",
        f"NumPy              : {np.__version__}",
        f"SciPy              : {scipy.__version__}",
        f"pandas             : {pd.__version__}",
        f"Matplotlib         : {matplotlib.__version__}",
        f"Sistema            : {platform.system()} {platform.release()}",
    ]
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return ruta


def main() -> None:
    DIR_TABLAS.mkdir(parents=True, exist_ok=True)
    DIR_FIGURAS.mkdir(parents=True, exist_ok=True)
    aplicar_estilo()

    rng = np.random.default_rng(SEMILLA)
    tabla_c1, tabla_c2 = probabilidades_binomiales(rng)
    tabla_c3, diseno = tamano_muestra(rng)
    tabla_c4 = explorar_todos_los_k()

    tabla_c1.to_csv(DIR_TABLAS / "tabla_C1_probabilidades.csv", index=False)
    tabla_c2.to_csv(DIR_TABLAS / "tabla_C2_errores_criterio.csv", index=False)
    tabla_c3.to_csv(DIR_TABLAS / "tabla_C3_tamano_muestra.csv", index=False)
    tabla_c4.to_csv(DIR_TABLAS / "tabla_C4_exploracion_k.csv", index=False)

    figura_binomial_vs_normal(tabla_c1, tabla_c2)
    figura_errores(tabla_c2)
    figura_tamano_muestra(tabla_c3, diseno)
    guardar_metadatos(diseno)

    pd.set_option("display.width", 220)
    pd.set_option("display.float_format", lambda v: f"{v:.5f}")
    print("\nTabla C1 — P(Y >= k)\n", tabla_c1.to_string(index=False))
    print("\nTabla C2 — errores y criterio §7.5\n", tabla_c2.to_string(index=False))
    print(f"\nDiseño de n: z = {diseno['z']:.5f}, n real = {diseno['n_real']:.4f} -> n = {diseno['n_disenado']}")
    print("\nTabla C3 — verificación del tamaño de muestra\n", tabla_c3.to_string(index=False))
    print("\nTabla C4 — ¿la corrección mejora para todo k?\n", tabla_c4.to_string(index=False))
    print(f"\nListo. Tablas en: {DIR_TABLAS}\nFiguras en: {DIR_FIGURAS}")


if __name__ == "__main__":
    main()
