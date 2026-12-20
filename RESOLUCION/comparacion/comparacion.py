"""Compara la resolución de RESOLUCION con la de Álvaro Chacarra (edición v1-07).

Lee los resultados de ambas resoluciones y genera tablas_comparacion.tex
(tablas paso a paso) y conteo.tex (macros con el recuento por estado).

Uso: python comparacion.py [ruta al clon de AlvaroChacarra/ejercicio-riesgo-de-mercado]
"""

import json
import sys
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook

AQUI = Path(__file__).resolve().parent
RES = AQUI.parent
ALV = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/home/user/alvarochacarra/ejercicio-riesgo-de-mercado")
EJ = ALV / "ejercicio" / "ejecuciones" / "v1-07"

m1 = json.loads((RES / "caso1" / "resultados_caso1.json").read_text())
m2 = json.loads((RES / "caso2" / "resultados_caso2.json").read_text())
a_rec = json.loads((EJ / "recalculo.json").read_text())
a_con = json.loads((EJ / "contraste.json").read_text())
a_aud = json.loads((EJ / "auditoria.json").read_text())
a1, a2 = a_rec["caso1"], a_rec["caso2"]
a1c = a1["con_danone"]

calc = load_workbook(RES / "caso1" / "Caso1_VaR_Simulacion_Historica.xlsx", data_only=True)["Calculo"]
incr_mio = [calc[f"F{r}"].value for r in range(13, 17)]  # contribución de clase


def f(x, d=2):
    """Número en formato español; negativo con signo matemático."""
    s = f"{abs(x):,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"\\ensuremath{{-}}{s}" if x < 0 else s


def p(x, d=2):
    return f(100 * x, d) + "\\,\\%"


def mismo(a, b, tol=0.01):
    return abs(a - b) <= tol


# Controles: lo que se declara idéntico debe coincidir al céntimo
assert mismo(m1["VaR_fx_factor"], a1c["var_fx"])
assert all(mismo(m1["standalone"][k], a1c["var_individual"][j]) for k, j in
           zip(["USD", "Apple", "Danone"], ["Efectivo USD", "Apple", "Danone"]))
# mi sensibilidad con tipos absolutos reproduce su VaR, EaR, ES e incrementales
ab = m1["tipos_absolutos"]
assert mismo(ab["VaR"], a1c["var"]) and mismo(ab["EaR"], a1c["ear"]) and mismo(ab["ES"], a1c["es"])
assert all(mismo(ab["incremental"][k], x) for k, x in zip(["Bono", "USD", "Apple", "Danone"], a_con["historico"]["incremental"]))
assert mismo(m1["N_bono"], a1["nominal_bono"])
assert mismo(m2["cartera"]["valor"], a2["v0"]) and mismo(m2["cartera"]["carry"], a2["tiempo_eur"])
assert mismo(m2["a"]["VaR_DGV"], a2["var_dgv"]) and mismo(m2["a"]["VaR_primer_orden"], a2["var_primer_orden"])
assert mismo(m2["a"]["impacto_primer_orden"], a2["impacto_primer_orden"])
assert mismo(m2["c"]["VaR_stress"], a2["estres"]["var"])
assert mismo(m2["c"]["solo_acc_VaR_su_ventana"], a2["estres_solo_acciones"]["var"])
assert mismo(m2["d"]["PyG"], a2["pnl_adverso_total"])
assert mismo(m2["a"]["VaR_DGV_1d"], a_aud["caso2"]["sensibilidad_raiz_del_tiempo"]["dgv_un_dia"])
assert mismo(m2["d"]["PyG_sin_subida_vol"], a_aud["caso2"]["pnl_adverso_alternativas_volatilidad"]["0"])
assert mismo(m2["cartera"]["gam"], 2 * a2["cuadratico"])

se = m2["a"]["se_MC_20k"]
exacto_base = a_con["revaloracion"]["Base"]["integrado"]
exacto_rho = a_con["revaloracion"]["Rho"]["integrado"]
mc_mio, mc_alv = m2["a"]["VaR_MC_20k"], a2["mc"]["base"]["var_principal"]
rho_mio, rho_alv = m2["b"]["VaR_MC_20k"], a2["mc"]["rho_090"]["var_principal"]
inc_rho_mio = rho_mio / mc_mio - 1
inc_rho_alv = rho_alv / mc_alv - 1
cf_alv = a_con["cornish_fisher"]["reciente"]["var"]

