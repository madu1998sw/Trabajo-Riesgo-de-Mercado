"""Construye la plantilla del caso 1 cumplimentada, con fórmulas vivas (una hoja de cálculo)."""
import openpyxl, pathlib
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
BASE = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(__file__).with_name("Caso1_VaR_Simulacion_Historica.xlsx")
wb = openpyxl.load_workbook(BASE/"VaR_Varios-AFI_5.xlsx")
ws = wb.create_sheet("Calculo")
B = Font(bold=True); H = PatternFill("solid", fgColor="1F3864"); HF = Font(bold=True, color="FFFFFF")
Y = PatternFill("solid", fgColor="FFF2CC"); G = PatternFill("solid", fgColor="E2EFDA")
EUR = '#,##0;[Red]-#,##0'; PCT = '0.00%'; P4 = '0.0000%'
def hdr(c, t):
    ws[c] = t; ws[c].font = HF; ws[c].fill = H
R0, N = 31, 488; R1 = R0 + N - 1
rng = lambda col: f"{col}${R0}:{col}${R1}"

ws["A1"] = "CASO 1 · VaR por simulación histórica (1 día, 95%) con revaluación completa"; ws["A1"].font = Font(bold=True, size=14)
hdr("A3", "Parámetros e inputs"); hdr("B3", "Valor")
par = [
 (4, "TCC 1 año (hoy)", "=Series!B2", P4), (5, "TCC 2 años (hoy)", "=Series!C2", P4),
 (6, "TCC 3 años (hoy)", "=Series!D2", P4), (7, "TCC 4 años (hoy)", "=Series!E2", P4),
 (8, "TCC 5 años (hoy)", "=Series!F2", P4), (9, "EURUSD hoy (USD por EUR)", "=Series!G2", "0.0000"),
 (10, "Apple hoy (USD)", "=Series!H2", "0.00"), (11, "Danone hoy (EUR)", "=Series!I2", "0.00"),
 (12, "Cupón anual bono", 0.03, PCT), (13, "Valor de mercado bono (EUR)", 1000000, EUR),
 (14, "Precio bono hoy (por 1 de nominal)", "=B12/(1+B4)^1+B12/(1+B5)^2+B12/(1+B6)^3+B12/(1+B7)^4+(1+B12)/(1+B8)^5", "0.000000"),
 (15, "Nominal bono", "=B13/B14", EUR), (16, "Posición USD (USD)", 1078300, EUR),
 (17, "Inversión en Apple (USD)", 1078300, EUR), (18, "Nº acciones Apple", "=B17/B10", "#,##0.00"),
 (19, "Valor Danone (corto, EUR)", -1000000, EUR), (20, "Nº acciones Danone (negativo = corto)", "=B19/B11", "#,##0.00"),
 (21, "Nivel de confianza", 0.95, "0%"), (22, "Nº escenarios (variaciones diarias)", f"=COUNT({rng('W')})", "0"),
 (23, "Exposición total a USD (USD)", "=B16+B18*B10", EUR),
 (24, "Valor cartera hoy (EUR)", "=B13+B16/B9+B18*B10/B9+B19", EUR),
]
for r, lab, f, fmt in par:
    ws.cell(r, 1, lab); c = ws.cell(r, 2, f); c.number_format = fmt
ws["A26"] = "Convención de clase (hoja BONO y RVFX de R. Knop): todos los factores, también los tipos, con r = LN(x_t/x_t-1) y escenario x_hoy·EXP(r). Revaluación completa."
ws["A27"] = "VaR = −PERCENTIL.EXC(P&G;5%), EaR = PERCENTIL.EXC(P&G;95%), ESF = PROMEDIO.SI(P&G;\"<\"&−VaR). Contribución = VaR − VaR sin el activo (\"poner cero acciones\")."

