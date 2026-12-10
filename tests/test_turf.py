from datetime import date
from itertools import permutations

import numpy as np
import pandas as pd
import pytest

from turf import normalize as nz
from turf import probas
from turf.backtest import regler
from turf.dataset import preparer
from turf.features import parse_musique
from turf.model import LogitBinaire, LogitConditionnel
from turf.store import Store

D = date(2026, 12, 7)


# ---------------------------------------------------------------- musique
def test_parse_musique_trot_et_annees():
    pos, annee = parse_musique("9a1a1aDa7a5aDa(25)4aDa")
    assert pos == [9, 1, 1, 12, 7, 5, 12, 4, 12]
    assert annee == 7


def test_parse_musique_zero_et_vide():
    assert parse_musique("0p1p")[0] == [11, 1]
    assert parse_musique(None) == ([], 0)


# ---------------------------------------------------------------- normalisation
PROG = {
    "programme": {
        "reunions": [
            {
                "pays": {"code": "FRA"},
                "hippodrome": {"code": "VIN", "libelleCourt": "VINCENNES"},
                "nature": "DIURNE",
                "audience": "NATIONAL",
                "parisEvenement": [{"codePari": "E_QUINTE_PLUS", "course": {"numReunion": 1, "numOrdre": 1}}],
                "courses": [
                    {
                        "numReunion": 1,
                        "numOrdre": 1,
                        "heureDepart": 1796648220000,
                        "timezoneOffset": 3600000,
                        "discipline": "ATTELE",
                        "statut": "ARRIVEE_DEFINITIVE_COMPLETE",
                        "ordreArrivee": [[2], [1], [3]],
                        "paris": [{"codePari": "E_SIMPLE_GAGNANT"}, {"codePari": "E_SIMPLE_PLACE"}],
                        "nombreDeclaresPartants": 4,
                    }
                ],
            }
        ]
    }
}

PART = {
    "participants": [
        {"numPmu": n, "nom": f"C{n}", "idCheval": f"C{n}", "statut": "PARTANT" if n != 4 else "NON_PARTANT",
         "musique": "1a2a", "dernierRapportDirect": {"rapport": cote}, "dernierRapportReference": {"rapport": cote},
         "ordreArrivee": arr}
        for n, cote, arr in [(1, 2.0, 2), (2, 3.0, 1), (3, 6.0, 3), (4, None, None)]
    ]
}
COMBI = {
    "combinaisons": [
        {"pariType": "E_SIMPLE_GAGNANT", "totalEnjeu": 100000, "updateTime": 1,
         "listeCombinaisons": [{"combinaison": [1], "totalEnjeu": 50000}, {"combinaison": [2], "totalEnjeu": 30000}]},
        {"pariType": "E_SIMPLE_PLACE", "totalEnjeu": 60000, "updateTime": 1,
         "listeCombinaisons": [{"combinaison": [1], "totalEnjeu": 30000}, {"combinaison": [2], "totalEnjeu": 20000},
                               {"combinaison": [3], "totalEnjeu": 10000}]},
    ]
}
RAPPORTS = [
    {"typePari": "E_SIMPLE_GAGNANT", "rembourse": False, "miseBase": 100,
     "rapports": [{"combinaison": "2", "dividendePourUnEuro": 290}]},
    {"typePari": "E_SIMPLE_PLACE", "rembourse": False, "miseBase": 100,
     "rapports": [{"combinaison": "2", "dividendePourUnEuro": 130}, {"combinaison": "1", "dividendePourUnEuro": 110}]},
]


def test_courses_du_programme():
    rows = nz.courses_du_programme(PROG, D)
    assert len(rows) == 1
    r = rows[0]
    assert r["course_id"] == "2026-12-07_R1C1"
    assert r["arrivee"] == "2-1-3"
    assert r["quinte"] and r["offre_sg"] and r["offre_sp"]
    assert r["depart"].startswith("2026-12-07T")


