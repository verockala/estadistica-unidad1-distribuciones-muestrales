"""
Proyecto B — Distribuciones ji cuadrada, t de Student y F de Snedecor
Estadística Inferencial (CA0701) · Unidad I · Universidad de Carabobo, FaCyT

Consigna (diapositiva 59):
  Dos poblaciones normales sintéticas independientes (ms):
      A con (mu_A, sigma_A) = (100, 20)      B con (mu_B, sigma_B) = (104, 15)
  1. Con n_A = 10, n_B = 15 y B >= 10 000, obtener Ybar_A, S2_A, Ybar_B, S2_B.
  2. Construir los pivotes
         Q = (n_A - 1) S2_A / sigma2_A
         T = (Ybar_A - mu_A) / (S_A / sqrt(n_A))
         F = (S2_A / sigma2_A) / (S2_B / sigma2_B)
  3. Comparar histogramas con chi2_9, t_9, F_{9,14} y sus cuantiles de orden .95.
  4. Obtener la correlación empírica entre Ybar_A y S2_A; explicar por qué
     cercanía a cero no prueba independencia.
  5. Comparar la distribución de D = Ybar_A - Ybar_B con su normal teórica y
     calcular P(D > 0).

Nota de nombres: en la consigna "B" designa a la vez la población B y el número
de repeticiones. Aquí las repeticiones se llaman B_REP.

Ejecución (desde cualquier carpeta):
    python proyecto_B.py

Salidas:
    ../tablas/tabla_B1_pivotes.csv
    ../tablas/tabla_B2_correlacion.csv
    ../tablas/tabla_B3_diferencia.csv
    ../tablas/metadatos_B.txt
    ../figuras/figura_B1_pivotes.png
    ../figuras/figura_B2_correlacion.png
    ../figuras/figura_B3_diferencia.png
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
B_REP = 20_000                # repeticiones Monte Carlo (consigna: B >= 10 000)
NIVEL = 0.95                  # orden de los cuantiles a comparar

MU_A, SIGMA_A, N_A = 100.0, 20.0, 10   # población A (ms)
MU_B, SIGMA_B, N_B = 104.0, 15.0, 15   # población B (ms)

GL_A, GL_B = N_A - 1, N_B - 1          # grados de libertad: n - 1 (no n)

# Contraste del ítem 4: poblaciones NO normales con la misma media (n = 10)
N_CONTRASTE = 10
MEDIA_CONTRASTE = 100.0
SIGMA_UNIFORME = 20.0                   # U(100 - 20*sqrt(3), 100 + 20*sqrt(3)) tiene sigma = 20
N_SEMILLAS_EXTRA = 40                   # repeticiones completas del experimento de correlación (semillas 701-k)
N_GRUPOS_DEPENDENCIA = 20               # grupos de Ybar para la curva "media de S2 según Ybar"
N_PUNTOS_DISPERSION = 3_000             # puntos dibujados (submuestra) en los diagramas

BASE = Path(__file__).resolve().parent.parent
DIR_TABLAS = BASE / "tablas"
DIR_FIGURAS = BASE / "figuras"

# Paleta validada (azul = simulación, naranja = teórica, aqua = referencia)
AZUL, NARANJA, AQUA = "#257de0", "#f47230", "#00b894"
TINTA, TINTA_2, REJILLA, EJE = "#191919", "#666666", "#e7e7e7", "#c2c2c2"


# ---------------------------------------------------------------------------
# 2. Funciones del modelo
# ---------------------------------------------------------------------------
def resumen_muestras(rng: np.random.Generator, mu: float, sigma: float, n: int, b: int) -> tuple[np.ndarray, np.ndarray]:
    """Genera b muestras iid N(mu, sigma^2) de tamaño n y devuelve (Ybar, S2) por réplica."""
    muestras = rng.normal(loc=mu, scale=sigma, size=(b, n))
    # ddof=1: S2 insesgada. Con el ddof=0 por defecto de NumPy, Q NO seguiría una ji cuadrada.
    return muestras.mean(axis=1), muestras.var(axis=1, ddof=1)


def pivotes(media_a: np.ndarray, s2_a: np.ndarray, s2_b: np.ndarray) -> dict[str, np.ndarray]:
    """Q ~ chi2_{n_A-1} (Teorema 7.3), T ~ t_{n_A-1} (Def. 7.2), F ~ F_{n_A-1, n_B-1} (Def. 7.3)."""
    q = GL_A * s2_a / SIGMA_A**2
    t = (media_a - MU_A) / (np.sqrt(s2_a) / np.sqrt(N_A))
    f = (s2_a / SIGMA_A**2) / (s2_b / SIGMA_B**2)  # numerador A -> F_{9,14}, no F_{14,9}
    return {"Q": q, "T": t, "F": f}


# Distribución teórica exacta de cada pivote (congelada con sus grados de libertad)
LEYES = {
    "Q": (stats.chi2(GL_A), f"Ji cuadrada con {GL_A} gl"),
    "T": (stats.t(GL_A), f"t de Student con {GL_A} gl"),
    "F": (stats.f(GL_A, GL_B), f"F con ({GL_A}, {GL_B}) gl"),
}


def ee_monte_carlo(p: float, b: int) -> float:
    """Error estándar Monte Carlo de una probabilidad simulada: sqrt(p(1-p)/B)."""
    return float(np.sqrt(p * (1 - p) / b))


def corr_teorica_media_varianza(mu3: float, mu4: float, sigma2: float, n: int) -> float:
    """Correlación exacta entre Ybar y S2 para una muestra iid de tamaño n.

    Cov(Ybar, S2) = mu3 / n,   Var(Ybar) = sigma2 / n,
    Var(S2) = (mu4 - sigma2^2 (n - 3)/(n - 1)) / n,
    donde mu3 y mu4 son el tercer y cuarto momentos centrales de la población.
    """
    cov = mu3 / n
    var_media = sigma2 / n
    var_s2 = (mu4 - sigma2**2 * (n - 3) / (n - 1)) / n
    return float(cov / np.sqrt(var_media * var_s2))


def generar_contraste(rng: np.random.Generator, poblacion: str, n: int, b: int) -> np.ndarray:
    """Muestras b x n de la población indicada, todas con media 100 ms."""
    if poblacion == "Normal":
        return rng.normal(loc=MU_A, scale=SIGMA_A, size=(b, n))
    if poblacion == "Uniforme":
        semiancho = SIGMA_UNIFORME * np.sqrt(3)
        return rng.uniform(MEDIA_CONTRASTE - semiancho, MEDIA_CONTRASTE + semiancho, size=(b, n))
    return rng.exponential(scale=MEDIA_CONTRASTE, size=(b, n))  # scale = media


def ee_correlacion_bajo_rho0(x: np.ndarray, y: np.ndarray) -> float:
    """Error estándar asintótico de la correlación muestral cuando rho = 0.

    Con X, Y estandarizadas: Var(r) ~ E[X^2 Y^2] / B. Si X e Y son independientes,
    E[X^2 Y^2] = 1 y se recupera el conocido 1/sqrt(B); si son dependientes pero
    no correlacionadas (p. ej. la uniforme), ese 1/sqrt(B) subestima el error.
    """
    zx = (x - x.mean()) / x.std()
    zy = (y - y.mean()) / y.std()
    return float(np.sqrt(np.mean(zx**2 * zy**2) / len(x)))


def momentos_centrales(poblacion: str) -> tuple[float, float, float]:
    """(sigma2, mu3, mu4) teóricos de cada población del contraste."""
    if poblacion == "Normal":
        s2 = SIGMA_A**2
        return s2, 0.0, 3 * s2**2
    if poblacion == "Uniforme":
        s2 = SIGMA_UNIFORME**2
        ancho = 2 * SIGMA_UNIFORME * np.sqrt(3)
        return s2, 0.0, ancho**4 / 80
    theta = MEDIA_CONTRASTE
    return theta**2, 2 * theta**3, 9 * theta**4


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


def histograma_densidad(ax, datos: np.ndarray, bordes: np.ndarray, total: int, etiqueta: str) -> None:
    """Histograma en escala de densidad usando el total de réplicas (no solo las visibles)."""
    conteos, _ = np.histogram(datos, bins=bordes)
    densidad = conteos / (total * np.diff(bordes))
    ax.stairs(densidad, bordes, fill=True, color=AZUL, alpha=0.45, label=etiqueta)
    ax.stairs(densidad, bordes, color=AZUL, linewidth=0.8)


# ---------------------------------------------------------------------------
# 4. Ítems 1 a 3: pivotes contra sus leyes exactas
# ---------------------------------------------------------------------------
def tabla_pivotes(piv: dict[str, np.ndarray]) -> pd.DataFrame:
    filas = []
    for nombre, valores in piv.items():
        ley, descripcion = LEYES[nombre]
        media_teo, var_teo = (float(v) for v in ley.stats(moments="mv"))
        q_teo = float(ley.ppf(NIVEL))
        p_sim = float(np.mean(valores > q_teo))
        ee_mc = ee_monte_carlo(p_sim, B_REP)
        filas.append({
            "Pivote": nombre,
            "Ley": descripcion,
            "gl": f"{GL_A}" if nombre != "F" else f"{GL_A},{GL_B}",
            "Media_teorica": media_teo,
            "Media_simulada": float(valores.mean()),
            "Var_teorica": var_teo,
            "Var_simulada": float(valores.var(ddof=1)),
            "Cuantil95_teorico": q_teo,
            "Cuantil95_empirico": float(np.quantile(valores, NIVEL)),
            "P_sim_mayor_cuantil": p_sim,
            "EE_MC": ee_mc,
            "z_MC_vs_005": (p_sim - (1 - NIVEL)) / ee_mc,
        })
    return pd.DataFrame(filas)


# ---------------------------------------------------------------------------
# 5. Ítem 4: correlación entre Ybar y S2 (y contraste con poblaciones no normales)
# ---------------------------------------------------------------------------
def tabla_correlacion(media_a: np.ndarray, s2_a: np.ndarray, rng: np.random.Generator) -> tuple[pd.DataFrame, dict]:
    datos = {"Normal": (media_a, s2_a)}  # la normal es la propia población A (n = 10)
    for poblacion in ("Uniforme", "Exponencial"):
        muestras = generar_contraste(rng, poblacion, N_CONTRASTE, B_REP)
        datos[poblacion] = (muestras.mean(axis=1), muestras.var(axis=1, ddof=1))

    filas = []
    for poblacion, (medias, s2) in datos.items():
        sigma2, mu3, mu4 = momentos_centrales(poblacion)
        r = float(np.corrcoef(medias, s2)[0, 1])
        ee_r = ee_correlacion_bajo_rho0(medias, s2)
        # Dependencia NO lineal: correlación de (Ybar - mu)^2 con S2
        r_cuad = float(np.corrcoef((medias - MEDIA_CONTRASTE) ** 2, s2)[0, 1])
        # Verificación: el mismo experimento repetido con otras N_SEMILLAS_EXTRA semillas
        r_extra = []
        for k in range(1, N_SEMILLAS_EXTRA + 1):
            rng_k = np.random.default_rng([SEMILLA, k])
            m = generar_contraste(rng_k, poblacion, N_CONTRASTE, B_REP)
            r_extra.append(np.corrcoef(m.mean(axis=1), m.var(axis=1, ddof=1))[0, 1])
        filas.append({
            "Poblacion": poblacion,
            "n": N_CONTRASTE,
            "Sigma": float(np.sqrt(sigma2)),
            "Corr_teorica": corr_teorica_media_varianza(mu3, mu4, sigma2, N_CONTRASTE),
            "Corr_empirica": r,
            "EE_r_bajo_rho0": ee_r,
            "EE_r_si_independientes": 1 / np.sqrt(B_REP),
            "z_vs_0": r / ee_r,
            "Corr_desvio2_con_S2": r_cuad,
            "Media_r_semillas_extra": float(np.mean(r_extra)),
            "DE_r_semillas_extra": float(np.std(r_extra, ddof=1)),
        })
    return pd.DataFrame(filas), datos


# ---------------------------------------------------------------------------
# 6. Ítem 5: diferencia de medias
# ---------------------------------------------------------------------------
def tabla_diferencia(d: np.ndarray, s2_a: np.ndarray, s2_b: np.ndarray) -> pd.DataFrame:
    media_teo = MU_A - MU_B
    var_teo = SIGMA_A**2 / N_A + SIGMA_B**2 / N_B
    ee_teo = float(np.sqrt(var_teo))
    p_teo = float(stats.norm.sf(0, loc=media_teo, scale=ee_teo))
    p_sim = float(np.mean(d > 0))
    ee_mc = ee_monte_carlo(p_sim, B_REP)
    # Inversión del orden de estabilidad: S2_A < S2_B aunque sigma_A > sigma_B.
    # S2_A/S2_B = F * sigma2_A/sigma2_B, luego S2_A < S2_B  <=>  F < sigma2_B/sigma2_A.
    p_inv_teo = float(stats.f.cdf(SIGMA_B**2 / SIGMA_A**2, GL_A, GL_B))
    p_inv_sim = float(np.mean(s2_a < s2_b))
    ee_inv = ee_monte_carlo(p_inv_sim, B_REP)
    return pd.DataFrame([{
        "Media_teorica": media_teo,
        "Media_simulada": float(d.mean()),
        "Var_teorica": var_teo,
        "EE_teorico": ee_teo,
        "EE_empirico": float(d.std(ddof=1)),
        "P_teorica_D_mayor_0": p_teo,
        "P_simulada_D_mayor_0": p_sim,
        "EE_MC": ee_mc,
        "z_MC": (p_sim - p_teo) / ee_mc,
        "P_teorica_S2A_menor_S2B": p_inv_teo,
        "P_simulada_S2A_menor_S2B": p_inv_sim,
        "EE_MC_S2": ee_inv,
        "z_MC_S2": (p_inv_sim - p_inv_teo) / ee_inv,
    }])


# ---------------------------------------------------------------------------
# 7. Figuras
# ---------------------------------------------------------------------------
def figura_pivotes(piv: dict[str, np.ndarray]) -> Path:
    fig, ejes = plt.subplots(1, 3, figsize=(10, 3.4))
    rangos = {"Q": (0, 35), "T": (-6, 6), "F": (0, 7)}
    titulos = {
        "Q": r"$Q=(n_A-1)S_A^2/\sigma_A^2$  vs  $\chi^2_{9}$",
        "T": r"$T=(\bar{Y}_A-\mu_A)/(S_A/\sqrt{n_A})$  vs  $t_{9}$",
        "F": r"$F=(S_A^2/\sigma_A^2)/(S_B^2/\sigma_B^2)$  vs  $F_{9,14}$",
    }
    for ax, (nombre, valores) in zip(ejes, piv.items()):
        ley, _ = LEYES[nombre]
        lo, hi = rangos[nombre]
        bordes = np.linspace(lo, hi, 71)
        histograma_densidad(ax, valores, bordes, B_REP, f"Simulación (B = {B_REP:,})".replace(",", " "))
        x = np.linspace(lo + 1e-6, hi, 600)
        ax.plot(x, ley.pdf(x), color=NARANJA, linewidth=2, label="Densidad teórica exacta")
        if nombre == "T":
            ax.plot(x, stats.norm.pdf(x), color=AQUA, linewidth=2, linestyle="--",
                    label="N(0, 1) (referencia)")
        q = ley.ppf(NIVEL)
        ax.axvline(q, color=TINTA_2, linewidth=1, linestyle=":")
        y_max = ax.get_ylim()[1]
        ax.text(q + 0.02 * (hi - lo), 0.88 * y_max, f"cuantil .95\n= {q:.3f}", color=TINTA_2, fontsize=8)
        ax.set_xlim(lo, hi)
        ax.set_title(titulos[nombre], fontsize=9)
        ax.set_xlabel({"Q": "q", "T": "t", "F": "f"}[nombre])
    ejes[0].set_ylabel("Densidad")
    manejadores, etiquetas = ejes[1].get_legend_handles_labels()
    fig.legend(manejadores, etiquetas, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.02))
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    ruta = DIR_FIGURAS / "figura_B1_pivotes.png"
    fig.savefig(ruta, bbox_inches="tight")
    plt.close(fig)
    return ruta


def figura_correlacion(datos: dict, tabla_b2: pd.DataFrame, rng: np.random.Generator) -> Path:
    fig, ejes = plt.subplots(1, 3, figsize=(10, 3.5))
    indices = rng.choice(B_REP, size=N_PUNTOS_DISPERSION, replace=False)
    for ax, (poblacion, (medias, s2)) in zip(ejes, datos.items()):
        fila = tabla_b2[tabla_b2["Poblacion"] == poblacion].iloc[0]
        ax.scatter(medias[indices], s2[indices], s=4, alpha=0.30, color=AZUL, linewidths=0,
                   label=f"Réplicas ({N_PUNTOS_DISPERSION:,} de {B_REP:,})".replace(",", " "))
        # Media de S2 dentro de grupos de Ybar (todas las réplicas): revela dependencia no lineal
        cortes = np.quantile(medias, np.linspace(0, 1, N_GRUPOS_DEPENDENCIA + 1))
        grupo = np.clip(np.searchsorted(cortes, medias, side="right") - 1, 0, N_GRUPOS_DEPENDENCIA - 1)
        x_g = np.array([medias[grupo == g].mean() for g in range(N_GRUPOS_DEPENDENCIA)])
        y_g = np.array([s2[grupo == g].mean() for g in range(N_GRUPOS_DEPENDENCIA)])
        ax.plot(x_g, y_g, color=NARANJA, linewidth=2, marker="o", markersize=4,
                label=r"Media de $S^2$ por grupo de $\bar{Y}$")
        ax.set_ylim(0, float(np.quantile(s2, 0.995)))
        ax.set_xlim(*np.quantile(medias, [0.001, 0.999]))
        r_texto = f"{fila['Corr_empirica']:.3f}".replace("-0.000", "0.000")
        ax.set_title(f"{poblacion} · r = {r_texto}")
        ax.set_xlabel(r"$\bar{Y}$ (ms)")
    ejes[0].set_ylabel(r"$S^2$ (ms$^2$)")
    manejadores, etiquetas = ejes[0].get_legend_handles_labels()
    leyenda = fig.legend(manejadores, etiquetas, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.02),
                         markerscale=3)
    for marca in leyenda.legend_handles:
        marca.set_alpha(1)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    ruta = DIR_FIGURAS / "figura_B2_correlacion.png"
    fig.savefig(ruta, bbox_inches="tight")
    plt.close(fig)
    return ruta


def figura_diferencia(d: np.ndarray, tabla_b3: pd.DataFrame) -> Path:
    fila = tabla_b3.iloc[0]
    media, ee = fila["Media_teorica"], fila["EE_teorico"]
    lo, hi = media - 4.5 * ee, media + 4.5 * ee
    fig, ax = plt.subplots(figsize=(7.5, 3.4))
    bordes = np.linspace(lo, hi, 71)
    histograma_densidad(ax, d, bordes, B_REP, f"Simulación de D (B = {B_REP:,})".replace(",", " "))
    x = np.linspace(lo, hi, 600)
    y = stats.norm.pdf(x, media, ee)
    ax.plot(x, y, color=NARANJA, linewidth=2, label=r"Normal teórica $N(-4,\ 55)$")
    derecha = x >= 0
    # Rayado (no relleno) para que el área no se mezcle con el azul del histograma
    ax.fill_between(x[derecha], y[derecha], facecolor="none", edgecolor=NARANJA, hatch="////",
                    linewidth=0, label=f"Área P(D > 0) teórica = {fila['P_teorica_D_mayor_0']:.4f}")
    ax.axvline(0, color=TINTA_2, linewidth=1, linestyle=":")
    ax.text(0.6, 0.9 * ax.get_ylim()[1], "D = 0", color=TINTA_2, fontsize=8)
    ax.set_xlim(lo, hi)
    ax.set_xlabel(r"$D=\bar{Y}_A-\bar{Y}_B$ (ms)")
    ax.set_ylabel("Densidad")
    ax.legend(loc="upper left")
    fig.tight_layout()
    ruta = DIR_FIGURAS / "figura_B3_diferencia.png"
    fig.savefig(ruta, bbox_inches="tight")
    plt.close(fig)
    return ruta


# ---------------------------------------------------------------------------
# 8. Programa principal
# ---------------------------------------------------------------------------
def guardar_metadatos() -> Path:
    ruta = DIR_TABLAS / "metadatos_B.txt"
    lineas = [
        "Proyecto B — metadatos de ejecución",
        f"Fecha de ejecución : {datetime.now():%Y-%m-%d %H:%M}",
        f"Semilla            : {SEMILLA} (numpy.random.default_rng)",
        f"Repeticiones B     : {B_REP}",
        f"Población A        : N({MU_A:g}, {SIGMA_A:g}^2), n_A = {N_A}",
        f"Población B        : N({MU_B:g}, {SIGMA_B:g}^2), n_B = {N_B}",
        f"Contraste ítem 4   : Uniforme (sigma = {SIGMA_UNIFORME:g}) y Exponencial (media = {MEDIA_CONTRASTE:g}), n = {N_CONTRASTE}",
        f"Semillas extra     : {N_SEMILLAS_EXTRA} (default_rng([{SEMILLA}, k]), k = 1..{N_SEMILLAS_EXTRA}) para verificar la correlación",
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
    # Ítem 1: las dos muestras se generan por separado (independientes entre sí)
    media_a, s2_a = resumen_muestras(rng, MU_A, SIGMA_A, N_A, B_REP)
    media_b, s2_b = resumen_muestras(rng, MU_B, SIGMA_B, N_B, B_REP)

    piv = pivotes(media_a, s2_a, s2_b)                       # ítem 2
    tabla_b1 = tabla_pivotes(piv)                            # ítem 3
    tabla_b2, datos_corr = tabla_correlacion(media_a, s2_a, rng)   # ítem 4
    d = media_a - media_b
    tabla_b3 = tabla_diferencia(d, s2_a, s2_b)               # ítem 5

    tabla_b1.to_csv(DIR_TABLAS / "tabla_B1_pivotes.csv", index=False)
    tabla_b2.to_csv(DIR_TABLAS / "tabla_B2_correlacion.csv", index=False)
    tabla_b3.to_csv(DIR_TABLAS / "tabla_B3_diferencia.csv", index=False)

    figura_pivotes(piv)
    figura_correlacion(datos_corr, tabla_b2, rng)
    figura_diferencia(d, tabla_b3)
    guardar_metadatos()

    pd.set_option("display.width", 220)
    pd.set_option("display.float_format", lambda v: f"{v:.5f}")
    print("\nTabla B1 — pivotes\n", tabla_b1.to_string(index=False))
    print("\nTabla B2 — correlación entre Ybar y S2\n", tabla_b2.to_string(index=False))
    print("\nTabla B3 — diferencia de medias D\n", tabla_b3.to_string(index=False))
    print(f"\nListo. Tablas en: {DIR_TABLAS}\nFiguras en: {DIR_FIGURAS}")


if __name__ == "__main__":
    main()
