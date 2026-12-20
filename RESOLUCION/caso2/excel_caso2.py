"""Plantilla del caso 2 cumplimentada: una hoja por apartado (a-e), fórmulas vivas."""
import json, numpy as np, openpyxl, pathlib
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.chart import LineChart, Reference
from openpyxl.utils import get_column_letter as CL
HERE = pathlib.Path(__file__).parent; BASE = HERE.parents[1]
R = json.load(open(HERE / "resultados_caso2.json")); sim = np.load(HERE / "simulaciones.npz"); rol = np.load(HERE / "rolling.npz")
wb = openpyxl.load_workbook(BASE / "MEFC_Datos_ejercicios_riesgo_mercado_2026_5.xlsx")
NROW = 4697                                   # última fila de datos (2008-01-02)
HF = Font(bold=True, color="FFFFFF"); HFILL = PatternFill("solid", fgColor="1F3864")
Y = PatternFill("solid", fgColor="FFF2CC"); GR = PatternFill("solid", fgColor="E2EFDA")
EUR = '#,##0;[Red]-#,##0'; PCT = '0.00%'; P4 = '0.0000%'
PSTR = lambda x: f"_xlfn.PERCENTILE.EXC({x}"
COV = "_xlfn.COVARIANCE.S"
def hdr(ws, c, t): ws[c] = t; ws[c].font = HF; ws[c].fill = HFILL
def put(ws, c, v, fmt=None, fill=None, bold=False):
    ws[c] = v
    if fmt: ws[c].number_format = fmt
    if fill: ws[c].fill = fill
    if bold: ws[c].font = Font(bold=True)
def title(ws, t, sub):
    ws["A1"] = t; ws["A1"].font = Font(bold=True, size=14); ws["A2"] = sub; ws["A2"].font = Font(italic=True)
def widths(ws, d):
    for k, v in d.items(): ws.column_dimensions[k].width = v

# =================== a) ===================
a = wb.create_sheet("a_Medicion"); A = "a_Medicion"
title(a, "Caso 2 · a) VaR 99% a 10 días: paramétrico delta-gamma-vega y Monte Carlo con revaluación completa",
      "Factores: rendimientos relativos de BBVA y Telefónica y variación absoluta de la volatilidad implícita (503 variaciones, 24/05/2024-15/05/2026).")
hdr(a, "A4", "Inputs"); hdr(a, "B4", "Valor")
inp = [(5, "Fecha de valoración", "=Datos_ejercicio!B4", "dd/mm/yyyy"), (6, "BBVA S0 (EUR)", "=Datos_ejercicio!C4", "0.000"),
 (7, "Telefónica S0 (EUR)", "=Datos_ejercicio!D4", "0.000"), (8, "Vol. implícita BBVA 6m σ0", "=Datos_ejercicio!E4", P4),
 (9, "Nº acciones Telefónica", 50000, "#,##0"), (10, "Nº acciones BBVA", 30000, "#,##0"), (11, "Nº puts (largas)", 30000, "#,##0"),
 (12, "Strike K (ATM)", "=B6", "0.000"), (13, "Tipo libre de riesgo continuo r", 0.03, PCT), (14, "Vencimiento inicial T0 (años)", 0.5, "0.0000"),
 (15, "Días naturales del horizonte", 10, "0"), (16, "Vencimiento tras horizonte T1 = T0 − 10/365", "=B14-B15/365", "0.0000"),
 (17, "Horizonte en días de negocio", 10, "0"), (18, "Nivel de confianza", 0.99, "0%"), (19, "Suelo de volatilidad (σ simulada ≤ 0)", 0.01, PCT),
 (20, "Nº variaciones de calibración", "=COUNT(B62:B564)", "0")]
for r, l, v, fm in inp: a[f"A{r}"] = l; put(a, f"B{r}", v, fm)
hdr(a, "A22", "Valoración Black-Scholes (put europea, q=0)"); hdr(a, "B22", "")
val = [(23, "d1 (T0)", "=(LN(B6/B12)+(B13+B8^2/2)*B14)/(B8*SQRT(B14))", "0.000000"), (24, "d2 (T0)", "=B23-B8*SQRT(B14)", "0.000000"),
 (25, "Prima put hoy", "=B12*EXP(-B13*B14)*NORMSDIST(-B24)-B6*NORMSDIST(-B23)", "0.000000"),
 (26, "Delta put", "=NORMSDIST(B23)-1", "0.000000"), (27, "Gamma put", "=EXP(-(B23^2)/2)/SQRT(2*PI())/(B6*B8*SQRT(B14))", "0.000000"),
 (28, "Vega put (por 1,00 de vol)", "=B6*EXP(-(B23^2)/2)/SQRT(2*PI())*SQRT(B14)", "0.000000"),
 (29, "Theta put (anual)", "=-B6*EXP(-(B23^2)/2)/SQRT(2*PI())*B8/(2*SQRT(B14))+B13*B12*EXP(-B13*B14)*NORMSDIST(-B24)", "0.000000"),
 (30, "d1 (T1, S y σ sin cambio)", "=(LN(B6/B12)+(B13+B8^2/2)*B16)/(B8*SQRT(B16))", "0.000000"),
 (31, "Prima put en T1 (S y σ sin cambio)", "=B12*EXP(-B13*B16)*NORMSDIST(-(B30-B8*SQRT(B16)))-B6*NORMSDIST(-B30)", "0.000000"),
 (32, "Prima put en T0 − 1/365 (para VaR 1 día)", "=B12*EXP(-B13*(B14-1/365))*NORMSDIST(-((LN(B6/B12)+(B13+B8^2/2)*(B14-1/365))/(B8*SQRT(B14-1/365))-B8*SQRT(B14-1/365)))-B6*NORMSDIST(-((LN(B6/B12)+(B13+B8^2/2)*(B14-1/365))/(B8*SQRT(B14-1/365))))", "0.000000"),
 (33, "Valor acciones Telefónica", "=B9*B7", EUR), (34, "Valor acciones BBVA", "=B10*B6", EUR), (35, "Valor puts", "=B11*B25", EUR),
 (36, "VALOR CARTERA", "=SUM(B33:B35)", EUR)]
