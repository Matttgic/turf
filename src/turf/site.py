"""Page de suivi (GitHub Pages) : paper trading par stratégie et par relevé, argent tardif, derniers signaux.

Générée par `turf site` à partir de la branche `donnees`, publiée par le workflow « Page de suivi ».
"""

from __future__ import annotations

import json
from datetime import date
import math
import time
from pathlib import Path

import numpy as np
import pandas as pd

from . import diagnostic, mises
from .live import dedoublonner
from .couples import DESCRIPTIONS as DESCRIPTIONS_COUPLES
from .store import Store
from .strategies import PAR_NOM

# Stratégies suivies en priorité, dans l'ordre (fixe) de leurs couleurs.
# « attendu » : ROI hors échantillon sur pools finaux (docs/RESULTATS.md), avant l'effet de l'argent tardif.
RETENUES = {
    "couple_CP_1.30": {
        "titre": "Couplé placé", "attendu": "+10 à +15 %", "lo": 0.10, "hi": 0.15,
        "resume": "Deux chevaux qui finissent tous les deux dans les 3 premiers.",
        "explication": "Le modèle estime la probabilité de chaque paire de finir dans les 3 premiers et la compare "
                       "au rapport que paierait le PMU. On joue quand l'espérance (probabilité × rapport) atteint 1,30.",
        "exemple": "Paire 3-7 : probabilité 12 %, rapport attendu 11,5. Espérance 0,12 × 11,5 = 1,38 ≥ 1,30, donc on joue 5 €. "
                   "Si le 3 et le 7 finissent dans les 3 premiers, on touche 5 € × le rapport final.",
    },
    "sp_P_1.05": {
        "titre": "Placé à l'étranger", "attendu": "+11 à +20 %", "lo": 0.11, "hi": 0.20,
        "resume": "Un cheval placé quand le PMU paie mieux que les bookmakers anglais.",
        "explication": "Sur les courses étrangères (Royaume-Uni, Irlande…), la cote des bookmakers britanniques prévoit "
                       "mieux que le petit pool PMU. On en déduit le juste prix du placé et on joue quand le PMU paie au moins 5 % de plus.",
        "exemple": "Cote anglaise 4,0 : juste rapport placé ≈ 1,9. Le PMU affiche 2,2, soit une espérance de 1,16 ≥ 1,05 : on joue 5 €.",
    },
    "couple_CG_1.30": {
        "titre": "Couplé gagnant", "attendu": "+5 à +15 %, en baisse", "lo": 0.05, "hi": 0.15,
        "resume": "Deux chevaux qui finissent 1er et 2e, dans n'importe quel ordre.",
        "explication": "Même méthode que le couplé placé, mais les deux chevaux doivent prendre les deux premières places : "
                       "plus rare, mieux payé. L'avantage baisse depuis 2025.",
        "exemple": "Paire 2-9 : probabilité 4 %, rapport attendu 36. Espérance 0,04 × 36 = 1,44 : on joue 5 €. "
                   "Gagné seulement si le 2 et le 9 font 1er et 2e.",
    },
    "sp_G_1.10": {
        "titre": "Gagnant à l'étranger", "attendu": "≈ +21 %, très dispersé", "lo": 0.10, "hi": 0.30,
        "resume": "Un cheval gagnant quand le PMU paie nettement mieux que la cote anglaise.",
        "explication": "Comme le placé à l'étranger, mais sur le gagnant, avec un seuil de 10 %. "
                       "Gains rares et gros : les résultats varient beaucoup d'un mois à l'autre.",
        "exemple": "Cote anglaise 8,0 (probabilité ≈ 12 %). Le PMU affiche 10,5 : espérance 1,26 ≥ 1,10, on joue 5 €.",
    },
    "matrice_CG_1.30": {
        "titre": "Couplé, paires rares", "attendu": "≈ 0 %, en observation", "lo": -0.05, "hi": 0.05,
        "resume": "Couplé gagnant sur les paires peu jouées, hors des 12 favorites.",
        "explication": "Cherche des paires sous-cotées dans la matrice complète des rapports probables. "
                       "Rentable en 2024, nulle depuis fin 2025 : suivie pour observation seulement.",
        "exemple": "Paire 5-11 : rapport probable 64, probabilité 2,2 %. Espérance 1,41 : on joue 5 €.",
    },
}
RELEVES = ("T-4", "T-2", "T-1")
REPO = "https://github.com/Matttgic/turf"


