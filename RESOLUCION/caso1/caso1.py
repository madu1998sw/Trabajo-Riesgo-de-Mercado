"""Caso 1 - VaR por simulación histórica (1 día, 95%), revaluación completa.

Convención de clase (R. Knop, VaR_Varios): todos los factores, también los tipos
cero, con rendimientos logarítmicos r = LN(x_t/x_t-1) y escenario x0*EXP(r);
VaR = -PERCENTIL.EXC(P&G;5%), EaR = PERCENTIL.EXC(P&G;95%), ESF = PROMEDIO.SI(P&G;"<"&-VaR);
contribución de cada activo = VaR cartera - VaR cartera sin el activo ("poner cero acciones").
"""
import numpy as np, openpyxl, json, pathlib
BASE = pathlib.Path(__file__).resolve().parents[2]
wb = openpyxl.load_workbook(BASE/"VaR_Varios-AFI_5.xlsx", data_only=False)
ws = wb["Series"]
rows = [[c.value for c in r][1:9] for r in ws.iter_rows(min_row=5, max_row=493)]
X = np.array(rows, float)                       # 489 x 8
z_hist = X[:, :5] / 100.0                        # TCC en decimal
fx, aapl, dan = X[:, 5], X[:, 6], X[:, 7]
z0 = np.array([ws.cell(2, c).value for c in range(2, 7)], float)
fx0, aapl0, dan0 = fx[-1], aapl[-1], dan[-1]
assert np.allclose(z0, z_hist[-1])

T = np.arange(1, 6); cpn = 0.03
def bond_px(z):           # precio por 1 de nominal, z (...,5) compuesto anual
    cf = np.full(5, cpn); cf[-1] += 1
    return (cf / (1 + z) ** T).sum(-1)
V_bond = 1_000_000.0
N_bond = V_bond / bond_px(z0)
usd_cash = 1_078_300.0
n_aapl = 1_078_300.0 / aapl0
V_dan = -1_000_000.0                             # corta
n_dan = V_dan / dan0

r_z = np.diff(np.log(z_hist), axis=0)            # rendimientos log de los tipos (clase)
dz = np.diff(z_hist, axis=0)                     # variaciones absolutas (solo sensibilidad)
r_fx = np.diff(np.log(fx)); r_a = np.diff(np.log(aapl)); r_d = np.diff(np.log(dan))
n = len(r_z)
fx_s = fx0 * np.exp(r_fx); a_s = aapl0 * np.exp(r_a); d_s = dan0 * np.exp(r_d)
pl = {
 "Bono":   N_bond * bond_px(z0 * np.exp(r_z)) - V_bond,
 "USD":    usd_cash / fx_s - usd_cash / fx0,
 "Apple":  n_aapl * a_s / fx_s - n_aapl * aapl0 / fx0,
 "Danone": n_dan * d_s - V_dan,
}
PL = sum(pl.values())

def pexc(x, p):                                  # = PERCENTILE.EXC de Excel
    s = np.sort(x); h = (len(s) + 1) * p
    k = int(np.floor(h)); f = h - k
    return s[k-1] + f * (s[k] - s[k-1])
def var(x): return -pexc(x, 0.05)

VaR = var(PL)
EaR = pexc(PL, 0.95)
ES = -PL[PL < -VaR].mean()
# VaR del factor tipo de cambio: sólo se mueve EURUSD, sobre toda la exposición USD
pl_fx_factor = (usd_cash + n_aapl * aapl0) * (1/fx_s - 1/fx0)
VaR_fx = var(pl_fx_factor)
VaR_fx_cash = var(pl["USD"])
# VaR individual (stand-alone) por activo
standalone = {a: var(v) for a, v in pl.items()}
# Contribución de clase: VaR cartera - VaR cartera sin el activo ("poner cero acciones")
incremental = {a: VaR - var(PL - v) for a, v in pl.items()}
# Component VaR (Euler, temario p. 68): P&G del activo en los escenarios del percentil
order = np.argsort(PL); h = (n + 1) * 0.05; k = int(np.floor(h)); f = h - k
i1, i2 = order[k-1], order[k]
component = {a: -(v[i1] + f * (v[i2] - v[i1])) for a, v in pl.items()}
mayor = max(standalone, key=standalone.get); menor = min(standalone, key=standalone.get)
# Sensibilidad: tipos con variaciones absolutas (alternativa de clase con tipos negativos)
pl_bond_abs = N_bond * bond_px(z0 + dz) - V_bond
PL_abs = PL - pl["Bono"] + pl_bond_abs
VaR_bond_abs = var(pl_bond_abs); VaR_tot_abs = var(PL_abs)
sa_abs = dict(standalone, Bono=VaR_bond_abs)
inc_abs = {a: VaR_tot_abs - var(PL_abs - (pl_bond_abs if a == "Bono" else v)) for a, v in pl.items()}
abs_res = dict(VaR=VaR_tot_abs, EaR=pexc(PL_abs, .95), ES=-PL_abs[PL_abs < -VaR_tot_abs].mean(),
               standalone=sa_abs, incremental=inc_abs,
               mayor=max(sa_abs, key=sa_abs.get), menor=min(sa_abs, key=sa_abs.get))
abs_res["ratio"] = abs_res["EaR"] / abs_res["VaR"]
r_max = np.abs(r_z).max(axis=0)

res = dict(n_escenarios=n, N_bono=N_bond, precio_bono=bond_px(z0)*100,
  n_aapl=n_aapl, n_dan=n_dan, factores=8, VaR=VaR, VaR_fx_factor=VaR_fx,
  VaR_fx_cash=VaR_fx_cash, EaR=EaR, ratio=EaR/VaR, ES=ES,
  standalone=standalone, contrib=incremental, component=component,
  mayor=mayor, menor=menor, suma_standalone=sum(standalone.values()),
  suma_contrib=sum(incremental.values()),
  escenario_VaR=[int(i1)+1, int(i2)+1], peso_interp=f,
  VaR_sin={a: var(PL - v) for a, v in pl.items()},
  tipos_absolutos=abs_res, r_tipos_max=r_max.tolist(), tcc_min=z_hist.min(axis=0).tolist())
if __name__ == "__main__":
    print(json.dumps(res, indent=1, ensure_ascii=False))
    json.dump(res, open(pathlib.Path(__file__).with_name("resultados_caso1.json"), "w"), indent=1, ensure_ascii=False)
    np.savez(pathlib.Path(__file__).with_name("pl_caso1.npz"), PL=PL, **pl)
