"""Ligne de commande : python -m turf <commande>."""

from __future__ import annotations

import argparse
import json
import logging
import sys
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from .pmu import PmuClient
from .store import Store


def _date(s: str) -> date:
    if s in ("hier", "yesterday"):
        from .live import aujourdhui

        return aujourdhui() - timedelta(days=1)
    if s in ("aujourdhui", "today"):
        from .live import aujourdhui

        return aujourdhui()
    return date.fromisoformat(s)


def cmd_collecte(a) -> None:
    from .collect import collect_day
    from .live import a_regler, regler_paper

    store = Store(a.data)
    # Horaires GitHub retardés de plusieurs heures : une journée peut avoir été sautée, on la rattrape.
    for k in range(a.rattraper, 0, -1):
        j = a.date - timedelta(days=k)
        if a_regler(store, j):
            print(json.dumps(collect_day(PmuClient(), store, j), ensure_ascii=False))
            p = regler_paper(store, j)
            if p is not None:
                print(f"Rattrapage {j} : {int(p['regle'].sum())}/{len(p)} signaux réglés")
    res = collect_day(PmuClient(), store, a.date)
    print(json.dumps(res, ensure_ascii=False))
    p = regler_paper(store, a.date)
    if p is not None:
        print(f"Paper trading réglé : {int(p['regle'].sum())}/{len(p)} signaux")


def cmd_a_regler(a) -> None:
    from .live import a_regler

    r = a_regler(Store(a.data), a.date)
    print(f"{a.date} : {'à régler' if r else 'rien à régler'}")
    sys.exit(0 if r else 1)


def cmd_rattrapage(a) -> None:
    from .collect import backfill

    res = backfill(PmuClient(), Store(a.data), a.debut, a.fin, force=a.force, budget_s=a.budget_min * 60 if a.budget_min else None)
    print(f"{len(res)} journées collectées")


def cmd_veille(a) -> None:
    from .live import veiller

    res = veiller(PmuClient(), Store(a.data), a.duree_min, mise=a.mise)
    print(json.dumps(res, ensure_ascii=False))
    if res["termine"]:
        sys.exit(3)  # plus de course aujourd'hui : la boucle du workflow s'arrête


SOURCES = ("zeturf", "sl", "couples", "masses")


def _externe(source: str, store: Store, debut: date, fin: date, budget_s: float | None) -> int:
    if source == "zeturf":
        from .zeturf import ZeturfClient, rattrapage

        return rattrapage(ZeturfClient(), store, debut, fin, budget_s=budget_s)
    if source == "sl":
        from .sportinglife import SportingLife, rattrapage

        return rattrapage(SportingLife(), store, debut, fin, budget_s=budget_s)
    if source == "masses":
        from .masses import rattrapage

        return rattrapage(PmuClient(), store, debut, fin, budget_s=budget_s)
    from .couples import rattrapage

    return rattrapage(PmuClient(), store, debut, fin, budget_s=budget_s)


def cmd_externes(a) -> None:
    """Sources de comparaison : cotes ZEturf, SP britanniques (Sporting Life), couplés PMU, masses points de vente + matrice couplé."""
    store = Store(a.data)
    budget = a.budget_min * 60 if a.budget_min else None
    for source in a.sources.split(","):
        try:
            n = _externe(source, store, a.debut or a.fin, a.fin, budget)
            print(f"{source} : {n} journées")
        except Exception as exc:  # une source externe en panne ne bloque pas les autres
            print(f"{source} : échec ({exc})", file=sys.stderr)


def cmd_manquants(a) -> None:
    store = Store(a.data)
    d, n = a.debut, 0
    while d <= a.fin:
        for table in a.tables.split(","):
            if table == "partants":
                n += not store.exists("partants", d)
            else:  # sources externes : seulement les journées PMU déjà collectées
                n += store.exists("courses", d) and not store.exists(table, d)
        d += timedelta(days=1)
    print(n)


