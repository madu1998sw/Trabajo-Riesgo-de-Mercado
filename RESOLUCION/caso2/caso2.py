"""Caso 2 - resolución completa (apartados a-d). Guarda resultados_caso2.json y datos para gráficos."""
import json, numpy as np, pathlib
from nucleo import *
OUT = pathlib.Path(__file__).parent
f, B, T, V = cargar()
c = Cartera(B[-1], T[-1], V[-1])
X = factores(B[-504:], T[-504:], V[-504:]); S1 = np.cov(X.T, ddof=1); S10 = H_DIAS * S1
sd = np.sqrt(np.diag(S1)); C = S1 / np.outer(sd, sd)
N_EXCEL, SEED = 20_000, 20260515
z_excel = np.random.default_rng(SEED).standard_normal((N_EXCEL, 3))
z_big = np.random.default_rng(SEED + 1).standard_normal((1_000_000, 3))
res = {"datos": dict(ventana=[str(f[-504].date()), str(f[-1].date())], n_var=len(X),
       vol_diaria=sd.tolist(), corr=C.tolist(), cov_diaria=S1.tolist())}
res["cartera"] = dict(SB=c.SB, ST=c.ST, vol=c.V0, K=c.K, T0=T0, T1=T1, put=c.p0, griegas={k: float(v) for k, v in c.g.items()},
    valor=c.valor, v_TEF=N_TEF * c.ST, v_BBVA=N_BBVA * c.SB, v_puts=N_PUT * c.p0, b=c.b.tolist(), gam=c.gam, carry=c.carry,
    theta_lineal=N_PUT * c.g["theta"] * H_NAT / 365)
# ---------- a) ----------
v_dgv, info = var_dgv(c, S10); v_dgv_st = var_dgv(c, S10, tiempo=False)[0]
v_lin = var_lineal(c, S10); v_lin_st = var_lineal(c, S10, tiempo=False)
L = np.linalg.cholesky(S10)
x_ex = z_excel @ L.T; pl_ex = c.pyg_full(x_ex); v_mc = -pexc(pl_ex, 1 - NC)
x_bg = z_big @ L.T; pl_bg = c.pyg_full(x_bg); v_mc_big = -np.quantile(pl_bg, 1 - NC)
v_mc_dgv_big = -np.quantile(c.pyg_dgv(x_bg), 1 - NC)
neg_vol = int((c.V0 + x_ex[:, 2] <= 0).sum()) + int((c.V0 + x_bg[:, 2] <= 0).sum())
# error estándar del cuantil MC (bootstrap rápido sobre 20.000)
bs = [-pexc(pl_ex[np.random.default_rng(i).integers(0, N_EXCEL, N_EXCEL)], 1 - NC) for i in range(300)]
# Cornish-Fisher con momentos exactos de la forma cuadrática (contraste)
from scipy.stats import norm as _n
def cf_var(cart, S):
    sB2 = S[0, 0]; m1 = cart.carry + 0.5 * cart.gam * sB2
    k2 = cart.b @ S @ cart.b + 0.5 * cart.gam ** 2 * sB2 ** 2
    k3 = 3 * cart.gam * (cart.b @ S[:, 0]) ** 2 + cart.gam ** 3 * sB2 ** 3
    k4 = 12 * cart.gam ** 2 * sB2 * (cart.b @ S[:, 0]) ** 2 + 3 * cart.gam ** 4 * sB2 ** 4
    g1, g2 = k3 / k2 ** 1.5, k4 / k2 ** 2; zq = _n.ppf(1 - NC)
    w = zq + (zq ** 2 - 1) * g1 / 6 + (zq ** 3 - 3 * zq) * g2 / 24 - (2 * zq ** 3 - 5 * zq) * g1 ** 2 / 36
    return -(m1 + w * np.sqrt(k2)), g1, g2
