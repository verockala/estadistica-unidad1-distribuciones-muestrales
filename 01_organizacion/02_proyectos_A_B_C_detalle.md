# 02 · Detalle de los Proyectos A, B y C

**Para qué sirve este archivo:** traduce cada ítem de la consigna en algo concreto que hay que producir (tabla, figura o número), dice qué valor teórico debería aparecer y qué trampas evitar.

Fuente: diapositivas 58 (A), 59 (B) y 60 (C). Valores de referencia calculados con Python (`statistics.NormalDist`); los de χ², t y F se confirman con SciPy en el Paso 3.

**Convención de la materia:** `N(media, varianza)`. Ojo: en NumPy/SciPy el parámetro `scale` de la normal es la **desviación estándar**, no la varianza.

---

## Resumen rápido

| Proyecto | Tema | Escenarios | Criterio de rúbrica | Productos mínimos |
|----------|------|-----------|---------------------|-------------------|
| **A** | Media y TLC | 2 poblaciones × 3 tamaños n = 6 | Media y TLC (4 pts) | 2 tablas + histogramas de Ȳ y U_n |
| **B** | χ², t y F | 2 poblaciones normales, 1 diseño | Leyes exactas y diferencia (4 pts) | 2 tablas + 4 histogramas |
| **C** | Binomial y tamaño de muestra | 3 valores de p × 3 de n = 9 | Binomial y tamaño (4 pts) | 2 tablas + gráfico de errores + diseño de n |

---

## Proyecto A — Media y Teorema del Límite Central

### Planteamiento

Dos poblaciones **independientes** de latencias sintéticas (en ms):

| Población | Modelo | μ | σ | Forma |
|-----------|--------|---|---|-------|
| Y_N | N(100, 20²) | 100 | 20 | Simétrica |
| Y_E | Exp(media = 100) | 100 | 100 | Asimetría positiva (cola derecha larga) |

> **No recortar los valores negativos de la normal.** La consigna lo prohíbe porque alteraría la ley. Además son rarísimos: P(Y_N < 0) = Φ(−5) ≈ 3 × 10⁻⁷.

Estadístico estandarizado (diapositiva 39):

```
U_n = (Ȳ − μ) / (σ / √n)
```

### Ítem por ítem

| Ítem | Qué hacer | Qué producir | Valor de referencia |
|------|-----------|--------------|---------------------|
| **A.1** | Para n = 5, 25, 100 y **B ≥ 10 000**, generar muestras iid de cada población | Matriz de B × n por escenario (6 escenarios) | — |
| **A.2** | Calcular cada media, su **EE teórico** (σ/√n) y el **EE empírico** (desviación estándar de las B medias) | **Tabla A1:** población, n, media teórica, media simulada, EE teórico, EE empírico, error relativo | Normal: 8.944 · 4.000 · 2.000 — Exp: 44.721 · 20.000 · 10.000 |
| **A.3** | Graficar histogramas de Ȳ y de U_n **con la normal superpuesta** | **Figura A1:** Ȳ (6 paneles, curva N(μ, σ²/n)) — **Figura A2:** U_n (6 paneles, curva N(0,1)) | Normal: coincide para todo n. Exp: asimétrica en n = 5, casi normal en n = 100 |
| **A.4** | Comparar P(U_n > 2) **simulada** con 1 − Φ(2). Para la exponencial, además, la **gamma exacta** de la suma | **Tabla A2:** población, n, P simulada, EE_MC, 1 − Φ(2), P exacta (gamma) | 1 − Φ(2) = **0.02275** |
| **A.5** | Explicar el **efecto separado de n y de B** | Párrafo + (recomendado) mini-experimento: fijar n y variar B | Ver abajo |

### Cómo calcular la gamma exacta (A.4)

Si Y_i ~ Exp(media 100) iid, la suma W = ΣY_i ~ **Gamma(forma = n, escala = 100)** (diapositiva 40). Entonces:

```
U_n > 2   ⟺   Ȳ > 100 + 2·100/√n   ⟺   W > 100·n + 200·√n
P exacta = 1 − F_Gamma(100·n + 200·√n ; n, 100)
```

Para la normal no hace falta: por el Teorema 7.1, U_n ~ N(0,1) **exactamente** para cualquier n.

### Qué se espera ver (para saber si la simulación está bien)

