"""Figuras de las memorias (casos 1 y 2)."""
import json, numpy as np, pathlib, datetime as dt, sys
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
HERE = pathlib.Path(__file__).parent
BLUE, ORANGE, AQUA, YELLOW, MAG, GREEN, VIOLET, RED = "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": AXIS, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 10, "axes.titlecolor": INK,
    "legend.frameon": False, "legend.labelcolor": INK2, "lines.linewidth": 2})
eur = FuncFormatter(lambda x, _: f"{x:,.0f}".replace(",", "."))
def save(fig, path): path.parent.mkdir(exist_ok=True); fig.tight_layout(); fig.savefig(path); plt.close(fig)
def vline(ax, x, txt, color, y=0.92, ha="right"):
    ax.axvline(x, color=color, lw=1.6, ls="--"); ax.text(x, ax.get_ylim()[1] * y, txt, color=INK, ha=ha, va="top", fontsize=8,
        bbox=dict(fc="white", ec="none", pad=1))

# ---------------- Caso 1 ----------------
c1 = HERE / "caso1"; R1 = json.load(open(c1 / "resultados_caso1.json")); P1 = np.load(c1 / "pl_caso1.npz")
fig, ax = plt.subplots(figsize=(7, 3.4))
ax.hist(P1["PL"], bins=45, color=BLUE, edgecolor="white", linewidth=0.8)
vline(ax, -R1["ES"], f"ES 95%\n−{R1['ES']:,.0f} €".replace(",", "."), RED, ha="right")
vline(ax, -R1["VaR"], f"VaR 95%\n−{R1['VaR']:,.0f} €".replace(",", "."), ORANGE, y=0.70, ha="left")
vline(ax, R1["EaR"], f"EaR 95%\n+{R1['EaR']:,.0f} €".replace(",", "."), GREEN, ha="left")
ax.xaxis.set_major_formatter(eur); ax.set_xlabel("P&G diaria simulada de la cartera (EUR)"); ax.set_ylabel("Nº escenarios")
ax.set_title("Caso 1 · Distribución histórica de P&G a 1 día (488 escenarios)", loc="left")
save(fig, c1 / "figuras" / "c1_distribucion.pdf")
fig, ax = plt.subplots(figsize=(7, 3.0))
names = ["Bono", "Dólares", "Apple", "Danone (corto)"]; keys = ["Bono", "USD", "Apple", "Danone"]
y = np.arange(4); h = 0.36
sa = [R1["standalone"][k] for k in keys]; co = [R1["contrib"][k] for k in keys]
ax.barh(y + h / 2 + 0.01, sa, h, color=BLUE, label="VaR individual")
ax.barh(y - h / 2 - 0.01, co, h, color=ORANGE, label="Contribución: VaR − VaR sin el activo")
for yi, v in zip(y, sa): ax.text(v + 300, yi + h / 2, f"{v:,.0f}".replace(",", "."), va="center", fontsize=8, color=INK)
for yi, v in zip(y, co): ax.text(v + 300, yi - h / 2, f"{v:,.0f}".replace(",", "."), va="center", fontsize=8, color=INK)
ax.set_yticks(y, names); ax.xaxis.set_major_formatter(eur); ax.set_xlabel("EUR"); ax.grid(axis="y", visible=False)
ax.legend(loc="lower right"); ax.set_xlim(0, max(sa) * 1.15)
ax.set_title(f"Caso 1 · VaR individual y contribución al VaR total ({R1['VaR']:,.0f} €)".replace(",", "."), loc="left")
save(fig, c1 / "figuras" / "c1_aportaciones.pdf")

