"""Genera el informe del Proyecto B (.docx + .pdf) a partir de las tablas y figuras del proyecto."""

from __future__ import annotations

import pandas as pd
from scipy import stats

from informe_comun import (RAIZ, anexo_reproducibilidad, contar_paginas_pdf, crear_documento, ecuacion,
                           entero, f, figura, guardar_y_exportar, leer_metadatos, parrafo, portada,
                           referencias, tabla, titulo, vinetas)

PROYECTO = RAIZ / "02_entregables" / "proyecto_B_chi2_t_F"
TABLAS, FIGURAS = PROYECTO / "tablas", PROYECTO / "figuras"

# Parámetros del diseño (los mismos del código del proyecto; se usan solo para texto y cálculos teóricos)
MU_A, SIGMA_A, N_A = 100, 20, 10
MU_B, SIGMA_B, N_B = 104, 15, 15
GL_A, GL_B = N_A - 1, N_B - 1


def main() -> None:
    b1 = pd.read_csv(TABLAS / "tabla_B1_pivotes.csv").set_index("Pivote")
    b2 = pd.read_csv(TABLAS / "tabla_B2_correlacion.csv").set_index("Poblacion")
    b3 = pd.read_csv(TABLAS / "tabla_B3_diferencia.csv").iloc[0]
    meta = leer_metadatos(TABLAS / "metadatos_B.txt")
    B = int(meta["Repeticiones B"])
    semilla = meta["Semilla"].split()[0]
    n_semillas = int(meta["Semillas extra"].split()[0])

    # Valores teóricos auxiliares para la interpretación (SciPy, exactos)
    z975, t975 = stats.norm.ppf(0.975), stats.t.ppf(0.975, GL_A)
    z95, t95 = stats.norm.ppf(0.95), stats.t.ppf(0.95, GL_A)
    cobertura_t = 1 - 2 * stats.t.sf(z975, GL_A)          # P(|T9| <= 1.96)
    s2_lo, s2_hi = (SIGMA_A**2 * stats.chi2.ppf(p, GL_A) / GL_A for p in (0.05, 0.95))
    z_max_piv = b1["z_MC_vs_005"].abs().max()
    err_q = (100 * (b1["Cuantil95_empirico"] - b1["Cuantil95_teorico"]) / b1["Cuantil95_teorico"]).abs().max()
    uni, nor, ex = b2.loc["Uniforme"], b2.loc["Normal"], b2.loc["Exponencial"]

    doc = crear_documento()
    portada(doc, "Proyecto B: distribuciones ji cuadrada, t de Student y F de Snedecor",
            "Laboratorio de confiabilidad de un servicio computacional")

    # 1 ---------------------------------------------------------------------
    titulo(doc, "1. Introducción y objetivo")
    parrafo(doc, "En la práctica la desviación estándar de las latencias de un servicio es desconocida y se "
                 "estima con S. Este proyecto responde, para ese escenario, la pregunta guía del laboratorio: "
                 "**¿qué tan precisos y confiables son los estadísticos que resumen el rendimiento de un "
                 "servicio computacional?**")
    parrafo(doc, "Se simulan dos implementaciones de un servicio (A y B) con latencias normales y se verifican "
                 "por Monte Carlo las tres leyes exactas que permiten razonar sobre la variabilidad: la ji "
                 "cuadrada (para S²), la t de Student (para la media cuando σ se estima) y la F de Snedecor "
                 "(para comparar dos variabilidades). Además se estudia si Ȳ y S² son independientes y con "
                 "qué probabilidad una comparación muestral invierte el orden real de las dos implementaciones.")

    # 2 ---------------------------------------------------------------------
    titulo(doc, "2. Modelo y conceptos")
    parrafo(doc, "**Poblaciones y parámetros.** Los datos son sintéticos, de modo que los parámetros son "
                 f"conocidos (Tabla 1). **Muestras:** {N_A} observaciones iid de A y {N_B} observaciones iid de "
                 "B, independientes entre sí. **Estadísticos:** la media Ȳ = ΣYᵢ/n y la varianza muestral "
                 "S² = Σ(Yᵢ − Ȳ)²/(n − 1) de cada muestra.")
    tabla(doc, ["Implementación", "Modelo", "μ (ms)", "σ (ms)", "σ² (ms²)", "n", "gl = n − 1"], [
        ["A", "N(100, 20²)", "100", "20", "400", str(N_A), str(GL_A)],
        ["B", "N(104, 15²)", "104", "15", "225", str(N_B), str(GL_B)],
    ], "Tabla 1", "Poblaciones simuladas. Convención: N(media, varianza).", [2.8, 2.8, 1.7, 1.7, 2.0, 1.2, 2.0])
    parrafo(doc, "**Pivotes y sus leyes exactas.** Un pivote es una función de la muestra y del parámetro cuya "
                 "distribución no depende de parámetros desconocidos:")
    ecuacion(doc, "Q = (n_A − 1) S²_A / σ²_A ~ χ²₉          (Teorema 7.3)")
    ecuacion(doc, "T = (Ȳ_A − μ_A) / (S_A / √n_A) ~ t₉          (Definición 7.2 y Teorema 7.3)")
    ecuacion(doc, "F = (S²_A / σ²_A) / (S²_B / σ²_B) ~ F₉,₁₄          (Definición 7.3)")
    ecuacion(doc, "D = Ȳ_A − Ȳ_B ~ N(μ_A − μ_B, σ²_A/n_A + σ²_B/n_B) = N(−4, 55)          (Teorema 7.1)")
    vinetas(doc, [
        "**Teorema 7.3:** si la muestra es normal, (n − 1)S²/σ² ~ χ²ₙ₋₁ y, además, **Ȳ y S² son "
        "independientes**. Esa independencia permite construir T = Z/√(U/ν) con Z normal y U ji cuadrada "
        "independientes (Definición 7.2).",
        "**Grados de libertad:** se pierde uno por estimar la media (los residuos Yᵢ − Ȳ suman cero), por eso "
        f"son n − 1: {GL_A} para A y {GL_B} para B. En F el orden importa: numerador A → F₉,₁₄, no F₁₄,₉.",
        "**Momentos teóricos:** E(χ²ᵥ) = ν y Var = 2ν; E(tᵥ) = 0 y Var = ν/(ν − 2); "
        "E(F_ν₁,ν₂) = ν₂/(ν₂ − 2).",
    ])
    parrafo(doc, "**Supuestos:** normalidad exacta de ambas poblaciones, independencia dentro de cada muestra "
                 "(iid) e independencia entre las muestras A y B. No se supone igualdad de varianzas "
                 "(σ_A = 20 ≠ σ_B = 15).")

    # 3 ---------------------------------------------------------------------
    titulo(doc, "3. Método")
    vinetas(doc, [
        f"**Diseño Monte Carlo:** B = {entero(B)} réplicas (el doble del mínimo de 10 000). En cada réplica se "
        "generan, por separado, una muestra de A (n = 10) y una de B (n = 15), y se calculan Ȳ_A, S²_A, Ȳ_B, "
        "S²_B (S² con divisor n − 1) y los pivotes Q, T, F y la diferencia D.",
        "**Comparación con la teoría:** media y varianza simuladas frente a las teóricas; cuantil empírico de "
        "orden .95 frente al teórico; y r̂ = proporción de réplicas por encima del cuantil teórico, que debe ser "
        "0.05. Se reportan EE_MC = √(r̂(1 − r̂)/B) y z_MC = (r̂ − p_teórica)/EE_MC; |z_MC| ≤ 2 indica "
        "concordancia.",
        "**Correlación entre Ȳ y S² (ítem 4):** coeficiente de Pearson r sobre las B réplicas. Como contraste "
        "se repite con una población **uniforme** (σ = 20) y una **exponencial** (media 100), ambas con n = 10. "
        "La correlación teórica es Cov(Ȳ, S²)/√(Var Ȳ · Var S²) con Cov(Ȳ, S²) = μ₃/n (μ₃: tercer momento "
        "central). El error de r bajo ρ = 0 se estima con √(E[X²Y²]/B), X e Y estandarizadas; si Ȳ y S² son "
        f"independientes se reduce a 1/√B. Para verificar, el experimento se repite con {n_semillas} semillas "
        "adicionales.",
        "**Diferencia de medias (ítem 5):** P(D > 0) = 1 − Φ(4/√55) frente a la proporción simulada.",
        f"**Software:** Python {meta['Python']}, NumPy {meta['NumPy']} (generador PCG64, semilla {semilla}), "
        f"SciPy {meta['SciPy']} (leyes χ², t, F y normal) y Matplotlib {meta['Matplotlib']}.",
    ])

    # 4 ---------------------------------------------------------------------
    titulo(doc, "4. Resultados")
    titulo(doc, "4.1 Pivotes frente a sus leyes exactas", 2)
    nombres = {"Q": "Q ~ χ²₉", "T": "T ~ t₉", "F": "F ~ F₉,₁₄"}
    filas = []
    for piv, r in b1.iterrows():
        filas.append([nombres[piv], f(r["Media_teorica"], 3), f(r["Media_simulada"], 3), f(r["Var_teorica"], 3),
                      f(r["Var_simulada"], 3), f(r["Cuantil95_teorico"], 3), f(r["Cuantil95_empirico"], 3),
                      f(r["P_sim_mayor_cuantil"]), f(r["EE_MC"]), f(r["z_MC_vs_005"], 2)])
    tabla(doc, ["Pivote", "Media teór.", "Media sim.", "Var. teór.", "Var. sim.", "Cuantil .95 teór.",
                "Cuantil .95 emp.", "P(> cuantil teór.)", "EE_MC", "z_MC"], filas, "Tabla 2",
          f"Momentos, cuantiles de orden .95 y probabilidad de superar el cuantil teórico (valor esperado: 0.05). "
          f"B = {entero(B)}.", [2.0, 1.5, 1.5, 1.5, 1.5, 1.7, 1.7, 1.8, 1.4, 1.2], tam=8.5)
    parrafo(doc, "Las tres leyes se verifican: medias y varianzas simuladas coinciden con las teóricas, los "
                 f"cuantiles empíricos difieren de los teóricos en menos de {f(err_q, 1)} % y la proporción de "
                 f"réplicas por encima del cuantil teórico es compatible con 0.05 en los tres casos "
                 f"(|z_MC| ≤ {f(z_max_piv, 2)}). La Figura 1 muestra el ajuste en toda la distribución: Q y F son "
                 "asimétricas a la derecha y solo toman valores positivos; T es simétrica pero con **colas más "
                 f"pesadas** que N(0, 1): su cuantil .95 es {f(t95, 3)} frente a {f(z95, 3)} de la normal.")
    figura(doc, FIGURAS / "figura_B1_pivotes.png", "Figura 1",
           "Histogramas de los pivotes simulados con su densidad teórica exacta. En el panel de T se agrega N(0, 1) "
           "como referencia. La línea punteada marca el cuantil teórico de orden .95.", ancho_cm=15.5)

    titulo(doc, "4.2 Correlación entre Ȳ y S²: correlación cero no es independencia", 2)
    filas = []
    for pob, r in b2.iterrows():
        filas.append([pob, f(r["Sigma"], 0), f(r["Corr_teorica"], 4), f(r["Corr_empirica"], 4),
                      f(r["EE_r_bajo_rho0"], 4), f(r["z_vs_0"], 2), f(r["Corr_desvio2_con_S2"], 3),
                      f(r["Media_r_semillas_extra"], 4), f(r["DE_r_semillas_extra"], 4)])
    tabla(doc, ["Población (n = 10)", "σ (ms)", "Corr. teórica", "r empírica", "EE de r (ρ = 0)", "z",
                "Corr. de (Ȳ − μ)² con S²", f"Media de r ({n_semillas} semillas)",
                f"DE de r ({n_semillas} semillas)"], filas, "Tabla 3",
          "Correlación entre Ȳ y S². La normal es la población A del proyecto; la uniforme y la exponencial son "
          "poblaciones de contraste con media 100 ms.", [2.4, 1.2, 1.6, 1.6, 1.7, 1.3, 2.0, 2.0, 2.0], tam=8.5)
    parrafo(doc, f"En la población normal r = {f(nor['Corr_empirica'], 4)} (z = {f(nor['z_vs_0'], 2)}), como "
                 "predice el Teorema 7.3. Sin embargo, **una correlación cercana a cero no prueba independencia**: "
                 "la correlación de Pearson solo mide asociación **lineal**. La población uniforme lo demuestra: "
                 "su correlación teórica es exactamente 0 (μ₃ = 0 por simetría) y, aun así, Ȳ y S² dependen entre "
                 "sí. En la Figura 2 la media de S² dibuja un arco: las medias extremas solo ocurren cuando todas "
                 "las observaciones caen cerca de un mismo borde, lo que reduce S². Esa dependencia no lineal se "
                 f"detecta con la correlación entre (Ȳ − μ)² y S², que vale {f(uni['Corr_desvio2_con_S2'], 3)} en "
                 f"la uniforme y {f(nor['Corr_desvio2_con_S2'], 3)} en la normal.")
    parrafo(doc, f"En la uniforme se obtuvo r = {f(uni['Corr_empirica'], 4)}, a {f(uni['z_vs_0'], 2)} errores "
                 f"estándar de 0. Se reporta sin eliminarlo: al repetir el experimento con {n_semillas} semillas "
                 f"distintas, la media de r fue {f(uni['Media_r_semillas_extra'], 4)} con una desviación de "
                 f"{f(uni['DE_r_semillas_extra'], 4)}, de modo que el valor observado es una fluctuación poco "
                 "frecuente del azar y no un error. También se comprobó que, cuando Ȳ y S² son dependientes, el "
                 f"error de r ({f(uni['EE_r_bajo_rho0'], 4)}) es mayor que el habitual 1/√B "
                 f"({f(uni['EE_r_si_independientes'], 4)}). En la exponencial la dependencia es fuerte y "
                 f"positiva: r = {f(ex['Corr_empirica'], 3)} frente a {f(ex['Corr_teorica'], 3)} teórico. La "
                 "independencia de Ȳ y S² es una **propiedad de la normal**, no un hecho general.")
    figura(doc, FIGURAS / "figura_B2_correlacion.png", "Figura 2",
           "Pares (Ȳ, S²) de 3 000 réplicas elegidas al azar y media de S² dentro de 20 grupos de Ȳ (todas las "
           "réplicas). Normal: curva plana (independencia). Uniforme: arco con r ≈ 0 (dependencia no lineal). "
           "Exponencial: crecimiento (dependencia positiva). Los ejes verticales difieren entre paneles.",
           ancho_cm=15.5)

    titulo(doc, "4.3 Diferencia de medias e inversión del orden", 2)
    tabla(doc, ["Cantidad", "Teórico", "Simulado", "EE_MC", "z_MC"], [
        ["Media de D (ms)", f(b3["Media_teorica"], 3), f(b3["Media_simulada"], 3), "—", "—"],
        ["Error estándar de D (ms)", f(b3["EE_teorico"], 3), f(b3["EE_empirico"], 3), "—", "—"],
        ["P(D > 0): A parece más lenta que B", f(b3["P_teorica_D_mayor_0"]), f(b3["P_simulada_D_mayor_0"]),
         f(b3["EE_MC"]), f(b3["z_MC"], 2)],
        ["P(S²_A < S²_B): A parece más estable que B", f(b3["P_teorica_S2A_menor_S2B"]),
         f(b3["P_simulada_S2A_menor_S2B"]), f(b3["EE_MC_S2"]), f(b3["z_MC_S2"], 2)],
    ], "Tabla 4", "Diferencia D = Ȳ_A − Ȳ_B y probabilidades de que la comparación muestral invierta el orden real. "
                  "La segunda probabilidad se obtiene de la F: S²_A < S²_B si y solo si F < σ²_B/σ²_A = 0.5625.",
          [6.4, 2.2, 2.2, 1.8, 1.6])
    parrafo(doc, f"La distribución simulada de D coincide con N(−4, 55) (Figura 3) y P(D > 0) simulada "
                 f"({f(b3['P_simulada_D_mayor_0'])}) concuerda con la teórica ({f(b3['P_teorica_D_mayor_0'])}). "
                 "Aunque A es en realidad 4 ms más rápida, en casi **3 de cada 10** comparaciones con estos "
                 "tamaños de muestra A parecerá más lenta. Del mismo modo, aunque A es menos estable "
                 f"(σ_A = 20 > σ_B = 15), en un {f(100 * b3['P_teorica_S2A_menor_S2B'], 1)} % de las comparaciones "
                 "sus mediciones parecerán más estables.")
    figura(doc, FIGURAS / "figura_B3_diferencia.png", "Figura 3",
           "Histograma de D = Ȳ_A − Ȳ_B con su normal teórica N(−4, 55). El área rayada a la derecha de 0 es "
           "P(D > 0).", ancho_cm=12.0)

    # 5 ---------------------------------------------------------------------
    titulo(doc, "5. Interpretación")
    vinetas(doc, [
        "**El precio de estimar σ.** Con 10 mediciones, el intervalo Ȳ ± 1.96·S/√n contiene a μ solo con "
        f"probabilidad P(|T₉| ≤ 1.96) = {f(cobertura_t, 3)}, no 0.95. Para conservar el 95 % hay que usar el "
        f"cuantil de la t, {f(t975, 3)}, en lugar de {f(z975, 3)}: el margen es {f(100 * (t975 / z975 - 1), 0)} % "
        "más ancho. Usar la normal con muestras pequeñas **subestima las colas**.",
        "**La variabilidad también varía.** Con n = 10 y σ = 20 ms, el 90 % central de S² va de "
        f"{f(s2_lo, 0)} a {f(s2_hi, 0)} ms², es decir, la desviación estimada puede salir entre "
        f"{f(s2_lo ** 0.5, 1)} y {f(s2_hi ** 0.5, 1)} ms. Una sola muestra pequeña da una idea imprecisa de la "
        "estabilidad del servicio.",
        "**Comparar dos implementaciones con pocas mediciones es arriesgado.** Tanto la comparación de medias "
        f"(P(D > 0) ≈ {f(b3['P_teorica_D_mayor_0'], 2)}) como la de variabilidades "
        f"(P(S²_A < S²_B) ≈ {f(b3['P_teorica_S2A_menor_S2B'], 2)}) pueden invertir el orden real. Las leyes t y "
        "F permiten cuantificar ese riesgo y son la base de los intervalos y contrastes de las Unidades III y IV.",
    ])

    # 6 ---------------------------------------------------------------------
    titulo(doc, "6. Limitaciones")
    vinetas(doc, [
        "Las leyes χ², t y F y la independencia de Ȳ y S² son **exactas solo bajo normalidad**. Las latencias "
        "reales suelen ser asimétricas (como la exponencial), y entonces Ȳ y S² están correlacionadas y T no "
        "sigue exactamente una t.",
        "La ji cuadrada de S² y el cociente F son **muy sensibles a la falta de normalidad** (dependen de la "
        "curtosis), mucho más que la t, que es relativamente robusta para la media.",
        "Se supuso independencia dentro y entre muestras; mediciones tomadas en el mismo periodo de carga pueden "
        "estar correlacionadas.",
        "Los parámetros son conocidos porque los datos son sintéticos; con datos reales σ²_A/σ²_B es desconocido. "
        "Tampoco se supuso igualdad de varianzas (la t combinada no aplica; se usaría Welch).",
        f"B es finito: las probabilidades simuladas tienen un error de ±{f(2 * b1['EE_MC'].max(), 4)} "
        "(dos EE_MC) y los cuantiles empíricos también tienen error de simulación.",
    ])

    # 7 ---------------------------------------------------------------------
    titulo(doc, "7. Conclusiones")
    vinetas(doc, [
        "Los pivotes Q, T y F siguen exactamente χ²₉, t₉ y F₉,₁₄: momentos, cuantiles .95 y colas concuerdan "
        "con la simulación dentro del error Monte Carlo.",
        "Los grados de libertad son n − 1, y el orden del numerador y el denominador en F importa.",
        "Bajo normalidad Ȳ y S² son independientes; una correlación cercana a cero no basta para afirmarlo, "
        "como muestra la población uniforme.",
        "D = Ȳ_A − Ȳ_B sigue N(−4, 55) y P(D > 0) ≈ 0.29: con estas muestras, la comparación de medias se "
        "invierte con frecuencia.",
        "**Recomendación:** con muestras pequeñas y σ desconocida, usar los cuantiles de la t (y de la F para "
        "comparar variabilidades), verificar la normalidad antes de confiar en χ² y F, y aumentar n cuando se "
        "comparen implementaciones.",
    ])

    referencias(doc)
    anexo_reproducibilidad(doc, "proyecto_B.py", meta, [
        "tablas/tabla_B1_pivotes.csv", "tablas/tabla_B2_correlacion.csv", "tablas/tabla_B3_diferencia.csv",
        "tablas/metadatos_B.txt", "figuras/figura_B1_pivotes.png", "figuras/figura_B2_correlacion.png",
        "figuras/figura_B3_diferencia.png"])

    ruta_pdf = guardar_y_exportar(doc, PROYECTO / "informe" / "Informe_Proyecto_B.docx")
    print(f"Informe generado: {ruta_pdf} ({contar_paginas_pdf(ruta_pdf)} páginas en total)")


if __name__ == "__main__":
    main()