- **Normal:** P simulada ≈ 0.02275 en los tres n (diferencias dentro de ±2·EE_MC).
- **Exponencial:** la cola derecha es más pesada con n chico, así que P(U_n > 2) **supera** 0.02275 en n = 5 y se acerca a medida que crece n. La gamma exacta y la simulación deben coincidir entre sí.

### El punto conceptual clave (A.5)

| | **n** (tamaño de cada muestra) | **B** (número de repeticiones) |
|---|---|---|
| Qué es | Cuántas observaciones promedia cada Ȳ | Cuántas veces se repite el experimento en la computadora |
| Qué cambia | **La ley de Ȳ**: EE = σ/√n y su forma (más normal) | **Solo la precisión de la simulación**: EE_MC ∝ 1/√B |
| Qué NO cambia | — | La distribución teórica de Ȳ |

> Diapositiva 11: "Aumentar B mejora la estimación por simulación, no cambia la ley teórica."

### Trampas

- `rng.exponential(scale=100)` usa la **media** como `scale`, no la tasa λ.
- EE empírico: usar `np.std(medias, ddof=1)` y declararlo.
- No confundir la dispersión de los datos (σ = 20) con la de los promedios (σ/√n) — diapositiva 13.

---

## Proyecto B — Ji cuadrada, t de Student y F de Snedecor

### Planteamiento

Dos poblaciones **normales independientes**:

| Población | μ | σ | σ² | Tamaño de muestra |
|-----------|---|---|----|-------------------|
| A | 100 | 20 | 400 | n_A = 10 |
| B | 104 | 15 | 225 | n_B = 15 |

Repeticiones: **B ≥ 10 000**.

> **Choque de nombres:** "B" es a la vez la población B y el número de repeticiones. En el código usar `B_rep` (o `R`) para las repeticiones.

### Ítem por ítem

| Ítem | Qué hacer | Qué producir | Valor de referencia |
|------|-----------|--------------|---------------------|
| **B.1** | En cada repetición calcular Ȳ_A, S²_A, Ȳ_B, S²_B | 4 vectores de largo B_rep | E(S²_A) = 400, E(S²_B) = 225 |
| **B.2** | Construir los tres pivotes | Q, T, F (fórmulas abajo) | — |
| **B.3** | Histogramas contra χ²₉, t₉ y F₉,₁₄, y comparar **cuantiles de orden .95** | **Figura B1:** 3 histogramas con densidad teórica — **Tabla B1:** pivote, gl, cuantil .95 teórico, cuantil .95 empírico, P(pivote > cuantil teórico) simulada ± EE_MC | χ²₉: **16.919** · t₉: **1.833** · F₉,₁₄: **≈ 2.65** |
| **B.4** | Correlación empírica entre Ȳ_A y S²_A; explicar por qué **cercanía a cero no prueba independencia** | Número + gráfico de dispersión (opcional) + párrafo | ≈ 0 (con ruido del orden de 1/√B ≈ 0.01) |
| **B.5** | Comparar D = Ȳ_A − Ȳ_B con su normal teórica y calcular P(D > 0) | **Figura B2:** histograma de D con N(−4, 55) — **Tabla B2:** P(D > 0) teórica vs simulada ± EE_MC | D ~ N(−4, 55), EE(D) = **7.416**, P(D > 0) = **0.2948** |

### Los tres pivotes (B.2)

```
Q = (n_A − 1)·S²_A / σ²_A                    ~ χ²  con 9 gl       (Teorema 7.3)
T = (Ȳ_A − μ_A) / (S_A / √n_A)                ~ t   con 9 gl       (Definición 7.2)
F = (S²_A / σ²_A) / (S²_B / σ²_B)              ~ F   con (9, 14) gl (Definición 7.3)
```

### El punto conceptual clave (B.4)

- Bajo normalidad, Ȳ y S² son **independientes** (Teorema 7.3). Por eso la correlación sale ≈ 0.
- Pero **correlación cero ≠ independencia**: la correlación solo mide dependencia **lineal**. Dos variables pueden tener correlación 0 y estar fuertemente relacionadas de forma no lineal.
- Además, la correlación empírica tiene error de muestreo: nunca da exactamente 0.
- **Recomendado (suma puntos en la defensa):** repetir con una población exponencial y mostrar que ahí la correlación entre Ȳ y S² es claramente **positiva** → la independencia es una propiedad de la normal, no algo general.

### Trampas