# ---------------- Caso 2 ----------------
c2 = HERE / "caso2"; sys.path.insert(0, str(c2))
from nucleo import *
R2 = json.load(open(c2 / "resultados_caso2.json")); S = np.load(c2 / "simulaciones.npz"); rol = np.load(c2 / "rolling.npz")
A = R2["a"]
fig, ax = plt.subplots(figsize=(7, 3.4))
ax.hist(S["pl_ex"], bins=70, color=BLUE, edgecolor="white", linewidth=0.6)
vline(ax, -A["VaR_primer_orden"], f"Primer orden\n−{A['VaR_primer_orden']:,.0f}".replace(",", "."), INK2, ha="right")
vline(ax, -A["VaR_DGV"], f"DGV\n−{A['VaR_DGV']:,.0f}".replace(",", "."), ORANGE, y=0.68, ha="right")
vline(ax, -A["VaR_MC_20k"], f"MC\n−{A['VaR_MC_20k']:,.0f}".replace(",", "."), RED, y=0.45, ha="left")
ax.xaxis.set_major_formatter(eur); ax.set_xlabel("P&G a 10 días (EUR), revaluación completa"); ax.set_ylabel("Nº escenarios")
ax.set_title("Caso 2 · Monte Carlo (20.000 escenarios) y VaR 99% por método", loc="left")
save(fig, c2 / "figuras" / "c2_mc.pdf")
f, B, T, V = cargar(); c = Cartera(B[-1], T[-1], V[-1])
rb = np.linspace(-0.30, 0.30, 241); x = np.zeros((len(rb), 3)); x[:, 0] = rb
full = c.pyg_full(x); dgv = c.pyg_dgv(x); lin = x @ c.b + c.carry
sh = (N_BBVA * c.SB) * rb
fig, ax = plt.subplots(figsize=(7, 3.4))
ax.plot(rb * 100, sh, color=INK2, lw=1.4, ls=":", label="Sólo acciones BBVA (sin put)")
ax.plot(rb * 100, lin, color=YELLOW, label="Primer orden (delta)")
ax.plot(rb * 100, dgv, color=ORANGE, label="Delta-gamma (DGV)")
ax.plot(rb * 100, full, color=BLUE, label="Revaluación completa")
ax.yaxis.set_major_formatter(eur); ax.set_xlabel("Variación de BBVA a 10 días (%) — TEF y vol. sin cambio"); ax.set_ylabel("P&G (EUR)")
ax.legend(loc="upper left", fontsize=8); ax.set_title("Caso 2 · Perfil de P&G frente a BBVA: la put aporta convexidad", loc="left")
save(fig, c2 / "figuras" / "c2_perfil.pdf")
fechas = [dt.datetime.strptime(str(s), "%Y-%m-%d") for s in rol["fin"]]
Cc = R2["c"]; i0 = dt.datetime.strptime(Cc["inicio"], "%Y-%m-%d"); i1 = dt.datetime.strptime(Cc["fin"], "%Y-%m-%d")
fig, ax = plt.subplots(figsize=(7, 3.4))
ax.axvspan(i0, i1, color=GRID, lw=0)
ax.plot(fechas, rol["crit_acc"], color=INK2, lw=1.4, label="Sólo acciones (sin put)")
ax.plot(fechas, rol["crit"], color=BLUE, label="Cartera con put")
ax.axhline(A["VaR_DGV"], color=ORANGE, lw=1.2, ls="--")
ax.text(dt.datetime(2016, 6, 1), A["VaR_DGV"] - 11000, f"VaR reciente {A['VaR_DGV']:,.0f} €".replace(",", "."), color=INK, fontsize=8)
ax.annotate(f"Ventana de estrés\n{i0:%d/%m/%Y}–{i1:%d/%m/%Y}\nVaR {Cc['VaR_stress']:,.0f} €".replace(",", "."),
            xy=(i1, Cc["VaR_stress"]), xytext=(dt.datetime(2022, 3, 1), 175000), fontsize=8, color=INK,
            arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
ax.set_ylim(20000, 205000); ax.yaxis.set_major_formatter(eur); ax.set_ylabel("VaR 99% 10d (EUR)"); ax.set_xlabel("Fecha fin de la ventana de 252 observaciones")
ax.legend(loc="upper center", fontsize=8); ax.set_title("Caso 2 · VaR paramétrico por ventana móvil (criterio de estrés)", loc="left")
save(fig, c2 / "figuras" / "c2_estres.pdf")
D = R2["d"]; comp = D["componentes"]
labs = ["Telefónica", "Acciones BBVA", "Puts BBVA", "Total cartera"]; vals = [comp["TEF"], comp["BBVA"], comp["puts"], D["PyG"]]
cols = [ORANGE, ORANGE, GREEN, BLUE]
fig, ax = plt.subplots(figsize=(7, 2.8))
yy = np.arange(4)[::-1]; ax.barh(yy, vals, 0.55, color=cols)
for yi, v in zip(yy, vals):
    ax.text(v + (2500 if v >= 0 else -2500), yi, f"{v:,.0f} €".replace(",", "."), va="center", ha="left" if v >= 0 else "right", fontsize=8, color=INK)
ax.axvline(-A["VaR_DGV"], color=RED, lw=1.4, ls="--"); ax.text(-A["VaR_DGV"] + 1500, -0.55, "−VaR 99% (42.125 €)", color=INK, fontsize=8, ha="left", va="center")
ax.axvline(0, color=AXIS, lw=1); ax.set_ylim(-0.85, 3.5); ax.set_yticks(yy, labs); ax.grid(axis="y", visible=False)
ax.xaxis.set_major_formatter(eur); ax.set_xlim(-135000, 95000); ax.set_xlabel("P&G a 10 días (EUR)")
ax.set_title("Caso 2 · Escenario adverso (TEF −12%, BBVA −18%, vol +10 p.p.)", loc="left")
save(fig, c2 / "figuras" / "c2_escenario.pdf")
print("ok")
