# 03 · Estructura del informe (4–6 páginas)

**Lo que pide la consigna (diapositiva 61):** "Informe de 4–6 páginas con método, tablas, gráficos, interpretación y limitaciones."

Esta plantilla se usa **igual para los tres proyectos** (A, B, C). Cada sección indica qué criterio de la rúbrica alimenta.

---

## Esqueleto con presupuesto de páginas

| # | Sección | Extensión | Alimenta el criterio |
|---|---------|-----------|---------------------|
| — | Portada | (no cuenta) | — |
| 1 | Introducción y objetivo | ½ pág. | Interpretación |
| 2 | Modelo y conceptos | ½ – 1 pág. | **Modelación y conceptos** |
| 3 | Método | ½ – 1 pág. | **Reproducibilidad** |
| 4 | Resultados | 2 págs. | **Criterio propio del proyecto** (A, B o C) |
| 5 | Interpretación | ½ – 1 pág. | **Interpretación** |
| 6 | Limitaciones | ¼ – ½ pág. | **Limitaciones** |
| 7 | Conclusiones | ¼ pág. | — |
| — | Referencias | (no cuenta) | — |
| — | Anexo: reproducibilidad y herramientas | (no cuenta) | **Reproducibilidad** |

---

## Qué va en cada sección

### Portada
- Universidad de Carabobo · FaCyT · Departamento de Matemática · Licenciatura en Computación
- Estadística Inferencial (CA0701) · Unidad I
- Título del proyecto (ej.: "Proyecto A: distribución muestral de la media y Teorema del Límite Central")
- Integrante(s), cédula(s), profesor, fecha

### 1. Introducción y objetivo
- La pregunta guía: *¿qué tan precisos y confiables son los estadísticos que resumen el rendimiento de un servicio computacional?*
- Qué pregunta concreta responde **este** proyecto.
- En 3–4 líneas: qué se hizo y qué se encontró.

### 2. Modelo y conceptos  ← 4 puntos de la rúbrica
Definir **explícitamente** (con símbolos):
- **Población** y su ley (ej.: Y ~ N(100, 20²)).
- **Parámetros** verdaderos (μ, σ², p) — son conocidos porque los datos son sintéticos.
- **Muestra aleatoria**: Y₁, …, Yₙ iid.
- **Estadísticos** usados (Ȳ, S², p̂, U_n, Q, T, F, D).
- **Distribución muestral teórica** esperada y el teorema que la justifica (Teorema 7.1, 7.3, 7.4, etc.).
- **Supuestos**: independencia, idéntica distribución, normalidad (cuándo es exacta y cuándo aproximada).

### 3. Método
- Diseño de la simulación Monte Carlo: qué se repite y cuántas veces.
- Valores de **n** y **B**.
- **Semilla** fija.
- Cómo se calcularon los valores exactos (SciPy) y los aproximados.
- Fórmula del error Monte Carlo: EE_MC = √(r̂(1 − r̂)/B).
- Software: versión de Python y librerías.

### 4. Resultados
- **Tablas** con columnas "teórico" y "simulado" lado a lado.
- **Figuras** numeradas (Figura 1, 2…), con título, ejes con nombre y unidades, leyenda y una línea de pie que diga qué se ve.
- Cada tabla y figura se **menciona en el texto** ("En la Tabla 1 se observa…").
- Probabilidades con 4 decimales y su EE_MC al lado.
- **No eliminar resultados inconvenientes.**

### 5. Interpretación
- ¿Coincide la teoría con la simulación? Medirlo: "la diferencia es de X, menor que 2·EE_MC".
- Qué significa en términos del servicio computacional (latencias, fallos).
- Responder a los puntos de discusión de la consigna (ej.: A.5, B.4, C.4).

### 6. Limitaciones
Ejemplos que aplican a esta unidad:
- Datos **sintéticos**: en un sistema real los parámetros son desconocidos.
- Supuesto **iid**: latencias reales suelen estar correlacionadas en el tiempo.
- La normal es una **idealización** (admite latencias negativas).
- **B finito**: los resultados simulados tienen error Monte Carlo.
- Las reglas prácticas (n > 30, criterio de §7.5) son orientaciones, **no cotas rigurosas** de error.

### 7. Conclusiones
- 3–5 viñetas que respondan la pregunta del proyecto.
- Una recomendación práctica (ej.: tamaño de muestra sugerido).

### Referencias
- Wackerly, D. D., Mendenhall, W. y Scheaffer, R. L. (2010). *Estadística matemática con aplicaciones* (7.ª ed.). Cengage Learning. Cap. 7, pp. 346–386.
- Universidad de Carabobo, FaCyT. *CA0701 — Unidad I: Distribuciones muestrales y el teorema del límite central* (material de clase).
- Documentación de NumPy, SciPy y Matplotlib.

### Anexo: reproducibilidad y herramientas
- Cómo ejecutar el código (comando exacto).
- Semilla, n, B, parámetros.
- Versiones: Python, NumPy, SciPy, Matplotlib, pandas.
- **Declaración de uso de IA:** qué se usó (Claude Code) y para qué (organización, apoyo en programación y revisión). El análisis y la interpretación son responsabilidad del estudiante.

---

## Reglas de forma

- [ ] Máximo 6 páginas sin contar portada, referencias ni anexo.
- [ ] Fórmulas escritas con notación matemática (no capturas de código).
- [ ] El código **no** va pegado en el informe: va en el archivo `.py` aparte.
- [ ] Cada número del informe sale del código (nada escrito "a mano").
- [ ] Unidades siempre: milisegundos (ms) para latencias.
