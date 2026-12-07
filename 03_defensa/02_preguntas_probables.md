# Preguntas probables de la defensa (con respuesta)

**Cómo usar este archivo:** leer la pregunta, intentar responderla en voz alta **sin mirar** y después comparar. La respuesta correcta siempre tiene tres partes: **concepto → dato del proyecto → supuesto**.

Índice:
1. Verificación conceptual de la clase (diapositivas 55–56): el profesor ya las anunció.
2. Proyecto A: media y TLC (el que se expone).
3. Proyecto B: χ², t y F.
4. Proyecto C: binomial y tamaño de muestra.
5. Reproducibilidad, código y herramientas.

---

## 1. Verificación conceptual (diapositivas 55–56)

**1.1 ¿Puede Ȳ ser normal si Y no lo es? ¿Exacta o aproximadamente?**
Aproximadamente, bajo las condiciones del TLC (iid y varianza finita) y con n suficiente. No es exacta. *Dato:* en la exponencial con n = 100 la asimetría de Ȳ todavía es 0.20 (debería ser 0 para ser normal) y la cola P(Uₙ > 2) es 1.22 veces la normal.

**1.2 Si n pasa de 25 a 100, ¿qué ocurre con el EE y con la media?**
El EE se reduce a la mitad (σ/√n: √100/√25 = 2) y E(Ȳ) = μ no cambia. *Dato:* exponencial, de 20 a 10 ms; normal, de 4 a 2 ms. La media simulada se mantuvo en 100 ± 0.2.

**1.3 ¿Por qué S² usa n − 1 y qué supuestos exige su ley exacta?**
Porque se pierde un grado de libertad al estimar la media: los residuos Yᵢ − Ȳ suman cero, así que solo n − 1 varían libremente. Dividir por n − 1 hace que E(S²) = σ² (insesgado). La ley exacta (n − 1)S²/σ² ~ χ²ₙ₋₁ exige una muestra **iid normal** (Teorema 7.3).

**1.4 ¿Qué cambia al usar S en lugar de σ en una muestra normal?**
El pivote (Ȳ − μ)/(S/√n) deja de ser N(0,1) y pasa a ser **t con n − 1 grados de libertad**, que tiene colas más pesadas: hay dos fuentes de variación, el promedio y el EE estimado. *Ejemplo de clase:* P(−2 ≤ T₅ ≤ 2) = 0.8981 contra 0.9545 con Z.

**1.5 Para Y ~ Bin(50, 0.1), ¿cómo se escribe P(Y ≥ 8) con una normal? ¿Se usaría sin verificar el error?**
W ~ N(np, npq) = N(5, 4.5); con corrección de continuidad, P(Y ≥ 8) ≈ P(W ≥ 7.5) = 0.1193. La exacta es 0.1221. **No conviene usarla sin verificar**: el criterio del libro pide n > 9·0.9/0.1 = 81 y aquí n = 50, así que no se cumple. Hay que compararla con la binomial exacta.

---

## 2. Proyecto A — media y TLC

**2.1 ¿Qué es una distribución muestral?**
La ley de probabilidad de un estadístico (por ejemplo Ȳ) cuando se repite el muestreo. μ es fija; Ȳ cambia con cada muestra. En el proyecto la construí repitiendo el muestreo B = 20 000 veces.

**2.2 ¿Diferencia entre parámetro, estadístico, estimador y estimación?**
Parámetro: valor fijo de la población (μ = 100). Estadístico: función de la muestra que no depende de parámetros desconocidos (Ȳ). Estimador: estadístico usado para aproximar un parámetro. Estimación: su valor calculado con datos concretos (por ejemplo 99.98).

**2.3 ¿Por qué en la exponencial σ = 100?**
Porque en la exponencial la desviación estándar es igual a la media: si la media es 1/λ = 100, la varianza es 1/λ² = 100².

**2.4 ¿Por qué en la población normal no hay error de aproximación aunque n = 5?**
Por el Teorema 7.1: si la población es normal, Ȳ es normal **exactamente** para cualquier n. El TLC no hace falta. *Dato:* la probabilidad exacta es 0.02275 para todo n.

**2.5 ¿Cómo calculaste la probabilidad exacta en la exponencial?**
La suma de n exponenciales iid con media 100 es Gamma(forma = n, escala = 100). Uₙ > 2 equivale a W > 100n + 200√n, así que P = 1 − F_Gamma(100n + 200√n). En Python: `stats.gamma.sf(...)`.

**2.6 ¿Por qué la normal subestima la cola derecha en la exponencial?**
Porque Ȳ hereda la asimetría positiva de la población (dividida por √n): la cola derecha es más larga que la de la normal. Por eso P(Uₙ > 2) exacta es mayor que 1 − Φ(2). *Dato:* 1.80, 1.42 y 1.22 veces para n = 5, 25 y 100.

**2.7 ¿Por qué la asimetría de Ȳ es 2/√n?**
La asimetría de una suma de n variables iid es la asimetría de una sola dividida por √n. La exponencial tiene asimetría 2. *Dato:* 0.894, 0.400 y 0.200 teóricas; 0.914, 0.403 y 0.224 simuladas.