for r, l, v, fm in val: a[f"A{r}"] = l; put(a, f"B{r}", v, fm)
a["B36"].font = Font(bold=True)
hdr(a, "A38", "Aproximación DGV: ΔV ≈ bB·rB + bT·rT + bV·Δσ + ½γ·rB² + efecto tiempo"); hdr(a, "B38", "")
sen = [(39, "bB = (nB + nPut·Δ)·S_B  (EUR por unidad de rendimiento)", "=(B10+B11*B26)*B6", EUR),
 (40, "bT = nT·S_T", "=B9*B7", EUR), (41, "bV = nPut·Vega (EUR por 1,00 de vol)", "=B11*B28", EUR),
 (42, "γ = nPut·Γ·S_B²", "=B11*B27*B6^2", EUR),
 (43, "Efecto tiempo 10d (exacto, determinista): nPut·[P(T1)−P(T0)]", "=B11*(B31-B25)", EUR),
 (44, "Pro memoria: θ lineal · 10/365", "=B11*B29*B15/365", EUR),
 (45, "Efecto tiempo 1d: nPut·[P(T0−1/365)−P(T0)]", "=B11*(B32-B25)", EUR)]
for r, l, v, fm in sen: a[f"A{r}"] = l; put(a, f"B{r}", v, fm)
hdr(a, "A47", "Exposiciones (sensibilidades de la cartera)"); hdr(a, "B47", "EUR")
ex = [(48, "Delta BBVA: P&G por +1% en BBVA", "=B39/100"), (49, "   de la cual acciones", "=B10*B6/100"),
 (50, "   de la cual puts (Δ put = cobertura)", "=B11*B26*B6/100"), (51, "Delta Telefónica: P&G por +1%", "=B40/100"),
 (52, "Vega: P&G por +1 p.p. de vol implícita", "=B41/100"), (53, "Gamma: P&G de ½γ·(1%)²", "=B42*0.0001/2"),
 (54, "Theta: P&G por paso de 10 días naturales", "=B43"), (55, "Delta neta BBVA en acciones equivalentes", "=B10+B11*B26")]
for r, l, v in ex: a[f"A{r}"] = l; put(a, f"B{r}", v, EUR if r != 55 else "#,##0")
a["A57"] = "El sistema reproduce con fórmulas todos los resultados. Las normales independientes N(0,1) del Monte Carlo (cols F:H) son valores fijos (semilla 20260515, numpy) para que el resultado sea reproducible."
# --- series (filas 62..564)
hdr(a, "A61", "Fecha"); hdr(a, "B61", "r BBVA"); hdr(a, "C61", "r TEF"); hdr(a, "D61", "Δσ (abs.)")
for i in range(503):
    r, k = 62 + i, 4 + i
    a[f"A{r}"] = f"=Datos_ejercicio!B{k}"; a[f"A{r}"].number_format = "dd/mm/yyyy"
    a[f"B{r}"] = f"=Datos_ejercicio!C{k}/Datos_ejercicio!C{k+1}-1"
    a[f"C{r}"] = f"=Datos_ejercicio!D{k}/Datos_ejercicio!D{k+1}-1"
    a[f"D{r}"] = f"=Datos_ejercicio!E{k}-Datos_ejercicio!E{k+1}"
    for c in "BCD": a[f"{c}{r}"].number_format = "0.0000%"
# --- covarianzas (D4:H..)
ser = {"B": "$B$62:$B$564", "T": "$C$62:$C$564", "V": "$D$62:$D$564"}
def bloque_cov(ws, r0, ser, mult_cell, nombre):
    hdr(ws, f"D{r0}", f"Covarianzas diarias ({nombre})")
    for j, c in enumerate("EFG"): hdr(ws, f"{c}{r0}", ["BBVA", "TEF", "Vol"][j])
    ks = "BTV"
    for i in range(3):
        ws[f"D{r0+1+i}"] = ["BBVA", "TEF", "Vol"][i]
        for j in range(3):
            put(ws, f"{'EFG'[j]}{r0+1+i}", f"={COV}({ser[ks[i]]},{ser[ks[j]]})", "0.000000000")
    ws[f"D{r0+4}"] = "Volatilidad diaria"; ws[f"D{r0+5}"] = "Volatilidad anualizada (√252)"
    for j, c in enumerate("EFG"):
        put(ws, f"{c}{r0+4}", f"=SQRT({c}{r0+1+j})", P4); put(ws, f"{c}{r0+5}", f"={c}{r0+4}*SQRT(252)", PCT)
    ws[f"D{r0+6}"] = "Correlaciones"
    for i in range(3):
        ws[f"D{r0+7+i}"] = ["BBVA", "TEF", "Vol"][i]
        for j in range(3):
            put(ws, f"{'EFG'[j]}{r0+7+i}", f"={'EFG'[j]}{r0+1+i}/({'EFG'[i]}{r0+4}*{'EFG'[j]}{r0+4})", "0.0000")
    ws[f"D{r0+10}"] = "Covarianzas a 10 días (Σ·h)"
    for i in range(3):
        ws[f"D{r0+11+i}"] = ["BBVA", "TEF", "Vol"][i]
        for j in range(3):
            put(ws, f"{'EFG'[j]}{r0+11+i}", f"={'EFG'[j]}{r0+1+i}*{mult_cell}", "0.000000000")
    return r0 + 11                              # primera fila de Σ10
