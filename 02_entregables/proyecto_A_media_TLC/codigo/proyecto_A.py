"""
Proyecto A — Distribución muestral de la media y Teorema del Límite Central
Estadística Inferencial (CA0701) · Unidad I · Universidad de Carabobo, FaCyT

Consigna (diapositiva 58):
  Dos poblaciones independientes de latencias sintéticas (ms):
      Y_N ~ N(100, 20^2)      Y_E ~ Exp(media = 100)
  1. Para n = 5, 25, 100 y B >= 10 000, generar muestras iid.
  2. Calcular cada media, su error estándar teórico y el empírico.
  3. Graficar histogramas de Ybar y de U_n con la normal superpuesta.
  4. Comparar P(U_n > 2) por simulación con 1 - Phi(2); para la exponencial,
     usar además la gamma exacta de la suma.
  5. Explicar el efecto separado de n y de B.

Ejecución (desde cualquier carpeta):
    python proyecto_A.py

Salidas:
    ../tablas/tabla_A1_centro_dispersion.csv
    ../tablas/tabla_A2_colas.csv
    ../tablas/tabla_A3_forma.csv
    ../tablas/tabla_A4_efecto_B.csv
    ../tablas/metadatos_A.txt
    ../figuras/figura_A1_medias.png
    ../figuras/figura_A2_estandarizadas.png
    ../figuras/figura_A3_efecto_n_y_B.png
"""

from __future__ import annotations

import platform
import sys
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # sin ventana: solo guarda archivos

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy
from scipy import stats

# ---------------------------------------------------------------------------
# 1. Configuración del experimento (todo lo que hay que reportar)
# ---------------------------------------------------------------------------
SEMILLA = 701                 # misma semilla que usa el material del curso
B = 20_000                    # repeticiones Monte Carlo (consigna: B >= 10 000)
TAMANOS = (5, 25, 100)        # tamaños de muestra n
MU = 100.0                    # media verdadera de ambas poblaciones (ms)
UMBRAL = 2.0                  # evento de cola: U_n > 2

# sigma: desviación estándar; asimetria: coeficiente de asimetría de UNA observación
POBLACIONES = {
    "Normal": {"sigma": 20.0, "asimetria": 0.0},
    "Exponencial": {"sigma": 100.0, "asimetria": 2.0},  # en la Exp, sigma = media
}

# Experimento del ítem 5: se fija n y se varía B
N_EXPERIMENTO_B = 25
VALORES_B = (1_000, 5_000, 20_000, 100_000)

BASE = Path(__file__).resolve().parent.parent
DIR_TABLAS = BASE / "tablas"
DIR_FIGURAS = BASE / "figuras"

# Paleta validada (azul = simulación, naranja = normal teórica, aqua = exacta)
AZUL, NARANJA, AQUA = "#257de0", "#f47230", "#00b894"
TINTA, TINTA_2, REJILLA, EJE = "#191919", "#666666", "#e7e7e7", "#c2c2c2"


# ---------------------------------------------------------------------------
# 2. Funciones del modelo
# ---------------------------------------------------------------------------
def generar_muestras(rng: np.random.Generator, poblacion: str, n: int, b: int) -> np.ndarray:
    """Devuelve una matriz b x n: cada fila es una muestra aleatoria iid de tamaño n."""
    if poblacion == "Normal":
        # No se recortan los (rarísimos) valores negativos: alteraría la ley.
        return rng.normal(loc=MU, scale=POBLACIONES["Normal"]["sigma"], size=(b, n))
    # NumPy parametriza la exponencial por su media (scale = 1/lambda), no por la tasa.
    return rng.exponential(scale=MU, size=(b, n))


def estandarizar(medias: np.ndarray, sigma: float, n: int) -> np.ndarray:
    """U_n = (Ybar - mu) / (sigma / sqrt(n))   (Teorema 7.4)."""
    return (medias - MU) / (sigma / np.sqrt(n))


def prob_cola_exacta(poblacion: str, n: int) -> float:
    """P(U_n > 2) exacta.

    Normal: por el Teorema 7.1, U_n ~ N(0, 1) exactamente para todo n.
    Exponencial: W = sum(Y_i) ~ Gamma(forma = n, escala = 100), y
        U_n > 2  <=>  W > n*mu + 2*sigma*sqrt(n).
    """
    if poblacion == "Normal":
        return float(stats.norm.sf(UMBRAL))
    sigma = POBLACIONES[poblacion]["sigma"]
    corte = n * MU + UMBRAL * sigma * np.sqrt(n)
    return float(stats.gamma.sf(corte, a=n, scale=MU))


