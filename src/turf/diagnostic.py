"""Diagnostics rapides du paper trading, bien avant que le ROI soit significatif.

1. Dérive : rapport au départ / rapport vu à la décision, pour la sélection jouée (effet de l'argent tardif).
   L'espérance au départ ≈ espérance vue × dérive (même probabilité, rapport final).
   - simple gagnant : cote finale / cote vue ;
   - simple placé : (pool placé / mise placé sur le cheval) au départ, rapporté au même ratio à la décision ;
   - couplés du top 12 : (total / mise sur la combinaison), départ contre relevé ;
   - matrice du couplé : rapport probable final / rapport probable au relevé.
2. Calibration : gagnants réels contre gagnants attendus (somme des probabilités du modèle).
"""
from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd

from .store import Store


def _num(s) -> pd.Series:
    return pd.to_numeric(s, errors="coerce")


def derive(p: pd.DataFrame, store: Store) -> pd.Series:
    """Ratio rapport au départ / rapport à la décision, par signal (NaN si inconnu)."""
    out = pd.Series(np.nan, index=p.index)
    if p.empty:
        return out
    debut = date.fromisoformat(str(p["date"].min()))
    pari = p["pari"].astype(str)

    g = pari.eq("G")
    if g.any() and "cote_finale" in p.columns:
        out[g] = (_num(p.loc[g, "cote_finale"]) / _num(p.loc[g, "cote_vue"])).to_numpy()

    pl = pari.eq("P")
    if pl.any() and {"mise_p_vue", "pool_p_vue"} <= set(p.columns):
        part, crs = store.read_range("partants", debut), store.read_range("courses", debut)
        if not part.empty and not crs.empty:
            f = part[["course_id", "num", "mise_p"]].merge(crs[["course_id", "pool_p"]], on="course_id")
            f["num"] = _num(f["num"])
            x = p.loc[pl, ["course_id", "num", "mise_p_vue", "pool_p_vue"]].assign(num=lambda d: _num(d["num"]))
            x = x.reset_index().merge(f, on=["course_id", "num"], how="left").set_index("index")
            vu = _num(x["pool_p_vue"]) / _num(x["mise_p_vue"])
            fin = _num(x["pool_p"]) / _num(x["mise_p"])
            out[x.index] = (fin / vu).to_numpy()

    cp = pari.isin(["CG", "CP"])
    if cp.any():
        vue = store.read_range("cotes_couples", debut)
        fin = store.read_range("couples", debut)
        mat_v, mat_f = store.read_range("cotes_cg", debut), store.read_range("matrice_cg", debut)
        x = p.loc[cp, ["course_id", "pari", "nom", "releve", "strategie"]].rename(columns={"nom": "combi"}).reset_index()
        r = pd.Series(np.nan, index=x["index"])
        if not vue.empty and not fin.empty:
            v = vue.drop_duplicates(["course_id", "pari", "combi", "releve"])
            v = v.assign(rv=_num(v["total"]) / _num(v["mise"]).where(_num(v["mise"]) > 0))
            f = fin.drop_duplicates(["course_id", "pari", "combi"])
            f = f.assign(rf=_num(f["total"]) / _num(f["mise"]).where(_num(f["mise"]) > 0))
            y = x.merge(v[["course_id", "pari", "combi", "releve", "rv"]], on=["course_id", "pari", "combi", "releve"], how="left")
            y = y.merge(f[["course_id", "pari", "combi", "rf"]], on=["course_id", "pari", "combi"], how="left")
            r[:] = (y["rf"] / y["rv"]).to_numpy()
        if not mat_v.empty and not mat_f.empty:  # paires hors top 12
            v = mat_v.drop_duplicates(["course_id", "combi", "releve"])[["course_id", "combi", "releve", "rapport"]]
            f = mat_f.drop_duplicates(["course_id", "combi"])[["course_id", "combi", "rapport"]]
            y = x.merge(v.rename(columns={"rapport": "rv"}), on=["course_id", "combi", "releve"], how="left")
            y = y.merge(f.rename(columns={"rapport": "rf"}), on=["course_id", "combi"], how="left")
            m = (_num(y["rf"]) / _num(y["rv"])).to_numpy()
            manque = r.isna().to_numpy() & np.isfinite(m)
            r[manque] = m[manque]
        out[r.index] = r.to_numpy()
    return out.where(np.isfinite(out) & (out > 0))


def proba_pari(p: pd.DataFrame) -> pd.Series:
    """Probabilité que le pari paie, selon le modèle de la stratégie (enregistrée depuis déc. 2026)."""
    pr = _num(p["p_pari"]) if "p_pari" in p.columns else pd.Series(np.nan, index=p.index)
    pari = p["pari"].astype(str)
    if "p_mod" in p.columns:  # couplés : p_mod est la probabilité de la paire
        pr = pr.where(pr.notna() | ~pari.isin(["CG", "CP"]), _num(p["p_mod"]))
    if {"ev", "cote_vue"} <= set(p.columns):  # simple gagnant : EV = p × cote (à l'impact près)
        pr = pr.where(pr.notna() | ~pari.eq("G"), _num(p["ev"]) / _num(p["cote_vue"]))
    return pr.where((pr > 0) & (pr < 1))


def bilan(r: pd.DataFrame) -> dict:
    """Diagnostic des signaux réglés `r` (colonnes retour, ev, derive, p_pari)."""
    retour = _num(r["retour"]) if "retour" in r.columns else _num(r["gain"]) + 1
    rembourse = (retour - 1).abs() < 1e-9  # non-partant : ni gagné ni perdu
    pr = proba_pari(r)
    ok = pr.notna() & ~rembourse & retour.notna()
    att = float(pr[ok].sum())
    sd = float(np.sqrt((pr[ok] * (1 - pr[ok])).sum()))
    d = _num(r["derive"]) if "derive" in r.columns else pd.Series(dtype=float)
    ev = _num(r["ev"]) if "ev" in r.columns else pd.Series(np.nan, index=r.index)
    evf = (ev * d).dropna()
    return {
        "gagnes": int((retour[ok] > 1).sum()), "attendus": round(att, 2), "attendus_sd": round(sd, 2), "n_proba": int(ok.sum()),
        "derive": round(float(d.median()), 4) if d.notna().any() else None, "n_derive": int(d.notna().sum()),
        "ev_vue": round(float(ev[d.notna()].mean()), 4) if len(evf) else None,
        "ev_finale": round(float(evf.mean()), 4) if len(evf) else None,
        "part_ev_ok": round(float((evf >= 1).mean()), 4) if len(evf) else None,
    }