s10 = bloque_cov(a, 4, ser, "$B$17", "ventana reciente 504 obs.")   # Σ10 en E15:G17
S = lambda i, j: f"{'EFG'[j]}{s10+i}"
def bloque_condicional(ws, r0, S, pref=""):
    """σ_B, pendiente y s de L|r_B para la forma cuadrática (usa b y γ de la hoja a)."""
    bB, bT, bV = f"{pref}$B$39", f"{pref}$B$40", f"{pref}$B$41"
    rows = [("σ_B (horizonte)", f"=SQRT({S(0,0)})"), ("β_T = Σ_TB/Σ_BB", f"={S(1,0)}/{S(0,0)}"), ("β_V = Σ_VB/Σ_BB", f"={S(2,0)}/{S(0,0)}"),
            ("Var cond. TT", f"={S(1,1)}-{S(1,0)}^2/{S(0,0)}"), ("Var cond. VV", f"={S(2,2)}-{S(2,0)}^2/{S(0,0)}"),
            ("Cov cond. TV", f"={S(1,2)}-{S(1,0)}*{S(2,0)}/{S(0,0)}")]
    for k, (l, f) in enumerate(rows): ws[f"I{r0+k}"] = l; put(ws, f"J{r0+k}", f, "0.00000000")
    ws[f"I{r0+6}"] = "Pendiente: bB + bT·β_T + bV·β_V"; put(ws, f"J{r0+6}", f"={bB}+{bT}*J{r0+1}+{bV}*J{r0+2}", EUR)
    ws[f"I{r0+7}"] = "s = desv. típica de L | r_B"; put(ws, f"J{r0+7}", f"=SQRT({bT}^2*J{r0+3}+{bV}^2*J{r0+4}+2*{bT}*{bV}*J{r0+5})", EUR)
    hdr(ws, f"I{r0-1}", "Distribución condicional (L | r_B normal)"); hdr(ws, f"J{r0-1}", "")
    return f"$J${r0}", f"$J${r0+6}", f"$J${r0+7}"
sB, slope, s_ = bloque_condicional(a, 5, S)
a["I14"] = "σ_B 1 día"; put(a, "J14", "=J5/SQRT(B17)", "0.00000000"); a["I15"] = "s 1 día"; put(a, "J15", "=J12/SQRT(B17)", EUR)
a["I16"] = "p = 1 − NC"; put(a, "J16", "=1-B18", PCT)
# rejilla 10d y 1d compartiendo u y pesos
hdr(a, "S61", "u = r_B/σ_B"); hdr(a, "T61", "φ(u)·Δu"); hdr(a, "U61", "μ(u) 10 días"); hdr(a, "V61", "μ(u) 1 día")
for i in range(721):
    r = 62 + i
    a[f"S{r}"] = -9 + 0.025 * i; a[f"T{r}"] = f"=EXP(-(S{r}^2)/2)/SQRT(2*PI())*0.025"
    a[f"U{r}"] = f"=$B$43+{slope}*S{r}*{sB}+0.5*$B$42*(S{r}*{sB})^2"
    a[f"V{r}"] = f"=$B$45+{slope}*S{r}*$J$14+0.5*$B$42*(S{r}*$J$14)^2"
def bisec(ws, cols, mu, s, r0=62):
    lo, hi, md, F = cols
    for c, t in zip(cols, ["q inferior", "q superior", "q medio", "F(q medio)"]): hdr(ws, f"{c}{r0-1}", t)
    ws[f"{lo}{r0}"] = -1000000; ws[f"{hi}{r0}"] = 0
    for i in range(60):
        r = r0 + i
        if i:
            ws[f"{lo}{r}"] = f"=IF({F}{r-1}<$J$16,{md}{r-1},{lo}{r-1})"; ws[f"{hi}{r}"] = f"=IF({F}{r-1}<$J$16,{hi}{r-1},{md}{r-1})"
        ws[f"{md}{r}"] = f"=({lo}{r}+{hi}{r})/2"
        ws[f"{F}{r}"] = f"=SUMPRODUCT(NORMSDIST(({md}{r}-${mu}$62:${mu}$782)/{s})*$T$62:$T$782)"
        for c in cols: ws[f"{c}{r}"].number_format = '#,##0.00'
    return f"{md}{r0+59}"
q10 = bisec(a, ["X", "Y", "Z", "AA"], "U", s_)
q1 = bisec(a, ["AC", "AD", "AE", "AF"], "V", "$J$15")
# --- Monte Carlo (F:Q, filas 62..20061)
L1 = ["L11", "L21", "L22", "L31", "L32", "L33"]
hdr(a, "I19", "Cholesky de Σ10 (L·Lᵀ = Σ10)"); hdr(a, "J19", "")
chol = [("L11", f"=SQRT({S(0,0)})"), ("L21", f"={S(1,0)}/J20"), ("L22", f"=SQRT({S(1,1)}-J21^2)"),
        ("L31", f"={S(2,0)}/J20"), ("L32", f"=({S(2,1)}-J23*J21)/J22"), ("L33", f"=SQRT({S(2,2)}-J23^2-J24^2)")]