K, KA = ["Bono", "USD", "Apple", "Danone"], ["Bono", "Efectivo USD", "Apple", "Danone"]
I, E, D, A, M = "I", "E", "D", "A", "M"
IG = "Igual"

# (paso, mío, Álvaro, estado, explicación)
SECCIONES = {
    "c1h": ("Caso 1 · Hipótesis y construcción de escenarios", [
        ("Posición en Danone", "Corto de $-$1.000.000\\,€ ("
         + f(m1["n_dan"]) + " acciones)", IG, I,
         "La hoja \\emph{Cartera} la incluye aunque el PDF no la cite. R.~Knop confirmó a Álvaro que el corto entra."),
        ("Bono: valor y nominal", "1.000.000\\,€ de mercado $\\Rightarrow$ nominal " + f(m1["N_bono"])
         + "\\,€ (precio " + f(m1["precio_bono"], 4) + "\\,\\%)", IG, I,
         "Ambos descuentan los cupones del 3\\,\\% con la curva cero (capitalización anual) y despejan el nominal. Knop confirmó que el millón es valor de mercado."),
        ("Número de escenarios", "489 observaciones $\\Rightarrow$ 488 variaciones diarias", IG, I,
         "Misma muestra (filas 5--493 de \\emph{Series})."),
        ("Tipos de interés", "Logarítmicos: $z_s=z_0\\,e^{r}$ (hoja BONO de clase)", "Variación absoluta: $z_s=z_0+\\Delta z$", D,
         "Es la diferencia de fondo. Yo aplico la fórmula de clase de Knop (en clase dijo que, sin tipos negativos, «no pasa nada por hacerlo logarítmico»). Álvaro usa la alternativa de clase para tipos negativos porque el tipo a 1 año está cerca de cero. Las dos son válidas."),
        ("Acciones y EURUSD", "$p_s=p_0\\,e^{r}$ con $r=\\ln(P_t/P_{t-1})$", "$p_s=p_0\\,P_t/P_{t-1}$", E,
         "Es la misma operación: $e^{\\ln(P_t/P_{t-1})}=P_t/P_{t-1}$."),
        ("Valoración", "Revaluación completa de los 4 activos en euros", IG, I, ""),
        ("Percentil", "\\texttt{PERCENTIL.EXC}, posición $(n+1)\\cdot 5\\,\\%=24{,}45$", "\\texttt{numpy} método \\emph{weibull}", E,
         "Son la misma fórmula: interpolan entre la pérdida 24 y la 25 con peso 0,45."),
        ("Días que fijan el VaR", "Escenarios " + " y ".join(map(str, m1["escenario_VaR"])), "Filas 233--234 y 187--188 de \\emph{Series} (escenarios 229 y 183)", D,
         "Cambian porque cambia el resultado del bono en cada día."),
    ]),
    "c1r": ("Caso 1 · Respuestas de la plantilla y análisis", [
        ("1) Factores de riesgo", "8", "8", I, "5 tipos cero, EURUSD, Apple y Danone."),
        ("2) VaR total 95\\,\\%", f(m1["VaR"]), f(a1c["var"]), D, "Por los tipos logarítmicos ($+$" + f(m1["VaR"] - a1c["var"]) + "\\,€, un 0,8\\,\\%). Con tipos absolutos mi Excel da exactamente su cifra."),
        ("3) VaR por tipo de cambio", f(m1["VaR_fx_factor"]), f(a1c["var_fx"]), I,
         "Ambos mueven solo el EURUSD sobre toda la exposición en dólares (efectivo y Apple), como la hoja RVFX de clase."),
        ("4) EaR 95\\,\\%", f(m1["EaR"]), f(a1c["ear"]), D, "Por los tipos. Misma fórmula (percentil 95\\,\\%)."),
        ("5) Ratio EaR/VaR", f(m1["ratio"], 4), f(a1c["ratio"], 4), D, "Por los tipos."),
        ("6) Expected Shortfall", f(m1["ES"]), f(a1c["es"]), D, "Por los tipos. Misma fórmula (media de las 24 pérdidas peores)."),
        ("7) Activo de mayor riesgo", m1["mayor"], "Apple", I, "Ambos ordenan por VaR individual."),
        ("8) Su aportación", f(m1["contrib"]["Apple"]) + " (VaR $-$ VaR sin Apple)", f(a1c["aportaciones"]["Apple"]) + " (Component VaR)", D,
         "Distinta definición. Yo uso la de la clase de Knop («poner cero acciones»), que no suma el VaR. Álvaro usa el Component VaR del temario (p.~68), que sí lo suma."),
        ("9) Activo de menor riesgo", "Dólares", "Bono", D,
         "Por los tipos: con logaritmos el VaR individual del bono sube a " + f(m1["standalone"]["Bono"]) + " y supera al de los dólares (" + f(m1["standalone"]["USD"]) + ")."),
        ("10) Su aportación", f(m1["contrib"]["USD"]), f(a1c["aportaciones"]["Bono"]), D, "Otro activo y otra definición de aportación."),
        ("VaR individual del bono", f(m1["standalone"]["Bono"]), f(a1c["var_individual"]["Bono"]), D, "Por los tipos."),
        ("VaR individuales de USD, Apple y Danone",
         " / ".join(f(m1["standalone"][k]) for k in ["USD", "Apple", "Danone"]), IG, I, "No dependen de los tipos."),
        ("Contribución quitando el activo", " / ".join(f(x) for x in incr_mio),
         " / ".join(f(x) for x in a_con["historico"]["incremental"]), D,
         "Misma fórmula (VaR $-$ VaR sin el activo); cambia por los tipos. Yo la llevo a la plantilla; Álvaro la da como «incremental»."),
        ("Component VaR (Euler)", "Pro memoria: " + " / ".join(f(m1["component"][k]) for k in K),
         "En la plantilla: " + " / ".join(f(a1c["aportaciones"][k]) for k in KA), D, "Misma fórmula; cambia por los tipos."),
        ("Sensibilidad a la otra convención", "Recalcula con tipos absolutos: VaR " + f(m1["tipos_absolutos"]["VaR"]) + ", EaR "
         + f(m1["tipos_absolutos"]["EaR"]) + ", ES " + f(m1["tipos_absolutos"]["ES"]),
         "Compara la mayor subida a 1 año: 27,41\\,pb (absoluto) frente a 169,25\\,pb (relativo)", D,
         "Mi sensibilidad reproduce al céntimo su VaR, EaR, ES e incrementales: la única diferencia de cálculo son los tipos."),
        ("Cartera sin Danone", "VaR sin cada activo (sin Danone: " + f(m1["VaR_sin"]["Danone"]) + ")",
         "Tabla propia: VaR " + f(a1["sin_danone"]["var"]) + ", EaR " + f(a1["sin_danone"]["ear"])
         + ", ES " + f(a1["sin_danone"]["es"]), A, "Álvaro añade el EaR y el ES de la cartera sin Danone."),
        ("Beneficio de diversificación", f(m1["suma_standalone"] - m1["VaR"]) + " ($\\sum$ individuales $-$ VaR)", "---", M, ""),
    ]),
    "c2h": ("Caso 2 · Hipótesis comunes y valoración", [
        ("Ventana de calibración", "24/05/2024--15/05/2026, 503 variaciones", IG, I, ""),
        ("Factores de riesgo", "Rendimiento simple de BBVA y TEF; cambio absoluto de la volatilidad", IG, I, ""),
        ("Covarianza", "Muestral con media ($n-1$)", IG, I,
         "Yo añado como sensibilidad la versión con media cero: DGV de 42.173 (+0,1\\,\\%)."),
        ("Escalado a 10 días", "$\\Sigma_{10}=10\\,\\Sigma_1$", IG, I, "A.~Cortés lo confirmó a Álvaro."),
        ("Correlaciones", "0,158 / $-$0,426 / $-$0,176", IG, I, "BBVA--TEF, BBVA--vol y TEF--vol."),
        ("Put (Black-Scholes)", f(m2["cartera"]["put"], 6) + "\\,€; $d_1=" + f(m2["cartera"]["griegas"]["d1"], 5) + "$", IG, I, ""),
        ("Griegas", "$\\Delta=" + f(m2["cartera"]["griegas"]["delta"], 5) + "$, $\\Gamma=" + f(m2["cartera"]["griegas"]["gamma"], 5)
         + "$, vega " + f(m2["cartera"]["griegas"]["vega"], 4), IG, I,
         "Álvaro las contrasta además con diferencias finitas."),
        ("Valor de la cartera", f(m2["cartera"]["valor"]) + "\\,€", IG, I, ""),
        ("Plazo de la put", "$T_0=0{,}5$; $T_1=T_0-10/365$", IG, I, "Diez días naturales, como pide el enunciado."),
    ]),
    "c2a": ("Caso 2 · Apartado a) Medición del VaR", [
        ("Efecto del tiempo en el DGV", "Exacto: $n\\,[P(T_1)-P(T_0)]=" + f(m2["cartera"]["carry"]) + "$", IG, I,
         "Ninguno usa la theta lineal ($" + f(m2["cartera"]["theta_lineal"]) + "$, que yo dejo como referencia)."),
        ("Coeficiente de gamma", f(m2["cartera"]["gam"]) + " (escribo $\\tfrac12\\gamma x^2$)",
         f(a2["cuadratico"]) + " (incluye el $\\tfrac12$)", E, "Es la misma convexidad con otra notación."),
        ("Percentil DGV", "Integración condicional en $r_{BBVA}$ y bisección (Gauss-Legendre en Python; rejilla de 721 puntos en Excel)",
         "Integración condicional en $r_{BBVA}$ (\\texttt{scipy quad} + \\texttt{brentq})", E,
         "Mismo método exacto, con distinta implementación numérica. Coinciden al céntimo."),
        ("VaR DGV", f(m2["a"]["VaR_DGV"]) + " (" + p(m2["a"]["VaR_DGV_pct"]) + ")", f(a2["var_dgv"]), I, ""),
        ("VaR de primer orden", f(m2["a"]["VaR_primer_orden"]), f(a2["var_primer_orden"]), I, "Delta y vega, sin gamma."),
        ("Impacto del primer orden", f(m2["a"]["impacto_primer_orden"]) + " (" + p(m2["a"]["impacto_primer_orden_pct"]) + ")",
         f(a2["impacto_primer_orden"]), I, "Primer orden menos DGV. Cortés confirmó esta definición."),
        ("Tamaño de la simulación", "20.000 escenarios vivos en Excel (semilla 20260515) y 1.000.000 en Python",
         "2.000.000 en Python (semilla 42); Excel revalúa los 2 sorteos de corte", D,
         "Yo priorizo que el Excel recalcule todo; Álvaro, la precisión."),
        ("VaR Monte Carlo (plantilla)", f(mc_mio), f(mc_alv), D,
         "Ruido de simulación. El valor sin ruido (integración con revaluación completa, de Álvaro) es " + f(exacto_base)
         + ": mi cifra queda " + f(exacto_base - mc_mio, 0) + "\\,€ por debajo (" + f((exacto_base - mc_mio) / se, 2)
         + " errores estándar; EE de " + f(se, 0) + "). Ambas son correctas; la suya es más precisa."),
        ("Revaluación Monte Carlo", "$S=S_0(1+x)$, $\\sigma=\\sigma_0+\\Delta\\sigma$, put con $T_1$ y el strike original", IG, I, ""),
        ("Volatilidades no positivas", "Suelo del 1\\,\\%", "Sustituir por 0,01\\,\\% (y spots $\\le 0$ por 0)", D,
         "Dos criterios coherentes. Ninguno se activa (0 casos), así que no cambia nada."),
        ("Cornish-Fisher (control)", f(m2["a"]["VaR_CornishFisher"]) + " (asimetría y curtosis)", f(cf_alv) + " (solo asimetría)", D,
         "Misma asimetría (0,3999). Yo añado el término de curtosis. Es solo un control del DGV."),
        ("MC sobre el polinomio DGV", f(m2["a"]["VaR_MC_sobre_DGV_1e6"]) + " (1\\,M)", f(a2["var_simulacion_polinomio"]) + " (2\\,M)", E,
         "Ruido de simulación; ambos validan el percentil DGV."),
        ("VaR sin ruido por integración", "---", f(exacto_base), A, "Separa el error de la aproximación DGV del error de muestreo."),
        ("Raíz del tiempo", "DGV 1 día " + f(m2["a"]["VaR_DGV_1d"]) + " $\\times\\sqrt{10}$ = " + f(m2["a"]["VaR_DGV_1d_x_raiz10"]), IG, I,
         "Ambos concluyen que no es apropiado con opciones (sobrestima un 9,9\\,\\%)."),
        ("Exposiciones", "Delta neta de " + f(m2["a"]["exposiciones"]["delta_neto_BBVA_acc"], 0) + " acciones de BBVA; vega "
         + f(m2["a"]["exposiciones"]["vega_1pp"]) + "\\,€/pp", IG, I, ""),
        ("VaR solo acciones (efecto de la put)", f(m2["b"]["VaR_solo_acciones_base"]) + " (delta-normal)",
         f(a_aud["caso2"]["contrastes_mc_2_millones"]["mercado_reciente_sin_put"]["var"]) + " (MC 2\\,M)", E,
         "La cartera sin put es lineal, así que el delta-normal es exacto; la diferencia es ruido."),
        ("VaR aislado por factor", "BBVA " + f(m2["a"]["VaR_aislado_BBVA"], 0) + "; TEF " + f(m2["a"]["VaR_aislado_TEF"], 0)
         + "; vol " + f(m2["a"]["VaR_aislado_vol"], 0), "---", M, ""),
    ]),
    "c2b": ("Caso 2 · Apartado b) Correlación 0,90", [
        ("Validez de la matriz", "Válida sin ajuste; autovalor mínimo " + f(m2["b"]["autovalores"][0], 4), IG, I, ""),
        ("Rango admisible de $\\rho$", "Menores principales, $\\det=" + f(m2["b"]["det"], 4) + "$, $\\rho\\in[" + f(m2["b"]["rango_rho12"][0], 3)
         + ";\\," + f(m2["b"]["rango_rho12"][1], 3) + "]$", "---", M, ""),
        ("VaR Monte Carlo $\\rho=0{,}90$", f(rho_mio) + " (+" + p(inc_rho_mio, 1) + ")", f(rho_alv) + " (+" + p(inc_rho_alv, 1) + ")", D,
         "Ruido de simulación. Valor sin ruido: " + f(exacto_rho) + "; mi cifra queda " + f(exacto_rho - rho_mio, 0)
         + "\\,€ por debajo. Las conclusiones coinciden."),
        ("VaR DGV con $\\rho=0{,}90$", f(m2["b"]["VaR_DGV"]), "---", M, ""),
    ]),
    "c2c": ("Caso 2 · Apartado c) VaR estresado", [
        ("Criterio", "Máximo VaR DGV de la cartera actual en ventanas de 252 sesiones", IG, I, ""),
        ("Ventanas evaluadas", "4.443 desde 2008", IG, I, ""),
        ("Ventana elegida", m2["c"]["inicio"][8:10] + "/" + m2["c"]["inicio"][5:7] + "/" + m2["c"]["inicio"][:4] + "--"
         + m2["c"]["fin"][8:10] + "/" + m2["c"]["fin"][5:7] + "/" + m2["c"]["fin"][:4], IG, I,
         "Álvaro añade que la segunda ventana solo difiere en 0,69\\,€."),
        ("VaR estresado", f(m2["c"]["VaR_stress"]) + " (" + p(m2["c"]["VaR_stress_pct"]) + ")", f(a2["estres"]["var"]), I, ""),
        ("Frente al reciente", "$\\times$" + f(m2["c"]["ratio_vs_reciente"], 2), "+92,85\\,\\%", I, "Es la misma cifra."),
        ("Cartera solo de acciones", "Ventana 21/02/2020--15/02/2021, VaR " + f(m2["c"]["solo_acc_VaR_su_ventana"])
         + "; la ventana con put queda 3.ª", IG, I, ""),
        ("Dato atípico del 09/09/2022", "No detectado", "Vol de BBVA 10,464\\,\\% entre 34,99\\,\\% y 33,42\\,\\%. Lo conserva y prueba a imputarlo",
         A, "Imputarlo no cambia la ventana ni el VaR, y queda fuera de la ventana reciente. No afecta a mis resultados, pero es un control que yo no hice."),
        ("Monte Carlo con covarianza de estrés", f(m2["c"]["VaR_MC_stress_1e6"]) + " (1\\,M)",
         f(a_aud["caso2"]["contrastes_mc_2_millones"]["ventana_estres_revaloracion_completa"]["var"]) + " (2\\,M)", E, "Ruido de simulación."),
    ]),
    "c2d": ("Caso 2 · Apartado d) Escenario adverso", [
        ("Resultado de la cartera", f(m2["d"]["PyG"]), f(a2["pnl_adverso_total"]), I, "Revaluación completa con $T_1$ y vol +10\\,pp."),
        ("Desglose BBVA / TEF / puts", f(m2["d"]["componentes"]["BBVA"]) + " / " + f(m2["d"]["componentes"]["TEF"]) + " / +"
         + f(m2["d"]["componentes"]["puts"]), IG, I, ""),
        ("Sin subida de volatilidad", f(m2["d"]["PyG_sin_subida_vol"]), IG, I, ""),
        ("Volatilidad $-$10\\,pp", "---", f(a_aud["caso2"]["pnl_adverso_alternativas_volatilidad"]["-0.1"]), A, ""),
        ("Comparación con el VaR", f(m2["d"]["veces_VaR_DGV"], 2) + " veces el VaR DGV",
         "Supera el VaR MC en 12.941,72\\,€", E, "La misma idea, medida frente a distinto VaR."),
        ("Aproximaciones y probabilidad", "DGV " + f(m2["d"]["PyG_DGV"]) + "; primer orden " + f(m2["d"]["PyG_primer_orden"])
         + "; Mahalanobis " + f(m2["d"]["mahalanobis"], 2), "---", M, ""),
    ]),
    "c2e": ("Caso 2 · Apartado e) Nota al comité", [
        ("Metodología habitual", "Monte Carlo con revaluación completa; DGV como control", IG, I, ""),
        ("Consumo del límite de 250.000\\,€", p(mc_mio / 250000), p(mc_alv / 250000), E, "Difiere solo por la cifra Monte Carlo."),
        ("Decisión", "Mantener la cartera", IG, I, ""),
        ("Riesgos que vigilar", "Correlación, régimen de estrés, Telefónica sin cubrir, vencimiento de las puts", IG, I, ""),
        ("Extensión", "Una página como máximo", IG, I, ""),
    ]),
    "fmt": ("Formato de la entrega", [
        ("Plantillas Excel", "Formato original intacto; solo relleno las celdas", "Cambia rótulos y añade filas (2b, 2d, 2e, controles)", D,
         "Las 20 celdas pedidas están en el mismo sitio en ambas."),
        ("Hojas de cálculo", "Una hoja por apartado (como pediste)", "Una hoja por tipo de cálculo (7 y 12 hojas)", D, ""),
        ("Monte Carlo en Excel", "20.000 escenarios con fórmulas vivas", "Sorteos de corte importados de Python", D, ""),
        ("Memoria", "\\LaTeX: tres PDF (4, 7 y 12 páginas)", "ReportLab: un PDF de 5 páginas", D, ""),
    ]),
}

