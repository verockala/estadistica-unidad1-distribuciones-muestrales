"""Genera el informe del Proyecto A (.docx + .pdf) a partir de las tablas y figuras del proyecto."""

from __future__ import annotations

import pandas as pd

from informe_comun import (RAIZ, anexo_reproducibilidad, contar_paginas_pdf, crear_documento, ecuacion,
                           entero, f, figura, guardar_y_exportar, leer_metadatos, parrafo, portada,
                           referencias, tabla, titulo, vinetas)

PROYECTO = RAIZ / "02_entregables" / "proyecto_A_media_TLC"
TABLAS, FIGURAS = PROYECTO / "tablas", PROYECTO / "figuras"


def main() -> None:
    a1 = pd.read_csv(TABLAS / "tabla_A1_centro_dispersion.csv")
    a2 = pd.read_csv(TABLAS / "tabla_A2_colas.csv")
    a3 = pd.read_csv(TABLAS / "tabla_A3_forma.csv")
    a4 = pd.read_csv(TABLAS / "tabla_A4_efecto_B.csv")
    meta = leer_metadatos(TABLAS / "metadatos_A.txt")
    B = int(meta["Repeticiones B"])

    exp = a2[a2["Poblacion"] == "Exponencial"].set_index("n")
    nor = a2[a2["Poblacion"] == "Normal"].set_index("n")
    p_normal = float(a2["P_normal_1_menos_Phi2"].iloc[0])
    razon = {n: exp.loc[n, "P_exacta"] / p_normal for n in exp.index}
    err_rel_max = a1["Error_relativo_EE_pct"].abs().max()
    z_max = a2["z_MC_sim_vs_exacta"].abs().max()
    ee_mc_min, ee_mc_max = a4["EE_MC"].iloc[-1], a4["EE_MC"].iloc[0]
    b_min, b_max = int(a4["B"].iloc[0]), int(a4["B"].iloc[-1])
    p_exacta_25 = float(a4["P_exacta"].iloc[0])

    doc = crear_documento()
    portada(doc, "Proyecto A: la media muestral y el Teorema del Límite Central",
            "Laboratorio de confiabilidad de un servicio computacional")

    # 1 ---------------------------------------------------------------------
    titulo(doc, "1. Introducción y objetivo")
    parrafo(doc, "Cuando se mide el tiempo de respuesta de un servicio web, el promedio de unas pocas "
                 "mediciones cambia de una muestra a otra. Este proyecto responde, para el caso de la "
                 "media muestral, la pregunta guía del laboratorio: **¿qué tan precisos y confiables son los "
                 "estadísticos que resumen el rendimiento de un servicio computacional?**")
    parrafo(doc, "Se simulan latencias de dos poblaciones con la misma media (100 ms) pero distinta forma: "
                 "una normal y una exponencial, esta última con la asimetría típica de los tiempos de espera. "
                 "Se estudia cómo se distribuye Ȳ, cuánto varía (error estándar), cuándo es válida la "
                 "aproximación normal del Teorema del Límite Central (TLC) en la cola P(Uₙ > 2) y se separa "
                 "el efecto del tamaño de muestra n del efecto del número de repeticiones B.")

    # 2 ---------------------------------------------------------------------
    titulo(doc, "2. Modelo y conceptos")
    parrafo(doc, "**Población y parámetros.** Los datos son sintéticos, por lo que los parámetros verdaderos "
                 "son conocidos (Tabla 1). **Muestra aleatoria:** Y₁, …, Yₙ independientes e idénticamente "
                 "distribuidas (iid). **Estadísticos:** la media muestral Ȳ y su versión estandarizada Uₙ.")
    tabla(doc, ["Población", "Modelo", "μ (ms)", "σ (ms)", "Asimetría de Y", "Observación"], [
        ["Normal", "N(100, 20²)", "100", "20", "0", "Simétrica. P(Y < 0) = Φ(−5) ≈ 2.9 × 10⁻⁷: no se recorta"],
        ["Exponencial", "Exp(media = 100)", "100", "100", "2", "Asimetría positiva; cola derecha larga"],
    ], "Tabla 1", "Poblaciones simuladas. Convención: N(media, varianza).", [2.4, 2.8, 1.4, 1.4, 2.2, 6.2])
    parrafo(doc, "**Resultados teóricos utilizados.** Para cualquier población iid con varianza finita "
                 "(no se requiere normalidad):")
    ecuacion(doc, "E(Ȳ) = μ,     Var(Ȳ) = σ²/n,     EE(Ȳ) = σ/√n,     Uₙ = (Ȳ − μ) / (σ/√n)")
    vinetas(doc, [
        "**Población normal (Teorema 7.1):** Ȳ ~ N(μ, σ²/n) y Uₙ ~ N(0, 1) **exactamente**, para todo n. "
        "Luego P(Uₙ > 2) = 1 − Φ(2) = " + f(p_normal, 5) + ".",
        "**Población exponencial:** la suma W = ΣYᵢ ~ Gamma(forma n, escala 100), de modo que la probabilidad "
        "exacta es P(Uₙ > 2) = P(W > 100n + 200√n).",
        "**TLC (Teorema 7.4):** si 0 < σ² < ∞, Uₙ converge en distribución a N(0, 1). Es una **aproximación** "
        "para n grande; no convierte los datos individuales en normales.",
    ])
    parrafo(doc, "**Supuestos:** independencia entre observaciones, idéntica distribución y varianza finita. "
                 "El modelo normal es una idealización (admite latencias negativas con probabilidad "
                 "despreciable); por indicación de la consigna no se recortan esos valores.")

    # 3 ---------------------------------------------------------------------
    titulo(doc, "3. Método")
    vinetas(doc, [
        f"**Diseño Monte Carlo:** para cada población y cada n ∈ {{5, 25, 100}} se generan B = {entero(B)} "
        "muestras iid (el doble del mínimo exigido de 10 000), es decir, una matriz de B × n observaciones.",
        "**Por muestra** se calcula Ȳ y Uₙ. El **EE empírico** es la desviación estándar (con n − 1) de las "
        "B medias; se compara con el **EE teórico** σ/√n.",
        "**Probabilidad de cola:** r̂ = proporción de réplicas con Uₙ > 2. Su incertidumbre se reporta con el "
        "error estándar Monte Carlo y se mide la discrepancia con la probabilidad exacta mediante z_MC:",
    ])
    ecuacion(doc, "EE_MC = √( r̂(1 − r̂) / B ),          z_MC = (r̂ − P_exacta) / EE_MC")
    parrafo(doc, "Si |z_MC| ≤ 2, la diferencia entre simulación y teoría es compatible con el azar de la "
                 "simulación. **Efecto de B:** con n = 25 (exponencial) se repite el cálculo con "
                 f"B ∈ {{{', '.join(entero(b) for b in a4['B'])}}}. **Software:** Python {meta['Python']}, "
                 f"NumPy {meta['NumPy']} (generador PCG64, semilla {meta['Semilla'].split()[0]}), "
                 f"SciPy {meta['SciPy']} (normal y gamma exactas) y Matplotlib {meta['Matplotlib']}.")

    # 4 ---------------------------------------------------------------------
    titulo(doc, "4. Resultados")
    titulo(doc, "4.1 Centro, dispersión y forma de Ȳ", 2)
    filas = []
    for (_, r1), (_, r3) in zip(a1.iterrows(), a3.iterrows()):
        filas.append([r1["Poblacion"], str(int(r1["n"])), f(r1["Media_simulada"], 3), f(r1["EE_teorico"], 3),
                      f(r1["EE_empirico"], 3), f(r1["Error_relativo_EE_pct"], 2) + " %",
                      f(r3["Asimetria_teorica"], 3), f(r3["Asimetria_simulada"], 3)])
    tabla(doc, ["Población", "n", "Media simulada", "EE teórico", "EE empírico", "Error rel. EE",
                "Asimetría teórica", "Asimetría simulada"], filas, "Tabla 2",
          f"Media, error estándar y asimetría de Ȳ (B = {entero(B)}). Media teórica: 100 ms en todos los casos. "
          "Asimetría teórica de Ȳ = asimetría de Y / √n.", [2.3, 1.0, 2.0, 1.8, 1.9, 1.9, 2.0, 2.0])
    parrafo(doc, f"En los seis escenarios la media simulada está a menos de 0.2 ms de μ = 100 y el EE empírico "
                 f"difiere del teórico en menos de {f(err_rel_max, 1)} %. Al cuadruplicar n (de 25 a 100) el "
                 "error estándar se reduce a la mitad (4 → 2 ms en la normal; 20 → 10 ms en la exponencial), "
                 "como predice σ/√n. Es importante no confundir la dispersión de los datos (σ) con la de sus "
                 "promedios (σ/√n). La asimetría de Ȳ en la población exponencial decrece como 2/√n "
                 f"({f(a3.iloc[3]['Asimetria_teorica'], 2)} → {f(a3.iloc[5]['Asimetria_teorica'], 2)}): la forma "
                 "se acerca a la normal, aunque no llega a serlo (Figura 1).")
    figura(doc, FIGURAS / "figura_A1_medias.png", "Figura 1", ancho_cm=14.0, leyenda=
           "Histogramas de las B medias simuladas con la densidad normal N(μ, σ²/n) superpuesta. Fila superior: "
           "población normal (ajuste exacto). Fila inferior: población exponencial (asimetría que disminuye con n).")

    titulo(doc, "4.2 Estandarización y contraste de colas", 2)
    filas = []
    for _, r in a2.iterrows():
        filas.append([r["Poblacion"], str(int(r["n"])), f(r["P_simulada"]), f(r["EE_MC"]),
                      f(r["z_MC_sim_vs_exacta"], 2), f(r["P_exacta"]), f(r["P_normal_1_menos_Phi2"]),
                      f(r["P_exacta"] / r["P_normal_1_menos_Phi2"], 2)])
    tabla(doc, ["Población", "n", "Prob. simulada", "EE_MC", "z_MC", "Prob. exacta", "1 − Φ(2)",
                "Exacta / normal"], filas, "Tabla 3",
          "P(Uₙ > 2): simulación, error Monte Carlo, probabilidad exacta (normal: Teorema 7.1; exponencial: "
          "Gamma) y aproximación normal del TLC.", [2.3, 1.0, 2.1, 1.6, 1.4, 2.0, 1.7, 2.0])
    parrafo(doc, f"En todos los casos |z_MC| ≤ {f(z_max, 2)}, de modo que la simulación concuerda con la "
                 "probabilidad exacta dentro del error Monte Carlo. Esto **valida el código**. En la población "
                 "normal, la probabilidad exacta coincide con 1 − Φ(2) para todo n, incluso n = 5, porque allí "
                 "la normalidad de Uₙ es exacta (Figura 2, fila superior). Para n = 5 se obtuvo "
                 f"z_MC = {f(nor.loc[5, 'z_MC_sim_vs_exacta'], 2)}: es una fluctuación aleatoria esperable y se "
                 "reporta sin eliminarla.")
    parrafo(doc, "En la población exponencial la aproximación normal **subestima la cola derecha**: la "
                 f"probabilidad exacta es {f(razon[5], 2)} veces 1 − Φ(2) con n = 5, {f(razon[25], 2)} veces con "
                 f"n = 25 y todavía {f(razon[100], 2)} veces con n = 100. El TLC funciona bien en el centro de la "
                 "distribución mucho antes que en las colas, como se observa en la fila inferior de la Figura 2, "
                 "donde la densidad exacta (vía Gamma) sigue al histograma mejor que N(0, 1).")
    figura(doc, FIGURAS / "figura_A2_estandarizadas.png", "Figura 2", ancho_cm=14.0, leyenda=
           "Histogramas de Uₙ en una escala común, con N(0, 1) superpuesta; en la exponencial se agrega la "
           "densidad exacta obtenida de la Gamma. La línea punteada marca el umbral u = 2.")

    titulo(doc, "4.3 Efecto separado de n y de B", 2)
    filas = []
    for _, r in a4.iterrows():
        filas.append([entero(r["B"]), f(r["P_simulada"]), f(r["EE_MC"]), f(r["Abs_sim_menos_exacta"]),
                      f(r["EE_empirico"], 3)])
    tabla(doc, ["B", "Prob. simulada", "EE_MC", "|simulada − exacta|", "EE empírico de Ȳ"], filas, "Tabla 4",
          f"Exponencial con n = 25 fijo y B variable. Valores teóricos: P exacta = {f(p_exacta_25)}, "
          f"1 − Φ(2) = {f(p_normal)}, EE teórico = 20 ms.", [2.4, 2.8, 2.4, 3.4, 3.4])
    parrafo(doc, "**n y B responden preguntas distintas.** El tamaño de muestra n define **qué** se estudia: "
                 "la ley de Ȳ. Al crecer n cambian el error estándar (σ/√n), la asimetría y el error de la "
                 "aproximación normal (Figura 3a). El número de repeticiones B define **con qué precisión** se "
                 f"estima esa ley por simulación: al pasar de B = {entero(b_min)} a B = {entero(b_max)} el EE_MC "
                 f"baja de {f(ee_mc_max)} a {f(ee_mc_min)}, aproximadamente 10 veces (√100), mientras que la "
                 "probabilidad exacta y el EE teórico no cambian (Tabla 4).")
    parrafo(doc, f"La Figura 3b muestra la consecuencia más importante: al aumentar B, la estimación converge a la "
                 f"probabilidad **exacta** ({f(p_exacta_25)}), no a 1 − Φ(2). **Aumentar B no corrige el error "
                 "de la aproximación normal; solo un n mayor lo reduce.**")
    figura(doc, FIGURAS / "figura_A3_efecto_n_y_B.png", "Figura 3", ancho_cm=15.5, leyenda=
           "(a) P(Uₙ > 2) exacta para la exponencial en función de n, con las estimaciones simuladas ± 1.96·EE_MC. "
           "(b) Con n = 25 fijo, las estimaciones se concentran alrededor de la probabilidad exacta al crecer B.")

    # 5 ---------------------------------------------------------------------
    titulo(doc, "5. Interpretación")
    vinetas(doc, [
        "**Precisión del promedio.** El error estándar de la latencia media depende de σ y de n, no de la forma "
        "de la población. Para reducirlo a la mitad hay que **cuadruplicar** el número de mediciones.",
        "**Confiabilidad de la aproximación normal.** Para latencias asimétricas, usar la normal para calcular "
        "la probabilidad de un promedio anormalmente alto lleva a subestimar el riesgo: con n = 25 el evento "
        f"es {f(razon[25], 2)} veces más probable de lo que indica la normal. La regla \"n > 30\" es una "
        "orientación, no una garantía, sobre todo en las colas.",
        "**Validación computacional.** La concordancia entre simulación, gamma exacta y teoría (|z_MC| ≤ 2) "
        "confirma que el código y los supuestos son coherentes.",
    ])

    # 6 ---------------------------------------------------------------------
    titulo(doc, "6. Limitaciones")
    vinetas(doc, [
        "Los datos son sintéticos: en un servicio real μ y σ son desconocidos y deben estimarse, lo que agrega "
        "variabilidad (por ejemplo, el uso de S en lugar de σ lleva a la distribución t).",
        "Se supone independencia: las latencias reales suelen estar correlacionadas en el tiempo (picos de carga), "
        "lo que invalidaría Var(Ȳ) = σ²/n.",
        "La normal es una idealización y la exponencial un modelo simple; poblaciones con colas más pesadas o "
        "varianza infinita pueden requerir n mucho mayores o hacer que el TLC no se aplique directamente.",
        f"B es finito: cada probabilidad simulada tiene un error de alrededor de ±{f(2 * a2['EE_MC'].max(), 4)} "
        "(dos errores estándar Monte Carlo).",
    ])

    # 7 ---------------------------------------------------------------------
    titulo(doc, "7. Conclusiones")
    vinetas(doc, [
        "E(Ȳ) = μ y EE(Ȳ) = σ/√n se verificaron en ambas poblaciones, con o sin normalidad.",
        "En la población normal, Ȳ es normal exactamente para todo n; en la exponencial, solo aproximadamente "
        "y la aproximación mejora con n.",
        "La cola P(Uₙ > 2) converge lentamente: incluso con n = 100 la normal subestima la probabilidad exacta.",
        "n controla la ley de Ȳ; B controla la precisión de la simulación. Ambos efectos son independientes.",
        "**Recomendación:** para latencias asimétricas, calcular las probabilidades de cola con la distribución "
        "exacta o por simulación, y no solo con la aproximación normal.",
    ])

    referencias(doc)
    anexo_reproducibilidad(doc, "proyecto_A.py", meta, [
        "tablas/tabla_A1_centro_dispersion.csv", "tablas/tabla_A2_colas.csv", "tablas/tabla_A3_forma.csv",
        "tablas/tabla_A4_efecto_B.csv", "tablas/metadatos_A.txt", "figuras/figura_A1_medias.png",
        "figuras/figura_A2_estandarizadas.png", "figuras/figura_A3_efecto_n_y_B.png"])

    ruta_pdf = guardar_y_exportar(doc, PROYECTO / "informe" / "Informe_Proyecto_A.docx")
    print(f"Informe generado: {ruta_pdf} ({contar_paginas_pdf(ruta_pdf)} páginas en total)")


if __name__ == "__main__":
    main()
