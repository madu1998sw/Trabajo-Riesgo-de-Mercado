# RESOLUCIÓN · Ejercicio de Riesgo de Mercado (MEFC 2026)

## Entregables

| Archivo | Contenido |
|---|---|
| `Memoria_Conjunta.pdf` / `.docx` | Memoria de los dos casos con explicación completa y conclusiones comunes (PDF y Word) |
| `caso1/Memoria_Caso1.pdf` / `.docx` | Memoria del caso 1: VaR por simulación histórica (PDF y Word) |
| `caso1/Caso1_VaR_Simulacion_Historica.xlsx` | Plantilla `Resultados` cumplimentada + hoja `Calculo` (todo el caso en una hoja, fórmulas vivas) |
| `caso2/Memoria_Caso2.pdf` / `.docx` | Memoria del caso 2 (PDF y Word): paramétrico DGV, Monte Carlo, correlación, estrés, escenario y nota al comité |
| `caso2/Caso2_VaR_Parametrico_MonteCarlo.xlsx` | `PlantillaResultados` cumplimentada + **una hoja por apartado**: `a_Medicion`, `b_Correlacion`, `c_Estres`, `d_Escenario`, `e_Nota_comite` |
| `comparacion/Comparacion_con_Alvaro.pdf` | Comparación paso a paso con la resolución de Álvaro Chacarra (tablas de idéntico / equivalente / distinto) |

## Comparación con la resolución de Álvaro

Ambas resoluciones son correctas. La mía sigue las fórmulas de clase. En el caso 1, Álvaro usa variaciones absolutas en los tipos y el Component VaR como aportación; con tipos absolutos mi Excel reproduce al céntimo su VaR, EaR, ES e incrementales. El caso 2 es idéntico salvo el VaR Monte Carlo, que difiere por ruido de simulación (20.000 escenarios en mi Excel frente a 2.000.000 en Python en la suya). De las 20 celdas de las plantillas, 11 son idénticas. Para regenerarla: `python comparacion/comparacion.py <ruta al clon de Álvaro>` y después `pdflatex` dos veces en `comparacion/`.

## Resultados principales

**Caso 1** (simulación histórica, 1 día, 95%, fórmulas de clase de R. Knop: todos los factores con LN/EXP, también los tipos, y aportación = VaR − VaR sin el activo): 8 factores · VaR 30.145 € · VaR tipo de cambio 17.507 € · EaR 32.870 € · EaR/VaR 1,090 · ES 39.695 € · mayor riesgo Apple (aporta 9.065 €) · menor riesgo Dólares (aporta 418 €).

**Caso 2** (99%, 10 días; valor de la cartera 809.669 €):

| Concepto | EUR | % |
|---|---|---|
| VaR paramétrico delta-gamma-vega | 42.125 | 5,20% |
| VaR Monte Carlo con revaluación completa | 41.806 | 5,16% |
| Impacto de la aproximación de primer orden | 7.436 | 0,92% |
| VaR con ρ(TEF,BBVA) = 0,90 (MC) | 52.788 | 6,52% |
| VaR estresado, ventana 18/02/2020–10/02/2021 | 81.239 | 10,03% |
| Escenario adverso (revaluación completa) | −54.914 | |

## Reproducir

Requisitos: Python 3 (numpy, scipy, openpyxl, matplotlib), LibreOffice (recalcular) y pdflatex. Los datos de entrada son los Excel de la raíz del repositorio.

```bash
cd RESOLUCION
python3 caso1/caso1.py && python3 caso1/excel_caso1.py
cd caso2 && python3 caso2.py && python3 excel_caso2.py && cd ..
python3 figuras.py && python3 gen_macros.py
cd latex && for f in Memoria_Caso1 Memoria_Caso2 Memoria_Conjunta; do pdflatex $f && pdflatex $f; done && cd ..
python3 gen_word.py   # memorias en Word (requiere pandoc)
```

Los scripts `excel_caso*.py` escriben las fórmulas sin valores calculados. Para obtener las versiones entregadas, con fórmulas y valores, se recalculan con LibreOffice:

```bash
soffice --headless --calc --convert-to xlsx --outdir recalculado caso2/Caso2_VaR_Parametrico_MonteCarlo.xlsx
``` Las únicas cifras pegadas son:
- las normales N(0,1) del Monte Carlo (semilla 20260515);
- la tabla de 4.443 ventanas móviles del apartado c, que también calcula `caso2.py`.

Todos los números de las memorias salen de `valores.tex`, que `gen_macros.py` genera a partir de los resultados.