def test_partants_dividendes_et_pools():
    rows, resume = nz.partants(PART, D, 1, 1, COMBI, RAPPORTS)
    by = {r["num"]: r for r in rows}
    assert by[2]["div_g"] == pytest.approx(2.9)
    assert by[1]["div_g"] == 0.0
    assert by[1]["div_p"] == pytest.approx(1.1)
    assert by[3]["div_p"] == 0.0
    assert np.isnan(by[4]["div_g"])  # non-partant : remboursé, hors analyse
    assert by[1]["mise_g"] == 500.0 and np.isnan(by[3]["mise_g"])
    assert resume["pool_g"] == 1000.0 and resume["nb_partants"] == 3 and resume["nb_places_payees"] == 2


def test_preparer_complete_les_mises():
    rows, resume = nz.partants(PART, D, 1, 1, COMBI, RAPPORTS)
    crow = nz.courses_du_programme(PROG, D)[0]
    crow.update(resume)
    df = preparer(pd.DataFrame([crow]), pd.DataFrame(rows))
    assert len(df) == 3
    assert df["mise_g_c"].sum() == pytest.approx(1000.0)  # reliquat attribué au n°3
    assert df["p_mkt"].sum() == pytest.approx(1.0)
    assert df.loc[df["num"] == 2, "gagnant"].item() == 1
    assert (df["k_places"] == 2).all()  # 3 partants sur 4 déclarés : le PMU paie 2 places (cf. nb_places_payees)


# ---------------------------------------------------------------- probabilités
def test_harville_exact_et_sommes():
    p = np.array([0.4, 0.25, 0.15, 0.1, 0.06, 0.04])
    for k in (2, 3):
        assert probas.proba_place(p, k).sum() == pytest.approx(k)
    brut = np.zeros(len(p))
    for c in permutations(range(len(p)), 3):
        pr = p[c[0]] * p[c[1]] / (1 - p[c[0]]) * p[c[2]] / (1 - p[c[0]] - p[c[1]])
        for i in c:
            brut[i] += pr
    assert np.allclose(brut, probas.proba_place(p, 3, 1.0, 1.0))


def test_esperance_place_baisse_avec_notre_mise():
    p = np.array([0.35, 0.25, 0.15, 0.1, 0.08, 0.04, 0.02, 0.01])
    s = np.array([500, 900, 700, 400, 300, 200, 100, 80.0])
    ev0, pp = probas.esperance_place(p, s, s.sum(), 3)
    ev50, _ = probas.esperance_place(p, s, s.sum(), 3, mise=50)
    assert (ev50 <= ev0 + 1e-12).all()
    assert pp.sum() == pytest.approx(3)
    assert ev0[0] > 1.0  # favori sous-joué au placé


def test_ajuster_alpha_retrouve_le_biais():
    rng = np.random.default_rng(0)
    rows = []
    for r in range(3000):
        p = rng.dirichlet(np.ones(10))
        true = p**1.3 / (p**1.3).sum()
        w = rng.choice(10, p=true)
        for i in range(10):
            rows.append((r, p[i], int(i == w)))
    df = pd.DataFrame(rows, columns=["course_id", "p", "g"])
    a = probas.ajuster_alpha(df["p"], df["g"], df["course_id"])
    assert a == pytest.approx(1.3, abs=0.08)


# ---------------------------------------------------------------- modèles
def test_logit_conditionnel_retrouve_beta():
    rng = np.random.default_rng(1)
    rows = []
    for r in range(4000):
        x1, x2 = rng.normal(size=8), rng.normal(size=8)
        u = 1.0 * x1 - 0.5 * x2
        p = np.exp(u) / np.exp(u).sum()
        w = rng.choice(8, p=p)
        for i in range(8):
            rows.append((f"c{r}", x1[i], x2[i], int(i == w)))
    df = pd.DataFrame(rows, columns=["course_id", "x1", "x2", "gagnant"])
    m = LogitConditionnel(["x1", "x2"], l2=0.1).fit(df)
    c = m.coefficients()
    assert c["x1"] == pytest.approx(1.0, abs=0.1)
    assert c["x2"] == pytest.approx(-0.5, abs=0.1)
    p = m.predict(df)
    assert p.groupby(df["course_id"]).sum().round(6).eq(1).all()


