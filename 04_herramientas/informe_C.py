"""Genera el informe del Proyecto C (.docx + .pdf) a partir de las tablas y figuras del proyecto."""

from __future__ import annotations

import math

import pandas as pd
from scipy import stats

from informe_comun import (RAIZ, anexo_reproducibilidad, contar_paginas_pdf, crear_documento, ecuacion,
                           entero, f, figura, guardar_y_exportar, leer_metadatos, parrafo, portada,
                           referencias, tabla, titulo, vinetas)

PROYECTO = RAIZ / "02_entregables" / "proyecto_C_binomial_tamano"
TABLAS, FIGURAS = PROYECTO / "tablas", PROYECTO / "figuras"


SUPERINDICES = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def num(valor: float, decimales: int = 4) -> str:
    """Decimales fijos; si el valor es tan chico que se vería como 0, usa notación científica."""
    if valor != 0 and abs(valor) < 0.5 * 10 ** (-decimales):
        exponente = math.floor(math.log10(abs(valor)))
        mantisa = valor / 10 ** exponente
        return f"{mantisa:.1f} × 10{str(exponente).translate(SUPERINDICES)}".replace("-", "−")
    return f(valor, decimales)


def fila_de(df: pd.DataFrame, p: float, n: int) -> pd.Series:
    return df[(df["p"].round(2) == round(p, 2)) & (df["n"] == n)].iloc[0]