def cmd_scan(a) -> None:
    from . import normalize as nz
    from .live import aujourdhui, contexte, now_ms, releve_course, signaux_course

    store = Store(a.data)
    client = PmuClient()
    d = aujourdhui()
    ctx = contexte(store, mise=a.mise)
    t = now_ms()
    courses = [
        c
        for c in nz.courses_du_programme(client.programme(d) or {}, d)
        if c.get("offre_sg") and c.get("depart_ts") and 0 < c["depart_ts"] - t <= a.minutes * 60000
    ]
    if not courses:
        print(f"Aucune course dans les {a.minutes} prochaines minutes.")
        return
    pd.set_option("display.width", 200)
    for c in courses:
        _, prep = releve_course(client, d, c)
        sig = signaux_course(prep, ctx, a.mise)
        mins = (c["depart_ts"] - now_ms()) / 60000
        print(f"\n{c['course_id']} {c['hippodrome']} {c['discipline']} — départ dans {mins:.0f} min")
        if sig.empty:
            print("  aucun signal")
        else:
            print(sig[["strategie", "pari", "num", "nom", "cote_vue", "p_mkt", "p_mod", "ev"]].to_string(index=False))


def cmd_backtest(a) -> None:
    from .backtest import bilan, executer, walk_forward
    from .dataset import charger
    from .report import rapport_backtest

    store = Store(a.data)
    df = charger(store, a.debut, a.fin)
    if df.empty:
        sys.exit("Aucune donnée : lancer d'abord `collecte` ou `rattrapage`.")
    if a.discipline:
        df = df[df["discipline"].isin(a.discipline.split(","))]
    if a.france:
        df = df[df["pays"].eq("FRA")]
    wf = walk_forward(df, warmup=a.warmup, mise=a.mise, l2=a.l2)
    sl = store.read_range("sl", a.debut, a.fin)
    if not sl.empty:  # courses étrangères : comparaison au SP britannique
        from .dataset import estimer_trj
        from .sportinglife import ajouter_sp

        wf.predictions = ajouter_sp(wf.predictions, sl, *estimer_trj(df), mise=a.mise)
    bets = executer(wf.predictions, mise=a.mise)
    cpl = store.read_range("couples", a.debut, a.fin)
    if not cpl.empty:  # couplés : probabilités de paire du modèle contre les 12 combinaisons publiées
        from . import couples

        ev = couples.esperances_glissantes(wf.predictions, cpl, "p_mod", mise=a.mise)
        bets = pd.concat([bets, couples.paris(ev, wf.predictions)], ignore_index=True)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 30)
    print(bilan(bets).drop(columns=["ev_moyenne"]).to_string(index=False))
    if a.sortie:
        Path(a.sortie).parent.mkdir(parents=True, exist_ok=True)
        Path(a.sortie).write_text(rapport_backtest(wf, bets, a.mise), encoding="utf-8")
        bets.to_csv(Path(a.sortie).with_suffix(".paris.csv.gz"), index=False)
        print(f"Rapport : {a.sortie}")


def cmd_bilan(a) -> None:
    from .live import bilan_paper
    from .report import rapport_paper

    store = Store(a.data)
    b = bilan_paper(store)
    txt = rapport_paper(b, store.read_range("paper"))
    out = Path(a.sortie) if a.sortie else store.root / "BILAN_PAPER.md"
    out.write_text(txt, encoding="utf-8")
    print(txt)


def cmd_site(a) -> None:
    from .site import generer

    print(generer(Store(a.data), a.sortie))