def test_logit_binaire():
    rng = np.random.default_rng(2)
    x = rng.normal(size=20000)
    y = (rng.random(20000) < 1 / (1 + np.exp(-(0.5 + 2 * x)))).astype(int)
    m = LogitBinaire(["x"], l2=0.01).fit(pd.DataFrame({"x": x, "place": y}))
    c = m.coefficients()
    assert c["constante"] == pytest.approx(0.5, abs=0.1)
    assert c["x"] == pytest.approx(2.0, abs=0.15)


# ---------------------------------------------------------------- règlement
def test_regler_impact_de_la_mise():
    df = pd.DataFrame(
        {"div_g": [5.0, 0.0], "mise_g_c": [200.0, 100.0], "pool_g": [1000.0, 1000.0]}
    )
    assert regler(df, "G").tolist() == [5.0, 0.0]
    adj = regler(df, "G", mise=50)
    assert 0 < adj.iloc[0] < 5.0 and adj.iloc[1] == 0


# ---------------------------------------------------------------- stockage
def test_store_aller_retour_deterministe(tmp_path):
    s = Store(tmp_path)
    df = pd.DataFrame({"a": [1, 2], "b": ["x", "y"]})
    p1 = s.write("courses", D, df).read_bytes()
    p2 = s.write("courses", D, df).read_bytes()
    assert p1 == p2
    assert s.read("courses", D).equals(df)
    s.append("courses", D, df)
    assert len(s.read("courses", D)) == 4
    assert s.days("courses") == [D]


def test_sources_externes():
    from turf import couples, sportinglife as sl, zeturf

    js = {"referenceDateTime": "x", "1": {"odds": {"reference": 5.2, "SG": 4.8, "SPMin": 1.6, "SPMax": 2.1}},
          "2": {"odds": {"reference": 0, "SG": None}}}
    z = zeturf.lignes(js, "2026-04-20_R3C8")
    assert [r["num"] for r in z] == [1, 2] and z[0]["zt_sg"] == 4.8 and z[1]["zt_sg"] is None

    combi = {"combinaisons": [{"pariType": "E_COUPLE_GAGNANT", "totalEnjeu": 244120,
                               "listeCombinaisons": [{"combinaison": [16, 4], "totalEnjeu": 35420}]}]}
    rapports = [{"typePari": "E_COUPLE_GAGNANT", "rapports": [{"combinaison": "4-16", "dividendePourUnEuro": 1770}]}]
    c = couples.lignes(combi, rapports, "x")
    assert c == [{"course_id": "x", "pari": "CG", "combi": "4-16", "mise": 354.2, "total": 2441.2, "div": 17.7}]

    assert sl.cote_decimale("7/4") == 2.75 and sl.cote_decimale("Evs") == 2.0 and sl.cote_decimale("11/10F") == 2.1
    assert sl.norm("Kempton Park (AW)") == "KEMPTONPARK"
    import pandas as pd

    pmu = pd.DataFrame({"course_id": ["a"], "hippodrome": ["SANDOWN PARK"], "depart": ["2026-12-05T15:20+01:00"]})
    cands = [{"cle": "SANDOWN", "ts": pd.Timestamp("2026-12-05T14:20Z").timestamp(), "race_id": 1, "slug": "sandown"}]
    assert sl.apparier(pmu, cands)[0][1]["race_id"] == 1


