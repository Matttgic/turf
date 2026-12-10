# turf — paris hippiques PMU (simple gagnant / simple placé)

Collecte les courses PMU, estime les probabilités de chaque cheval, teste des stratégies sur l'historique, puis les suit en conditions réelles (paper trading + alertes Telegram).

> 18+ · Jouer comporte des risques : endettement, dépendance. Joueurs Info Service : 09 74 75 13 13.

## Ce qui change par rapport aux paris sportifs

| | Bookmaker (cote fixe) | PMU (pari mutuel) |
|---|---|---|
| Qui paie | le bookmaker | les autres parieurs (pool commun) |
| Limitation des gagnants | oui | **non** |
| Cote obtenue | celle affichée au moment du pari | **la cote finale**, inconnue au moment de jouer |
| Marge | ~3–8 % | prélèvement mesuré ≈ **12,5 % en gagnant**, ≈ **10 % en placé** (pools internet) |
| Effet de sa propre mise | aucun | **fait baisser sa propre cote** (pool gagnant médian ≈ 12 700 € par course) |

Conséquences :
- Pour gagner, il faut battre **le prélèvement**, pas seulement le marché.
- Pas de bookmaker « sharp » accessible pour les courses françaises (Betfair est bloqué en France et aux États-Unis). Références utilisées :
  - **le pool lui-même au départ** (l'argent informé arrive en dernier) et la **comparaison pool gagnant / pool placé / couplés** ;
  - **ZEturf**, second pari mutuel (masse séparée) sur les mêmes courses ;
  - **la cote britannique (SP)**, via Sporting Life, pour les courses étrangères offertes au PMU (Royaume-Uni, Irlande, États-Unis, Émirats).
- Les mises doivent rester petites devant le pool ; le backtest et le live simulent cet impact.

## Ce que fait le dépôt

1. **Collecte** (API publique PMU, pools pmu.fr) : programme, partants (driver/jockey, entraîneur, musique, gains, ferrure…), cote de référence (≈ T-30) et cote finale, **mises par cheval des pools gagnant et placé**, **12 combinaisons les plus jouées des couplés**, rapports définitifs. Historique disponible depuis au moins 2019. Sources de comparaison : cotes ZEturf, SP britanniques (`python -m turf externes`).
2. **Probabilités** : marché (part du pool gagnant), marché calibré (biais favori-outsider), Harville escompté pour les places, modèle de forme façon Benter (logit conditionnel), modèle de place combinant les deux pools.
3. **Backtest walk-forward** : chaque mois est prédit avec des paramètres appris uniquement sur les mois précédents ; règlement aux rapports réels, avec impact de la mise.
4. **Live** : relevés à T-30, T-10, T-4, T-2, T-1 min ; signaux enregistrés à T-4, T-2 et T-1 (simples, couplés, matrice du couplé, cote britannique en direct pour les courses étrangères), alerte à T-2, paper trading, règlement le lendemain, alertes Telegram.

Détails des stratégies : [docs/STRATEGIES.md](docs/STRATEGIES.md). Format des données : [docs/DONNEES.md](docs/DONNEES.md). Premiers résultats : [docs/RESULTATS.md](docs/RESULTATS.md).

## Mise en route (GitHub)

1. Fusionner sur `main`.
2. Actions → **Rattrapage historique** → `debut = 2023-01-01`. Il se relance seul jusqu'à la fin (quelques heures) et publie sur la branche `donnees`.
3. Automatique ensuite :
   - **Collecte quotidienne** : lancée par la veille vers 6 h (heure de Paris), horaire 7 h 17 en secours ; résultats de la veille, règlement du paper trading (et des 5 jours précédents restés sans règlement), `BILAN_PAPER.md`.
   - **Veille des courses** (en continu, relance chaque nuit) : relevés et signaux.
   - **Page de suivi** : https://matttgic.github.io/turf/ — paper trading par stratégie et par moment de décision, argent tardif, derniers signaux. Reconstruite après chaque tranche de veille et chaque collecte. Une fois : Settings → Pages → Source « GitHub Actions ».
   - **Backtest** (lundi) : `donnees/rapports/BACKTEST.md`.
4. Alertes Telegram (facultatif) : secrets `TELEGRAM_BOT_TOKEN` et `TELEGRAM_CHAT_ID`. Variable `TURF_ALERTES` = stratégies à notifier (défaut : `couple_CG_1.30,couple_CP_1.30,sp_P_1.05`, les stratégies confirmées hors échantillon ; `matrice_CG_1.30` est en paper seulement). Variable `TURF_MISE` = mise de référence en € (défaut 5).
5. Arrêt de la veille : variable de dépôt `VEILLE_AUTO=non`.

## En local

```bash
pip install -e ".[dev]"
python -m turf rattrapage --debut 2026-01-01          # historique → ./data
python -m turf backtest --mise 5 --sortie rapports/BACKTEST.md
python -m turf scan --minutes 30                       # signaux des 30 prochaines minutes
python -m turf veille --duree-min 120                  # relevés + paper trading
python -m turf collecte --date hier                    # résultats + règlement
python -m turf externes --debut 2026-01-01            # ZEturf, Sporting Life, couplés manquants
python -m turf bilan                                   # bilan du paper trading
python -m turf site --sortie _site                     # page de suivi (HTML statique)
pytest -q
```

Options utiles du backtest : `--france` (courses courues en France), `--discipline ATTELE,MONTE`, `--warmup 3`, `--debut/--fin`.

`TURF_DATA_DIR` (ou `--data`) choisit le dossier des données (`./data` par défaut, `donnees/` dans les workflows).

## Limites

- L'API PMU n'est pas documentée : un changement de format peut casser la collecte (les tests et la CI le signaleront).
- Le backtest calcule les espérances sur les pools **finaux** ; en réel on décide ~4 min avant. Seul le paper trading mesure l'écart. Ne miser de l'argent réel qu'après plusieurs mois de paper trading positif et significatif.
- Le PMU ne publie que les 12 plus grosses mises par pool ; le reste est réparti au prorata des cotes.