NOMBRE = {I: "Idéntico", E: "Equivalente", D: "Distinto, válido", A: "Solo Álvaro", M: "Solo mío"}
CLAVE = {I: "Ig", E: "Eq", D: "Di", A: "Al", M: "Mi"}


def fila(paso, mio, alv, est, por):
    if alv == IG:
        cuerpo = f"\\multicolumn{{2}}{{p{{\\dimexpr\\cMio+\\cAlv+2\\tabcolsep\\relax}}}}{{\\centering {mio}}}"
    else:
        cuerpo = f"{mio} & {alv}"
    return f"{paso} & {cuerpo} & \\est{CLAVE[est]} & {por} \\\\"


tex, total, por_seccion = [], Counter(), {}
for clave, (titulo, filas) in SECCIONES.items():
    c = Counter(r[3] for r in filas)
    por_seccion[clave] = (titulo, c)
    total.update(c)
    tex.append(f"\\subsection*{{{titulo}}}\\addcontentsline{{toc}}{{subsection}}{{{titulo}}}")
    tex.append("\\begin{tablacomp}")
    tex += [fila(*r) for r in filas]
    tex.append("\\end{tablacomp}")
(AQUI / "tablas_comparacion.tex").write_text("\n".join(tex) + "\n", encoding="utf-8")