def test_regler_couples():
    import pandas as pd
    from turf.live import _regler_couples

    sig = pd.DataFrame({"course_id": ["c"] * 3, "pari": ["CG", "CG", "CP"], "nom": ["4-16", "4-12", "12-16"],
                        "mise_ref": [5.0] * 3})
    courses = pd.DataFrame({"course_id": ["c"], "arrivee": ["16-4-12"]})
    cpl = pd.DataFrame({"course_id": ["c", "c"], "pari": ["CG", "CP"], "combi": ["4-16", "12-16"],
                        "mise": [100.0, 50.0], "total": [1000.0, 800.0], "div": [7.9, 4.5]})
    r = _regler_couples(sig, courses, cpl)
    assert abs(r[0] - 7.9 * 100 / 105 * 1005 / 1000) < 1e-9 and r[1] == 0.0
    assert abs(r[2] - (1 + (3 * 50 * 3.5 - (1 - 0.776) * 5) / (3 * 55))) < 1e-9  # règle PMU du couplé placé
    # ex æquo, gagnant hors top 12 (mise 0 → déduite), non-partant remboursé, perdant non publié
    sig = pd.DataFrame({"course_id": ["d"] * 4, "pari": ["CG", "CG", "CG", "CP"], "nom": ["4-7", "3-9", "5-9", "4-9"],
                        "mise_ref": [5.0] * 4})
    courses = pd.DataFrame({"course_id": ["d"], "arrivee": ["4=7-12-3"]})
    cpl = pd.DataFrame({"course_id": ["d"], "pari": ["CG"], "combi": ["4-7"], "mise": [0.0], "total": [1000.0], "div": [20.0]})
    r = _regler_couples(sig, courses, cpl, {("d", 5)})
    s_impl = 0.79 * 1000 / 20.0
    assert abs(r[0] - 20.0 * s_impl / (s_impl + 5) * 1005 / 1000) < 1e-9
    assert r[1] == 0.0 and r[2] == 1.0 and r[3] == 0.0
    r15 = _regler_couples(sig, courses, cpl, {("d", 5)}, mise_test=15.0)  # palier de mise testé
    assert abs(r15[0] - 20.0 * s_impl / (s_impl + 15) * 1015 / 1000) < 1e-9 and r15[0] < r[0] and r15[2] == 1.0


def test_prix_live_ignore_la_prevision():
    from turf.sportinglife import prix_live

    r = {"betting": {"current_odds": "8/1", "historical_odds": ["11/4", "3/1", "10/3"]}}
    assert prix_live(r) == (1 + 10 / 3, "hippodrome")
    r = {"betting": {"current_odds": "16/1", "historical_odds": []}, "bookmakerOdds": [{"decimalOdds": 7.5}]}
    assert prix_live(r) == (7.5, "bookmaker")
    assert prix_live({"betting": {"current_odds": "5/4"}}) == (2.25, "prevision")


def test_esperances_matrice():
    import pandas as pd
    from turf import couples

    pred = pd.DataFrame({"course_id": ["c"] * 4, "num": [1, 2, 3, 4], "p_mod": [0.25] * 4})
    m = pd.DataFrame({"course_id": ["c"] * 3, "combi": ["1-2", "1-3", "3-4"], "rapport": [20.0, 5.0, 999.0],
                      "tendance": [None] * 3, "grosse_prise": [False] * 3, "total": [1000.0] * 3})
    ev = couples.esperances_matrice(pred, m, mise=0.0, trj=0.8,
                                    exclure=pd.DataFrame({"course_id": ["c"], "combi": ["1-3"]}))
    assert list(ev["combi"]) == ["1-2"]  # 1-3 publiée, 3-4 plafonnée à 999
    assert abs(ev["rapport_estime"].iloc[0] - 20.0) < 1e-9 and abs(ev["ev"].iloc[0] - 20.0 / 6) < 1e-9
    # une gagnante hors top 12 (mise 0, ajoutée pour le règlement) n'est pas une combinaison publiée
    ex = pd.DataFrame({"course_id": ["c", "c"], "combi": ["1-3", "1-2"], "mise": [50.0, 0.0]})
    assert list(couples.esperances_matrice(pred, m, mise=0.0, trj=0.8, exclure=ex)["combi"]) == ["1-2"]


def test_veiller_programme_vide_ne_termine_pas(tmp_path):
    from turf import live
    from turf.store import Store

    class Client:
        def programme(self, d):
            return None  # réponse 204/404 passagère de l'API

    res = live.veiller(Client(), Store(tmp_path), duree_min=0.005, pause_s=0.05)
    assert res["termine"] is False and res["releves"] == 0


