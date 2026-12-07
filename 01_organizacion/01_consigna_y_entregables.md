# 01 · Consigna, entregables y evaluación

**En una línea:** enviar los 3 proyectos (A, B, C) con código reproducible e informe, y defender uno de ellos en 8–10 minutos.

Fuente: `documentacion/Unidad_I_Distribuciones_Muestrales.pdf`, diapositivas 57 a 62.

---

## 1. La pregunta guía (diapositiva 57)

> **¿Qué tan precisos y confiables son los estadísticos que resumen el rendimiento de un servicio computacional?**

Todo el proyecto responde esto. Los cuatro objetivos declarados:

1. **Modelar** latencias bajo condiciones controladas y fallos de solicitudes.
2. **Construir** distribuciones muestrales mediante simulación Monte Carlo.
3. **Contrastar** resultados exactos o aproximados con los resultados experimentales.
4. **Recomendar** tamaños muestrales y explicar los límites del modelo.

### Modalidad

| Aspecto | Lo que dice la consigna |
|---------|------------------------|
| Equipo | 2–3 estudiantes |
| Defensa | **Individual** (cada uno responde por sí mismo) |
| Software | R base **o Python (NumPy/SciPy)** → usamos **Python** |
| Datos | **Sintéticos** (simulados), para que los parámetros verdaderos sean conocidos |

---

## 2. Qué se entrega (diapositiva 61)

| # | Entregable | Formato | Qué debe contener |
|---|-----------|---------|-------------------|
| 1 | **Código reproducible** | `.py` o notebook `.ipynb` | Un script por proyecto. Corre de principio a fin sin tocar nada y regenera **todas** las tablas y figuras. |
| 2 | **Archivo de instrucciones** | `README.md` (o `.txt`) | Cómo instalar y ejecutar, versión de Python y librerías, semilla usada, qué archivo genera qué. |
| 3 | **Informe** | 4–6 páginas (PDF) | Método, tablas, gráficos, interpretación y **limitaciones**. Estructura en `03_estructura_del_informe.md`. |
| 4 | **Defensa** | 8–10 minutos | Cada integrante explica **al menos un resultado y un supuesto**. |

### Protocolo mínimo de reproducibilidad (OBLIGATORIO, diapositiva 61)

Esto se evalúa explícitamente en el último criterio de la rúbrica. No es opcional.

- [ ] **Fijar y reportar la semilla** (ej.: `np.random.default_rng(701)`).
- [ ] Reportar **tamaños** (`n`, `B`), **parámetros** (μ, σ, p), **versión del software** y **supuestos**.
- [ ] **No eliminar resultados inconvenientes.** Si algo no coincide con la teoría, se reporta y se explica.
- [ ] Para **cada probabilidad simulada** r̂ obtenida con B repeticiones, reportar su error estándar Monte Carlo:

  ```
  EE_MC = sqrt( r̂ (1 − r̂) / B )
  ```

  Si r̂ = 0 o r̂ = 1, advertir que ese EE es **poco informativo** (da 0, pero eso no significa precisión perfecta).

---

## 3. Cómo evalúan — rúbrica de 20 puntos (diapositiva 62)

| Criterio | Evidencia que buscan | Pts | Dónde se gana |
|----------|---------------------|-----|---------------|
| **Modelación y conceptos** | Define parámetros, muestra, estadísticos y supuestos | 4 | Sección "Modelo" de **los tres** informes |
| **Media y TLC** | Error estándar, histogramas, estandarización y contraste de colas | 4 | **Proyecto A** |
| **Leyes exactas y diferencia** | Pivotes correctos, grados de libertad y comparación teórica | 4 | **Proyecto B** |
| **Binomial y tamaño** | Eventos, corrección de continuidad, errores y diseño de n | 4 | **Proyecto C** |
| **Reproducibilidad y defensa** | Código ejecutable, incertidumbre Monte Carlo, interpretación y limitaciones | 4 | Los tres + la exposición |
| **Total** | | **20** | |

> **Por qué hay que entregar los tres:** la rúbrica tiene un criterio por proyecto (A, B, C). Si falta uno, se pierden directamente 4 puntos.
> El proyecto que se expone pesa sobre todo en el último criterio.
>
> Nota de la diapositiva: "La calificación propuesta se ajusta al esquema de evaluación que determine el profesor."

---

## 4. Puntos a confirmar con el profesor

Decisiones provisionales mientras no haya respuesta:

| Duda | Decisión provisional | Por qué |
|------|---------------------|---------|
| ¿Un informe **por proyecto** o **uno integrado** de 4–6 páginas? | Uno por proyecto (4–6 págs. c/u) | Dijo "enviarme todos los proyectos". Si pide uno solo, se fusionan fácil. |
| ¿Trabajo **individual** o en **equipo**? | Por definir | Cambia el reparto de la defensa (cada integrante: ≥1 resultado + ≥1 supuesto). |
| Fecha de entrega y de defensa | Por definir | "Según calendario docente" (diapositiva 4). |
| Formato del informe (PDF / Word) | PDF | Formato estándar que no se desconfigura. |
| ¿Cuál proyecto exponer? ¿Lo elige el estudiante? | Por definir | Se decide en el Paso 6. |

---

## 5. Checklist final de entrega

Antes de enviar, todo debe estar marcado:

**Por cada proyecto (A, B, C):**
- [ ] El script corre completo desde cero y regenera figuras y tablas.
- [ ] Semilla fija y reportada.
- [ ] B ≥ 10 000 repeticiones (lo exige cada consigna).
- [ ] Cada probabilidad simulada tiene su EE_MC al lado.
- [ ] Todas las figuras tienen título, ejes con nombre y unidades (ms), y leyenda.
- [ ] Todas las tablas comparan **teórico vs. simulado**.
- [ ] Informe de 4–6 páginas con: modelo, método, resultados, interpretación, limitaciones, referencias.

**General:**
- [ ] `README.md` de ejecución con versiones de Python y librerías.
- [ ] Referencia al libro base: Wackerly, Mendenhall y Scheaffer (2010), 7.ª ed., cap. 7.
- [ ] Declaración del uso de herramientas (Python, librerías y asistente de IA).
- [ ] Defensa ensayada y cronometrada (8–10 min).