**2.8 ¿Basta con n = 30?**
No como garantía. Es una orientación (diapositiva 41). Depende de la asimetría de la población y de qué probabilidad se aproxima: en las colas hace falta más. *Dato:* con n = 100 la normal todavía subestima la cola en un 22 %.

**2.9 ¿Qué es el EE_MC y por qué lo reportaste?**
Es el error estándar de una probabilidad estimada por simulación: √(r̂(1 − r̂)/B). Lo exige el protocolo de la consigna, porque una probabilidad simulada es una estimación, no un valor exacto. Con r̂ ≈ 0.023 y B = 20 000 vale ≈ 0.001.

**2.10 En la normal con n = 5 salió z_MC = −1.83. ¿Es un error?**
No. |z| ≤ 2 significa que la diferencia es compatible con el azar de la simulación. Además, con 6 comparaciones es esperable que alguna esté cerca de 2. Se reporta sin eliminarla, como pide el protocolo.

**2.11 ¿Por qué B = 20 000 si pedían 10 000?**
Para reducir el error Monte Carlo en un factor √2. Con 20 000 el EE_MC de la cola es ≈ 0.001, suficiente para distinguir la exacta de la normal en la exponencial (diferencias de 0.005 a 0.018).

**2.12 ¿Cuál es el efecto separado de n y de B?**
n cambia la **ley** de Ȳ: su EE, su forma y el error de la aproximación normal. B cambia solo la **precisión** con que la simulación estima esa ley: EE_MC ∝ 1/√B. Aumentar B hace que la simulación converja a la probabilidad **exacta** (0.0324), no a la normal (0.0228).

**2.13 ¿Qué pasa si las latencias no son independientes?**
Var(Ȳ) deja de ser σ²/n. Con correlación positiva (picos de carga) la varianza real es mayor, así que el EE σ/√n **subestima** la incertidumbre. Además, el TLC en su versión iid no se aplica directamente.

**2.14 ¿Por qué no recortaste los valores negativos de la normal?**
Porque la consigna lo prohíbe: recortarlos cambiaría la ley y ya no sería N(100, 20²). Además, son despreciables: P(Y < 0) = Φ(−5) ≈ 3 × 10⁻⁷.

**2.15 ¿El EE empírico usa n − 1? ¿Importa?**
Usé `ddof=1`. Con B = 20 000 la diferencia con dividir por B es un factor √(B/(B − 1)) ≈ 1.000025: despreciable, pero se declara.

---

## 3. Proyecto B — χ², t y F

**3.1 ¿Por qué Q tiene 9 grados de libertad y no 10?**
Al estimar μ con Ȳ, los residuos suman cero y solo n − 1 = 9 varían libremente. Por el Teorema 7.3, (n − 1)S²/σ² ~ χ²₉. *Dato:* media simulada 8.996 frente a 9; cuantil .95 empírico 16.806 frente a 16.919.

**3.2 ¿Qué cambia al usar S en lugar de σ?**
El pivote pasa a ser t₉, con colas más pesadas: cuantil .95 de 1.833 frente a 1.645 de la normal. Con n = 10, el intervalo Ȳ ± 1.96·S/√n cubre a μ solo el **91.8 %** de las veces, no el 95 %; para el 95 % hay que usar 2.262.

**3.3 La correlación entre Ȳ_A y S²_A da ≈ 0. ¿Eso prueba independencia?**
No. La correlación de Pearson solo mide asociación **lineal**. *Dato:* en la población uniforme r ≈ 0 y sin embargo Ȳ y S² dependen entre sí: la correlación de (Ȳ − μ)² con S² es −0.269 (la Figura 2 dibuja un arco). En la normal, la independencia la garantiza el **Teorema 7.3**, no el valor de r.

**3.4 ¿Y en la exponencial?**
Ȳ y S² están fuertemente correlacionadas: r = 0.698 (teórico 0.6975). Cuando sale una muestra con valores grandes, sube la media y también la varianza. La independencia de Ȳ y S² es una **propiedad de la normal**, no un hecho general.

**3.5 ¿Por qué F₉,₁₄ y no F₁₄,₉?**
El numerador es la muestra A (n = 10, 9 gl) y el denominador la B (n = 15, 14 gl). Invertirlos cambia la distribución: el orden importa (diapositiva 30). *Dato:* cuantil .95 de 2.646 teórico frente a 2.665 empírico.

**3.6 ¿Qué significa P(D > 0) = 0.29?**
D = Ȳ_A − Ȳ_B ~ N(−4, 400/10 + 225/15) = N(−4, 55). Aunque A es 4 ms más rápida, en casi **3 de cada 10** comparaciones con n = 10 y 15 parecerá más lenta. *Dato:* 0.2948 teórica, 0.2930 ± 0.0032 simulada.

**3.7 ¿Qué pasa si las latencias no son normales?**
χ² y F dejan de ser exactas y son **muy sensibles** a la falta de normalidad (dependen de la curtosis). La t es más robusta para la media. Además Ȳ y S² se correlacionan.