def test_site(tmp_path):
    import json
    import re
    from datetime import date

    import pandas as pd
    from turf import site
    from turf.store import Store

    st = Store(tmp_path / "d")
    st.write("paper", date(2026, 12, 9), pd.DataFrame({
        "ts": [1, 2, 3], "date": ["2026-12-09"] * 3, "strategie": ["couple_CP_1.30", "couple_CP_1.30", "favori_P"],
        "releve": ["T-2", "T-2", "T-4"], "course_id": ["2026-12-09_R1C1"] * 3, "pari": ["CP", "CP", "P"],
        "num": [-1, -1, 4], "nom": ["1-2", "3-4", "</script>X"], "cote_vue": [9.0, 7.0, 2.0], "ev": [1.4, 1.3, None],
        "mise_ref": [5.0] * 3, "gain": [3.0, -1.0, None], "regle": [True, True, False],
    }))
    f = site.generer(st, tmp_path / "s")
    html = f.read_text(encoding="utf-8")
    d = json.loads(re.search(r'id="donnees" type="application/json">(.*?)</script>', html, re.S).group(1))
    cp = next(s for s in d["strategies"] if s["nom"] == "couple_CP_1.30")
    assert cp["regles"] == 2 and cp["gain_eur"] == 10.0 and cp["roi"] == 1.0
    assert d["courbes"]["couple_CP_1.30@T-2"] == [["2026-12-09", 10.0]]
    assert "</script>X" not in html  # nom de cheval échappé dans le JSON
    assert d["veille"] is None
    from turf.live import ecrire_etat
    ecrire_etat(st, {"ts": 1, "termine": False, "prochaine": 2})
    assert site.donnees_page(st)["veille"]["prochaine"] == 2


def test_mises_variantes():
    import numpy as np
    import pandas as pd
    from turf import mises

    assert mises.mise_avantage("sp_P_1.05", [1.05, 1.19, 1.38, 2.5]).tolist() == [2.0, 5.0, 10.0, 15.0]
    r = pd.DataFrame({"ev": [1.30, 1.60], "retour": [0.0, 3.0],
                      "retour_2": [0.0, 3.1], "retour_5": [0.0, 3.0], "retour_10": [0.0, 2.8], "retour_15": [0.0, 2.6]})
    assert np.allclose(mises.retour_a(r, [5.0, 12.5]), [0.0, 2.7])
    v = {x["cle"]: x for x in mises.variantes(r, "couple_CG_1.30")}
    assert v["fixe"]["regles"] == 2 and v["fixe"]["gain_eur"] == 5.0  # −5 + 5 × (3 − 1)
    m = mises.mise_avantage("couple_CG_1.30", [1.30, 1.60])
    assert abs(v["avantage"]["gain_eur"] - (-m[0] + m[1] * (np.interp(m[1], mises.PALIERS, [3.1, 3.0, 2.8, 2.6]) - 1))) < 0.01
    assert v["stricte"]["regles"] == 1 and v["stricte"]["seuil"] == 1.40 and v["stricte"]["roi"] == 2.0
    # signaux réglés avant les paliers : retour à la mise de référence
    assert np.allclose(mises.retour_a(r[["ev", "retour"]], 10.0), [0.0, 3.0])


def test_a_regler(tmp_path):
    from datetime import date

    import pandas as pd

    from turf.live import a_regler
    from turf.store import Store

    s, d = Store(tmp_path), date(2026, 12, 9)
    assert not a_regler(s, d)  # aucun signal
    s.write("paper", d, pd.DataFrame({"strategie": ["x"] * 3, "ev": [1.4] * 3}))
    assert a_regler(s, d)  # jamais réglé
    s.write("paper", d, pd.DataFrame({"strategie": ["x"] * 10, "regle": [True] * 9 + [False]}))
    assert not a_regler(s, d)  # 90 % réglés : un pari indécidable ne relance pas la collecte
    s.write("paper", d, pd.DataFrame({"strategie": ["x"] * 10, "regle": [True] * 5 + [False] * 5}))
    assert a_regler(s, d)