hdr("D3", "Resultados"); hdr("E3", "EUR")
res = [
 (4, "1) Nº factores de riesgo (5 TCC + EURUSD + Apple + Danone)", 8, "0"),
 (5, "2) VaR total 95%", f"=-_xlfn.PERCENTILE.EXC({rng('W')},1-B21)", EUR),
 (6, "3) VaR por tipo de cambio 95% (factor EURUSD, toda la exposición USD)", f"=-_xlfn.PERCENTILE.EXC({rng('X')},1-B21)", EUR),
 (7, "   Pro memoria: VaR sólo de la posición en dólares", f"=-_xlfn.PERCENTILE.EXC({rng('T')},1-B21)", EUR),
 (8, "4) EaR total 95% (percentil 95% de la P&G)", f"=_xlfn.PERCENTILE.EXC({rng('W')},B21)", EUR),
 (9, "5) Ratio EaR/VaR", "=E8/E5", "0.000"),
 (10, "6) Expected Shortfall 95%", f'=-AVERAGEIF({rng("W")},"<"&-E5)', EUR),
]
for r, lab, f, fmt in res:
    ws.cell(r, 4, lab); c = ws.cell(r, 5, f); c.number_format = fmt; c.fill = Y

for c, t in zip("DEFGHI", ["Activo", "VaR individual", "Contribución al VaR (clase)", "VaR cartera sin el activo", "% de la suma de contribuciones", "Pro memoria: Component VaR (Euler)"]):
    hdr(f"{c}12", t)
assets = [("Bono", "S", "Y"), ("Dólares (USD)", "T", "Z"), ("Apple", "U", "AA"), ("Danone (corto)", "V", "AB")]
for i, (name, col, colx) in enumerate(assets):
    r = 13 + i
    ws.cell(r, 4, name)
    ws.cell(r, 5, f"=-_xlfn.PERCENTILE.EXC({rng(col)},1-$B$21)").number_format = EUR
    ws.cell(r, 7, f"=-_xlfn.PERCENTILE.EXC({rng(colx)},1-$B$21)").number_format = EUR
    ws.cell(r, 6, f"=$E$5-G{r}").number_format = EUR
    ws.cell(r, 8, f"=F{r}/$F$17").number_format = PCT
    ws.cell(r, 9, f"=-(INDEX({rng(col)},$E$22)+$E$21*(INDEX({rng(col)},$E$23)-INDEX({rng(col)},$E$22)))").number_format = EUR
ws["D17"] = "Suma"; ws["D17"].font = B
for c in "EFHI":
    ws[f"{c}17"] = f"=SUM({c}13:{c}16)"; ws[f"{c}17"].number_format = PCT if c == "H" else EUR; ws[f"{c}17"].font = B
ws["D18"] = "Beneficio de diversificación (Σ VaR individuales − VaR total)"; ws["E18"] = "=E17-E5"; ws["E18"].number_format = EUR
ws["D20"] = "Posición del percentil h=(n+1)(1−NC)"; ws["E20"] = "=(B22+1)*(1-B21)"
ws["D21"] = "Peso de interpolación f = h − INT(h)"; ws["E21"] = "=E20-INT(E20)"
ws["D22"] = "Fila del escenario k-ésimo peor (k=INT(h))"; ws["E22"] = f"=MATCH(SMALL({rng('W')},INT(E20)),{rng('W')},0)"
ws["D23"] = "Fila del escenario (k+1)-ésimo peor"; ws["E23"] = f"=MATCH(SMALL({rng('W')},INT(E20)+1),{rng('W')},0)"
ws["D24"] = "Control: la suma de Component VaR reproduce el VaR"; ws["E24"] = "=I17"; ws["E24"].number_format = EUR
ws["D26"] = "7) Activo de mayor riesgo (mayor VaR individual) y 8) su contribución"; ws["E26"] = "=INDEX(D13:D16,MATCH(MAX(E13:E16),E13:E16,0))"
ws["F26"] = "=INDEX(F13:F16,MATCH(MAX(E13:E16),E13:E16,0))"; ws["F26"].number_format = EUR
ws["D27"] = "9) Activo de menor riesgo (menor VaR individual) y 10) su contribución"; ws["E27"] = "=INDEX(D13:D16,MATCH(MIN(E13:E16),E13:E16,0))"
ws["F27"] = "=INDEX(F13:F16,MATCH(MIN(E13:E16),E13:E16,0))"; ws["F27"].number_format = EUR
for c in ("E26", "F26", "E27", "F27"): ws[c].fill = Y

