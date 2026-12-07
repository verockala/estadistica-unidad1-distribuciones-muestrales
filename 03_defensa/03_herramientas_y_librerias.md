# Herramientas y librerías utilizadas

**Para qué sirve este archivo:** poder explicar en la defensa **con qué** se hizo el proyecto, **para qué** sirve cada herramienta y **qué función concreta** se usó en cada cálculo. Si el profesor pregunta "¿cómo calculaste esto?", la respuesta está acá.

---

## 1. Resumen en una tabla

| Herramienta | Versión | Rol en el proyecto | Explicación en una frase |
|-------------|---------|--------------------|--------------------------|
| **Python** | 3.12.10 | Lenguaje | La consigna acepta "R base o Python (NumPy/SciPy)" (diapositiva 57). |
| **NumPy** | 2.5.5 | Simulación | Genera las muestras aleatorias y calcula medias, varianzas e histogramas de forma vectorizada. |
| **SciPy** (`scipy.stats`) | 1.18.1 | Distribuciones exactas | Da las probabilidades, densidades y cuantiles exactos (normal, gamma, χ², t, F, binomial). |
| **pandas** | 3.1.2 | Tablas | Organiza los resultados en tablas y los guarda en CSV. |
| **Matplotlib** | 3.11.2 | Gráficos | Produce los histogramas con las curvas teóricas superpuestas. |
| **python-docx** | 1.2.0 | Informe | Arma el informe Word leyendo las tablas CSV (ningún número escrito a mano). |
| **python-pptx** | 1.0.2 | Presentación | Arma las diapositivas de la defensa. |
| **Microsoft Word / PowerPoint** | 16 | Exportación | Convierte el informe y la presentación a PDF. |
| **Claude Code** (Anthropic) | — | Asistente de IA | Apoyo para organizar la consigna, programar, revisar y redactar. Ver sección 4. |

---

## 2. Qué función se usó para cada cálculo

### Simulación (NumPy)

| Cálculo | Función | Detalle importante |
|---------|---------|--------------------|
| Generador con semilla | `np.random.default_rng(701)` | Generador PCG64. La semilla hace que el resultado sea **reproducible**. |
| Muestras normales | `rng.normal(loc=100, scale=20, size=(B, n))` | `scale` es la **desviación estándar**, no la varianza. |
| Muestras exponenciales | `rng.exponential(scale=100, size=(B, n))` | `scale` es la **media** (1/λ), no la tasa λ. |
| Muestras uniformes | `rng.uniform(a, b, size=(B, n))` | Proyecto B, contraste del ítem 4 (correlación 0 sin independencia). |
| Muestras binomiales | `rng.binomial(n, p, size=B)` | Proyecto C. |
| Media de cada muestra | `muestras.mean(axis=1)` | Una matriz B × n → B medias de una sola vez (vectorización). |
| Varianza muestral S² | `muestras.var(axis=1, ddof=1)` | **`ddof=1` divide por n − 1.** Por defecto NumPy divide por n (sesgada). |
| EE empírico | `medias.std(ddof=1)` | Desviación estándar de las B medias. |
| Probabilidad simulada | `np.mean(u > 2)` | Proporción de réplicas que cumplen el evento. |
| Correlación | `np.corrcoef(x, y)` | Proyecto B, ítem 4. |

### Distribuciones exactas (SciPy)

| Cálculo | Función SciPy | Equivalente en R (clase) |
|---------|---------------|--------------------------|
| Φ(z), acumulada normal | `stats.norm.cdf(z)` | `pnorm(z)` |
| 1 − Φ(z), cola superior | `stats.norm.sf(z)` | `pnorm(z, lower.tail = FALSE)` |
| Cuantil normal | `stats.norm.ppf(0.975)` | `qnorm(.975)` |
| Cola de la Gamma (suma de exponenciales) | `stats.gamma.sf(x, a=n, scale=100)` | `pgamma(x, n, scale = 100, lower.tail = FALSE)` |
| Cuantil χ² | `stats.chi2.ppf(.95, df=9)` | `qchisq(.95, 9)` |
| Cuantil t | `stats.t.ppf(.95, df=9)` | `qt(.95, 9)` |
| Cuantil F | `stats.f.ppf(.95, 9, 14)` | `qf(.95, 9, 14)` |
| P(Y ≥ k) binomial | `stats.binom.sf(k - 1, n, p)` | `pbinom(k - 1, n, p, lower.tail = FALSE)` |
| Densidades para las curvas | `stats.norm.pdf`, `stats.gamma.pdf`, `stats.chi2.pdf`, … | `dnorm`, `dgamma`, `dchisq`, … |
| Asimetría muestral | `stats.skew(x)` | (paquete `e1071` o fórmula) |

