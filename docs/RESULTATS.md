# Résultats (décembre 2026)

Données : 372 jours PMU (1er déc. 2025 → 7 déc. 2026), ≈ 20 900 courses, 239 000 partants ; couplés sur 190 jours ; ZEturf sur un an ; SP britanniques pour 1 575 courses étrangères.
Backtest walk-forward : 10 mois testés (mars → décembre 2026), modèles réappris chaque mois sur le passé seul.
Hors échantillon : 2024-01 → 2025-11 (31 000 courses, 344 000 partants, couplés et SP inclus), stratégies et seuils gelés sur 2026. 3e période pour les couplés : déc. 2025 → mai 2026 (9 260 courses ; couplés jamais vus).
Règlement aux rapports réels (recoupés avec l'API sur 90 paris tirés au hasard : aucun écart), impact d'une mise de 5 € inclus. Nombre de places payées d'après les partants déclarés (accord 99,7 % avec les rapports). Rapport complet : [BACKTEST_2026-12.md](BACKTEST_2026-12.md).

## En bref

- **Hors échantillon, les couplés et la cote britannique tiennent.** Test sur 2024-2025, 20 mois jamais vus, stratégies et seuils gelés : couplé gagnant +15 % (z 3,7), couplé placé +10 % (z 3,2), `sp_P` +11 % (z 2,4), `sp_G` +21 % (z 1,9).
- **3e période (déc. 2025 → mai 2026)** : le couplé placé confirme (+15 %, z 2,7, 6 mois positifs sur 6). Le couplé gagnant faiblit (+5 %, z 0,7). La matrice hors top 12 tombe à 0 %.
- **Le placé au trot échoue** : +0,6 %. C'était du surajustement.
- **La grande inconnue est l'argent tardif.** Tous ces chiffres décident sur les pools **finaux**. Or, sur les premiers relevés réels (8 déc. 2026, 5 courses), seulement **23 % du pool gagnant final est joué à T-4**, et 41 % à T-1. À T-30, les couplés perdent 16 %.
- **Prochaine étape.** La veille enregistre désormais les signaux à T-4, T-2 et T-1 : quelques semaines de paper trading diront si l'avantage survit à une décision prise une à deux minutes avant le départ.

| Stratégie (mise 5 €) | 2026, pools finaux [IC 95 %] | Hors échantillon (gelée) : 2024-25 ; déc. 2025 → mai 2026 | Verdict |
|---|---|---|---|
| `couple_CG_1.30` (couplé gagnant) | +21 % [+9 ; +34], z 3,2 | **+15 %**, z 3,7, 16/20 mois ; déc.→mai +5 % | Faiblit ; dépend de T-1 |
| `couple_CP_1.30` (couplé placé) | +17 %, z 3,6 | **+10 %**, z 3,2, 15/20 mois ; déc.→mai **+15 %**, 6/6 | Le plus régulier ; dépend de T-1 |
| `matrice_CG_1.30` (CG hors top 12) | +20 %, z 3,6, 9/10 mois | **+15 %**, z 3,1, 15/20 mois ; 2024 +31 %, 2025 +4 %, déc.→mai 0 % | **S'éteint** ; paper seulement |
| `sp_P_1.05` (placé, étranger) | +15 % [+5 ; +25], z 2,8 | **+11 %**, z 2,4, 14/20 mois | Tient |
| `sp_G_1.10` (gagnant, étranger) | +32 % [+11 ; +55], z 2,7 | **+21 %**, z 1,9, 12/20 mois | Plausible, très dispersé |
| `placemod_P_trot` (placé, trot) | +4,7 % [+1,3 ; +8,1], z 2,7 | +0,6 %, z 0,5 | **Échoue** : surajusté |
| `placemod_P_fav` (placé, cote ≤ 6) | +3,8 %, z 2,5 | +1,3 %, z 1,4 | Faible |
| `drz_P_fav` (Dr Z, favoris) | +2,1 %, z 1,9 | +2,7 %, z 2,7, 17/20 mois | Faible mais stable |

### Pourquoi « fragile »

- **Tests multiples.** Plus de 100 variantes ont été essayées. Un z de 3 isolé n'est pas concluant : corrigé du nombre d'essais, aucune stratégie ne passe seule. En revanche, trois familles indépendantes positives rejettent l'hypothèse « tout est du bruit ».
- **Gros gains rares.** Sans le 1 % de paris les plus gagnants, quatre stratégies sur cinq deviennent négatives. Il faut plus de 1 000 paris pour juger.
- **Choix faits après coup.** Le segment trot (en pratique : l'attelé), les seuils (1,30 est le meilleur z pour CG) et les pays ont été choisis en voyant les résultats.
- **Le temps.** La 2e moitié est moins bonne que la 1re pour `sp_G`, en 2026 (+48 % puis +15 %) comme en 2024-25 (+31 % puis +12 %). Les couplés baissent aussi au fil de 2025 (matrice : +31 % en 2024, +4 % en 2025).
- **Le TRJ des couplés a changé** : 0,763 en 2024-25, 0,794 en 2026. Il est mesuré sur les 90 derniers jours.

### Vérifié et sain

- Règlement exact.
- Pas de fuite d'information dans les variables de carrière, la musique ou l'historique : toutes sont antérieures à la course.
- Le TRJ des couplés estimé hors échantillon donne les mêmes résultats.
- La corrélation entre paris d'une même journée ne gonfle pas les z.

## Ce qui gagne en backtest (pools finaux)

| Stratégie | Pari | Paris | Paris/jour | ROI | z | Mois positifs | 1re / 2e moitié |
|---|---|---|---|---|---|---|---|
| `couple_CG_1.30` | couplé gagnant | 5 895 | 31 | +21 % | 3,2 | 6/7 | +20 % / +22 % |
| `couple_CP_1.30` | couplé placé | 3 392 | 18 | +17 % | 3,6 | 6/7 | +11 % / +22 % |
| `sp_G_1.10` | gagnant (étranger) | 2 150 | 16 | +32 % | 2,7 | 8/10 | +48 % / +15 % |
| `sp_P_1.05` | placé (étranger) | 2 781 | 21 | +15 % | 2,8 | 8/10 | +17 % / +12 % |
| `placemod_P_trot` | placé (trot) | 3 523 | 13 | +4,7 % | 2,7 | 9/10 | +4,3 % / +5,1 % |
| `placemod_P_fav` | placé (cote ≤ 6) | 4 738 | 17 | +3,8 % | 2,5 | 8/10 | +4,6 % / +3,1 % |
| `favori_P` (témoin) | placé | 14 999 | 53 | -7,0 % | -10,9 | 0/10 | |

### Couplés

Pour les 12 combinaisons les plus jouées, le PMU publie la mise, donc le rapport. On le compare à la probabilité de la paire tirée du modèle gagnant (Harville escompté, bien calibré).

- **Couplé gagnant.** Le profit vient surtout des combinaisons classées 9 à 12 dans le top 12 final : +38 %, contre +7 % pour les rangs 1 à 4. C'est justement le classement le moins sûr à T-4. La matrice complète (ci-dessous) lève ce biais : les paires hors top 12 gagnent aussi.
- **Couplé placé.** Le PMU paie 1 + (TRJ × pool − S) / (3 × mise sur la combinaison), où S est la mise totale sur les 3 combinaisons gagnantes. Le rapport dépend donc du 3e cheval ; il est désormais moyenné sur ce 3e cheval. L'ancienne formule, qui partageait le pool en trois parts égales, surestimait l'espérance : 1,53 annoncée pour 1,09 réalisée.

### Matrice complète du couplé gagnant

Le PMU publie aussi les rapports probables de **toutes** les paires (depuis 2024). Le rapport probable final colle au dividende réel : écart médian -0,8 %. Sur 282 jours de 2026, la même règle (EV ≥ 1,30, rapport ≤ 100, mise de 5 € incluse) appliquée aux paires **hors** top 12 donne +20 % (19 560 paris, z 3,6, 9 mois positifs sur 10). Même la probabilité du seul marché gagnant (`p_cal`, sans modèle de forme) fait +13 % (z 2,2). Conclusion : le pool couplé est réellement moins efficace que le pool gagnant ; le gain ne s'explique pas par la sélection des 12 combinaisons publiées.

**Hors échantillon 2024-2025** (règle gelée, TRJ de la période 0,763) : +15,5 % sur 26 070 paris, z 3,1, 15 mois positifs sur 20 ; bootstrap par jour IC 95 % [+5 % ; +27 %]. Mais l'avantage fond : +31 % en 2024, +4 % en 2025 (par trimestre : +23, +33, +36, -4, +6, +8, +5 %). La baisse est significative (z ≈ 2,6). Le couplé du top 12 baisse aussi, moins fort (+23 % au 2e semestre 2024, +9 % au 2e semestre 2025). Tout le gain vient des paires à EV entre 1,5 et 3 (+35 %) ; entre 1,30 et 1,5, c'est +1,6 %. Le seuil de 1,30 a été choisi sur 2026 : ne pas le changer après coup, mais le noter.

**Correction (déc. 2026).** La matrice du PMU liste environ 1 paire sur 4 dans les deux ordres (3-12 et 12-3) : ces paris étaient comptés deux fois. Sans doublons, 2024-2025 donne +15,3 % sur 20 160 paris, au lieu de +15,5 % sur 26 070. Le rendement ne change pas, mais les z-scores ci-dessus sont un peu surestimés. Doublons supprimés à la collecte, dans le calcul et dans le paper trading.

### 3e période hors échantillon : déc. 2025 → mai 2026

Couplés collectés après coup, règles gelées, TRJ de la période (CG 0,765, CP 0,759), mise 5 €.

| Stratégie | Paris | ROI | IC 95 % (jours) | Mois positifs |
|---|---|---|---|---|
| `couple_CP_1.30` | 2 502 | **+14,5 %**, z 2,7 | [+4 ; +26] | 6/6 |
| `couple_CG_1.30` | 4 227 | +4,8 %, z 0,7 | [-7 ; +17] | 4/6 |
| `matrice_CG_1.30` | 9 755 | +0,3 %, z 0,0 | — | 3/6 |

Pour la matrice, les 3 mois vraiment nouveaux (déc. → fév.) sont négatifs (-14, -34, -11 %) ; mars → mai, inclus dans la période qui a servi à la concevoir, sont positifs (+15 à +18 %). Suite de la matrice : +31 % (2024), +4 % (2025), 0 % ici. L'avantage du couplé gagnant suit la même pente, moins forte : +23 % (2e semestre 2024), +9 % (2e semestre 2025), +5 % ici. Le couplé placé, lui, tient sur les trois périodes.

Les stratégies SP, `placemod` et `drz` ont été conçues sur mars → déc. 2026 : seuls déc. → fév. sont neufs pour elles. Sur ces 3 mois, `sp_P_1.05` fait +23 à +29 % par mois.

### Courses étrangères : la cote britannique bat le pool PMU

Le SP (marché des bookmakers sur l'hippodrome) prévoit mieux que le pool PMU, qui est petit (≈ 8 000 € en gagnant) : 299 gagnants observés, 299 prévus par le SP, 207 prévus par le PMU.

Quand la cote PMU dépasse le juste prix du SP, le pari est rentable. En remplaçant le SP final par la **cote d'ouverture** sur l'hippodrome (connue tôt), sur les 832 courses où cette ouverture est complète :

- gagnant : **+17 %** (z 1,5) ;
- placé : **+8 %** (z 1,5).

Le chiffre de +30 % publié avant correction était gonflé : il remplaçait les ouvertures manquantes par le SP final.

Le pool PMU de ces courses se forme surtout dans les dernières minutes. La veille décide donc à **T-2** pour les courses étrangères, avec la cote britannique du moment.

### Placé au trot

Le modèle de place (pool gagnant + pool placé + régularité) ne gagne qu'à l'attelé, avec +5 %. Au monté, en plat et en obstacle, il ne gagne rien. Le seuil choisi sur mars-juillet tient sur août-décembre (+5,6 %). **Mais hors échantillon (2024-25), il ne fait plus que +0,6 % : segment choisi après coup, abandonné.**

### Règles strictes et mises variables

Testé sur déc. 2025 → mai 2026, hors échantillon, avec l'effet de notre propre mise sur le rapport. Résultats sur les mêmes paris (`src/turf/mises.py`).

**Notre mise fait baisser le rapport.** ROI selon la mise par pari :

| Stratégie | 2 € | 5 € | 10 € | 15 € | 30 € |
|---|---|---|---|---|---|
| Couplé gagnant | +8 % | +5 % | +1 % | -3 % | -11 % |
| Couplé placé | +17 % | +15 % | +11 % | +9 % | +1 % |
| Gagnant étranger (SP) | +48 % | +46 % | +43 % | +40 % | +32 % |
| Placé étranger (SP) | +22 % | +20 % | +17 % | +14 % | +7 % |

**Règle plus stricte (seuil d'espérance relevé), 5 € :** moins de paris, ROI plus haut, sauf pour le couplé placé. Même tendance en 2024-25.

| Stratégie | Seuil actuel | Seuil strict |
|---|---|---|
| Placé étranger | EV ≥ 1,05 : +20 %, 18 paris/j | EV ≥ 1,25 : +28 %, 7 paris/j |
| Gagnant étranger | EV ≥ 1,10 : +46 %, 15 paris/j | EV ≥ 1,25 : +66 %, 7 paris/j |
| Couplé gagnant | EV ≥ 1,30 : +5 %, 23 paris/j | EV ≥ 1,40 : +14 %, 14 paris/j |
| Couplé placé | EV ≥ 1,30 : +15 %, 14 paris/j | EV ≥ 1,50 : +16 %, 4 paris/j |

**Mise selon l'avantage** (5 € pour l'avantage habituel, de 2 à 15 €) : placé étranger +20 % → +24 %, gagnant étranger +46 % → +58 %, couplé gagnant +5 % → +6 %, couplé placé +15 % → +13 %. Kelly ¼ plafonné fait de même, avec des pertes passagères plus fortes. Utile pour les courses étrangères seulement.

Le paper trading règle chaque signal à 2, 5, 10 et 15 € et suit ces variantes sur la page de suivi.

## Mouvements de cotes (« drops »)

Au PMU, on est payé à la cote **finale** : suivre une baisse, c'est jouer la cote déjà baissée.

| Cote PMU, T-30 → départ | ROI gagnant | ROI placé |
|---|---|---|
| doublée ou plus (cheval délaissé) | -36 % | -29 % |
| stable | -13 à -19 % | -12 à -15 % |
| baisse de plus de 50 % | -9 % | -7 % |

Pour les courses étrangères, le mouvement chez les bookmakers anglais compte aussi :

- **dérive ×1,5 ou plus** : -49 % au PMU. Ne jamais jouer au PMU un cheval qui dérive en Angleterre.
- **au-delà du SP**, le mouvement anglais n'ajoute presque rien. Le filtre utile reste « cote PMU > juste prix britannique ».

## Argent tardif : premières mesures réelles

Relevés de la veille du 8 décembre 2026 : 5 à 6 courses françaises seulement, chiffres très provisoires.

| Relevé | Part du pool gagnant final déjà jouée | Part du mouvement de cote déjà connue |
|---|---|---|
| T-30 | 9 % | — |
| T-10 | 17 % | 0,16 |
| T-4 | 23 % | 0,33 |
| T-2 | 33 % | 0,49 |
| T-1 | 41 % | 0,58 |

**Effet mesuré sur nos paris (9 décembre 2026, une seule journée, décision à T-2)** : rapport au départ comparé au rapport vu, et espérance recalculée au départ (même probabilité, rapport final ; `src/turf/diagnostic.py`, affiché sur la page).

| Stratégie | Rapport au départ | Espérance vue → au départ |
|---|---|---|
| Couplé placé | -25 % | 1,56 → 1,21 |
| Couplé gagnant | -17 % | 1,68 → 1,41 |
| Couplé, paires rares | -14 % | 1,73 → 1,29 |
| Gagnant à l'étranger | -33 % | 1,55 → 0,98 |
| Placé à l'étranger | -34 % | 1,56 → 0,96 |

À confirmer sur plusieurs semaines. Si cela se confirme : les couplés gardent un avantage au départ, mais pas les courses étrangères, dont le pool PMU se forme dans la dernière minute.

D'après l'audit, l'avantage des couplés n'est plus que de +5 % (CG) et +1 % (CP) quand la moitié du mouvement est connue. Décider à T-4 est donc probablement trop tôt. Les signaux sont enregistrés à T-4, T-2 et T-1, et le bilan du paper les sépare (`stratégie @relevé`).

## Ce qui ne marche pas (testé)

| Piste | Résultat |
|---|---|
| Simple gagnant sur le modèle de forme | ≈ 0 % : le pool gagnant est efficace. |
| Cote T-30, suivre les baisses (`steam_G`) | -16 %, -9 %. |
| Dr Z naïf (placé sans l'information du pool placé) | -4 %. |
| ZEturf (second pari mutuel) | Aucun pari rentable ; jouer sur ZEturf quand il paie plus : -8 à -13 %. |
| LightGBM au lieu de la régression logistique | Même précision, mêmes résultats. |
| Vitesse (réductions kilométriques) | Aucun apport. |
| Cheval qui écrase le pool placé | -8 % (z -9). |
| Kelly plein | Inapplicable : l'impact sur les petits pools mange l'avantage. Kelly ¼ plafonné à 15 € : voir « Règles strictes et mises variables ». |
| Betfair | Bloqué depuis la France et les États-Unis ; pas de marché à cote fixe sur les courses françaises. |
| Placé au trot (`placemod_P_trot`) | +4,7 % en 2026, +0,6 % hors échantillon : surajusté. |
| Couplés étrangers évalués avec le SP (`sp_CG`) | Rien de significatif. |
| Pools des points de vente (OFFLINE) comme référence | Gagnant ≈ 0 %, placé -11 %. |

L'avantage fond avec la mise. Pour `placemod_P_trot` : +4,9 % à 5 €, +3,9 % à 20 €. Pour les couplés et `sp_*`, l'avantage s'effondre vers 50 à 100 €.

## Plan d'exécution (si le paper trading confirme)

- **Volume.** 20 à 25 paris par jour au maximum, à la main. Priorité : couplés placés en France, puis SP Royaume-Uni et Irlande, puis couplés gagnants. Ne pas automatiser les clics : c'est probablement contraire aux conditions d'utilisation du PMU.
- **Mises.** 2 à 5 € sur les couplés (au-delà de ≈ 12 €, notre mise annule l'avantage du couplé gagnant) ; selon l'avantage, de 2 à 15 €, sur les courses étrangères si le paper trading le confirme. Bankroll de référence 1 500 €.
- **Arrêt.** Arrêter si le ROI est inférieur à -10 % après 1 000 paris.
- **Gain réaliste.** Quelques centaines d'euros par an à ces mises, avec une forte variance.

## Prochaines étapes

1. **Veille quotidienne.** Lancer chaque jour le workflow « Veille des courses » : signaux à T-4, T-2 et T-1, réglés chaque matin. Après environ 4 semaines, garder le relevé le plus tardif qui reste rentable.
2. **Surveiller la pente du couplé gagnant.** Il est passé de +23 % à +5 % en 18 mois hors échantillon. Si le paper trading le confirme proche de 0, le retirer des alertes.
3. **Dérive des cotes.** Si l'avantage fond à T-1, modéliser la dérive T-1 → départ à partir des relevés et de la tendance publiée par le PMU.
