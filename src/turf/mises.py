"""Variantes testées en paper trading sur les mêmes signaux : mise selon l'avantage et règle plus stricte.

Chaque signal est réglé à plusieurs mises (`PALIERS`), impact de sa propre mise sur le rapport inclus :
une variante n'est qu'un autre choix de mise (ou un sous-ensemble des signaux), sans nouveau relevé.

Hors échantillon (déc. 2025 → mai 2026, impact inclus) :
- règle stricte : sp_P +20 % → +28 % (EV ≥ 1,25), sp_G +46 % → +66 %, couple_CG +5 % → +14 % (EV ≥ 1,40) ;
  le couplé placé n'y gagne rien ;
- mise selon l'avantage (2 à 15 €) : sp_P +20 % → +24 %, sp_G +46 % → +58 % ; neutre sur les couplés ;
- au-delà de ≈ 12 € par pari, notre propre mise fait passer le couplé gagnant en perte.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

MISE = 5.0
PALIERS = (2.0, 5.0, 10.0, 15.0)
MISE_MIN, MISE_MAX = 2.0, 15.0
# avantage médian (EV − 1) des paris de chaque stratégie, hors échantillon 2024-2026
AVANTAGE_REF = {"couple_CG_1.30": 0.44, "couple_CP_1.30": 0.42, "matrice_CG_1.30": 0.44,
                "sp_G_1.10": 0.25, "sp_P_1.05": 0.19}
STRICTES = {"couple_CG_1.30": 1.40, "sp_G_1.10": 1.25, "sp_P_1.05": 1.25, "couple_CP_1.30": 1.50}


def colonne(m: float) -> str:
    return f"retour_{m:g}"


def mise_avantage(strategie: str, ev) -> np.ndarray:
    """5 € pour un avantage médian, proportionnellement plus ou moins, au demi-euro, bornée à 2-15 €."""
    ref = AVANTAGE_REF.get(strategie, 0.3)
    ev = pd.to_numeric(pd.Series(ev), errors="coerce").fillna(1.0).to_numpy(dtype=float)
    return np.clip(np.round(2 * MISE * (ev - 1.0) / ref) / 2, MISE_MIN, MISE_MAX)  # au demi-euro


def retour_a(df: pd.DataFrame, mises) -> np.ndarray:
    """Retour pour 1 € à la mise donnée (interpolé entre les paliers réglés ; à défaut, retour à la mise de référence)."""
    mises = np.broadcast_to(np.asarray(mises, dtype=float), (len(df),))
    base = pd.to_numeric(df["retour"] if "retour" in df.columns else df["gain"] + 1.0, errors="coerce").to_numpy(dtype=float)
    cols = [colonne(m) for m in PALIERS]
    if not all(c in df.columns for c in cols):
        return base
    R = df[cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
    out = base.copy()
    for i in range(len(df)):
        r = R[i]
        if np.isfinite(r).all():
            out[i] = np.interp(mises[i], PALIERS, r)
    return out


def variantes(r: pd.DataFrame, strategie: str) -> list[dict]:
    """Bilan des variantes sur les signaux réglés `r` d'une stratégie (un relevé)."""
    out = []
    ev = pd.to_numeric(r["ev"], errors="coerce") if "ev" in r.columns else pd.Series(np.nan, index=r.index)
    choix = [("fixe", r, np.full(len(r), MISE)), ("avantage", r, mise_avantage(strategie, ev))]
    if strategie in STRICTES:
        sel = ev >= STRICTES[strategie]
        choix.append(("stricte", r[sel.to_numpy()], np.full(int(sel.sum()), MISE)))
    for cle, g, mise in choix:
        n = len(g)
        if n:
            gain = mise * (retour_a(g, mise) - 1.0)
            ok = np.isfinite(gain)
            gain, mise_ok = gain[ok], mise[ok]
        else:
            gain = mise_ok = np.array([])
        m = float(mise_ok.sum())
        out.append({"cle": cle, "regles": int(len(gain)), "mises": round(m, 2), "gain_eur": round(float(gain.sum()), 2),
                    "roi": round(float(gain.sum() / m), 4) if m > 0 else None,
                    "seuil": STRICTES.get(strategie) if cle == "stricte" else None})
    return out