def main() -> None:
    c1 = pd.read_csv(TABLAS / "tabla_C1_probabilidades.csv")
    c2 = pd.read_csv(TABLAS / "tabla_C2_errores_criterio.csv")
    c3 = pd.read_csv(TABLAS / "tabla_C3_tamano_muestra.csv")
    c4 = pd.read_csv(TABLAS / "tabla_C4_exploracion_k.csv")
    meta = leer_metadatos(TABLAS / "metadatos_C.txt")
    B = int(meta["Repeticiones B"])
    B_dis = int(meta["B diseño de n"])

    # --- Valores derivados (todos salen de los CSV) -------------------------
    z_max_c1 = c1["z_MC_sim_vs_exacta"].abs().max()
    z_max_c3 = c3["z_MC_sim_vs_teorica"].abs().max()
    n_z_max_c3 = int(c3.loc[c3["z_MC_sim_vs_teorica"].abs().idxmax(), "n"])
    comparaciones = len(c1) + len(c3)
    z_max_total = max(z_max_c1, z_max_c3)
    prob_al_menos_una = 1 - (1 - 2 * stats.norm.sf(z_max_total)) ** comparaciones

    err_sin_min, err_sin_max = c2["Error_abs_sin_correccion"].min(), c2["Error_abs_sin_correccion"].max()
    mejora_todas = (c2["Correccion_mejora"] == "Sí").all()
    r_02_25 = fila_de(c2, 0.02, 25)
    r_02_100 = fila_de(c2, 0.02, 100)
    r_02_500 = fila_de(c2, 0.02, 500)
    r_50_25 = fila_de(c2, 0.50, 25)
    p_02_25 = fila_de(c1, 0.02, 25)
    veces_subestima = p_02_25["P_exacta"] / p_02_25["P_normal_sin_correccion"]

    total_k = int(c4["k_evaluados"].sum())
    total_no_mejora = int(c4["k_correccion_no_mejora"].sum())
    casos_no_mejora = c4[c4["k_correccion_no_mejora"] > 0]
    e4_02_25 = fila_de(c4, 0.02, 25)
    # Probabilidad exacta del primer caso donde la corrección no mejora (para describir la cola)
    caso = casos_no_mejora.iloc[0]
    k_caso = int(str(caso["Valores_k_no_mejora"]).split()[0])
    prob_caso = float(stats.binom.sf(k_caso - 1, int(caso["n"]), float(caso["p"])))
    # Órdenes de magnitud de mejora con p = 0.50
    p50 = c2[c2["p"].round(2) == 0.50]
    ordenes = [math.log10(s / c) for s, c in zip(p50["Error_abs_sin_correccion"], p50["Error_abs_con_correccion"])]
    e4_50_500 = fila_de(c4, 0.50, 500)

    diseno = {par.split("=")[0].strip(): par.split("=")[1].strip()
              for par in meta["Diseño de n"].split(",")}
    n_real = float(diseno["n real"])
    n_dis = int(diseno["n"])
    z975 = float(diseno["z"])
    r96 = c3[c3["n"] == n_dis - 1].iloc[0]
    r97 = c3[c3["n"] == n_dis].iloc[0]
    dif_sim = r97["P_simulada"] - r96["P_simulada"]
    ee_dif = math.sqrt(r96["EE_MC"] ** 2 + r97["EE_MC"] ** 2)

    doc = crear_documento()
    portada(doc, "Proyecto C: aproximación normal a la binomial y diseño del tamaño de muestra",
            "Laboratorio de confiabilidad de un servicio computacional")

    # 1 ---------------------------------------------------------------------
    titulo(doc, "1. Introducción y objetivo")
    parrafo(doc, "Un servicio computacional recibe n solicitudes y cada una puede fallar. El número de fallos "
                 "es la base de alarmas y acuerdos de nivel de servicio. Este proyecto responde, para conteos "
                 "de fallos y para el diseño de mediciones, la pregunta guía del laboratorio: **¿qué tan "
                 "precisos y confiables son los estadísticos que resumen el rendimiento de un servicio "
                 "computacional?**")
    parrafo(doc, "Se estudian dos preguntas concretas: (1) ¿cuándo la distribución normal aproxima bien la "
                 "probabilidad de observar \"demasiados\" fallos, y cuánto ayuda la corrección de continuidad?; "
                 "(2) ¿cuántas mediciones de latencia hacen falta para estimar la latencia media con un error "
                 "máximo de 4 ms y probabilidad de al menos 0.95?")

    # 2 ---------------------------------------------------------------------
    titulo(doc, "2. Modelo y conceptos")
    parrafo(doc, "**Población y parámetros.** Cada solicitud i se modela como Xᵢ ~ Bernoulli(p), con Xᵢ = 1 si "
                 "falla. Con n solicitudes independientes, el número de fallos es **Y = ΣXᵢ ~ Bin(n, p)**, con "
                 "p ∈ {0.02, 0.10, 0.50} y n ∈ {25, 100, 500} (9 pares). Los parámetros n y p son conocidos "
                 "porque los datos son sintéticos.")
    ecuacion(doc, "E(Y) = np,     Var(Y) = npq  (q = 1 − p),     k = ⌈ np + √(npq) ⌉")
    parrafo(doc, "El umbral k representa una alarma: \"más fallos que lo esperado más una desviación estándar\". "
                 "Como Y es una suma de variables iid, el **TLC** justifica la aproximación "
                 "**Y ≈ W ~ N(np, npq)** para n grande. Como Y es discreta y W continua, la **corrección de "
                 "continuidad** asigna a cada valor entero el intervalo de ancho 1 centrado en él (Tabla 1).")
    tabla(doc, ["Evento discreto", "Evento continuo aproximante", "Uso en este proyecto"], [
        ["Y ≥ a", "W ≥ a − 0.5", "P(Y ≥ k): alarma de fallos"],
        ["Y ≤ b", "W ≤ b + 0.5", "—"],
        ["Y = a", "a − 0.5 ≤ W ≤ a + 0.5", "Barras de la Figura 1"],
    ], "Tabla 1", "Traducción de eventos con corrección de continuidad (Wackerly et al., §7.5).", [4.0, 5.0, 5.5])
    parrafo(doc, "**Criterio de §7.5.** La aproximación se considera apropiada si p ± 3√(pq/n) queda dentro de "
                 "(0, 1), lo que equivale a **n > 9·máx(p, q)/mín(p, q)**: n > 441 para p = 0.02, n > 81 para "
                 "p = 0.10 y n > 9 para p = 0.50. Es una regla práctica, no una cota del error.")
    parrafo(doc, "**Diseño del tamaño de muestra.** Si las latencias son N(μ, σ²) con σ = 20 ms conocida, por el "
                 "Teorema 7.1 Ȳ ~ N(μ, σ²/n) exactamente, y:")
    ecuacion(doc, "P(|Ȳ − μ| ≤ d) = 2Φ(d√n / σ) − 1 ≥ 0.95   ⇔   n ≥ (z₀.₉₇₅ · σ / d)²")
    parrafo(doc, "**Supuestos:** solicitudes independientes con la misma probabilidad de fallo p; para el diseño "
                 "de n, población normal con σ conocida y observaciones iid.")

    # 3 ---------------------------------------------------------------------
    titulo(doc, "3. Método")
    vinetas(doc, [
        f"**Probabilidad exacta:** P(Y ≥ k) = 1 − P(Y ≤ k − 1), calculada con *binom.sf(k − 1, n, p)* de SciPy "
        "(*binom.sf(k)* daría P(Y > k), un error frecuente).",
        "**Aproximaciones normales:** P(W ≥ k) sin corrección y P(W ≥ k − 0.5) con corrección, con "
        "W ~ N(np, npq).",
        f"**Simulación:** para cada par se generan B = {entero(B)} conteos Y ~ Bin(n, p) y se calcula la "
        "proporción r̂ con Y ≥ k, su error estándar Monte Carlo EE_MC = √(r̂(1 − r̂)/B) y "
        "z_MC = (r̂ − P_exacta)/EE_MC (|z_MC| ≤ 2 indica concordancia).",
        "**Cálculo de k:** en 4 pares, np + √(npq) es un entero exacto (k = 4, 13, 15 y 55). Para que un error "
        "de redondeo de punto flotante no produzca k + 1, el valor se redondea a 9 decimales antes de ⌈·⌉.",
        "**Exploración de todos los k:** para estudiar si la corrección siempre mejora, se repite la comparación "
        "para todo k = 1, …, n con 10⁻⁴ ≤ P(Y ≥ k) ≤ 1 − 10⁻⁴ (fuera de ese rango ambos errores son nulos).",
        f"**Diseño de n:** se generan B = {entero(B_dis)} muestras completas de N(100, 20²) para cada "
        f"n ∈ {{{', '.join(str(int(n)) for n in c3['n'])}}} y se estima P(|Ȳ − 100| ≤ 4).",
        f"**Software:** Python {meta['Python']}, NumPy {meta['NumPy']} (PCG64, semilla "
        f"{meta['Semilla'].split()[0]}), SciPy {meta['SciPy']}, Matplotlib {meta['Matplotlib']}.",
    ])

    # 4 ---------------------------------------------------------------------
    titulo(doc, "4. Resultados")
    titulo(doc, "4.1 Probabilidad de alarma P(Y ≥ k)", 2)
    filas = [[f"{r['p']:.2f}", str(int(r["n"])), str(int(r["k"])), f(r["P_exacta"]),
              f(r["P_normal_sin_correccion"]), f(r["P_normal_con_correccion"]), f(r["P_simulada"]),
              f(r["EE_MC"]), f(r["z_MC_sim_vs_exacta"], 2)] for _, r in c1.iterrows()]
    tabla(doc, ["p", "n", "k", "Exacta", "Normal sin corr.", "Normal con corr.", "Simulada", "EE_MC", "z_MC"],
          filas, "Tabla 2", f"P(Y ≥ k) por los cuatro métodos (B = {entero(B)}).",
          [1.1, 1.1, 1.1, 1.8, 2.1, 2.1, 1.8, 1.6, 1.4])
    parrafo(doc, f"La simulación concuerda con la probabilidad exacta en los nueve pares (|z_MC| ≤ "
                 f"{f(z_max_c1, 2)}), lo que valida tanto el código como la traducción del evento Y ≥ k. La "
                 "normal **sin** corrección subestima la probabilidad en todos los casos. El caso extremo es "
                 f"p = 0.02, n = 25: la normal da {f(p_02_25['P_normal_sin_correccion'])}, cuando la "
                 f"probabilidad real es {f(p_02_25['P_exacta'])} ({f(veces_subestima, 1)} veces mayor).")

    titulo(doc, "4.2 Errores de aproximación y criterio de §7.5", 2)
    filas = [[f"{r['p']:.2f}", str(int(r["n"])), entero(round(r["Umbral_criterio"])), r["Cumple_criterio"],
              f(r["Error_abs_sin_correccion"]), num(r["Error_abs_con_correccion"], 5),
              f(r["Error_rel_sin_correccion_pct"], 1) + " %", num(r["Error_rel_con_correccion_pct"], 2) + " %",
              r["Correccion_mejora"]] for _, r in c2.iterrows()]
    tabla(doc, ["p", "n", "Umbral (n >)", "¿Cumple?", "|Error| sin corr.", "|Error| con corr.",
                "Error rel. sin corr.", "Error rel. con corr.", "¿Mejora?"], filas, "Tabla 3",
          "Errores absolutos y relativos respecto de la probabilidad exacta, y verificación del criterio de §7.5.",
          [1.0, 1.0, 1.6, 1.5, 1.9, 1.9, 1.9, 1.9, 1.5])
    parrafo(doc, f"Sin corrección, el error absoluto va de {f(err_sin_min)} a {f(err_sin_max)}; con corrección "
                 f"se reduce en {'los nueve' if mejora_todas else 'la mayoría de los'} pares, con mejoras de "
                 f"{f(min(ordenes), 1)} a {f(max(ordenes), 1)} órdenes de magnitud cuando p = 0.50 (Figura 2). Donde el criterio no se cumple, el "
                 "error relativo corregido sigue siendo grande: "
                 f"{f(r_02_25['Error_rel_con_correccion_pct'], 1)} % para p = 0.02, n = 25. Además, **el criterio "
                 "no es una cota del error** y el error no siempre baja al aumentar n: con p = 0.02, el par "
                 f"n = 100 (no cumple) tiene un error corregido de {f(r_02_100['Error_abs_con_correccion'], 5)}, "
                 f"menor que el del par n = 500 (sí cumple), {f(r_02_500['Error_abs_con_correccion'], 5)}. Esto "
                 "ocurre porque k es entero y su posición relativa a la masa cambia de un n a otro.")
    figura(doc, FIGURAS / "figura_C1_binomial_vs_normal.png", "Figura 1",
           "Masas binomiales (barras de ancho 1) con la normal aproximante N(np, npq). En azul oscuro, el evento "
           "Y ≥ k; la línea punteada marca el límite corregido k − 0.5. En naranja claro, la masa normal "
           "asignada a conteos negativos, imposibles en la binomial.", ancho_cm=12.5)
    figura(doc, FIGURAS / "figura_C2_errores.png", "Figura 2",
           "Error absoluto (a) y relativo (b) de las aproximaciones normales en función de n, en escala "
           "logarítmica. Línea sólida: sin corrección; línea discontinua: con corrección.", ancho_cm=15.0)

    titulo(doc, "4.3 ¿La corrección de continuidad garantiza mejora?", 2)
    filas = [[f"{r['p']:.2f}", str(int(r["n"])), str(int(r["k_evaluados"])),
              str(int(r["k_correccion_no_mejora"])) + ("" if r["Valores_k_no_mejora"] == "—"
                                                       else f" (k = {r['Valores_k_no_mejora']})"),
              num(r["Error_abs_max_sin_correccion"]), num(r["Error_abs_max_con_correccion"])]
             for _, r in c4.iterrows()]
    tabla(doc, ["p", "n", "k evaluados", "k donde no mejora", "Error máx. sin corr.", "Error máx. con corr."],
          filas, "Tabla 4", "Exploración de P(Y ≥ k) para todos los k con 10⁻⁴ ≤ P ≤ 1 − 10⁻⁴.",
          [1.2, 1.2, 2.2, 3.4, 3.0, 3.0])
    texto_casos = "; ".join(f"p = {r['p']:.2f}, n = {int(r['n'])}, k = {r['Valores_k_no_mejora']}"
                            for _, r in casos_no_mejora.iterrows())
    parrafo(doc, f"Con el umbral k de la consigna la corrección mejoró siempre. Al recorrer todos los k, de "
                 f"{total_k} casos evaluados solo en {total_no_mejora} la corrección no mejoró ({texto_casos}): "
                 f"una cola extrema con P(Y ≥ {k_caso}) = {f(prob_caso, 5)}, donde ambas aproximaciones fallan en "
                 "términos relativos. La lección es doble: (1) la corrección **no garantiza** una mejora en cada "
                 "evento, en particular en colas extremas; (2) mejorar no significa aproximar bien: con p = 0.02 "
                 f"y n = 25 el error máximo corregido todavía es {f(e4_02_25['Error_abs_max_con_correccion'])}, "
                 f"frente a {f(e4_50_500['Error_abs_max_con_correccion'], 5)} con p = 0.50 y n = 500. La "
                 "asimetría de la binomial con p pequeño y la masa normal en conteos negativos (Figura 1) no se "
                 "corrigen desplazando el límite medio punto.")

    titulo(doc, "4.4 Diseño del tamaño de muestra", 2)
    parrafo(doc, f"Con z₀.₉₇₅ = {f(z975, 5)}, σ = 20 y d = 4: n ≥ ({f(z975, 5)} · 20 / 4)² = {f(n_real, 2)}, y "
                 f"como n debe ser entero y cumplir la desigualdad, **n = {n_dis}** (se redondea hacia arriba). "
                 f"La Tabla 5 muestra por qué: con n = {n_dis - 1} la probabilidad teórica es "
                 f"{f(r96['P_teorica'], 5)} < 0.95, y con n = {n_dis} es {f(r97['P_teorica'], 5)}.")
    filas = [[str(int(r["n"])), f(r["P_teorica"], 5), f(r["P_simulada"], 5), f(r["EE_MC"], 5),
              f(r["z_MC_sim_vs_teorica"], 2), r["Cumple_095_teorica"]] for _, r in c3.iterrows()]
    tabla(doc, ["n", "Prob. teórica", "Prob. simulada", "EE_MC", "z_MC", "¿≥ 0.95 (teórica)?"], filas,
          "Tabla 5", f"P(|Ȳ − μ| ≤ 4 ms) para población N(100, 20²), con B = {entero(B_dis)} muestras por n.",
          [1.4, 2.6, 2.6, 2.2, 1.8, 3.0])
    parrafo(doc, f"La simulación confirma la curva teórica (Figura 3). Con n = {n_dis} se obtuvo "
                 f"{f(r97['P_simulada'], 5)} ± {f(r97['EE_MC'], 5)}, compatible con 0.95. Sin embargo, la "
                 f"diferencia simulada entre n = {n_dis - 1} y n = {n_dis} ({f(dif_sim, 5)}) es del orden de su "
                 f"error estándar ({f(ee_dif, 5)}): **la simulación no puede distinguir ambos tamaños de forma "
                 "concluyente**. La decisión de usar 97 la da la fórmula exacta; la simulación solo verifica que "
                 f"el diseño es razonable. El mayor desvío fue z_MC = {f(z_max_c3, 2)} en n = {n_z_max_c3}; con "
                 f"{comparaciones} comparaciones en el proyecto, la probabilidad de observar al menos un |z| de "
                 f"ese tamaño por azar es de aproximadamente {f(prob_al_menos_una, 2)}, por lo que se reporta "
                 "sin considerarlo una contradicción.")
    figura(doc, FIGURAS / "figura_C3_tamano_muestra.png", "Figura 3",
           "(a) Probabilidad de cumplir la tolerancia de 4 ms en función de n: curva teórica y simulación "
           "± 1.96·EE_MC. (b) Ampliación alrededor del tamaño mínimo real (96.04).", ancho_cm=15.5)

    # 5 ---------------------------------------------------------------------
    titulo(doc, "5. Interpretación")
    vinetas(doc, [
        "**Fallos poco frecuentes son eventos raros.** Con p = 0.02 el conteo es asimétrico y pegado a cero: la "
        f"normal sin corrección estima la alarma en {f(p_02_25['P_normal_sin_correccion'])}, cuando ocurre en "
        f"{f(p_02_25['P_exacta'])} de los lotes de 25 solicitudes.",
        "**La corrección de continuidad es casi gratis y casi siempre ayuda**, pero no reemplaza la verificación: "
        "con software moderno la binomial exacta está disponible y debe preferirse para decisiones.",
        f"**Precisión diseñada antes de medir.** Para estimar la latencia media con ±4 ms y 95 % de probabilidad "
        f"hacen falta {n_dis} mediciones. Reducir la tolerancia a la mitad exigiría cuadruplicar n.",
    ])

    # 6 ---------------------------------------------------------------------
    titulo(doc, "6. Limitaciones")
    vinetas(doc, [
        "El criterio de §7.5 es una regla práctica, no una cota del error, y solo se estudió el evento Y ≥ k.",
        "Se supone independencia y p constante; en servicios reales los fallos llegan en ráfagas (dependencia), "
        "lo que aumenta la varianza del conteo respecto de npq.",
        "Para p pequeño conviene usar la binomial exacta o la aproximación de Poisson, no la normal.",
        "El diseño de n supone σ conocida y población normal; en la práctica σ se estima con S (distribución t) "
        "y haría falta un n algo mayor.",
        "B es finito: la simulación confirma ≈ 0.95, pero no alcanza a separar n = 96 de n = 97.",
    ])

    # 7 ---------------------------------------------------------------------
    titulo(doc, "7. Conclusiones")
    vinetas(doc, [
        "La normal sin corrección subestimó P(Y ≥ k) en los nueve pares; la corrección de continuidad redujo el "
        "error en todos ellos.",
        "La corrección no garantiza mejora en todo evento: falló en una cola extrema, y con p = 0.02 el error "
        "sigue siendo grande aun corregido.",

        f"Para estimar una media normal con σ = 20 ms, d = 4 ms y probabilidad 0.95 se requiere **n = {n_dis}**; "
        "la simulación lo confirma dentro de su error.",
        "**Recomendación:** para tasas de fallo bajas, calcular las alarmas con la binomial exacta; usar la "
        "normal corregida solo cuando el criterio se cumple holgadamente y verificando el error.",
    ])

    # Referencias en página nueva sin párrafo de salto: si el cuerpo termina justo al final de una
    # página, un párrafo con salto manual quedaría solo y generaría una página en blanco.
    indice_referencias = len(doc.paragraphs)
    referencias(doc)
    doc.paragraphs[indice_referencias].paragraph_format.page_break_before = True
    anexo_reproducibilidad(doc, "proyecto_C.py", meta, [
        "tablas/tabla_C1_probabilidades.csv", "tablas/tabla_C2_errores_criterio.csv",
        "tablas/tabla_C3_tamano_muestra.csv", "tablas/tabla_C4_exploracion_k.csv", "tablas/metadatos_C.txt",
        "figuras/figura_C1_binomial_vs_normal.png", "figuras/figura_C2_errores.png",
        "figuras/figura_C3_tamano_muestra.png"])

    ruta_pdf = guardar_y_exportar(doc, PROYECTO / "informe" / "Informe_Proyecto_C.docx")
    print(f"Informe generado: {ruta_pdf} ({contar_paginas_pdf(ruta_pdf)} páginas en total)")


if __name__ == "__main__":
    main()