def test_matrice_paires_en_double():
    import pandas as pd

    from turf.live import dedoublonner
    from turf.masses import lignes_matrice

    js = {"totalEnjeu": 100000, "rapportsParticipant": [
        {"numerosParticipant": [3, 12], "rapportDirect": 55.2}, {"numerosParticipant": [12, 3], "rapportDirect": 55.2},
        {"numerosParticipant": [1, 2], "rapportDirect": 9.0}]}
    assert [r["combi"] for r in lignes_matrice(js, "c")] == ["3-12", "1-2"]
    p = pd.DataFrame({"strategie": ["m"] * 3, "releve": ["T-1"] * 3, "course_id": ["c"] * 3, "num": [-1] * 3,
                      "nom": ["3-12", "3-12", "1-2"]})
    assert len(dedoublonner(p)) == 2


def test_diagnostic(tmp_path):
    from datetime import date

    import numpy as np
    import pandas as pd

    from turf import diagnostic
    from turf.live import _proba_pari
    from turf.store import Store

    s, d = Store(tmp_path), date(2026, 12, 9)
    s.write("partants", d, pd.DataFrame({"course_id": ["c"], "num": [3], "mise_p": [200.0]}))
    s.write("courses", d, pd.DataFrame({"course_id": ["c"], "pool_p": [1000.0]}))
    s.write("cotes_couples", d, pd.DataFrame({"course_id": ["c"], "pari": ["CG"], "combi": ["1-2"], "mise": [10.0],
                                              "total": [200.0], "releve": ["T-2"], "ts": [1]}))
    s.write("couples", d, pd.DataFrame({"course_id": ["c"], "pari": ["CG"], "combi": ["1-2"], "mise": [20.0],
                                        "total": [300.0], "div": [0.0]}))
    s.write("cotes_cg", d, pd.DataFrame({"course_id": ["c"], "combi": ["4-9"], "rapport": [50.0], "total": [200.0], "releve": ["T-2"]}))
    s.write("matrice_cg", d, pd.DataFrame({"course_id": ["c"], "combi": ["4-9"], "rapport": [40.0], "total": [300.0]}))
    p = pd.DataFrame({
        "date": ["2026-12-09"] * 4, "course_id": ["c"] * 4, "releve": ["T-2"] * 4, "strategie": ["g", "p", "cg", "m"],
        "pari": ["G", "P", "CG", "CG"], "num": [1, 3, -1, -1], "nom": ["A", "B", "1-2", "4-9"],
        "cote_vue": [10.0, 4.0, 20.0, 50.0], "cote_finale": [8.0, 3.0, np.nan, np.nan],
        "mise_p_vue": [np.nan, 100.0, np.nan, np.nan], "pool_p_vue": [np.nan, 800.0, np.nan, np.nan],
        "ev": [1.5, 1.2, 1.6, 1.4], "p_mod": [np.nan, np.nan, 0.08, 0.028], "retour": [9.0, 0.0, 0.0, 1.0]})
    r = diagnostic.derive(p, s)
    assert np.allclose(r, [0.8, (1000 / 200) / (800 / 100), (300 / 20) / (200 / 10), 0.8])
    b = diagnostic.bilan(p.assign(derive=r))
    # p_pari : G → ev / cote (0,15), P inconnu, couplés → p_mod ; le 4-9 remboursé est exclu
    assert b["n_proba"] == 2 and b["gagnes"] == 1 and abs(b["attendus"] - 0.23) < 1e-9
    assert b["n_derive"] == 4 and abs(b["ev_finale"] - np.mean(p["ev"] * r)) < 1e-4
    row = pd.Series({"p_sp": 0.21, "pp_sp": 0.55, "p_mkt": 0.1})
    assert _proba_pari(row, "ev_g_sp") == 0.21 and _proba_pari(row, "ev_p_sp") == 0.55
    assert _proba_pari(row, "ev_g_brut") == 0.1 and np.isnan(_proba_pari(row, None))
