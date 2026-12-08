# Résultats (décembre 2026)

Données : 372 jours PMU (1er déc. 2025 → 7 déc. 2026), ≈ 20 900 courses, 239 000 partants ; couplés sur 190 jours ; ZEturf sur un an (17 400 courses appariées) ; SP britanniques pour 1 575 courses étrangères.
Backtest walk-forward : 10 mois testés (mars → décembre 2026), modèles réappris chaque mois sur le passé seul.
Règlement aux rapports réels, impact d'une mise de 5 € inclus. Rapport complet : [BACKTEST_2026-12.md](BACKTEST_2026-12.md).

## Ce qui gagne en backtest

| Stratégie (mise 5 €) | Pari | Paris | Paris/jour | ROI | z | Mois positifs | 1re / 2e moitié |
|---|---|---|---|---|---|---|---|
| `couple_CG_1.30` | couplé gagnant | 5 681 | 30 | **+21 %** | 3,2 | 6/7 | +24 % / +19 % |
| `couple_CP_1.30` | couplé placé | 7 307 | 38 | **+9 %** | 3,0 | 7/7 | +8 % / +11 % |
| `sp_P_1.05` ⚠️ | placé (étranger) | 2 882 | 22 | **+14 %** | 2,8 | 8/10 | +17 % / +12 % |
| `sp_G_1.10` ⚠️ | gagnant (étranger) | 2 144 | 16 | **+32 %** | 2,7 | 8/10 | +48 % / +16 % |
| `placemod_P_trot` | placé (trot) | 3 719 | 13 | **+4,9 %** | 2,9 | 9/10 | +4,4 % / +5,3 % |
| `placemod_P_fav` | placé | 6 365 | 23 | +2,3 % | 1,7 | 7/10 | +1,7 % / +2,9 % |
| `favori_P` (témoin) | placé | 14 987 | 53 | -7,0 % | -10,9 | 0/10 | |

⚠️ = « optimiste » : le backtest compare des cotes **finales** des deux côtés ; en réel la décision se prend à T-4 avec la cote britannique du moment.

### 1. Couplés : le pool couplé est moins juste que le pool gagnant

Pour les 12 combinaisons les plus jouées, le PMU publie la mise : le rapport est donc connu au prélèvement près (TRJ mesuré : 0,79 couplé gagnant, 0,86 couplé placé). On le compare à la probabilité de la paire tirée du modèle gagnant (Harville escompté, bien calibrée : prédit 2,3 % → observé 2,6 %, prédit 14,5 % → observé 14,6 %).
Les combinaisons retenues gagnent **7,2 %** du temps (couplé gagnant) alors que leur rapport moyen (16,9) n'en exige que 5,9 %. Les gains viennent de rapports élevés : résultats très dispersés (93 % de paris perdants), il faut du volume.

### 2. Courses étrangères : la cote britannique bat le pool PMU

Sur les courses britanniques, américaines, irlandaises et émiraties offertes au PMU, le SP (marché des bookmakers / pool américain, publié par Sporting Life) est bien plus précis que le pool PMU (vraisemblance -1,741 contre -1,786 par course). Les pools PMU y sont petits (≈ 8 000 € en gagnant) et joués par des parieurs peu informés : quand la cote PMU dépasse le juste prix du SP, le pari est rentable, au Royaume-Uni comme aux États-Unis.
Seul doute : la dérive entre T-4 et le départ, des deux côtés. La veille relève maintenant la cote britannique en direct à T-4 : le paper trading tranchera.

### 3. Placé au trot

Le modèle de place (pool gagnant + pool placé + régularité) ne gagne qu'au trot (attelé, monté) : le pool placé y sous-estime certains favoris réguliers. Au galop, rien.

## Ce qui ne marche pas (testé)

| Piste | Résultat |
|---|---|
| Simple gagnant sur le modèle de forme | ≈ 0 % : la foule du gagnant est déjà très efficace. |
| Cote du matin, « steam » (argent tardif) | -16 %, -9 %. |
| Dr Z naïf (placé sans l'information du pool placé) | -4 %. |
| ZEturf (second pari mutuel) | Améliore un peu les probabilités (consensus PMU + ZEturf), mais aucun pari rentable ; jouer sur ZEturf quand il paie plus : -8 à -13 %. |
| LightGBM au lieu de la régression logistique | Même précision (-0,4840 contre -0,4841), mêmes résultats. |
| Vitesse (réductions kilométriques passées) | Aucun apport. |
| Cheval qui écrase le pool placé (« bridge-jumper ») | Le jouer placé : -8 % (z = -9). |
| Kelly | Inapplicable : l'impact sur les petits pools mange l'avantage. Mise plate 5–10 €. |
| Betfair | Bloqué depuis la France et les États-Unis. |

Effet de la mise : `placemod_P_trot` +4,9 % à 5 €, +4,5 % à 10 €, +3,9 % à 20 €.

## Prudence

- Une centaine de variantes ont été testées : à z ≈ 3, un faux positif reste possible. Les cinq stratégies retenues ont chacune une explication économique et tiennent sur les deux moitiés de la période.
- Le backtest décide sur les pools **finaux**. En réel, à T-4, l'argent tardif peut effacer une partie de l'avantage. **Le paper trading de la veille est le juge de paix** (`BILAN_PAPER.md`, section dérive).
- Couplés : seulement 6 mois d'historique et forte dispersion (quelques gros rapports font le résultat).

## Prochaines étapes

1. Lancer « Rattrapage historique » (2023-01-01) : il collecte aussi ZEturf, Sporting Life et les couplés. Relancer le backtest sur 3 ans.
2. Laisser tourner la veille 4 à 6 semaines : signaux couplés, SP et trot à T-4, réglés chaque matin.
3. Si le paper trading confirme : petites mises réelles sur la meilleure stratégie, puis élargissement.