for k, (l, f) in enumerate(chol): a[f"I{20+k}"] = l; put(a, f"J{20+k}", f, "0.00000000")
NMC = sim["z_excel"].shape[0]; z = sim["z_excel"]
mc_h = ["z1", "z2", "z3", "rB sim", "rT sim", "Δσ sim", "S_B sim", "S_T sim", "σ sim", "d1", "Put T1", "P&G cartera"]
for j, t in enumerate(mc_h): hdr(a, f"{'FGHIJKLMNOPQ'[j]}61", t)
def mc_rows(ws, z_ref, chol_cells, r0=62, n=NMC, pref=""):
    l11, l21, l22, l31, l32, l33 = chol_cells
    for i in range(n):
        r = r0 + i
        if z_ref is None:
            ws[f"F{r}"], ws[f"G{r}"], ws[f"H{r}"] = (round(float(v), 10) for v in z[i])
            zF, zG, zH = f"F{r}", f"G{r}", f"H{r}"
        else:
            zF, zG, zH = (f"{z_ref}{c}{r}" for c in "FGH")
            ws[f"F{r}"], ws[f"G{r}"], ws[f"H{r}"] = f"={zF}", f"={zG}", f"={zH}"
        ws[f"I{r}"] = f"={l11}*F{r}"; ws[f"J{r}"] = f"={l21}*F{r}+{l22}*G{r}"; ws[f"K{r}"] = f"={l31}*F{r}+{l32}*G{r}+{l33}*H{r}"
        ws[f"L{r}"] = f"={pref}$B$6*(1+I{r})"; ws[f"M{r}"] = f"={pref}$B$7*(1+J{r})"; ws[f"N{r}"] = f"=MAX({pref}$B$8+K{r},{pref}$B$19)"
        ws[f"O{r}"] = f"=(LN(L{r}/{pref}$B$12)+({pref}$B$13+N{r}^2/2)*{pref}$B$16)/(N{r}*SQRT({pref}$B$16))"
        ws[f"P{r}"] = f"={pref}$B$12*EXP(-{pref}$B$13*{pref}$B$16)*NORMSDIST(-(O{r}-N{r}*SQRT({pref}$B$16)))-L{r}*NORMSDIST(-O{r})"
        ws[f"Q{r}"] = f"={pref}$B$9*(M{r}-{pref}$B$7)+{pref}$B$10*(L{r}-{pref}$B$6)+{pref}$B$11*(P{r}-{pref}$B$25)"
        ws[f"Q{r}"].number_format = EUR
mc_rows(a, None, [f"$J${20+k}" for k in range(6)])
RQ = f"$Q$62:$Q${61+NMC}"
# --- resultados (D22:G..)
hdr(a, "D22", "RESULTADOS a) — VaR 99%, 10 días"); hdr(a, "E22", "EUR"); hdr(a, "F22", "% valor cartera")
resa = [(23, "VaR paramétrico delta-gamma-vega (percentil exacto)", f"=-{q10}"),
 (24, "  Control: F(−VaR) debe ser 1,00%", f"=SUMPRODUCT(NORMSDIST((-E23-$U$62:$U$782)/{s_})*$T$62:$T$782)"),
 (25, f"VaR Monte Carlo revaluación completa ({NMC:,} escenarios)".replace(",", "."), f"=-{PSTR(RQ)},1-B18)"),
 (26, "VaR primer orden (delta-vega + efecto tiempo, normal)",
  f"=-B43+NORMSINV(B18)*SQRT(B39^2*{S(0,0)}+B40^2*{S(1,1)}+B41^2*{S(2,2)}+2*B39*B40*{S(0,1)}+2*B39*B41*{S(0,2)}+2*B40*B41*{S(1,2)})"),
 (27, "Impacto aproximación primer orden (primer orden − DGV)", "=E26-E23"),
 (28, "Diferencia DGV − Monte Carlo", "=E23-E25"),
 (29, "Escenarios con σ simulada ≤ 0 (se aplica suelo)", f'=COUNTIF(K62:K{61+NMC},"<="&-B8)'),
 (31, "VaR DGV a 1 día (percentil exacto)", f"=-{q1}"),
 (32, "VaR 1 día × √10", "=E31*SQRT(B17)"),
 (33, "Error del escalado √t frente al VaR 10d DGV", "=E32/E23-1"),
 (35, "P&G media Monte Carlo (≈ efecto tiempo + convexidad)", f"=AVERAGE({RQ})"),
 (36, "Expected Shortfall 99% Monte Carlo (pro memoria)", f'=-AVERAGEIF({RQ},"<"&-E25)')]
for r, l, f in resa:
    a[f"D{r}"] = l; put(a, f"E{r}", f, EUR if r not in (24, 29, 33) else (P4 if r == 24 else ("0" if r == 29 else PCT)), Y if r in (23, 25, 27) else None)
    if r in (23, 25, 26, 27, 28, 31, 32, 36): put(a, f"F{r}", f"=E{r}/$B$36", PCT)
a["D38"] = "Percentil DGV: L = a + bᵀx + ½γ r_B². Condicionado a r_B, L es normal (media μ(r_B), desv. s), así que"
a["D39"] = "F(q) = ∫ Φ((q − μ(r_B))/s) φ(r_B) dr_B (rejilla S:U) y VaR = −q con F(q) = 1% (bisección X:AA). No es la fórmula delta-normal."
widths(a, {"A": 52, "B": 14, "D": 56, "E": 15, "F": 14, "G": 13, "I": 30, "J": 14})

# =================== b) ===================
b = wb.create_sheet("b_Correlacion"); P = "a_Medicion!"
title(b, "Caso 2 · b) Sensibilidad a la correlación: ρ(TEF, BBVA) = 0,90",
      "Se mantienen las volatilidades marginales y las demás correlaciones si la matriz resultante es semidefinida positiva.")
