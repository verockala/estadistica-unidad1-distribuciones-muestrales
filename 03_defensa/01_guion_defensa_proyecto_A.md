# Guion de defensa — Proyecto A (8–10 minutos)

**Proyecto a exponer:** A — La media muestral y el Teorema del Límite Central.
**Diapositivas:** `Presentacion_Defensa_Proyecto_A.pptx` (11 diapositivas + 3 de respaldo). Las notas del orador de cada diapositiva tienen este mismo texto.

### Por qué elegimos el Proyecto A

| Razón | Detalle |
|-------|---------|
| Es el **título de la unidad** | "Distribuciones muestrales y el teorema del límite central" |
| Cubre **dos criterios** de la rúbrica | "Media y TLC" + "Reproducibilidad y defensa" (EE_MC, n vs B) |
| Tiene el **mejor hallazgo** para contar | Aumentar B no corrige el error del TLC: solo un n mayor lo reduce |
| Responde 2 de las 5 preguntas de verificación conceptual | Diapositiva 55, preguntas 1 y 2 |

---

## Cronograma

| Bloque | Tiempo | Diapositiva | Qué se explica | Supuesto que se menciona |
|--------|--------|-------------|----------------|-------------------------|
| 0. Apertura | 0:00 – 0:40 | 1 | Quién soy, qué proyecto y qué pregunta respondo | — |
| 1. Modelo | 0:40 – 1:50 | 2–3 | Poblaciones, parámetros, estadísticos, teoremas | **iid** y **varianza finita** |
| 2. Método | 1:50 – 2:50 | 4 | Monte Carlo, B, semilla, EE_MC, z_MC | — |
| 3. Resultado 1 | 2:50 – 3:50 | 5 | Error estándar: σ/√n | Independencia (sin ella falla σ²/n) |
| 4. Resultado 2 | 3:50 – 5:00 | 6–7 | Forma de Ȳ y de Uₙ: exacta vs TLC | **Normalidad** (Teorema 7.1) |
| 5. Resultado 3 | 5:00 – 6:10 | 8 | Colas: la normal subestima | — |
| 6. Resultado 4 | 6:10 – 7:30 | 9 | Efecto separado de n y de B | — |
| 7. Limitaciones | 7:30 – 8:20 | 10 | Datos sintéticos, iid, B finito | Los tres |
| 8. Cierre | 8:20 – 9:00 | 11 | Conclusiones y recomendación | — |

> Ensayar con cronómetro. Si a los 4:00 todavía no se llegó a la diapositiva 6, acortar el bloque 4.

---

## Texto sugerido por bloque

No hay que leerlo palabra por palabra. Hay que **entenderlo** y decirlo con palabras propias.

### 0. Apertura (diapositiva 1) — 40 s
> "Buenos días. Voy a presentar el Proyecto A del laboratorio de confiabilidad. La pregunta guía es: **¿qué tan precisos y confiables son los estadísticos que resumen el rendimiento de un servicio?** En este proyecto la respondo para la media de las latencias: cuánto varía, qué forma tiene y cuándo se puede confiar en la aproximación normal del Teorema del Límite Central."

### 1. Modelo (diapositivas 2–3) — 70 s
> "Simulé dos poblaciones de latencias con la **misma media, 100 ms**. Una es normal, con σ = 20, y es simétrica. La otra es exponencial con media 100; en la exponencial σ es igual a la media, o sea 100, y tiene asimetría positiva, como los tiempos de espera reales. Los datos son sintéticos, así que **los parámetros verdaderos son conocidos** y puedo comparar contra la teoría."
>
> "Los estadísticos son la media muestral Ȳ y su versión estandarizada Uₙ = (Ȳ − μ)/(σ/√n). Uso tres resultados: para cualquier población iid, E(Ȳ) = μ y Var(Ȳ) = σ²/n; si la población es normal, Ȳ es normal **exactamente** (Teorema 7.1); y si no lo es, el **TLC** dice que Uₙ tiende a una N(0,1), pero eso es una **aproximación**."
>
> **Supuestos:** "Las observaciones son **independientes e idénticamente distribuidas** y la varianza es **finita**; sin varianza finita el TLC no aplica. La normal admite valores negativos, pero con probabilidad Φ(−5), unos 3 en 10 millones, y la consigna pide no recortarlos porque cambiaría la ley."

### 2. Método (diapositiva 4) — 60 s
> "Para cada población y cada n — 5, 25 y 100 — generé **B = 20 000 muestras**, el doble del mínimo pedido. En cada muestra calculo Ȳ y Uₙ. Con eso comparo el error estándar teórico σ/√n contra el empírico, que es la desviación estándar de las 20 000 medias."
>
> "Toda probabilidad simulada tiene un error por la simulación misma, el **error Monte Carlo**: √(r̂(1 − r̂)/B). Para saber si la simulación concuerda con la teoría calculo z_MC = (simulada − exacta)/EE_MC; si |z_MC| ≤ 2, la diferencia es puro azar de la simulación. Todo está en Python con NumPy y SciPy, con **semilla fija 701**, así que se reproduce exactamente."

