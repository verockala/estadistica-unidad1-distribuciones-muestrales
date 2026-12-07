# Instrucciones de ejecución — Proyecto integrador, Unidad I (CA0701)

**Laboratorio de confiabilidad de un servicio computacional**
Universidad de Carabobo · FaCyT · Estadística Inferencial · Unidad I: Distribuciones muestrales y el teorema del límite central.

Este paquete contiene los tres proyectos de la Unidad I. Cada uno tiene su código reproducible, las tablas y figuras que el código genera y el informe.

| Proyecto | Tema | Código | Informe |
|----------|------|--------|---------|
| A | Media muestral y Teorema del Límite Central | `proyecto_A_media_TLC/codigo/proyecto_A.py` | `proyecto_A_media_TLC/informe/Informe_Proyecto_A.pdf` |
| B | Distribuciones ji cuadrada, t y F; diferencia de medias | `proyecto_B_chi2_t_F/codigo/proyecto_B.py` | `proyecto_B_chi2_t_F/informe/Informe_Proyecto_B.pdf` |
| C | Aproximación normal a la binomial y tamaño de muestra | `proyecto_C_binomial_tamano/codigo/proyecto_C.py` | `proyecto_C_binomial_tamano/informe/Informe_Proyecto_C.pdf` |

---

## 1. Requisitos

- **Python 3.10 o superior** (desarrollado y probado con Python 3.12.10 en Windows 11).
- Librerías (versiones usadas): NumPy 2.5.5 · SciPy 1.18.1 · Matplotlib 3.11.2 · pandas 3.1.2.

Instalación:

```bash
python -m pip install -r requirements.txt
```

## 2. Ejecución

Cada script es independiente y se puede ejecutar desde cualquier carpeta:

```bash
python proyecto_A_media_TLC/codigo/proyecto_A.py
python proyecto_B_chi2_t_F/codigo/proyecto_B.py
python proyecto_C_binomial_tamano/codigo/proyecto_C.py
```

Cada script:

1. Simula los datos sintéticos con **semilla fija 701** (`numpy.random.default_rng`).
2. Calcula los valores exactos o aproximados con SciPy.
3. Guarda las tablas (`.csv`) en `tablas/` y las figuras (`.png`) en `figuras/` de su proyecto.
4. Guarda `tablas/metadatos_X.txt` con la semilla, los tamaños, los parámetros y las versiones del software.
5. Imprime las tablas en la consola.

Tiempo aproximado: menos de 30 segundos por proyecto.

## 3. Estructura de cada proyecto

```
proyecto_X/
├── codigo/     script .py (único archivo necesario para reproducir todo)
├── tablas/     resultados numéricos en CSV + metadatos de la ejecución
├── figuras/    gráficos PNG usados en el informe
└── informe/    informe en PDF (y .docx editable)
```

## 4. Reproducibilidad (protocolo mínimo de la consigna)

| Requisito | Cómo se cumple |
|-----------|----------------|
| Semilla fija y reportada | `SEMILLA = 701` al inicio de cada script y en `metadatos_X.txt` |
| Tamaños, parámetros y supuestos | Constantes al inicio de cada script; sección "Modelo" de cada informe |
| Versión del software | `metadatos_X.txt` y anexo de cada informe |
| No eliminar resultados inconvenientes | Todas las réplicas se usan; las discrepancias se reportan con z_MC |
| Error Monte Carlo | Toda probabilidad simulada r̂ se acompaña de EE_MC = √(r̂(1 − r̂)/B) |
| B ≥ 10 000 | B = 20 000 en todos los proyectos (más en los experimentos que lo requieren) |

> Al ejecutar con la misma semilla y las mismas versiones se obtienen exactamente los mismos números. Con otras versiones de NumPy los valores simulados pueden variar levemente, pero las conclusiones no cambian.

## 5. Herramientas utilizadas

- **Python** como lenguaje; **NumPy** para la simulación, **SciPy** para las distribuciones exactas, **pandas** para las tablas y **Matplotlib** para los gráficos.
- El asistente de IA **Claude Code** (Anthropic) se usó como apoyo para organizar, programar, revisar y redactar. Los resultados y su interpretación fueron verificados por los autores.