hdr(b, "D4", "Correlación base"); hdr(b, "I4", "Correlación con ρ(BBVA,TEF)=0,90")
for j, c in enumerate("EFG"): hdr(b, f"{c}4", ["BBVA", "TEF", "Vol"][j]); hdr(b, f"{'JKL'[j]}4", ["BBVA", "TEF", "Vol"][j])
b["A5"] = "ρ(BBVA, TEF) objetivo"; put(b, "B5", 0.9, "0.00", Y)
for i in range(3):
    b[f"D{5+i}"] = b[f"I{5+i}"] = ["BBVA", "TEF", "Vol"][i]
    for j in range(3):
        put(b, f"{'EFG'[j]}{5+i}", f"={P}{'EFG'[j]}{11+i}", "0.0000")
        f = "=$B$5" if {i, j} == {0, 1} else f"={'EFG'[j]}{5+i}"
        put(b, f"{'JKL'[j]}{5+i}", f, "0.0000")
b["A7"] = "Volatilidades diarias (de a)"
for j, c in enumerate("EFG"): put(b, f"{c}9", f"={P}{c}8", P4)
b["D9"] = "Vol. diaria"
hdr(b, "A11", "Validación de la matriz (semidefinida positiva)"); hdr(b, "B11", "")
chk = [(12, "Menor principal 1×1", "=J5", "0.0000"), (13, "Menor principal 2×2 (1 − ρ²)", "=J5*K6-K5*J6", "0.0000"),
 (14, "Determinante 3×3", "=MDETERM(J5:L7)", "0.000000"),
 (15, "ρ12 mínimo admisible (con ρ13, ρ23 fijos)", "=L5*L6-SQRT((1-L5^2)*(1-L6^2))", "0.0000"),
 (16, "ρ12 máximo admisible (con ρ13, ρ23 fijos)", "=L5*L6+SQRT((1-L5^2)*(1-L6^2))", "0.0000"),
 (17, "¿Es semidefinida positiva?", '=IF(AND(B12>=0,B13>=0,B14>=0),"SÍ: no requiere ajuste","NO: requiere ajuste")', None)]
for r, l, f, fm in chk: b[f"A{r}"] = l; put(b, f"B{r}", f, fm)
b["A18"] = "Si no lo fuera: se reducirían |ρ13| y |ρ23| proporcionalmente (o matriz de correlación más cercana, Higham 2002) hasta det ≥ 0, manteniendo ρ12 = 0,90."
hdr(b, "D11", "Σ10 con ρ = 0,90"); [hdr(b, f"{c}11", ["BBVA", "TEF", "Vol"][j]) for j, c in enumerate("EFG")]
for i in range(3):
    b[f"D{12+i}"] = ["BBVA", "TEF", "Vol"][i]
    for j in range(3):
        put(b, f"{'EFG'[j]}{12+i}", f"={'JKL'[i]}{5+j}*{'EFG'[i]}9*{'EFG'[j]}9*{P}$B$17", "0.000000000")
hdr(b, "I11", "Cholesky Σ10 (ρ=0,90)"); hdr(b, "J11", "")
Sb = lambda i, j: f"{'EFG'[j]}{12+i}"
cholb = [("L11", f"=SQRT({Sb(0,0)})"), ("L21", f"={Sb(1,0)}/J12"), ("L22", f"=SQRT({Sb(1,1)}-J13^2)"),
         ("L31", f"={Sb(2,0)}/J12"), ("L32", f"=({Sb(2,1)}-J15*J13)/J14"), ("L33", f"=SQRT({Sb(2,2)}-J15^2-J16^2)")]
for k, (l, f) in enumerate(cholb): b[f"I{12+k}"] = l; put(b, f"J{12+k}", f, "0.00000000")
hdr(b, "D20", "RESULTADOS b) — VaR Monte Carlo 99%, 10 días"); hdr(b, "E20", "EUR"); hdr(b, "F20", "% cartera")
rb = [(21, "VaR MC caso base (de a)", f"={P}E25"), (22, "VaR MC con ρ = 0,90 (mismos N(0,1))", f"=-{PSTR(f'$Q$62:$Q${61+NMC}')},1-{P}B18)"),
 (23, "Variación absoluta", "=E22-E21"), (24, "Variación relativa", "=E22/E21-1"),
 (25, "Pro memoria: VaR sólo acciones (delta-normal) base",
  f"=NORMSINV({P}B18)*SQRT(({P}B10*{P}B6)^2*{P}E15+({P}B9*{P}B7)^2*{P}F16+2*{P}B10*{P}B6*{P}B9*{P}B7*{P}F15)"),
 (26, "Pro memoria: VaR sólo acciones (delta-normal) ρ = 0,90",
  f"=NORMSINV({P}B18)*SQRT(({P}B10*{P}B6)^2*E12+({P}B9*{P}B7)^2*F13+2*{P}B10*{P}B6*{P}B9*{P}B7*F12)"),
 (27, "Escenarios con σ simulada ≤ 0", f'=COUNTIF(K62:K{61+NMC},"<="&-{P}B8)')]
for r, l, f in rb:
    b[f"D{r}"] = l; put(b, f"E{r}", f, PCT if r == 24 else ("0" if r == 27 else EUR), Y if r == 22 else None)
    if r in (21, 22, 23, 25, 26): put(b, f"F{r}", f"=E{r}/{P}$B$36", PCT)