heads = ["Escenario", "r TCC 1A", "r TCC 2A", "r TCC 3A", "r TCC 4A", "r TCC 5A", "r EURUSD", "r Apple", "r Danone",
 "z1 sim", "z2 sim", "z3 sim", "z4 sim", "z5 sim", "EURUSD sim", "Apple sim", "Danone sim", "Precio bono sim",
 "P&G Bono", "P&G USD", "P&G Apple", "P&G Danone", "P&G TOTAL", "P&G factor EURUSD",
 "P&G sin Bono", "P&G sin USD", "P&G sin Apple", "P&G sin Danone"]
for j, t in enumerate(heads, 1):
    c = ws.cell(R0 - 1, j, t); c.font = HF; c.fill = H; c.alignment = Alignment(wrap_text=True, horizontal="center")
for j in range(1, N + 1):
    r = R0 + j - 1; s1, s0 = 5 + j, 4 + j
    row = [j]
    row += [f"=LN(Series!{c}{s1}/Series!{c}{s0})" for c in "BCDEF"]
    row += [f"=LN(Series!{c}{s1}/Series!{c}{s0})" for c in "GHI"]
    row += [f"=$B${4+i}*EXP({L(2+i)}{r})" for i in range(5)]
    row += [f"=$B$9*EXP(G{r})", f"=$B$10*EXP(H{r})", f"=$B$11*EXP(I{r})"]
    row += [f"=$B$12/(1+J{r})^1+$B$12/(1+K{r})^2+$B$12/(1+L{r})^3+$B$12/(1+M{r})^4+(1+$B$12)/(1+N{r})^5"]
    row += [f"=$B$15*R{r}-$B$13", f"=$B$16/O{r}-$B$16/$B$9", f"=$B$18*P{r}/O{r}-$B$18*$B$10/$B$9",
            f"=$B$20*Q{r}-$B$19", f"=SUM(S{r}:V{r})", f"=$B$23*(1/O{r}-1/$B$9)",
            f"=W{r}-S{r}", f"=W{r}-T{r}", f"=W{r}-U{r}", f"=W{r}-V{r}"]
    for k, v in enumerate(row, 1):
        c = ws.cell(r, k, v)
        if 2 <= k <= 9: c.number_format = "0.0000%"
        elif 10 <= k <= 14: c.number_format = P4
        elif k >= 19: c.number_format = EUR
ws.column_dimensions["A"].width = 40; ws.column_dimensions["D"].width = 62
for k in range(2, 29):
    if L(k) != "D": ws.column_dimensions[L(k)].width = 13
ws.column_dimensions["E"].width = 16
for c in "FGHI": ws.column_dimensions[c].width = 17
for c in "DEFGHI": ws[f"{c}12"].alignment = Alignment(wrap_text=True, vertical="center")
ws.freeze_panes = f"B{R0}"

rs = wb["Resultados"]
links = {"B1": "=Calculo!E4", "B2": "=Calculo!E5", "B3": "=Calculo!E6", "B4": "=Calculo!E8",
         "B5": "=Calculo!E9", "B6": "=Calculo!E10", "B7": "=Calculo!E26", "C7": "=Calculo!F26",
         "B8": "=Calculo!E27", "C8": "=Calculo!F27"}
for k, v in links.items():
    rs[k] = v
    if k not in ("B1", "B5", "B7", "B8"): rs[k].number_format = EUR
rs["B5"].number_format = "0.000"
rs["A12"] = "Unidades: euros, horizonte 1 día, NC 95%. Fórmulas de clase en la hoja 'Calculo'. Aportación = VaR cartera − VaR cartera sin el activo."
rs.column_dimensions["A"].width = 30; rs.column_dimensions["B"].width = 18; rs.column_dimensions["C"].width = 16
wb.active = wb.sheetnames.index("Resultados")
from openpyxl.workbook.properties import CalcProperties
wb.calculation = CalcProperties(calcMode="auto", fullCalcOnLoad=True)
wb.save(OUT); print(OUT)