### 3. Resultado 1: error estándar (diapositiva 5) — 60 s
> "Primer resultado: en los seis escenarios el EE empírico difiere del teórico en **menos de 1.6 %**, y eso vale para las dos poblaciones: **no hace falta normalidad** para que EE = σ/√n. Al pasar de n = 25 a n = 100 el EE baja **a la mitad**: de 4 a 2 ms en la normal y de 20 a 10 ms en la exponencial. **Para reducir el error a la mitad hay que cuadruplicar las mediciones.**"
>
> **Supuesto:** "Esto depende de la independencia. Si las latencias estuvieran correlacionadas, por ejemplo por picos de carga, Var(Ȳ) ya no sería σ²/n."

### 4. Resultado 2: forma y TLC (diapositivas 6–7) — 70 s
> "En la normal la campana teórica coincide con el histograma **incluso con n = 5**: es el Teorema 7.1, la normalidad de Ȳ es exacta. En la exponencial, con n = 5 la distribución de Ȳ está claramente sesgada a la derecha. La asimetría de Ȳ es la de Y dividida por √n, o sea 2/√n: **0.89 con n = 5, 0.40 con n = 25 y 0.20 con n = 100**. Se acerca a la normal, pero **nunca llega a serlo**."
>
> "En la diapositiva 7 todo está en la misma escala. La línea punteada es la densidad **exacta**, que obtuve de la Gamma porque la suma de exponenciales iid es Gamma(n, 100). La exacta sigue al histograma mejor que la N(0,1)."

### 5. Resultado 3: colas (diapositiva 8) — 70 s
> "Primero, la validación: en los 6 casos |z_MC| ≤ 1.83, así que **la simulación concuerda con la teoría**. En la normal con n = 5 salió z = −1.83; es una fluctuación esperable y **la reporté sin eliminarla**, como pide el protocolo."
>
> "El hallazgo importante es que, en la exponencial, la normal **subestima la cola derecha**. La probabilidad exacta de que Uₙ supere 2 es **1.80 veces** la que dice la normal con n = 5, **1.42 veces** con n = 25 y todavía **1.22 veces con n = 100**. O sea: el TLC funciona en el centro mucho antes que en las colas, y la regla de n > 30 **no es una garantía**."

### 6. Resultado 4: n vs B (diapositiva 9) — 80 s
> "El ítem 5 pide separar el efecto de n y de B, y este gráfico es la clave. **n define qué se estudia**: la ley de Ȳ. Al crecer n, el panel izquierdo muestra cómo la probabilidad exacta baja hacia 0.0228. **B define con qué precisión** se estima esa ley: en el panel derecho, con n = 25 fijo, al pasar de B = 1 000 a 100 000 el error Monte Carlo baja de 0.0060 a 0.0006, unas 10 veces, que es √100."
>
> "Y lo más importante: al aumentar B la estimación converge a la probabilidad **exacta**, 0.0324, **no** a 0.0228. **Aumentar B no corrige el error de la aproximación normal; solo un n mayor lo reduce.** Son dos errores distintos: el error Monte Carlo y el error de aproximación."

### 7. Limitaciones (diapositiva 10) — 50 s
> "Las limitaciones son cuatro. Uno: los datos son sintéticos; en un sistema real σ es desconocida y hay que estimarla, y ahí aparece la t. Dos: supuse independencia, y las latencias reales suelen estar correlacionadas. Tres: la normal y la exponencial son modelos simples; con colas más pesadas haría falta un n mucho mayor. Cuatro: B es finito, así que cada probabilidad simulada tiene un error de alrededor de ±0.003."

### 8. Cierre (diapositiva 11) — 40 s
> "En conclusión: el error estándar σ/√n se cumple con o sin normalidad; la normalidad de Ȳ es exacta solo si la población es normal; en poblaciones asimétricas la aproximación del TLC es buena en el centro pero **subestima las colas**; y n y B controlan cosas distintas. Mi recomendación: **para latencias asimétricas, calcular las probabilidades de cola con la distribución exacta o por simulación**, no solo con la normal. Muchas gracias; quedo a la espera de sus preguntas."

---

## Reparto si el equipo tiene 2 o 3 integrantes

La consigna exige que **cada integrante explique al menos un resultado y un supuesto**.

| Integrantes | Integrante 1 | Integrante 2 | Integrante 3 |
|-------------|--------------|--------------|--------------|
| **2** | Bloques 0–3 · Resultado: EE = σ/√n · Supuesto: independencia (iid) | Bloques 4–8 · Resultado: colas y n vs B · Supuesto: normalidad / varianza finita | — |
| **3** | Bloques 0–2 + 3 · Resultado: EE = σ/√n · Supuesto: iid | Bloques 4–5 · Resultado: forma y colas · Supuesto: normalidad (Teorema 7.1) | Bloques 6–8 · Resultado: n vs B · Supuesto: varianza finita (TLC) |

**Todos** tienen que poder responder cualquier pregunta del proyecto, porque la defensa es individual.

---

## Tres frases que hay que poder decir sin mirar

1. "**E(Ȳ) = μ y EE = σ/√n no requieren normalidad**; la **forma** normal sí: exacta si la población es normal, aproximada por el TLC si no."
2. "**n cambia la ley de Ȳ; B solo cambia la precisión de la simulación.**"
3. "**El TLC converge más lento en las colas**: con n = 100 la normal todavía subestima la cola en un 22 %." (exacta/normal = 1.22)

## Si el profesor pregunta algo que no se sabe

- No inventar. Decir: "No lo verifiqué en este proyecto, pero lo que espero es… porque…", y razonarlo desde los conceptos (E, Var, supuestos).
- Volver a los datos: "En la Tabla 3 se ve que…".
- Ver `02_preguntas_probables.md`.