for j, t in enumerate(mc_h): hdr(b, f"{'FGHIJKLMNOPQ'[j]}61", t)
mc_rows(b, "a_Medicion!", [f"$J${12+k}" for k in range(6)], pref=P)
widths(b, {"A": 46, "B": 22, "D": 52, "E": 15, "F": 12, "I": 22, "J": 13})

# =================== c) ===================
cst = wb.create_sheet("c_Estres")
title(cst, "Caso 2 · c) VaR en condiciones de estrés: ventana de 252 días de mayor riesgo para ESTA cartera",
      "Criterio: entre todas las ventanas móviles de 252 observaciones (251 variaciones) desde 2008, la que maximiza el VaR paramétrico DGV 99% 10d de la cartera actual.")
c_ = R["c"]; Nf = 4694
fin_idx = int(np.where(rol["fin"] == c_["fin"])[0][0]); ini_idx = fin_idx       # índice de ventana
# filas en Datos_ejercicio: fecha (ascendente j) -> fila 4+(Nf-1-j); ventana i: niveles j=i..i+251
j_ini = fin_idx; j_fin = fin_idx + 251
row_fin = 4 + (Nf - 1 - j_fin); row_ini = 4 + (Nf - 1 - j_ini)
hdr(cst, "A4", "Ventana seleccionada"); hdr(cst, "B4", "")
cst["A5"] = "Fecha inicio"; put(cst, "B5", f"=Datos_ejercicio!B{row_ini}", "dd/mm/yyyy", Y)
cst["A6"] = "Fecha fin"; put(cst, "B6", f"=Datos_ejercicio!B{row_fin}", "dd/mm/yyyy", Y)
cst["A7"] = "Nº variaciones"; put(cst, "B7", "=COUNT(B62:B312)", "0")
cst["A8"] = "Nº ventanas evaluadas"; put(cst, "B8", f"=COUNT(L62:L{61+len(rol['crit'])})", "#,##0")
hdr(cst, "A61", "Fecha"); hdr(cst, "B61", "r BBVA"); hdr(cst, "C61", "r TEF"); hdr(cst, "D61", "Δσ (abs.)")
for i in range(251):
    r, k = 62 + i, row_fin + i
    cst[f"A{r}"] = f"=Datos_ejercicio!B{k}"; cst[f"A{r}"].number_format = "dd/mm/yyyy"
    cst[f"B{r}"] = f"=Datos_ejercicio!C{k}/Datos_ejercicio!C{k+1}-1"; cst[f"C{r}"] = f"=Datos_ejercicio!D{k}/Datos_ejercicio!D{k+1}-1"
    cst[f"D{r}"] = f"=Datos_ejercicio!E{k}-Datos_ejercicio!E{k+1}"
    for c in "BCD": cst[f"{c}{r}"].number_format = "0.0000%"
sers = {"B": "$B$62:$B$312", "T": "$C$62:$C$312", "V": "$D$62:$D$312"}
s10c = bloque_cov(cst, 10, sers, f"{P}$B$17", "ventana de estrés")       # Σ10 en E21:G23
Sc = lambda i, j: f"{'EFG'[j]}{s10c+i}"
sBc, slopec, sc = bloque_condicional(cst, 5, Sc, pref=P)
cst["I14"] = "p = 1 − NC"; put(cst, "J14", f"=1-{P}B18", PCT)
hdr(cst, "S61", "u"); hdr(cst, "T61", "φ(u)·Δu"); hdr(cst, "U61", "μ(u) estrés")
for i in range(721):
    r = 62 + i
    cst[f"S{r}"] = -9 + 0.025 * i; cst[f"T{r}"] = f"=EXP(-(S{r}^2)/2)/SQRT(2*PI())*0.025"
    cst[f"U{r}"] = f"={P}$B$43+{slopec}*S{r}*{sBc}+0.5*{P}$B$42*(S{r}*{sBc})^2"
lo, hi, md, F = "X", "Y", "Z", "AA"
for cc, t in zip([lo, hi, md, F], ["q inferior", "q superior", "q medio", "F(q medio)"]): hdr(cst, f"{cc}61", t)
cst["X62"] = -1000000; cst["Y62"] = 0
for i in range(60):
    r = 62 + i
    if i:
        cst[f"X{r}"] = f"=IF(AA{r-1}<$J$14,Z{r-1},X{r-1})"; cst[f"Y{r}"] = f"=IF(AA{r-1}<$J$14,Y{r-1},Z{r-1})"
    cst[f"Z{r}"] = f"=(X{r}+Y{r})/2"; cst[f"AA{r}"] = f"=SUMPRODUCT(NORMSDIST((Z{r}-$U$62:$U$782)/{sc})*$T$62:$T$782)"
hdr(cst, "D27", "RESULTADOS c) — VaR paramétrico 99%, 10 días"); hdr(cst, "E27", "EUR"); hdr(cst, "F27", "% cartera")
lin_acc = lambda S_: f"=NORMSINV({P}B18)*SQRT(({P}B10*{P}B6)^2*{S_(0,0)}+({P}B9*{P}B7)^2*{S_(1,1)}+2*{P}B10*{P}B6*{P}B9*{P}B7*{S_(0,1)})"
rc = [(28, "VaR estresado (DGV, ventana seleccionada)", "=-Z121"),
 (29, "VaR reciente (DGV, apartado a)", f"={P}E23"), (30, "Ratio estresado / reciente", "=E28/E29"),
 (32, "Cartera SÓLO acciones: VaR en la ventana seleccionada", lin_acc(Sc)),
 (33, "Cartera SÓLO acciones: VaR reciente", lin_acc(lambda i, j: f"{P}{'EFG'[j]}{15+i}")),
 (34, "Cartera SÓLO acciones: ratio estresado / reciente", "=E32/E33"),
 (35, "Cartera SÓLO acciones: VaR máximo entre todas las ventanas", f"=MAX(M62:M{61+len(rol['crit'])})"),
 (36, "Ventana óptima sólo acciones: fecha fin", f"=INDEX(K62:K{61+len(rol['crit'])},MATCH(E35,M62:M{61+len(rol['crit'])},0))"),
 (37, "Posición de la ventana seleccionada en el ranking sólo acciones", f"=COUNTIF(M62:M{61+len(rol['crit'])},\">\"&E32)+1"),
 (38, "Control: máximo de la tabla de ventanas (columna L)", f"=MAX(L62:L{61+len(rol['crit'])})")]