def _description(nom: str) -> str:
    if nom in PAR_NOM:
        return PAR_NOM[nom].description
    return DESCRIPTIONS_COUPLES.get(nom, "")


def _nombre(x, nd: int = 4):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return round(x, nd) if math.isfinite(x) else None


def _texte(x):
    return None if x is None or (isinstance(x, float) and not math.isfinite(x)) else str(x)


def _tardif(store: Store, cotes: pd.DataFrame) -> list[dict]:
    """Part du pool final déjà jouée à chaque relevé (médiane sur les courses réglées)."""
    if cotes.empty or "releve" not in cotes.columns:
        return []
    jours = sorted(set(cotes["course_id"].str[:10]))
    fin = [store.read("courses", pd.Timestamp(j).date()) for j in jours]
    fin = [f for f in fin if f is not None and not f.empty]
    if not fin:
        return []
    fin = pd.concat(fin, ignore_index=True).set_index("course_id")
    c = cotes.drop_duplicates(["course_id", "releve"])[["course_id", "releve", "pool_g", "pool_p"]].copy()
    for col in ("pool_g", "pool_p"):
        final = pd.to_numeric(c["course_id"].map(fin[col]) if col in fin else np.nan, errors="coerce")
        c[f"part_{col[-1]}"] = pd.to_numeric(c[col], errors="coerce") / final.where(final > 0)
    c = c[c["part_g"].between(0, 1.5)]
    out = []
    for r, g in c.groupby("releve"):
        out.append({
            "releve": r, "courses": int(len(g)),
            "part_g": _nombre(g["part_g"].median()), "part_g_q1": _nombre(g["part_g"].quantile(0.25)),
            "part_g_q3": _nombre(g["part_g"].quantile(0.75)), "part_p": _nombre(g["part_p"].median()),
        })
    ordre = {"T-30": 0, "T-10": 1, "T-4": 2, "T-2": 3, "T-1": 4}
    return sorted(out, key=lambda x: ordre.get(x["releve"], 9))