def cmd_regler(a) -> None:
    from .live import regler_paper

    p = regler_paper(Store(a.data), a.date)
    print("rien à régler" if p is None else f"{int(p['regle'].sum())}/{len(p)} signaux réglés")


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="turf", description="Collecte PMU et tests de stratégies hippiques.")
    ap.add_argument("--data", default=None, help="Dossier des données (défaut : $TURF_DATA_DIR ou ./data)")
    ap.add_argument("-v", "--verbose", action="store_true")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("collecte", help="Collecte complète d'une journée (défaut : hier) puis règle le paper trading")
    p.add_argument("--date", type=_date, default=_date("hier"))
    p.add_argument("--rattraper", type=int, default=5, help="Jours précédents à régler s'ils ne l'ont pas été")
    p.set_defaults(func=cmd_collecte)

    p = sub.add_parser("a-regler", help="Code 0 si la journée a des signaux non réglés (sinon 1)")
    p.add_argument("--date", type=_date, default=_date("hier"))
    p.set_defaults(func=cmd_a_regler)

    p = sub.add_parser("rattrapage", help="Collecte historique sur une période")
    p.add_argument("--debut", type=_date, required=True)
    p.add_argument("--fin", type=_date, default=_date("hier"))
    p.add_argument("--force", action="store_true", help="Recollecter les jours déjà présents")
    p.add_argument("--budget-min", type=float, default=None, help="Arrêt propre après N minutes")
    p.set_defaults(func=cmd_rattrapage)

    p = sub.add_parser("externes", help="Collecte ZEturf / Sporting Life / couplés pour des journées déjà collectées")
    p.add_argument("--sources", default=",".join(SOURCES), help="zeturf,sl,couples,masses")
    p.add_argument("--debut", type=_date, default=None, help="Défaut : = --fin")
    p.add_argument("--fin", type=_date, default=_date("hier"))
    p.add_argument("--budget-min", type=float, default=None)
    p.set_defaults(func=cmd_externes)

    p = sub.add_parser("manquants", help="Nombre de journées non collectées sur une période")
    p.add_argument("--tables", default="partants", help="ex. partants,zeturf,sl,couples")
    p.add_argument("--debut", type=_date, required=True)
    p.add_argument("--fin", type=_date, default=_date("hier"))
    p.set_defaults(func=cmd_manquants)

    p = sub.add_parser("veille", help="Relevés pré-course et signaux en direct (paper trading)")
    p.add_argument("--duree-min", type=float, default=330)
    p.add_argument("--mise", type=float, default=5.0, help="Mise de référence (€) pour l'impact sur le pool")
    p.set_defaults(func=cmd_veille)

    p = sub.add_parser("scan", help="Signaux immédiats pour les courses des prochaines minutes")
    p.add_argument("--minutes", type=float, default=30)
    p.add_argument("--mise", type=float, default=5.0)
    p.set_defaults(func=cmd_scan)

    p = sub.add_parser("backtest", help="Backtest walk-forward de toutes les stratégies")
    p.add_argument("--debut", type=_date, default=None)
    p.add_argument("--fin", type=_date, default=None)
    p.add_argument("--warmup", type=int, default=3, help="Mois d'apprentissage avant le premier mois testé")
    p.add_argument("--mise", type=float, default=0.0, help="Mise simulée (€) pour l'impact sur le pool")
    p.add_argument("--l2", type=float, default=20.0, help="Pénalité L2 des modèles")
    p.add_argument("--discipline", default=None, help="ex. ATTELE,MONTE,PLAT,HAIES,STEEPLECHASE,CROSS")
    p.add_argument("--france", action="store_true", help="Courses courues en France uniquement")
    p.add_argument("--sortie", default=None, help="Fichier Markdown du rapport")
    p.set_defaults(func=cmd_backtest)

    p = sub.add_parser("bilan", help="Bilan du paper trading")
    p.add_argument("--sortie", default=None)
    p.set_defaults(func=cmd_bilan)

    p = sub.add_parser("site", help="Page de suivi du paper trading (HTML statique)")
    p.add_argument("--sortie", default="_site")
    p.set_defaults(func=cmd_site)

    p = sub.add_parser("regler", help="Règle les signaux paper d'une date (après collecte)")
    p.add_argument("--date", type=_date, default=_date("hier"))
    p.set_defaults(func=cmd_regler)

    a = ap.parse_args(argv)
    logging.basicConfig(level=logging.DEBUG if a.verbose else logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    a.func(a)


if __name__ == "__main__":
    main()
