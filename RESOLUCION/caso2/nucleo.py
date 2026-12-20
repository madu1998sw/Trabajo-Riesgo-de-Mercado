"""Caso 2 - núcleo de cálculo común (datos, Black-Scholes, sensibilidades, VaR DGV exacto, MC)."""
import numpy as np, openpyxl, pathlib, datetime as dt
from scipy.stats import norm
from scipy.optimize import brentq

BASE = pathlib.Path(__file__).resolve().parents[2]
NC, H_DIAS, H_NAT = 0.99, 10, 10            # nivel, horizonte (días negocio), días naturales
N_TEF, N_BBVA, N_PUT = 50_000, 30_000, 30_000
R, T0 = 0.03, 0.5                            # tipo continuo, vencimiento 6 meses (años)
T1 = T0 - H_NAT / 365.0
SIG_MIN = 0.01                               # suelo de volatilidad (criterio para σ ≤ 0)

def cargar():
    wb = openpyxl.load_workbook(BASE / "MEFC_Datos_ejercicios_riesgo_mercado_2026_5.xlsx", data_only=True)
    ws = wb["Datos_ejercicio"]
    rows = [(r[1].value, r[2].value, r[3].value, r[4].value) for r in ws.iter_rows(min_row=4, max_row=ws.max_row)]
    rows = [r for r in rows if r[0] is not None]
    rows.sort(key=lambda r: r[0])                          # ascendente
    fechas = np.array([r[0] for r in rows]); X = np.array([r[1:] for r in rows], float)
    return fechas, X[:, 0], X[:, 1], X[:, 2]               # BBVA, TEF, vol implícita

def factores(B, T, V):
    """Variaciones diarias: rendimientos relativos (acciones) y cambio absoluto (vol)."""
    return np.column_stack([B[1:] / B[:-1] - 1, T[1:] / T[:-1] - 1, np.diff(V)])

def bs_put(S, K, r, T, s):
    S, s = np.asarray(S, float), np.asarray(s, float)
    d1 = (np.log(S / K) + (r + 0.5 * s * s) * T) / (s * np.sqrt(T)); d2 = d1 - s * np.sqrt(T)
    return K * np.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)

def griegas(S, K, r, T, s):
    d1 = (np.log(S / K) + (r + 0.5 * s * s) * T) / (s * np.sqrt(T)); d2 = d1 - s * np.sqrt(T)
    return dict(d1=d1, d2=d2, delta=norm.cdf(d1) - 1, gamma=norm.pdf(d1) / (S * s * np.sqrt(T)),
                vega=S * norm.pdf(d1) * np.sqrt(T),
                theta=-S * norm.pdf(d1) * s / (2 * np.sqrt(T)) + r * K * np.exp(-r * T) * norm.cdf(-d2))

class Cartera:
    def __init__(self, SB, ST, V):
        self.SB, self.ST, self.V0, self.K = SB, ST, V, SB          # put ATM: K = S0
        self.p0 = float(bs_put(SB, self.K, R, T0, V))
        self.g = griegas(SB, self.K, R, T0, V)
        self.valor = N_TEF * ST + N_BBVA * SB + N_PUT * self.p0
        # Coeficientes de la aproximación DGV sobre x = (r_BBVA, r_TEF, Δσ)
        self.b = np.array([N_BBVA * SB + N_PUT * self.g["delta"] * SB, N_TEF * ST, N_PUT * self.g["vega"]])
        self.gam = N_PUT * self.g["gamma"] * SB ** 2              # coef. de ½ r_B²
        self.carry = N_PUT * (float(bs_put(SB, self.K, R, T1, V)) - self.p0)   # efecto tiempo exacto (S, σ fijos)
    def pyg_full(self, x, t=T1):
        sB = self.SB * (1 + x[..., 0]); sT = self.ST * (1 + x[..., 1])
        vol = np.maximum(self.V0 + x[..., 2], SIG_MIN)
        return (N_TEF * (sT - self.ST) + N_BBVA * (sB - self.SB)
                + N_PUT * (bs_put(sB, self.K, R, t, vol) - self.p0))
    def pyg_dgv(self, x, tiempo=True):
        return x @ self.b + 0.5 * self.gam * x[..., 0] ** 2 + (self.carry if tiempo else 0.0)

def var_dgv(cart, S10, tiempo=True, nc=NC, solo_acciones=False):
    """Percentil exacto de L = a + bᵀx + ½γ r_B², x~N(0,Σ): condicionando en r_B,
    L|r_B es normal ⇒ F(q) = ∫ Φ((q-μ(r))/s) φ(r/σ_B)/σ_B dr (cuadratura 1D) y se invierte F(q)=1-nc."""
    b = cart.b.copy(); gam = cart.gam; a = cart.carry if tiempo else 0.0
    if solo_acciones:
        b = np.array([N_BBVA * cart.SB, N_TEF * cart.ST, 0.0]); gam = 0.0; a = 0.0
    sB = np.sqrt(S10[0, 0]); beta = S10[1:, 0] / S10[0, 0]
    Ccond = S10[1:, 1:] - np.outer(S10[1:, 0], S10[0, 1:]) / S10[0, 0]
    s = np.sqrt(b[1:] @ Ccond @ b[1:])
    u, w = np.polynomial.legendre.leggauss(400); u = 9 * u; w = 9 * w      # r_B/σ_B en [-9, 9]
    rB = u * sB; dens = norm.pdf(u) * w
    mu = a + rB * (b[0] + b[1:] @ beta) + 0.5 * gam * rB ** 2
    F = lambda q: float(np.sum(norm.cdf((q - mu) / s) * dens)) if s > 0 else float(np.sum((mu <= q) * dens))
    lo = mu.min() - 12 * s - 1; hi = mu.max() + 12 * s + 1
    q = brentq(lambda q: F(q) - (1 - nc), lo, hi, xtol=1e-6)
    return -q, dict(s=s, sB=sB, beta=beta, F=F)

def var_lineal(cart, S10, tiempo=True, nc=NC):
    """Primer orden (delta-vega, sin gamma): normal ⇒ VaR = -a + z·sqrt(bᵀΣb)."""
    a = cart.carry if tiempo else 0.0
    return -a + norm.ppf(nc) * np.sqrt(cart.b @ S10 @ cart.b)

def pexc(x, p):
    s = np.sort(x); h = (len(s) + 1) * p; k = int(np.floor(h)); f = h - k
    return s[k - 1] + f * (s[k] - s[k - 1])