for r, l, f in rc:
    cst[f"D{r}"] = l; put(cst, f"E{r}", f, "0.00" if r in (30, 34) else ("dd/mm/yyyy" if r == 36 else ("0" if r == 37 else EUR)), Y if r == 28 else None)
    if r in (28, 29, 32, 33, 35): put(cst, f"F{r}", f"=E{r}/{P}$B$36", PCT)
hdr(cst, "K61", "Fin ventana"); hdr(cst, "L61", "VaR DGV cartera"); hdr(cst, "M61", "VaR sólo acciones")
cst["K60"] = "Tabla de ventanas móviles (valores calculados con caso2.py: mismo método DGV exacto, 4.443 ventanas)"
import datetime as dt
for i, (ff, v1, v2) in enumerate(zip(rol["fin"], rol["crit"], rol["crit_acc"])):
    r = 62 + i
    cst[f"K{r}"] = dt.datetime.strptime(str(ff), "%Y-%m-%d"); cst[f"K{r}"].number_format = "dd/mm/yyyy"
    cst[f"L{r}"] = round(float(v1), 2); cst[f"M{r}"] = round(float(v2), 2)
ch = LineChart(); ch.title = "VaR 99% 10d por ventana móvil de 252 obs. (fecha fin)"; ch.height = 9; ch.width = 22
ch.add_data(Reference(cst, min_col=12, min_row=61, max_row=61 + len(rol["crit"])), titles_from_data=True)
ch.add_data(Reference(cst, min_col=13, min_row=61, max_row=61 + len(rol["crit"])), titles_from_data=True)
ch.set_categories(Reference(cst, min_col=11, min_row=62, max_row=61 + len(rol["crit"])))
ch.x_axis.number_format = "yyyy"; ch.y_axis.title = "EUR"
cst.add_chart(ch, "H30")
widths(cst, {"A": 30, "B": 14, "D": 58, "E": 15, "F": 12, "I": 30, "J": 14, "K": 12, "L": 15, "M": 15})

# =================== d) ===================
d = wb.create_sheet("d_Escenario")
title(d, "Caso 2 · d) Escenario adverso con revaluación completa a 10 días naturales",
      "Telefónica −12%, BBVA −18%, volatilidad implícita de BBVA +10 p.p.; la put pasa a T1 = T0 − 10/365.")
hdr(d, "A4", "Escenario"); hdr(d, "B4", "Valor")
sc_ = [(5, "Shock Telefónica", -0.12, PCT), (6, "Shock BBVA", -0.18, PCT), (7, "Shock vol. implícita (p.p.)", 0.10, PCT),
 (8, "Telefónica final", f"={P}B7*(1+B5)", "0.0000"), (9, "BBVA final", f"={P}B6*(1+B6)", "0.0000"), (10, "Vol. implícita final", f"={P}B8+B7", PCT),
 (11, "d1 final (T1)", f"=(LN(B9/{P}B12)+({P}B13+B10^2/2)*{P}B16)/(B10*SQRT({P}B16))", "0.000000"),
 (12, "Prima put final", f"={P}B12*EXP(-{P}B13*{P}B16)*NORMSDIST(-(B11-B10*SQRT({P}B16)))-B9*NORMSDIST(-B11)", "0.000000"),
 (13, "Prima put inicial", f"={P}B25", "0.000000")]
for r, l, v, fm in sc_: d[f"A{r}"] = l; put(d, f"B{r}", v, fm, Y if r <= 7 else None)
hdr(d, "D4", "RESULTADOS d)"); hdr(d, "E4", "EUR"); hdr(d, "F4", "% cartera")
rd = [(5, "P&G Telefónica", f"={P}B9*({'B8'}-{P}B7)"), (6, "P&G acciones BBVA", f"={P}B10*(B9-{P}B6)"),
 (7, "P&G puts (revaluación completa)", f"={P}B11*(B12-B13)"), (8, "P&G TOTAL (revaluación completa)", "=SUM(E5:E7)"),
 (10, "VaR 99% 10d paramétrico DGV (a)", f"={P}E23"), (11, "VaR 99% 10d Monte Carlo (a)", f"={P}E25"),
 (12, "Pérdida del escenario / VaR DGV", "=-E8/E10"), (13, "VaR estresado (c)", "=c_Estres!E28"), (14, "Pérdida del escenario / VaR estresado", "=-E8/E13"),
 (16, "Pro memoria: P&G con aproximación DGV",
  f"={P}B39*B6+{P}B40*B5+{P}B41*B7+0.5*{P}B42*B6^2+{P}B43"),
 (17, "Pro memoria: P&G con primer orden (delta-vega + tiempo)", f"={P}B39*B6+{P}B40*B5+{P}B41*B7+{P}B43"),
 (18, "Pro memoria: P&G sin las puts", "=E5+E6"),
 (19, "Pro memoria: P&G si la vol. NO sube (sólo caídas)",
  f"=E5+E6+{P}B11*(({P}B12*EXP(-{P}B13*{P}B16)*NORMSDIST(-((LN(B9/{P}B12)+({P}B13+{P}B8^2/2)*{P}B16)/({P}B8*SQRT({P}B16))-{P}B8*SQRT({P}B16)))-B9*NORMSDIST(-((LN(B9/{P}B12)+({P}B13+{P}B8^2/2)*{P}B16)/({P}B8*SQRT({P}B16)))))-B13)"),
 (21, "Severidad del shock BBVA (en σ a 10 días)", f"=B6/SQRT({P}E15)"), (22, "Severidad del shock TEF (en σ a 10 días)", f"=B5/SQRT({P}F16)"),
 (23, "Severidad del shock vol (en σ a 10 días)", f"=B7/SQRT({P}G17)")]