**Ojo (pregunta típica):** `sf` es la función de supervivencia, P(X > x). Para la binomial, que es discreta, **P(Y ≥ k) = P(Y > k − 1)**, por eso se usa `sf(k - 1)`.

### Equivalencias con el código R de la clase

| En la clase (R) | En el proyecto (Python) |
|-----------------|-------------------------|
| `set.seed(701)` | `rng = np.random.default_rng(701)` |
| `replicate(B, mean(rexp(n, rate=.1)))` | `rng.exponential(scale=10, size=(B, n)).mean(axis=1)` |
| `hist(m, probability=TRUE)` + `curve(dnorm(...), add=TRUE)` | `ax.stairs(...)` + `ax.plot(x, stats.norm.pdf(x, ...))` |
| `pnorm(x, mu, sigma)` | `stats.norm.cdf(x, mu, sigma)` |

> Con la misma semilla, R y Python **no** generan los mismos números: usan generadores distintos. Las conclusiones sí son las mismas.

---

## 3. Conceptos de programación que pueden preguntar

| Concepto | Qué es | Por qué importa |
|----------|--------|-----------------|
| **Semilla** | Número que fija la secuencia pseudoaleatoria | Reproducibilidad: el mismo código da los mismos números |
| **Pseudoaleatorio** | Secuencia determinista que se comporta como aleatoria | Por eso se puede reproducir |
| **Vectorización** | Generar una matriz B × n y operar por filas, sin bucles | Más rápido y más claro que un `for` de 20 000 vueltas |
| **B (réplicas)** | Cuántas veces se repite el experimento | Controla el **error Monte Carlo**, no la ley teórica |
| **EE_MC** | √(r̂(1 − r̂)/B) | Incertidumbre de una probabilidad simulada |
| **z_MC** | (simulada − exacta)/EE_MC | Si \|z\| ≤ 2, la diferencia es azar de la simulación |
| **CSV** | Tabla en texto plano | El informe lee los números de ahí: nada escrito a mano |

---

## 4. Uso de inteligencia artificial (Claude Code)

### Qué se le pidió

1. Leer el material de la Unidad I y **organizar** la consigna, los entregables y la rúbrica.
2. **Proponer y escribir** el código de simulación siguiendo la consigna de cada proyecto.
3. **Verificar** los valores teóricos (cuantiles, probabilidades exactas) antes de usarlos.
4. Generar los **informes** y la **presentación** a partir de los resultados.
5. Preparar el **guion** y las **preguntas probables** de la defensa.

### Qué es responsabilidad del estudiante (y lo que el profesor va a evaluar)

- **Entender** cada fórmula, cada supuesto y cada número del informe.
- **Ejecutar** el código y comprobar que reproduce los resultados.
- **Explicar** por qué la simulación coincide (o no) con la teoría.
- **Responder** preguntas sin el asistente: la defensa es individual.

### Cómo decirlo en la defensa

> "Programé la simulación en Python con NumPy y SciPy. Usé el asistente de IA Claude Code como apoyo para organizar el trabajo, revisar el código y redactar. Todos los resultados los verifiqué contra la teoría: por ejemplo, en todos los casos |z_MC| ≤ 2."

La IA es una **herramienta**, igual que la calculadora o R. El análisis lo dirige el estudiante. Declararla en el anexo del informe es lo honesto, y ya está incluido.