def donnees_page(store: Store) -> dict:
    out = {
        "genere": int(time.time() * 1000), "depot": REPO,
        "retenues": [{"nom": n, **info, "description": _description(n)} for n, info in RETENUES.items()],
        "releves": list(RELEVES), "strategies": [], "courbes": {}, "tardif": [], "signaux": [],
        "jours": 0, "dernier_releve": None, "mise": None, "veille": None,
    }
    etat = store.root / "veille.json"
    if etat.exists():
        try:
            out["veille"] = json.loads(etat.read_text(encoding="utf-8"))
        except ValueError:
            pass
    cotes = store.read_range("cotes")
    if not cotes.empty and "ts" in cotes.columns:
        out["dernier_releve"] = int(pd.to_numeric(cotes["ts"], errors="coerce").max())
    out["tardif"] = _tardif(store, cotes)
    p = store.read_range("paper")
    if p.empty:
        return out
    p = p.copy()
    p["releve"] = p["releve"].fillna("T-4") if "releve" in p.columns else "T-4"
    p = dedoublonner(p)
    p["regle"] = p["regle"].fillna(False).astype(bool) if "regle" in p.columns else False
    p["gain"] = pd.to_numeric(p["gain"], errors="coerce") if "gain" in p.columns else np.nan
    p["regle"] &= p["gain"].notna()
    mise = pd.to_numeric(p["mise_ref"], errors="coerce").fillna(5.0) if "mise_ref" in p.columns else 5.0
    p["mise_eur"] = mise
    p["gain_eur"] = p["gain"] * p["mise_eur"]
    out["jours"] = int(p["date"].nunique())
    out["mise"] = _nombre(np.median(p["mise_eur"]), 2)

    ret = p["retenue"] = p["strategie"].isin(list(RETENUES))
    p["derive"] = np.nan
    if ret.any():
        try:
            p.loc[ret, "derive"] = diagnostic.derive(p[ret], store).to_numpy()
        except Exception as exc:  # un diagnostic ne doit pas empêcher la page
            print(f"Dérive non calculée : {exc}")
    for (nom, rel), g in p.groupby(["strategie", "releve"]):
        r = g[g["regle"]]
        n = len(r)
        out["strategies"].append({
            "nom": nom, "releve": rel, "retenue": nom in RETENUES, "description": _description(nom),
            "signaux": int(len(g)), "regles": int(n), "en_attente": int(len(g) - n),
            "mises": _nombre(r["mise_eur"].sum(), 2), "gain_eur": _nombre(r["gain_eur"].sum(), 2),
            "roi": _nombre(r["gain"].mean()) if n else None,
            "ic95": _nombre(1.96 * r["gain"].std(ddof=1) / math.sqrt(n)) if n > 1 else None,
            "gagnants": int((r["gain"] > 0).sum()),
            "variantes": mises.variantes(r, nom) if nom in RETENUES else [],
            "diagnostic": diagnostic.bilan(r) if nom in RETENUES and n else None,
        })

    for nom in RETENUES:
        for rel in RELEVES:
            g = p[(p["strategie"] == nom) & (p["releve"] == rel) & p["regle"]]
            if not g.empty:
                cumul = g.groupby("date")["gain_eur"].sum().sort_index().cumsum()
                out["courbes"][f"{nom}@{rel}"] = [[d, round(float(v), 2)] for d, v in cumul.items()]

    s = p[p["strategie"].isin(list(RETENUES))]
    s = s.sort_values("ts", ascending=False).head(200) if "ts" in s.columns else s.tail(200)
    hippo = {}
    try:  # hippodrome : enregistré par la veille depuis déc. 2026, sinon table courses (après la collecte)
        crs = store.read_range("courses", date.fromisoformat(str(s["date"].min()))) if len(s) else pd.DataFrame()
        if not crs.empty and "hippodrome" in crs.columns:
            hippo = crs.set_index("course_id")["hippodrome"].dropna().astype(str).to_dict()
    except (ValueError, KeyError):
        pass
    for row in s.to_dict("records"):
        ts, avant = pd.to_numeric(row.get("ts"), errors="coerce"), pd.to_numeric(row.get("minutes_avant"), errors="coerce")
        depart = round((ts + avant * 60_000) / 60_000) * 60_000 if pd.notna(ts) and pd.notna(avant) else None
        out["signaux"].append({
            "ts": _nombre(row.get("ts"), 0), "depart": _nombre(depart, 0), "date": _texte(row.get("date")), "course": _texte(row.get("course_id")),
            "hippodrome": _texte(row.get("hippodrome")) or hippo.get(row.get("course_id")),
            "strategie": row["strategie"], "releve": row["releve"], "pari": _texte(row.get("pari")),
            "num": _nombre(row.get("num"), 0), "nom": _texte(row.get("nom")),
            "cote_vue": _nombre(row.get("cote_vue"), 2), "ev": _nombre(row.get("ev"), 3),
            "cote_finale": _nombre(row.get("cote_finale"), 2), "regle": bool(row["regle"]),
            "gain_eur": _nombre(row.get("gain_eur"), 2) if row["regle"] else None,
        })
    return out


def generer(store: Store, sortie: str | Path) -> Path:
    sortie = Path(sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    data = json.dumps(donnees_page(store), ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    page = (Path(__file__).with_name("page.html")).read_text(encoding="utf-8")
    html = page.replace("__DONNEES__", data.replace("</", "<\\/"))
    f = sortie / "index.html"
    f.write_text(html, encoding="utf-8")
    (sortie / ".nojekyll").write_text("", encoding="utf-8")
    return f
