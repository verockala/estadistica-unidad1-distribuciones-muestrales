# Unidad I — Distribuciones muestrales y TLC (CA0701)

**Universidad de Carabobo · FaCyT · Licenciatura en Computación · Estadística Inferencial**

> **Qué pide el profesor:** "Deben enviarme **todos** los proyectos y **exponer uno** de ellos."
> Se entregan los Proyectos **A, B y C** (código + informe cada uno) y se defiende el **Proyecto A** en 8–10 minutos.

---

## Qué enviar al profesor

Enviar la carpeta **`02_entregables/` completa** (comprimida en .zip). Contiene:

| Entregable exigido (diap. 61) | Dónde está |
|-------------------------------|------------|
| Código reproducible (.py) | `02_entregables/proyecto_X/codigo/proyecto_X.py` |
| Archivo de instrucciones | `02_entregables/README.md` + `requirements.txt` |
| Informe de 4–6 páginas | `02_entregables/proyecto_X/informe/Informe_Proyecto_X.pdf` |
| Tablas y figuras | `02_entregables/proyecto_X/tablas/` y `figuras/` |

### Antes de enviar (obligatorio)

1. Abrir cada `Informe_Proyecto_X.docx` y completar en la portada: **nombres, cédulas y nombre del profesor**.
2. Guardar como PDF desde Word (Archivo → Exportar → PDF), reemplazando el PDF existente.
3. Completar el nombre en la diapositiva 1 de `03_defensa/Presentacion_Defensa_Proyecto_A.pptx`.

---

## Mapa de carpetas

```
estadistica/
├── README.md                         ← ESTE archivo
├── documentacion/                    ← material del profesor y libro de texto (no incluido en el repositorio: derechos de autor)
│
├── 01_organizacion/                  ← QUÉ hay que hacer y CÓMO lo evalúan
│   ├── 01_consigna_y_entregables.md     consigna, entregables, rúbrica, checklist final
│   ├── 02_proyectos_A_B_C_detalle.md    cada ítem de A, B y C: qué producir, valores de referencia, trampas
│   └── 03_estructura_del_informe.md     secciones del informe de 4–6 páginas
│
├── 02_entregables/                   ← LO QUE SE ENVÍA AL PROFESOR
│   ├── README.md · requirements.txt     instrucciones de ejecución
│   ├── proyecto_A_media_TLC/            { codigo/, tablas/, figuras/, informe/ }
│   ├── proyecto_B_chi2_t_F/             { codigo/, tablas/, figuras/, informe/ }
│   └── proyecto_C_binomial_tamano/      { codigo/, tablas/, figuras/, informe/ }
│
├── 03_defensa/                       ← preparación de la exposición
│   ├── 01_guion_defensa_proyecto_A.md   guion minuto a minuto + reparto por integrantes
│   ├── 02_preguntas_probables.md        preguntas con respuesta (conceptuales, A, B, C, código)
│   ├── 03_herramientas_y_librerias.md   Python, librerías, funciones usadas, equivalencias con R, uso de IA
│   ├── 04_resumen_proyectos_B_y_C.md    cómo explicar B o C en 1 minuto si lo piden
│   └── Presentacion_Defensa_Proyecto_A.pptx (+ .pdf)   diapositivas con notas del orador
│
└── 04_herramientas/                  ← uso interno (NO se envía)
    ├── informe_comun.py · informe_A.py · informe_B.py · informe_C.py    generan los informes .docx/.pdf
    └── presentacion_A.py                                                 genera la presentación
```

---

## Plan paso a paso

| Paso | Qué se hizo | Estado |
|------|-------------|--------|
| 1 | Organización: consigna, entregables, rúbrica, estructura del informe | ✅ |
| 2 | Proyecto A: código, 3 figuras, 4 tablas, informe | ✅ |
| 3 | Proyecto B: código, 3 figuras, 3 tablas, informe | ✅ |
| 4 | Proyecto C: código, 3 figuras, 4 tablas, informe | ✅ |
| 5 | Instrucciones de ejecución + `requirements.txt` | ✅ |
| 6 | Defensa: guion, preguntas, herramientas, resumen B y C, presentación | ✅ |

## Cómo regenerar todo

```bash
python -m pip install -r 02_entregables/requirements.txt python-docx python-pptx
python 02_entregables/proyecto_A_media_TLC/codigo/proyecto_A.py
python 02_entregables/proyecto_B_chi2_t_F/codigo/proyecto_B.py
python 02_entregables/proyecto_C_binomial_tamano/codigo/proyecto_C.py
cd 04_herramientas
python informe_A.py ; python informe_B.py ; python informe_C.py ; python presentacion_A.py
```

> Regenerar los informes **sobrescribe** los .docx: si ya se completaron los nombres en la portada, hay que volver a completarlos.

---

## Herramientas

Python 3.12 · NumPy · SciPy · pandas · Matplotlib · python-docx · python-pptx · Microsoft Word/PowerPoint (exportación a PDF) · Claude Code (asistente de IA, declarado en cada informe). Detalle en `03_defensa/03_herramientas_y_librerias.md`.