for r, l, f in rd:
    d[f"D{r}"] = l; put(d, f"E{r}", f, "0.00" if r in (12, 14, 21, 22, 23) else EUR, Y if r == 8 else None)
    if r in (5, 6, 7, 8, 16, 17, 18, 19): put(d, f"F{r}", f"=E{r}/{P}$B$36", PCT)
widths(d, {"A": 30, "B": 14, "D": 56, "E": 15, "F": 12})

# =================== e) ===================
e = wb.create_sheet("e_Nota_comite")
title(e, "Caso 2 · e) Nota al Comité de Riesgos (resumen; texto completo en la memoria)", "Límite de VaR propuesto: 250.000 EUR (99%, 10 días).")
hdr(e, "A4", "Métrica (99%, 10 días)"); hdr(e, "B4", "EUR"); hdr(e, "C4", "% cartera"); hdr(e, "D4", "Consumo del límite")
e["A3"] = "Límite VaR"; put(e, "B3", 250000, EUR, Y)
me = [(5, "VaR paramétrico DGV (reciente)", f"={P}E23"), (6, "VaR Monte Carlo revaluación completa (reciente)", f"={P}E25"),
 (7, "VaR primer orden (delta-vega)", f"={P}E26"), (8, "VaR MC con ρ(TEF,BBVA) = 0,90", "=b_Correlacion!E22"),
 (9, "VaR estresado (DGV, ventana COVID)", "=c_Estres!E28"), (10, "Pérdida escenario adverso (d)", "=-d_Escenario!E8"),
 (11, "Pérdida sin coberturas (sólo acciones, escenario d)", "=-d_Escenario!E18")]
for r, l, f in me:
    e[f"A{r}"] = l; put(e, f"B{r}", f, EUR); put(e, f"C{r}", f"=B{r}/{P}$B$36", PCT); put(e, f"D{r}", f"=B{r}/$B$3", PCT)
nota = [
 "1) Metodología recomendada: Monte Carlo con revaluación completa (o simulación histórica con revaluación completa), porque la cartera tiene una opción:",
 "   capta la convexidad (gamma), la vega y el paso del tiempo sin aproximaciones. El DGV paramétrico se mantiene como control diario rápido.",
 "2) Resultado: VaR 99% 10d ≈ 42.000 EUR (≈5,2% del valor), el 17% del límite. El VaR estresado (≈81.000 EUR) y el escenario adverso (≈55.000 EUR) también caben.",
 "3) Limitaciones: normalidad (colas finas), correlaciones y volatilidades estables, ventana de 2 años tranquila, escalado a 10 días, modelo BS con vol plana,",
 "   riesgo de modelo de la put (smile), liquidez y gaps. El VaR no dice cuánto se pierde más allá del percentil (usar ES y estrés).",
 "4) Pérdidas mayores si: suben las correlaciones (ρ=0,90 → VaR +26%), caen las acciones sin subir la vol. implícita (la put protege menos), se repite un régimen",
 "   tipo 2020, o pasa el tiempo (theta) y la put pierde cobertura. Telefónica no está cubierta.",
 "5) Decisión: mantener la cartera, que cumple el límite con holgura incluso en estrés. Propuesta: fijar alertas (p.ej. 75% del límite), seguir VaR estresado",
 "   y ES, y revisar la cobertura de Telefónica y el roll de la put antes del vencimiento."]
for i, t in enumerate(nota): e[f"A{14+i}"] = t
widths(e, {"A": 62, "B": 15, "C": 12, "D": 18})

# =================== Plantilla ===================
p = wb["PlantillaResultados"]
links = {"C5": f"={P}E23", "D5": f"={P}F23", "C6": f"={P}E25", "D6": f"={P}F25", "C8": f"={P}E27", "D8": f"={P}F27",
         "C11": "=c_Estres!E28", "D11": "=c_Estres!F28", "C12": "=c_Estres!B5", "D12": "=c_Estres!B6"}
for k, v in links.items():
    p[k] = v; p[k].number_format = EUR if k[0] == "C" else PCT
p["C12"].number_format = p["D12"].number_format = "dd/mm/yyyy"
p["B14"] = "VaR 99%, 10 días, en EUR y % del valor de la cartera. Impacto primer orden = VaR primer orden (delta-vega) − VaR DGV. Detalle en hojas a-e."
order = ["PlantillaResultados", "a_Medicion", "b_Correlacion", "c_Estres", "d_Escenario", "e_Nota_comite", "Datos_ejercicio"]
wb._sheets = [wb[n] for n in order]; wb.active = 0
from openpyxl.workbook.properties import CalcProperties
wb.calculation = CalcProperties(calcMode="auto", fullCalcOnLoad=True)
out = HERE / "Caso2_VaR_Parametrico_MonteCarlo.xlsx"; wb.save(out); print(out)