# Tabla resumen por sección y macros de recuento
res = ["\\begin{tabular}{l*{5}{c}c}\\toprule",
       "Bloque & \\est{Ig} & \\est{Eq} & \\est{Di} & \\est{Al} & \\est{Mi} & Total \\\\\\midrule"]
for clave, (titulo, c) in por_seccion.items():
    res.append(titulo.replace("Caso 2 · ", "C2 · ").replace("Caso 1 · ", "C1 · ") + " & "
               + " & ".join(str(c[k]) for k in (I, E, D, A, M)) + f" & {sum(c.values())} \\\\")
res.append("\\midrule\\textbf{Total} & " + " & ".join(f"\\textbf{{{total[k]}}}" for k in (I, E, D, A, M))
           + f" & \\textbf{{{sum(total.values())}}} \\\\\\bottomrule\\end{{tabular}}")
(AQUI / "tabla_resumen.tex").write_text("\n".join(res) + "\n", encoding="utf-8")

n = sum(total.values())
macros = {"nTotal": n, "nIg": total[I], "nEq": total[E], "nDi": total[D], "nAl": total[A], "nMi": total[M],
          "nIgEq": total[I] + total[E], "nComunes": n - total[A] - total[M]}
macros["nComunesIgEq"] = macros["nIgEq"]
(AQUI / "conteo.tex").write_text("".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in macros.items())
                                 + f"\\newcommand{{\\mcMio}}{{{f(mc_mio)}}}\\newcommand{{\\mcAlv}}{{{f(mc_alv)}}}"
                                 f"\\newcommand{{\\mcExacto}}{{{f(exacto_base)}}}\\newcommand{{\\mcSE}}{{{f(se, 0)}}}\n",
                                 encoding="utf-8")
