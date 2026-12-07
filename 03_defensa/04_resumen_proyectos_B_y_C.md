# Resumen de los Proyectos B y C (por si el profesor pide explicar otro)

**Para qué sirve:** el profesor puede preguntar por cualquiera de los proyectos entregados. Este resumen permite explicar B o C en **un minuto**, con la misma estructura: pregunta → modelo → resultado clave → supuesto.

Las diapositivas 12 y 13 de la presentación (respaldo) muestran la figura principal de cada uno.

---

## Proyecto B — ji cuadrada, t y F

**Pregunta:** cuando σ es desconocida y se estima con S, ¿qué leyes siguen los estadísticos y qué tan seguido una comparación entre dos implementaciones engaña?

**Modelo:** A ~ N(100, 20²) con n = 10; B ~ N(104, 15²) con n = 15; B = 20 000 réplicas.

| Pivote | Ley exacta | Cuantil .95 teórico | Empírico | P(> cuantil) simulada |
|--------|-----------|---------------------|----------|-----------------------|
| Q = 9·S²_A/400 | χ²₉ | 16.919 | 16.806 | 0.0479 ± 0.0015 |
| T = (Ȳ_A − 100)/(S_A/√10) | t₉ | 1.833 | 1.802 | 0.0474 ± 0.0015 |
| F = (S²_A/400)/(S²_B/225) | F₉,₁₄ | 2.646 | 2.665 | 0.0514 ± 0.0016 |

**Tres resultados para contar:**
1. Las tres leyes se verifican (|z_MC| ≤ 1.70).
2. **Correlación cero no es independencia:** en la normal r(Ȳ, S²) ≈ 0 por el Teorema 7.3. En la uniforme también da ≈ 0, pero Ȳ y S² dependen entre sí (forma de arco). En la exponencial, r = 0.70.
3. **Las comparaciones engañan:** D = Ȳ_A − Ȳ_B ~ N(−4, 55) y P(D > 0) = 0.295. Aunque A es 4 ms más rápida, parece más lenta en casi 3 de cada 10 comparaciones.

**Supuesto clave:** normalidad. χ², t, F y la independencia de Ȳ y S² son exactas **solo** bajo normalidad.

> Frase en voz alta: "Al estimar σ con S se paga un precio: la t tiene colas más pesadas y con n = 10 el intervalo con 1.96 cubre solo el 91.8 %."

---

## Proyecto C — binomial y tamaño de muestra

**Pregunta:** ¿cuándo aproxima bien la normal a un conteo de fallos y cuántas mediciones hacen falta para estimar una latencia media con precisión?

**Modelo:** Y ~ Bin(n, p), con p ∈ {0.02, 0.10, 0.50} y n ∈ {25, 100, 500}; evento de alarma Y ≥ k, con k = ⌈np + √(npq)⌉.

**Tres resultados para contar:**
1. **La normal sin corrección subestima siempre.** El peor caso es p = 0.02, n = 25: da 0.0161 cuando la exacta es 0.0886, 5.5 veces más.
2. **La corrección de continuidad (k − 0.5) mejoró en los 9 pares**, pero no garantiza una buena aproximación: con p = 0.02 el error relativo sigue en 13.6 %. El criterio n > 9·máx(p,q)/mín(p,q) es una regla práctica, no una cota.
3. **Diseño de n:** con σ = 20, d = 4 y 95 %: n ≥ (1.96·20/4)² = 96.04, así que **n = 97**. Con 96 la probabilidad es 0.94996 y no alcanza. La simulación confirma ≈ 0.95, pero no puede distinguir 96 de 97: la decisión la da la fórmula.

**Supuesto clave:** ensayos independientes con p constante; para el diseño de n, población normal con σ conocida.

> Frase en voz alta: "Para tasas de fallo bajas la normal falla porque el conteo es asimétrico y pegado a cero; con software moderno conviene usar la binomial exacta."