**3.8 En la uniforme salió z = 2.62. ¿Es un error?**
No. Se repitió el experimento con 40 semillas: la media de r fue 0.0009 con desviación 0.0074, así que el valor observado es una fluctuación poco frecuente del azar. Se reporta sin eliminarlo, como pide el protocolo.

---

## 4. Proyecto C — binomial y tamaño de muestra

**4.1 ¿Por qué P(Y ≥ k) se calcula con `binom.sf(k − 1)` y no con `sf(k)`?**
Porque `sf(x)` es P(Y > x). "Al menos k" es 1 − P(Y ≤ k − 1) = P(Y > k − 1). Con `sf(k)` se perdería la masa de Y = k y se subestimaría la probabilidad.

**4.2 ¿Por qué se resta 0.5 en la corrección de continuidad?**
Cada entero y se representa con la barra [y − 0.5, y + 0.5]. El evento Y ≥ k empieza en el borde izquierdo de la barra de k, o sea W ≥ k − 0.5 (diapositiva 49). *Dato:* con p = 0.5 y n = 100, el error pasa de 0.0254 a 0.00004.

**4.3 ¿Por qué la normal falla con p = 0.02?**
El conteo es asimétrico y está pegado a cero, y la normal asigna probabilidad a conteos negativos, imposibles en la binomial. *Dato:* con n = 25, sin corrección da 0.0161 y la exacta es 0.0886, 5.5 veces más. Aun corregida, el error relativo es 13.6 %.

**4.4 ¿El criterio de §7.5 garantiza una buena aproximación?**
No: es una regla práctica, no una cota del error. *Dato:* con p = 0.02, el par n = 100 (no cumple) tiene error corregido 0.00095, menor que el par n = 500 (sí cumple), 0.00154. Pasa porque k es entero y su posición relativa cambia con n.

**4.5 ¿La corrección siempre mejora?**
Con el k de la consigna mejoró en los 9 pares. Probando todos los k, de 252 casos solo falló en uno (p = 0.5, n = 25, k = 21), una cola extrema con P = 0.00046. Además, **mejorar no es aproximar bien**: con p = 0.02 y n = 25 el error máximo corregido sigue siendo 0.10.

**4.6 ¿Por qué k = ⌈np + √(npq)⌉ necesita cuidado al programarlo?**
En 4 pares (k = 4, 13, 15, 55) el valor es un entero exacto, y un error de punto flotante mínimo (13.000000000000002) daría k + 1. Se redondea a 9 decimales antes del techo. Lo mismo pasó con el umbral del criterio: 9·0.9/0.1 da 80.99999999999999 en la computadora.

**4.7 ¿Por qué n = 97 y no 96? ¿La simulación lo prueba?**
La fórmula (1.95996·20/4)² da 96.04 y n debe cumplir la desigualdad, así que se redondea hacia arriba. Con n = 96 la probabilidad teórica es 0.94996, menor que 0.95; con 97, 0.95114. La simulación (B = 100 000) confirma ≈ 0.95, pero **no puede separar 96 de 97**: la diferencia (0.0014) es del orden de su error estándar (0.00097). La decisión la da la fórmula exacta.

**4.8 ¿Qué pasa si σ no es conocida en el diseño de n?**
Hay que estimarla con S y el pivote pasa a ser t, así que haría falta un n algo mayor. Suponer σ conocida es una limitación del diseño.

---

## 5. Reproducibilidad, código y herramientas

**5.1 ¿Para qué sirve la semilla?**
Para que la secuencia pseudoaleatoria sea siempre la misma: cualquier persona que ejecute el código obtiene exactamente los mismos números. Usé 701, la misma del material de la clase.

**5.2 Si ejecuto con otra semilla, ¿cambian las conclusiones?**
Los números simulados cambian un poco (dentro del EE_MC), las conclusiones no. Las probabilidades exactas no dependen de la semilla.

**5.3 ¿Cómo generaste las muestras sin un bucle?**
Con vectorización: genero una matriz de B × n y calculo la media por filas (`mean(axis=1)`). Cada fila es una muestra iid.

**5.4 ¿Por qué Python y no R?**
La consigna acepta ambos (diapositiva 57). Las funciones son equivalentes: `pnorm` ↔ `stats.norm.cdf`, `qchisq` ↔ `stats.chi2.ppf`, `pbinom` ↔ `stats.binom.cdf`, `set.seed` ↔ `default_rng`.

**5.5 ¿Usaste inteligencia artificial?**
Sí, Claude Code como asistente para organizar, programar, revisar y redactar; está declarado en el anexo de cada informe. Los resultados los verifiqué contra la teoría (|z_MC| ≤ 2) y puedo explicar cada uno.

**5.6 ¿Cómo sé que el código está bien?**
Porque la simulación coincide con resultados **exactos** que no dependen de ella: E(Ȳ) = μ, EE = σ/√n, la normal exacta del Teorema 7.1 y la Gamma exacta. En todos los casos |z_MC| ≤ 2.