print(dict(total), "total", n, "comunes", macros["nComunes"])

# Plantillas: las 20 celdas pedidas, leídas de los dos libros entregados
ENT = ALV / "ejercicio" / "entrega" / "edicion-v1-07"
libros = [
    ("Caso 1", load_workbook(RES / "caso1" / "Caso1_VaR_Simulacion_Historica.xlsx", data_only=True)["Resultados"],
     load_workbook(ENT / "Caso 1 - VaR histórico.xlsx", data_only=True)["Resultados"],
     [("B1", "Factores de riesgo"), ("B2", "VaR total"), ("B3", "VaR tipo de cambio"), ("B4", "EaR"), ("B5", "Ratio EaR/VaR"),
      ("B6", "Expected Shortfall"), ("B7", "Activo de mayor riesgo"), ("C7", "Su aportación"), ("B8", "Activo de menor riesgo"),
      ("C8", "Su aportación")]),
    ("Caso 2", load_workbook(RES / "caso2" / "Caso2_VaR_Parametrico_MonteCarlo.xlsx", data_only=True)["PlantillaResultados"],
     load_workbook(ENT / "Caso 2 - Riesgo de mercado.xlsx", data_only=True)["PlantillaResultados"],
     [("C5", "VaR paramétrico DGV"), ("D5", "en \\% del valor"), ("C6", "VaR Monte Carlo"), ("D6", "en \\% del valor"),
      ("C8", "Impacto primer orden"), ("D8", "en \\% del valor"), ("C11", "VaR estresado"), ("D11", "en \\% del valor"),
      ("C12", "Inicio de la ventana"), ("D12", "Fin de la ventana")]),
]


