"""Couplé gagnant / couplé placé (collectés avec chaque journée ; ce module sert aussi au rattrapage) : mises des 12 combinaisons les plus jouées et rapports.

Le PMU publie, par pool, les 12 combinaisons les plus jouées avec leur mise totale.
Pour ces combinaisons (les « favoris » du couplé), le rapport est connu à l'avance
au prélèvement près : rapport ≈ TRJ × pool / mise sur la combinaison. On peut donc
comparer à la probabilité de la paire issue du pool simple gagnant (Harville).

Table `couples` : course_id, pari (CG, CP), combi (« a-b », a < b), mise (€), total (€), div (€ pour 1 €, 0 si perdante).
"""

from __future__ import annotations

import logging
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

import numpy as np
import pandas as pd

from .pmu import PmuClient
from .store import Store

log = logging.getLogger("turf.couples")

PARIS = {"E_COUPLE_GAGNANT": "CG", "E_COUPLE_PLACE": "CP"}
COLONNES = ["course_id", "pari", "combi", "mise", "total", "div"]


def _cle(nums) -> str:
    a = sorted(int(x) for x in nums)
    return f"{a[0]}-{a[1]}"


def lignes(combi: dict | None, rapports: list | None, course_id: str) -> list[dict]:
    if not combi:
        return []
    divs: dict[tuple[str, str], float] = {}
    for it in rapports or []:
        code = PARIS.get(it.get("typePari"))
        if not code:
            continue
        for r in it.get("rapports") or []:
            nums = str(r.get("combinaison", "")).split("-")
            if len(nums) == 2 and all(n.isdigit() for n in nums):
                divs[(code, _cle(nums))] = (r.get("dividendePourUnEuro") or 0) / 100.0
    out = []
    for it in combi.get("combinaisons") or []:
        code = PARIS.get(it.get("pariType"))
        if not code:
            continue
        total = (it.get("totalEnjeu") or 0) / 100.0
        for c in it.get("listeCombinaisons") or []:
            nums = c.get("combinaison") or []
            if len(nums) != 2:
                continue
            k = _cle(nums)
            out.append({"course_id": course_id, "pari": code, "combi": k, "mise": (c.get("totalEnjeu") or 0) / 100.0,
                        "total": total, "div": divs.get((code, k), 0.0)})
    return out


def collecter_jour(client: PmuClient, store: Store, d: date, workers: int = 4) -> int:
    courses = store.read("courses", d)
    if courses is None or courses.empty:
        return 0
    courses = courses[courses["resultats"].fillna(False).astype(bool)] if "resultats" in courses else courses

    def job(t):
        try:
            r, c = int(t.reunion), int(t.course)
            return lignes(client.combinaisons(d, r, c), client.rapports_definitifs(d, r, c), t.course_id)
        except Exception as exc:
            log.warning("%s : %s", t.course_id, exc)
            return []

    with ThreadPoolExecutor(max_workers=workers) as ex:
        rows = [x for res in ex.map(job, courses[["course_id", "reunion", "course"]].itertuples(index=False)) for x in res]
    store.write("couples", d, pd.DataFrame(rows, columns=COLONNES))
    return len(rows)


def rattrapage(client: PmuClient, store: Store, start: date, end: date, budget_s: float | None = None) -> int:
    t0, d, n = time.monotonic(), end, 0
    while d >= start:
        if budget_s and time.monotonic() - t0 > budget_s:
            break
        if store.exists("courses", d) and not store.exists("couples", d):
            log.info("%s : %d combinaisons", d, collecter_jour(client, store, d))
            n += 1
        d -= timedelta(days=1)
    return n


# --------------------------------------------------------------------------- valeur

TRJ_DEFAUT = {"CG": 0.79, "CP": 0.855}  # mesurés (pools internet, 2026) ; k parts égales en couplé placé
PARTS = {"CG": 1, "CP": 3}
SEUILS = {"couple_CG_1.30": ("CG", 1.30), "couple_CP_1.30": ("CP", 1.30)}
DESCRIPTIONS = {
    "couple_CG_1.30": "Couplé gagnant, 12 combinaisons publiées : P(paire) du modèle × rapport attendu ≥ 1,30.",
    "couple_CP_1.30": "Couplé placé, 12 combinaisons publiées : P(paire dans les 3) du modèle × rapport attendu ≥ 1,30.",
}