def densidad_exacta_U_exponencial(u: np.ndarray, n: int) -> np.ndarray:
    """Densidad exacta de U_n en la población exponencial (cambio de variable de la gamma)."""
    sigma = POBLACIONES["Exponencial"]["sigma"]
    escala = sigma * np.sqrt(n)
    return escala * stats.gamma.pdf(n * MU + escala * u, a=n, scale=MU)


def ee_monte_carlo(p: float, b: int) -> float:
    """Error estándar Monte Carlo de una probabilidad simulada: sqrt(p(1-p)/B)."""
    return float(np.sqrt(p * (1 - p) / b))


# ---------------------------------------------------------------------------
# 3. Estilo de gráficos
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


def histograma_densidad(ax, datos: np.ndarray, bordes: np.ndarray, total: int, etiqueta: str) -> None:
    """Histograma en escala de densidad usando el total de réplicas (no solo las visibles)."""
    conteos, _ = np.histogram(datos, bins=bordes)
    densidad = conteos / (total * np.diff(bordes))
    ax.stairs(densidad, bordes, fill=True, color=AZUL, alpha=0.45, label=etiqueta)
    ax.stairs(densidad, bordes, color=AZUL, linewidth=0.8)


# ---------------------------------------------------------------------------
# 4. Simulación principal (ítems 1 a 4)
# ---------------------------------------------------------------------------
def simular(rng: np.random.Generator) -> tuple[dict, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    resultados = {}
    filas_a1, filas_a2, filas_a3 = [], [], []

    for poblacion, par in POBLACIONES.items():
        sigma = par["sigma"]
        for n in TAMANOS:
            muestras = generar_muestras(rng, poblacion, n, B)
            medias = muestras.mean(axis=1)
            u = estandarizar(medias, sigma, n)
            resultados[(poblacion, n)] = {"medias": medias, "u": u}

            # Ítem 2: centro y dispersión
            ee_teo = sigma / np.sqrt(n)
            ee_emp = medias.std(ddof=1)
            filas_a1.append({
                "Poblacion": poblacion,
                "n": n,
                "Media_teorica": MU,
                "Media_simulada": medias.mean(),
                "EE_teorico": ee_teo,
                "EE_empirico": ee_emp,
                "Error_relativo_EE_pct": 100 * (ee_emp - ee_teo) / ee_teo,
            })

            # Ítem 4: contraste de colas
            p_sim = float(np.mean(u > UMBRAL))
            ee_mc = ee_monte_carlo(p_sim, B)
            p_exacta = prob_cola_exacta(poblacion, n)
            filas_a2.append({
                "Poblacion": poblacion,
                "n": n,
                "P_simulada": p_sim,
                "EE_MC": ee_mc,
                "P_normal_1_menos_Phi2": float(stats.norm.sf(UMBRAL)),
                "P_exacta": p_exacta,
                "Metodo_exacta": "N(0,1) (Teorema 7.1)" if poblacion == "Normal" else "Gamma(n, 100)",
                "z_MC_sim_vs_exacta": (p_sim - p_exacta) / ee_mc,
                "Error_aprox_normal": float(stats.norm.sf(UMBRAL)) - p_exacta,
            })

            # Forma: asimetría de Ybar (teórica = asimetría de Y / sqrt(n))
            filas_a3.append({
                "Poblacion": poblacion,
                "n": n,
                "Asimetria_teorica": par["asimetria"] / np.sqrt(n),
                "Asimetria_simulada": float(stats.skew(medias)),
            })

    return resultados, pd.DataFrame(filas_a1), pd.DataFrame(filas_a2), pd.DataFrame(filas_a3)


# ---------------------------------------------------------------------------
# 5. Experimento del ítem 5: efecto de B con n fijo
# ---------------------------------------------------------------------------
def experimento_B(rng: np.random.Generator) -> pd.DataFrame:
    n = N_EXPERIMENTO_B
    sigma = POBLACIONES["Exponencial"]["sigma"]
    p_exacta = prob_cola_exacta("Exponencial", n)
    filas = []
    for b in VALORES_B:
        medias = generar_muestras(rng, "Exponencial", n, b).mean(axis=1)
        u = estandarizar(medias, sigma, n)
        p_sim = float(np.mean(u > UMBRAL))
        filas.append({
            "Poblacion": "Exponencial",
            "n": n,
            "B": b,
            "P_simulada": p_sim,
            "EE_MC": ee_monte_carlo(p_sim, b),
            "P_exacta": p_exacta,
            "P_normal_1_menos_Phi2": float(stats.norm.sf(UMBRAL)),
            "Abs_sim_menos_exacta": abs(p_sim - p_exacta),
            "EE_empirico": medias.std(ddof=1),
            "EE_teorico": sigma / np.sqrt(n),
        })
    return pd.DataFrame(filas)


# ---------------------------------------------------------------------------
# 6. Figuras
# ---------------------------------------------------------------------------
def figura_medias(resultados: dict) -> Path:
    fig, ejes = plt.subplots(2, 3, figsize=(10, 5.6))
    for i, (poblacion, par) in enumerate(POBLACIONES.items()):
        sigma = par["sigma"]
        for j, n in enumerate(TAMANOS):
            ax = ejes[i, j]
            medias = resultados[(poblacion, n)]["medias"]
            ee = sigma / np.sqrt(n)
            lo = MU - 4 * ee if poblacion == "Normal" else max(MU - 4 * ee, -60)
            hi = MU + 4 * ee if poblacion == "Normal" else MU + 6 * ee
            bordes = np.linspace(lo, hi, 61)
            histograma_densidad(ax, medias, bordes, B, f"Simulación (B = {B:,})".replace(",", " "))
            x = np.linspace(lo, hi, 400)
            ax.plot(x, stats.norm.pdf(x, MU, ee), color=NARANJA, linewidth=2,
                    label=r"Normal teórica $N(\mu,\ \sigma^2/n)$")
            ax.set_xlim(lo, hi)
            ax.set_title(f"{poblacion} · n = {n}")
            if j == 0:
                ax.set_ylabel("Densidad")
            if i == 1:
                ax.set_xlabel(r"$\bar{Y}$ (ms)")
    manejadores, etiquetas = ejes[0, 0].get_legend_handles_labels()
    fig.legend(manejadores, etiquetas, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    ruta = DIR_FIGURAS / "figura_A1_medias.png"
    fig.savefig(ruta, bbox_inches="tight")
    plt.close(fig)
    return ruta


def figura_estandarizadas(resultados: dict) -> Path:
    fig, ejes = plt.subplots(2, 3, figsize=(10, 5.6), sharex=True, sharey=True)
    bordes = np.linspace(-4, 7, 89)
    u_graf = np.linspace(-4, 7, 600)
    for i, poblacion in enumerate(POBLACIONES):
        for j, n in enumerate(TAMANOS):
            ax = ejes[i, j]
            u = resultados[(poblacion, n)]["u"]
            histograma_densidad(ax, u, bordes, B, f"Simulación de $U_n$ (B = {B:,})".replace(",", " "))
            ax.plot(u_graf, stats.norm.pdf(u_graf), color=NARANJA, linewidth=2,
                    label="N(0, 1) (aproximación del TLC)")
            if poblacion == "Exponencial":
                ax.plot(u_graf, densidad_exacta_U_exponencial(u_graf, n), color=AQUA,
                        linewidth=2, linestyle="--", label="Densidad exacta (vía Gamma)")
            ax.axvline(UMBRAL, color=TINTA_2, linewidth=1, linestyle=":")
            ax.text(UMBRAL + 0.15, 0.47, "u = 2", color=TINTA_2, fontsize=8)
            ax.set_title(f"{poblacion} · n = {n}")
            ax.set_xlim(-4, 7)
            ax.set_ylim(0, 0.52)
            if j == 0:
                ax.set_ylabel("Densidad")
            if i == 1:
                ax.set_xlabel(r"$u = (\bar{y} - \mu)\,/\,(\sigma/\sqrt{n})$")
    manejadores, etiquetas = ejes[1, 0].get_legend_handles_labels()
    fig.legend(manejadores, etiquetas, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    ruta = DIR_FIGURAS / "figura_A2_estandarizadas.png"
    fig.savefig(ruta, bbox_inches="tight")
    plt.close(fig)
    return ruta


def figura_efecto_n_y_B(tabla_a2: pd.DataFrame, tabla_a4: pd.DataFrame) -> Path:
    fig, (ax_n, ax_b) = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    p_normal = float(stats.norm.sf(UMBRAL))

    # (a) Efecto de n: la probabilidad exacta se acerca a 1 - Phi(2) al crecer n
    n_cont = np.arange(2, 401)
    p_cont = [prob_cola_exacta("Exponencial", int(n)) for n in n_cont]
    ax_n.plot(n_cont, p_cont, color=AQUA, linewidth=2, label="Exacta (Gamma) — Exponencial")
    ax_n.axhline(p_normal, color=NARANJA, linewidth=2, linestyle="--", label=r"$1-\Phi(2)$ = 0.0228")
    exp_sim = tabla_a2[tabla_a2["Poblacion"] == "Exponencial"]
    ax_n.errorbar(exp_sim["n"], exp_sim["P_simulada"], yerr=1.96 * exp_sim["EE_MC"], fmt="o",
                  color=AZUL, markersize=6, capsize=3, linewidth=1.2,
                  label=f"Simulación ± 1.96·EE_MC (B = {B:,})".replace(",", " "))
    ax_n.set_xscale("log")
    ax_n.set_xticks([2, 5, 10, 25, 50, 100, 200, 400])
    ax_n.set_xticklabels(["2", "5", "10", "25", "50", "100", "200", "400"])
    ax_n.set_xlabel("Tamaño de muestra n (escala log)")
    ax_n.set_ylabel(r"$P(U_n > 2)$")
    ax_n.set_title("(a) Efecto de n: cambia la ley de $\\bar{Y}$")
    ax_n.legend(loc="upper right")

    # (b) Efecto de B con n fijo: la simulación converge a la EXACTA, no a 1 - Phi(2)
    p_exacta = float(tabla_a4["P_exacta"].iloc[0])
    ax_b.axhline(p_exacta, color=AQUA, linewidth=2, label=f"Exacta (Gamma) = {p_exacta:.4f}")
    ax_b.axhline(p_normal, color=NARANJA, linewidth=2, linestyle="--", label=r"$1-\Phi(2)$ = 0.0228")
    ax_b.errorbar(tabla_a4["B"], tabla_a4["P_simulada"], yerr=1.96 * tabla_a4["EE_MC"], fmt="o",
                  color=AZUL, markersize=6, capsize=3, linewidth=1.2, label="Simulación ± 1.96·EE_MC")
    ax_b.set_xscale("log")
    ax_b.set_xticks(list(VALORES_B))
    ax_b.set_xticklabels([f"{b:,}".replace(",", " ") for b in VALORES_B])
    ax_b.set_xlabel("Número de repeticiones B (escala log)")
    ax_b.set_title(f"(b) Efecto de B (Exponencial, n = {N_EXPERIMENTO_B}): solo cambia la precisión")
    ax_b.legend(loc="upper right")

    fig.tight_layout()
    ruta = DIR_FIGURAS / "figura_A3_efecto_n_y_B.png"
    fig.savefig(ruta, bbox_inches="tight")
    plt.close(fig)
    return ruta


# ---------------------------------------------------------------------------
# 7. Programa principal
# ---------------------------------------------------------------------------
def guardar_metadatos() -> Path:
    ruta = DIR_TABLAS / "metadatos_A.txt"
    lineas = [
        "Proyecto A — metadatos de ejecución",
        f"Fecha de ejecución : {datetime.now():%Y-%m-%d %H:%M}",
        f"Semilla            : {SEMILLA} (numpy.random.default_rng)",
        f"Repeticiones B     : {B}",
        f"Tamaños n          : {TAMANOS}",
        f"Poblaciones        : Normal N(100, 20^2); Exponencial(media = 100)",
        f"Experimento de B   : n = {N_EXPERIMENTO_B}, B en {VALORES_B}",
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
    resultados, tabla_a1, tabla_a2, tabla_a3 = simular(rng)
    tabla_a4 = experimento_B(rng)

    tabla_a1.to_csv(DIR_TABLAS / "tabla_A1_centro_dispersion.csv", index=False)
    tabla_a2.to_csv(DIR_TABLAS / "tabla_A2_colas.csv", index=False)
    tabla_a3.to_csv(DIR_TABLAS / "tabla_A3_forma.csv", index=False)
    tabla_a4.to_csv(DIR_TABLAS / "tabla_A4_efecto_B.csv", index=False)

    figura_medias(resultados)
    figura_estandarizadas(resultados)
    figura_efecto_n_y_B(tabla_a2, tabla_a4)
    guardar_metadatos()

    pd.set_option("display.width", 200)
    pd.set_option("display.float_format", lambda v: f"{v:.5f}")
    print("\nTabla A1 — centro y dispersión de Ybar\n", tabla_a1.to_string(index=False))
    print("\nTabla A2 — P(U_n > 2)\n", tabla_a2.to_string(index=False))
    print("\nTabla A3 — asimetría de Ybar\n", tabla_a3.to_string(index=False))
    print("\nTabla A4 — efecto de B (Exponencial, n = 25)\n", tabla_a4.to_string(index=False))
    print(f"\nListo. Tablas en: {DIR_TABLAS}\nFiguras en: {DIR_FIGURAS}")


if __name__ == "__main__":
    main()