def ver(v, celda):
    if isinstance(v, str):
        return v
    if hasattr(v, "strftime"):
        return v.strftime("%d/%m/%Y")
    if celda.startswith("D") and abs(v) < 1:
        return p(v, 2)
    if float(v).is_integer():
        return str(int(v))
    return f(v, 4 if abs(v) < 10 else 2)


pl, iguales = ["\\begin{tabular}{llrrc}\\toprule Caso & Celda y contenido & Mía & Álvaro & Estado \\\\\\midrule"], 0
for caso, ws_m, ws_a, celdas in libros:
    for celda, nombre in celdas:
        vm, va = ws_m[celda].value, ws_a[celda].value
        ok = vm == va if isinstance(vm, str) or hasattr(vm, "strftime") else abs(vm - va) < 0.005 * (1 if abs(vm) > 1 else 0.01)
        iguales += ok
        pl.append(f"{caso} & \\texttt{{{celda}}} {nombre} & {ver(vm, celda)} & {ver(va, celda)} & "
                  + ("\\est{Ig}" if ok else "\\est{Di}") + " \\\\")
    pl.append("\\midrule")
pl[-1] = "\\bottomrule\\end{tabular}"
(AQUI / "tabla_plantillas.tex").write_text("\n".join(pl) + "\n", encoding="utf-8")
with (AQUI / "conteo.tex").open("a", encoding="utf-8") as fh:
    fh.write(f"\\newcommand{{\\nCeldasIg}}{{{iguales}}}\n")
print("celdas iguales", iguales, "de 20")
