"""Genera valores.tex con todos los números de las memorias a partir de los JSON de resultados."""
import json, pathlib, datetime as dt
H = pathlib.Path(__file__).parent
R1 = json.load(open(H / "caso1/resultados_caso1.json")); R2 = json.load(open(H / "caso2/resultados_caso2.json"))
def n(x, d=0):
    s = f"{abs(x):,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("\\ensuremath{-}" + s) if round(x, d) < 0 else s
def p(x, d=2): return n(100 * x, d) + "\\thinspace\\%"
def fe(s): return dt.datetime.strptime(s, "%Y-%m-%d").strftime("%d/%m/%Y")
a, b, c, d, k = R2["a"], R2["b"], R2["c"], R2["d"], R2["cartera"]
M = {
 # caso 1
 "uVaR": n(R1["VaR"]), "uVaRfx": n(R1["VaR_fx_factor"]), "uVaRfxcash": n(R1["VaR_fx_cash"]), "uEaR": n(R1["EaR"]),
 "uRatio": n(R1["ratio"], 3), "uES": n(R1["ES"]), "uESratio": n(R1["ES"] / R1["VaR"], 2),
 "uNbono": n(R1["N_bono"]), "uPbono": n(R1["precio_bono"], 4), "uNaapl": n(R1["n_aapl"], 2), "uNdan": n(-R1["n_dan"], 2),
 "uSAbono": n(R1["standalone"]["Bono"]), "uSAusd": n(R1["standalone"]["USD"]), "uSAaapl": n(R1["standalone"]["Apple"]), "uSAdan": n(R1["standalone"]["Danone"]),
 "uCbono": n(R1["contrib"]["Bono"]), "uCusd": n(R1["contrib"]["USD"]), "uCaapl": n(R1["contrib"]["Apple"]), "uCdan": n(R1["contrib"]["Danone"]),
 "uPCbono": p(R1["contrib"]["Bono"] / R1["suma_contrib"], 1), "uPCusd": p(R1["contrib"]["USD"] / R1["suma_contrib"], 1),
 "uPCaapl": p(R1["contrib"]["Apple"] / R1["suma_contrib"], 1), "uPCdan": p(R1["contrib"]["Danone"] / R1["suma_contrib"], 1),
 "uSinbono": n(R1["VaR_sin"]["Bono"]), "uSinusd": n(R1["VaR_sin"]["USD"]), "uSinaapl": n(R1["VaR_sin"]["Apple"]), "uSindan": n(R1["VaR_sin"]["Danone"]),
 "uCObono": n(R1["component"]["Bono"]), "uCOusd": n(R1["component"]["USD"]), "uCOaapl": n(R1["component"]["Apple"]), "uCOdan": n(R1["component"]["Danone"]),
 "uSumC": n(R1["suma_contrib"]), "uSumCpct": p(R1["suma_contrib"] / R1["VaR"], 0),
 "uSumSA": n(R1["suma_standalone"]), "uDiv": n(R1["suma_standalone"] - R1["VaR"]), "uDivpct": p(1 - R1["VaR"] / R1["suma_standalone"], 1),
 "uFXpct": p(R1["VaR_fx_factor"] / R1["VaR"], 0), "uEsc": "%d y %d" % tuple(R1["escenario_VaR"]),
 "uRmax": p(R1["r_tipos_max"][0], 0), "uTCCmin": p(R1["tcc_min"][0], 3),
 "uAVaR": n(R1["tipos_absolutos"]["VaR"]), "uAEaR": n(R1["tipos_absolutos"]["EaR"]), "uAES": n(R1["tipos_absolutos"]["ES"]),
 "uARatio": n(R1["tipos_absolutos"]["ratio"], 3), "uASAbono": n(R1["tipos_absolutos"]["standalone"]["Bono"]),
 "uACaapl": n(R1["tipos_absolutos"]["incremental"]["Apple"]), "uACbono": n(R1["tipos_absolutos"]["incremental"]["Bono"]),
 # caso 2 - cartera
 "dPut": n(k["put"], 4), "dDelta": n(k["griegas"]["delta"], 4), "dGamma": n(k["griegas"]["gamma"], 4), "dVega": n(k["griegas"]["vega"], 4),
 "dTheta": n(k["griegas"]["theta"], 4), "dValor": n(k["valor"]), "dVtef": n(k["v_TEF"]), "dVbbva": n(k["v_BBVA"]), "dVputs": n(k["v_puts"]),
 "dCarry": n(k["carry"]), "dThetaLin": n(k["theta_lineal"]), "dTuno": n(k["T1"], 6),
 "dVolB": p(R2["datos"]["vol_diaria"][0] * 252 ** .5), "dVolT": p(R2["datos"]["vol_diaria"][1] * 252 ** .5),
 "dVolV": n(R2["datos"]["vol_diaria"][2] * 100, 2), "dRhoBT": n(R2["datos"]["corr"][0][1], 3), "dRhoBV": n(R2["datos"]["corr"][0][2], 3), "dRhoTV": n(R2["datos"]["corr"][1][2], 3),
 "dSdB": p(a["sd_10d"][0]), "dSdT": p(a["sd_10d"][1]), "dSdV": n(a["sd_10d"][2] * 100, 2),
 # a
 "dVaRdgv": n(a["VaR_DGV"]), "dVaRdgvp": p(a["VaR_DGV_pct"]), "dVaRmc": n(a["VaR_MC_20k"]), "dVaRmcp": p(a["VaR_MC_20k_pct"]),
 "dVaRmcbig": n(a["VaR_MC_1e6"]), "dVaRmcdgv": n(a["VaR_MC_sobre_DGV_1e6"]), "dVaRcf": n(a["VaR_CornishFisher"]), "dSE": n(a["se_MC_20k"]),
 "dVaRlin": n(a["VaR_primer_orden"]), "dVaRlinst": n(a["VaR_primer_orden_sin_tiempo"]), "dVaRdgvst": n(a["VaR_DGV_sin_tiempo"]),
 "dImp": n(a["impacto_primer_orden"]), "dImpp": p(a["impacto_primer_orden_pct"]), "dImprel": p(a["impacto_primer_orden"] / a["VaR_DGV"], 1),
 "dDifMC": n(a["VaR_DGV"] - a["VaR_MC_20k"]), "dSkew": n(a["asimetria"], 2), "dKurt": n(a["curtosis_exc"], 2),
 "dVaRunod": n(a["VaR_DGV_1d"]), "dVaRunodx": n(a["VaR_DGV_1d_x_raiz10"]), "dErrRaiz": p(a["VaR_DGV_1d_x_raiz10"] / a["VaR_DGV"] - 1, 1),
 "dVaRmcunodx": n(a["VaR_MC_1d_x_raiz10"]),
 "dExB": n(a["exposiciones"]["delta_BBVA_1pct"]), "dExT": n(a["exposiciones"]["delta_TEF_1pct"]), "dExV": n(a["exposiciones"]["vega_1pp"]),
 "dExG": n(a["exposiciones"]["gamma_1pct2"]), "dExPutAcc": n(-a["exposiciones"]["delta_put_acc_equiv"]), "dExNeta": n(a["exposiciones"]["delta_neto_BBVA_acc"]),
 "dIsoB": n(a["VaR_aislado_BBVA"]), "dIsoT": n(a["VaR_aislado_TEF"]), "dIsoV": n(a["VaR_aislado_vol"]),
 # b
 "bVaR": n(b["VaR_MC_20k"]), "bVaRp": p(b["VaR_MC_20k_pct"]), "bVaRbig": n(b["VaR_MC_1e6"]), "bVaRdgv": n(b["VaR_DGV"]),
 "bInc": n(b["VaR_MC_20k"] - a["VaR_MC_20k"]), "bIncp": p(b["VaR_MC_20k"] / a["VaR_MC_20k"] - 1, 1), "bDet": n(b["det"], 4),
 "bEigMin": n(min(b["autovalores"]), 4), "bEigs": ", ".join(n(e, 3) for e in b["autovalores"]),
 "bRmin": n(b["rango_rho12"][0], 3), "bRmax": n(b["rango_rho12"][1], 3),
 "bAccBase": n(b["VaR_solo_acciones_base"]), "bAccRho": n(b["VaR_solo_acciones_rho90"]),
 "bAccInc": p(b["VaR_solo_acciones_rho90"] / b["VaR_solo_acciones_base"] - 1, 1),
 # c
 "cIni": fe(c["inicio"]), "cFin": fe(c["fin"]), "cVaR": n(c["VaR_stress"]), "cVaRp": p(c["VaR_stress_pct"]), "cRatio": n(c["ratio_vs_reciente"], 2),
 "cNv": n(c["n_ventanas"]), "cVolB": p(c["vol_diaria"][0] * 252 ** .5), "cVolT": p(c["vol_diaria"][1] * 252 ** .5), "cVolV": n(c["vol_diaria"][2] * 100, 2),
 "cRhoBT": n(c["corr"][0][1], 3), "cRhoBV": n(c["corr"][0][2], 3), "cRhoTV": n(c["corr"][1][2], 3),
 "cAccIni": fe(c["solo_acc_inicio"]), "cAccFin": fe(c["solo_acc_fin"]), "cAccMax": n(c["solo_acc_VaR_su_ventana"]),
 "cAccSel": n(c["solo_acc_VaR_en_ventana_cartera"]), "cAccRec": n(c["solo_acc_VaR_reciente"]),
 "cAccRatio": n(c["solo_acc_VaR_en_ventana_cartera"] / c["solo_acc_VaR_reciente"], 2), "cRank": str(c["rank_ventana_cartera_para_acciones"]),
 "cMC": n(c["VaR_MC_stress_1e6"]), "cLin": n(c["VaR_primer_orden_stress"]),
 # d
 "ePyG": n(d["PyG"]), "ePyGabs": n(-d["PyG"]), "eTEF": n(d["componentes"]["TEF"]), "eBBVA": n(d["componentes"]["BBVA"]), "ePuts": n(d["componentes"]["puts"]),
 "ePutF": n(d["put_final"], 4), "eDGV": n(d["PyG_DGV"]), "eLin": n(d["PyG_primer_orden"]), "eVeces": n(d["veces_VaR_DGV"], 2),
 "eVecesStress": n(-d["PyG"] / c["VaR_stress"], 2), "eSinPut": n(d["PyG_sin_put"]), "eSinVol": n(d["PyG_sin_subida_vol"]),
 "eSigB": n(-d["sigmas"]["BBVA"], 2), "eSigT": n(-d["sigmas"]["TEF"], 2), "eSigV": n(d["sigmas"]["vol"], 2), "eMaha": n(d["mahalanobis"], 2),
 "eConsumo": p(a["VaR_MC_20k"] / 250000, 0), "eConsumoStress": p(c["VaR_stress"] / 250000, 0),
}
assert all(k_.isalpha() for k_ in M)
with open(H / "valores.tex", "w") as fh:
    fh.write("% Generado por gen_macros.py — no editar a mano\n")
    for k_, v in M.items(): fh.write(f"\\newcommand{{\\{k_}}}{{{v}}}\n")
print(len(M), "macros")