def estimer_trj(c: pd.DataFrame) -> dict[str, float]:
    """TRJ effectif = rapport × mise sur la combinaison × parts / pool, sur les combinaisons gagnantes publiées."""
    out = dict(TRJ_DEFAUT)
    w = c[(c["div"] > 0) & (c["total"] > 0)]
    for pari, k in PARTS.items():
        x = w[w["pari"] == pari]
        if len(x) >= 200:
            out[pari] = float((x["div"] * x["mise"] / x["total"] * k).median())
    return out


def esperances(pred: pd.DataFrame, c: pd.DataFrame, p_col: str = "p_mod", mise: float = 0.0,
               trj: dict[str, float] | None = None) -> pd.DataFrame:
    """EV de chaque combinaison publiée : P(paire) (Harville escompté) × rapport attendu.

    Rapport attendu = TRJ × (pool + mise) / parts / (mise sur la combinaison + mise).
    `retour` (si `div` connu) = rapport réel corrigé de l'impact de sa propre mise.
    """
    from . import probas

    trj = trj or TRJ_DEFAUT
    c = c[c["course_id"].isin(pred["course_id"].unique())]
    par_course = {cid: g for cid, g in c.groupby("course_id")}
    rows = []
    for cid, g in pred.groupby("course_id", sort=False):
        cc = par_course.get(cid)
        if cc is None or len(g) < 4:
            continue
        p = g[p_col].fillna(0).to_numpy(float)
        if p.sum() <= 0:
            continue
        idx = {int(n): i for i, n in enumerate(g["num"])}
        p2 = probas.probas_ensembles(p, 2)
        p3 = probas.probas_ensembles(p, 3).sum(axis=2) if int(g["k_places"].iloc[0]) == 3 else None
        for r in cc.itertuples(index=False):
            a, b = (int(x) for x in r.combi.split("-"))
            if a not in idx or b not in idx or r.mise <= 0:
                continue
            if r.pari == "CG":
                pr = p2[idx[a], idx[b]]
            elif p3 is not None:
                pr = p3[idx[a], idx[b]]
            else:
                continue
            k = PARTS[r.pari]
            rap = max(trj[r.pari] * (r.total + mise) / k / (r.mise + mise), 1.05)
            ret = max(r.div * r.mise / (r.mise + mise) * (r.total + mise) / r.total, 1.05) if r.div > 0 else 0.0
            rows.append({"course_id": cid, "pari": r.pari, "combi": r.combi, "proba": pr, "rapport_estime": rap,
                         "ev": pr * rap, "retour": ret})
    return pd.DataFrame(rows, columns=["course_id", "pari", "combi", "proba", "rapport_estime", "ev", "retour"])


def paris(ev: pd.DataFrame, pred: pd.DataFrame) -> pd.DataFrame:
    """Paris des stratégies couplés, au format de backtest.executer."""
    info = pred.drop_duplicates("course_id").set_index("course_id")[["date", "mois", "discipline"]]
    out = []
    for nom, (pari, seuil) in SEUILS.items():
        sel = ev[(ev["pari"] == pari) & (ev["ev"] >= seuil)].join(info, on="course_id")
        if sel.empty:
            continue
        out.append(pd.DataFrame({"strategie": nom, "pari": pari, "date": sel["date"], "mois": sel["mois"],
                                 "course_id": sel["course_id"], "num": np.nan, "nom": sel["combi"],
                                 "discipline": sel["discipline"], "cote": sel["rapport_estime"], "ev": sel["ev"],
                                 "retour": sel["retour"]}))
    if not out:
        return pd.DataFrame()
    b = pd.concat(out, ignore_index=True)
    b["gain"] = b["retour"] - 1.0
    return b