v_cf, g1, g2 = cf_var(c, S10)
# 1 día y escalado √10
c1 = Cartera(c.SB, c.ST, c.V0); c1.carry = N_PUT * (float(bs_put(c.SB, c.K, R, T0 - 1 / 365, c.V0)) - c.p0)
v_dgv_1d = var_dgv(c1, S1)[0]
pl1 = c.pyg_full(z_big @ np.linalg.cholesky(S1).T, t=T0 - 1 / 365); v_mc_1d = -np.quantile(pl1, 1 - NC)
# exposiciones
expo = dict(delta_BBVA_1pct=c.b[0] / 100, delta_TEF_1pct=c.b[1] / 100, vega_1pp=c.b[2] / 100,
            gamma_1pct2=0.5 * c.gam * 1e-4, delta_put_acc_equiv=N_PUT * c.g["delta"],
            delta_neto_BBVA_acc=N_BBVA + N_PUT * c.g["delta"], theta_10d=c.carry)
# descomposición del VaR por factor aislado (MC, mismos escenarios)
def iso(k):
    x = np.zeros_like(x_bg); x[:, k] = x_bg[:, k]; return -np.quantile(c.pyg_full(x), 1 - NC)
res["a"] = dict(VaR_DGV=v_dgv, VaR_DGV_sin_tiempo=v_dgv_st, VaR_primer_orden=v_lin, VaR_primer_orden_sin_tiempo=v_lin_st,
    VaR_MC_20k=v_mc, VaR_MC_1e6=v_mc_big, VaR_MC_sobre_DGV_1e6=v_mc_dgv_big, VaR_CornishFisher=v_cf, asimetria=g1, curtosis_exc=g2,
    se_MC_20k=float(np.std(bs)), vols_no_positivas=neg_vol, impacto_primer_orden=v_lin - v_dgv,
    VaR_DGV_1d=v_dgv_1d, VaR_DGV_1d_x_raiz10=v_dgv_1d * np.sqrt(10), VaR_MC_1d=v_mc_1d, VaR_MC_1d_x_raiz10=v_mc_1d * np.sqrt(10),
    exposiciones=expo, VaR_aislado_BBVA=iso(0), VaR_aislado_TEF=iso(1), VaR_aislado_vol=iso(2),
    sd_10d=np.sqrt(np.diag(S10)).tolist())
for k in ("VaR_DGV", "VaR_MC_20k", "impacto_primer_orden"):
    res["a"][k + "_pct"] = res["a"][k] / c.valor
# ---------- b) ----------
Cb = C.copy(); Cb[0, 1] = Cb[1, 0] = 0.90
eig = np.linalg.eigvalsh(Cb); det = np.linalg.det(Cb)
lim = [Cb[0, 2] * Cb[1, 2] - np.sqrt((1 - Cb[0, 2] ** 2) * (1 - Cb[1, 2] ** 2)),
       Cb[0, 2] * Cb[1, 2] + np.sqrt((1 - Cb[0, 2] ** 2) * (1 - Cb[1, 2] ** 2))]   # rango de ρ12 admisible
Sb = np.outer(sd, sd) * Cb * H_DIAS; Lb = np.linalg.cholesky(Sb)
v_mc_b = -pexc(c.pyg_full(z_excel @ Lb.T), 1 - NC); v_mc_b_big = -np.quantile(c.pyg_full(z_big @ Lb.T), 1 - NC)
res["b"] = dict(corr=Cb.tolist(), autovalores=eig.tolist(), det=det, rango_rho12=lim, ajuste_necesario=bool(eig.min() < 0),
    VaR_MC_20k=v_mc_b, VaR_MC_1e6=v_mc_b_big, VaR_DGV=var_dgv(c, Sb)[0], VaR_MC_20k_pct=v_mc_b / c.valor,
    VaR_solo_acciones_base=var_dgv(c, S10, solo_acciones=True)[0], VaR_solo_acciones_rho90=var_dgv(c, Sb, solo_acciones=True)[0])
# ---------- c) ventana de estrés ----------
Xall = factores(B, T, V); W = 251                      # 252 observaciones = 251 variaciones
cs = np.cumsum(np.vstack([np.zeros((1, 3)), Xall]), 0)
cp = np.cumsum(np.vstack([np.zeros((1, 3, 3)), Xall[:, :, None] * Xall[:, None, :]]), 0)
crit, crit_acc, crit_sd = [], [], []
for i in range(len(Xall) - W + 1):
    m = (cs[i + W] - cs[i]) / W; S = ((cp[i + W] - cp[i]) - W * np.outer(m, m)) / (W - 1)
    crit.append(var_dgv(c, H_DIAS * S)[0]); crit_acc.append(var_dgv(c, H_DIAS * S, solo_acciones=True)[0])
