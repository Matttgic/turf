# Premiers résultats (décembre 2026)

Données : 372 jours PMU (1er déc. 2025 → 7 déc. 2026), ≈ 20 900 courses (19 400 avec rapports), 239 000 partants déclarés.
Backtest walk-forward : 10 mois testés (mars → décembre 2026), modèles réappris chaque mois sur le passé seul.
Règlement aux rapports réels, impact d'une mise de 5 € inclus. Rapport complet : [BACKTEST_2026-12.md](BACKTEST_2026-12.md).

## Ce que disent les données

1. **Prélèvement mesuré** : TRJ ≈ 0,875 en gagnant, ≈ 0,90 en placé (pools internet).
2. **Biais favori-outsider très fort** : miser sur tous les chevaux à plus de 50/1 perd 46 % (gagnant). Miser sur tout le monde perd 22 % en gagnant, 18 % en placé, bien plus que le prélèvement.
3. **La foule du gagnant est déjà très efficace** : le modèle de forme n'améliore la vraisemblance que de façon infime (-1,859 contre -1,862 pour le marché). Pas assez pour battre 12,5 % de prélèvement en simple gagnant.
4. **La cote du matin est bien moins informative que la cote finale** (-2,01 contre -1,86) : beaucoup d'information arrive tard. Jouer tôt est pénalisant ; c'est aussi le principal risque du backtest (voir plus bas).
5. **Le pool placé contient une information propre** : un cheval relativement peu joué au placé se place réellement moins souvent (fautes au trot notamment). Le « Dr Z » naïf, qui ignore cela, perd ≈ 4 %.
6. **Là où ça passe : le placé sur les chevaux à petite cote**, quand le pool placé les sous-joue :

| Stratégie (mise 5 €) | Paris | Paris/jour | ROI | z | Mois positifs | 1re / 2e moitié |
|---|---|---|---|---|---|---|
| `placemod_P_fav` | 6 365 | 22,6 | **+2,3 %** | 1,73 | 7/10 | +1,7 % / +2,9 % |
| `drz_P_fav` | 7 012 | 24,9 | **+1,9 %** | 1,73 | 6/10 | +0,4 % / +3,5 % |
| `placemod_P_1.20` | 2 856 | 10,2 | +5,3 % | 1,19 | 6/10 | +7,9 % / +2,6 % |
| `favori_P` (témoin) | 14 987 | 53,1 | -7,0 % | -10,9 | 0/10 | |
| `modele_G_1.05` | 3 069 | 10,9 | +0,4 % | 0,06 | 6/10 | -12,7 % / +13,4 % |

Effet de la mise (stratégies « fav ») : ROI ≈ +2,2 % sans impact, +2 % à 5 €, **+0,8 % à 20 €**. Les pools sont petits : la mise doit rester faible.

## Ce qu'il faut en retenir

- Aucune stratégie n'est encore **statistiquement établie** (z < 2) ; 18 stratégies testées = risque de faux positif.
- Un résultat sur 4 mois (+12 % pour le modèle gagnant) a disparu sur 10 mois : il faut du volume.
- Le backtest décide sur les pools **finaux**. En réel, la décision est prise à T-4 min : l'argent tardif peut effacer un avantage de 2 %. **Le paper trading de la veille est le juge de paix.**
- Ordre de grandeur honnête : ~23 paris/jour × 5 € × 2 % ≈ 2 €/jour, si l'avantage tient en réel.

## Prochaines étapes

1. Rattraper 2023-2025 (workflow « Rattrapage historique ») et relancer le backtest : plus de mois testés, z plus fiable.
2. Laisser tourner la veille (paper trading, alertes `placemod_P_fav,drz_P_fav`) au moins 4 à 6 semaines et comparer à ce backtest.
3. Si l'avantage tient : mesurer la dérive T-4 → départ et ajuster les seuils ; sinon, explorer les pistes de [STRATEGIES.md](STRATEGIES.md) (ZEturf, couplés).