- **`np.var` usa `ddof=0` por defecto** → S² sesgada → Q no sigue χ²₉. Usar `ddof=1` SIEMPRE.
- Grados de libertad: **n − 1** (9 y 14), no n.
- Orden de la F: numerador A → **F₉,₁₄**, no F₁₄,₉ (diapositiva 30: "el orden de los grados de libertad importa").
- En Q y F se divide por σ² (400 y 225), no por σ.

---

## Proyecto C — Binomial y decisión de muestreo

### Planteamiento

Número de fallos Y ~ Bin(n, p) con:

- p ∈ {0.02, 0.10, 0.50}
- n ∈ {25, 100, 500}
- → **9 pares (n, p)**

### Ítem por ítem

| Ítem | Qué hacer | Qué producir | Valor de referencia |
|------|-----------|--------------|---------------------|
| **C.1** | Para cada par, k = ⌈np + √(np(1−p))⌉ (media más una desviación, redondeado hacia arriba) | Columna k en la tabla | Ver tabla de k abajo |
| **C.2** | P(Y ≥ k) de **cuatro formas**: exacta, normal sin corrección, normal con corrección y simulación (B ≥ 10 000) | **Tabla C1:** n, p, k, exacta, normal s/c, normal c/c, simulada, EE_MC | — |
| **C.3** | Errores absolutos respecto de la exacta y verificar el criterio de §7.5 | **Tabla C2:** n, p, \|error s/c\|, \|error c/c\|, ¿cumple criterio? | Ver tabla de criterio abajo |
| **C.4** | Graficar el error según n para cada p; discutir cuándo la corrección **no garantiza** mejora | **Figura C1:** error vs n (una línea por p, con y sin corrección) + párrafo | Peor en p = 0.02 |
| **C.5** | Diseñar n para estimar una media normal con σ = 20 y tolerancia d = 4 ms con probabilidad ≥ 0.95; **comprobar por simulación** | Cálculo + tabla de verificación (n = 96 vs n = 97) | **n = 97** |

### Valores de k y criterio de §7.5

Criterio del libro (diapositiva 46): la aproximación es apropiada si **n > 9·máx(p, q) / mín(p, q)**.

| p | Umbral del criterio | n = 25 | n = 100 | n = 500 |
|---|--------------------|--------|---------|---------|
| 0.02 | n > 441 | k = 2 · ❌ | k = 4 · ❌ | k = 14 · ✅ |
| 0.10 | n > 81 | k = 4 · ❌ | k = 13 · ✅ | k = 57 · ✅ |
| 0.50 | n > 9 | k = 15 · ✅ | k = 55 · ✅ | k = 262 · ✅ |

### Cómo traducir el evento (diapositiva 49)

| Forma | Cálculo de P(Y ≥ k) |
|-------|---------------------|
| Exacta | P(Y ≥ k) = 1 − P(Y ≤ k − 1) → `binom.sf(k − 1, n, p)` |
| Normal sin corrección | P(W ≥ k), con W ~ N(np, npq) |
| Normal **con** corrección | P(W ≥ **k − 0.5**) |
| Simulación | Proporción de las B repeticiones con Y ≥ k, más su EE_MC |

### Diseño de n (C.5)

Fórmula (diapositiva 18):

```
n ≥ ( z_{0.975} · σ / d )²  =  (1.95996 · 20 / 4)²  =  96.04   →   n = 97
```

Comprobación teórica que conviene mostrar en el informe:

| n | P(\|Ȳ − μ\| ≤ 4) | ¿Cumple ≥ 0.95? |
|---|------------------|-----------------|
| 96 | 0.94996 | ❌ (por muy poco) |
| 97 | 0.95114 | ✅ |

> Esto demuestra **por qué se redondea hacia arriba** (diapositiva 18). La simulación debe dar ≈ 0.951 con n = 97.

### Trampas

- **`binom.sf(k, n, p)` es P(Y > k), no P(Y ≥ k).** Para "al menos k" se usa `binom.sf(k − 1, n, p)`.
- Corrección para "Y ≥ a" es **W ≥ a − 0.5** (se resta, no se suma).
- **Caso borde de punto flotante:** en 4 pares (k = 4, 13, 15, 55) el valor np + √(npq) es un entero exacto. Un error de redondeo mínimo podría dar k + 1. Hay que controlarlo en el código y mencionarlo.
- El tamaño n siempre se redondea **hacia arriba** (`math.ceil`).
- Con p = 0.02 gran parte de la normal cae en valores negativos (fuera del soporte) → por eso la aproximación falla (diapositiva 47).