crit, crit_acc = np.array(crit), np.array(crit_acc)
i_s = int(crit.argmax()); i_a = int(crit_acc.argmax())
fin = lambda i: f[i + W]; ini = lambda i: f[i]
Xs = Xall[i_s:i_s + W]; Ss = np.cov(Xs.T, ddof=1); sds = np.sqrt(np.diag(Ss))
v_stress = var_dgv(c, H_DIAS * Ss)[0]
Xa = Xall[i_a:i_a + W]; Sa = np.cov(Xa.T, ddof=1)
res["c"] = dict(criterio="máx. VaR paramétrico DGV (99%, 10d) de la cartera actual sobre ventanas móviles de 252 obs.",
    n_ventanas=len(crit), inicio=str(ini(i_s).date()), fin=str(fin(i_s).date()), VaR_stress=v_stress, VaR_stress_pct=v_stress / c.valor,
    ratio_vs_reciente=v_stress / v_dgv, vol_diaria=sds.tolist(), corr=(Ss / np.outer(sds, sds)).tolist(),
    solo_acc_inicio=str(ini(i_a).date()), solo_acc_fin=str(fin(i_a).date()), solo_acc_VaR_su_ventana=crit_acc[i_a],
    solo_acc_VaR_en_ventana_cartera=crit_acc[i_s], solo_acc_VaR_reciente=var_dgv(c, S10, solo_acciones=True)[0],
    cartera_VaR_en_ventana_acciones=crit[i_a], rank_ventana_cartera_para_acciones=int((crit_acc > crit_acc[i_s]).sum()) + 1,
    VaR_MC_stress_1e6=-np.quantile(c.pyg_full(z_big @ np.linalg.cholesky(H_DIAS * Ss).T), 1 - NC),
    VaR_primer_orden_stress=var_lineal(c, H_DIAS * Ss))
np.savez(OUT / "rolling.npz", fin=np.array([str(fin(i).date()) for i in range(len(crit))]), crit=crit, crit_acc=crit_acc)
# ---------- d) escenario ----------
xs = np.array([-0.18, -0.12, 0.10]); pls = float(c.pyg_full(xs))
comp = dict(TEF=N_TEF * c.ST * -0.12, BBVA=N_BBVA * c.SB * -0.18,
            puts=N_PUT * (float(bs_put(c.SB * 0.82, c.K, R, T1, c.V0 + 0.10)) - c.p0))
res["d"] = dict(PyG=pls, componentes=comp, put_final=float(bs_put(c.SB * 0.82, c.K, R, T1, c.V0 + 0.10)),
    PyG_DGV=float(c.pyg_dgv(xs)), PyG_primer_orden=float(xs @ c.b + c.carry), veces_VaR_DGV=-pls / v_dgv,
    sigmas={"BBVA": -0.18 / np.sqrt(S10[0, 0]), "TEF": -0.12 / np.sqrt(S10[1, 1]), "vol": 0.10 / np.sqrt(S10[2, 2])},
    PyG_sin_put=N_TEF * c.ST * -0.12 + N_BBVA * c.SB * -0.18,
    PyG_sin_subida_vol=float(c.pyg_full(np.array([-0.18, -0.12, 0.0]))))
# Mahalanobis del escenario y probabilidad asociada (normal)
d2 = xs @ np.linalg.solve(S10, xs); res["d"]["mahalanobis"] = float(np.sqrt(d2))
json.dump(res, open(OUT / "resultados_caso2.json", "w"), indent=1, ensure_ascii=False, default=float)
np.savez(OUT / "simulaciones.npz", z_excel=z_excel, pl_ex=pl_ex, pl_bg=pl_bg[:200000], pl_dgv=c.pyg_dgv(x_bg)[:200000])
print(json.dumps({k: res[k] for k in ("a", "b", "c", "d")}, indent=1, ensure_ascii=False, default=float))
