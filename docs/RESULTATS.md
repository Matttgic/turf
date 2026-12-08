# Résultats (décembre 2026)

Données : 372 jours PMU (1er déc. 2025 → 7 déc. 2026), ≈ 20 900 courses, 239 000 partants ; couplés sur 190 jours ; ZEturf sur un an ; SP britanniques pour 1 575 courses étrangères.
Backtest walk-forward : 10 mois testés (mars → décembre 2026), modèles réappris chaque mois sur le passé seul.
Règlement aux rapports réels (recoupés avec l'API sur 90 paris tirés au hasard : aucun écart), impact d'une mise de 5 € inclus. Nombre de places payées d'après les partants déclarés (accord 99,7 % avec les rapports). Rapport complet : [BACKTEST_2026-12.md](BACKTEST_2026-12.md).

## En bref

**Aucune stratégie n'est encore prouvée.** Les cinq stratégies positives décident toutes sur les pools **finaux**. Or on joue avant le départ, et l'audit montre que l'avantage se forme dans les dernières minutes :

- si on décide à T-30 au lieu du départ, les couplés passent de +21 % à **-16 %** ;
- avec la cote PMU de T-30, `sp_G` passe de +32 % à +6 %.

Seule la veille (relevés T-30, T-10, T-4, T-2, T-1, puis règlement) dira ce qui reste à T-4. Les premiers relevés réels datent du 8 décembre 2026.

| Stratégie (mise 5 €) | Backtest, pools finaux [IC 95 % par journée] | Estimation réaliste | Verdict |
|---|---|---|---|
| `couple_CG_1.30` (couplé gagnant) | +21 % [+9 ; +34], z 3,2 | +5 à +16 % si 50 à 70 % du mouvement est connu à T-4 | Fragile |
| `couple_CP_1.30` (couplé placé) | +17 %, z 3,6 (formule PMU corrigée) | inconnue : la correction de formule est récente | Fragile |
| `sp_G_1.10` (gagnant, étranger) | +32 % [+11 ; +55], z 2,7 | +10 à +18 % | Fragile, signal le plus plausible |
| `sp_P_1.05` (placé, étranger) | +15 % [+5 ; +25], z 2,8 | ≈ +8 % | Fragile |
| `placemod_P_trot` (placé, trot) | +4,7 % [+1,4 ; +8,0], z 2,7 | +0 à +3 % | Fragile, marge mince |

### Pourquoi « fragile »

- **Tests multiples.** Plus de 100 variantes ont été essayées. Un z de 3 isolé n'est pas concluant : corrigé du nombre d'essais, aucune stratégie ne passe seule. En revanche, trois familles indépendantes positives rejettent l'hypothèse « tout est du bruit ».
- **Gros gains rares.** Sans le 1 % de paris les plus gagnants, quatre stratégies sur cinq deviennent négatives. Il faut plus de 1 000 paris pour juger.
- **Choix faits après coup.** Le segment trot (en pratique : l'attelé), les seuils (1,30 est le meilleur z pour CG) et les pays ont été choisis en voyant les résultats.
- **Le temps.** La 2e moitié est moins bonne que la 1re pour `sp_G` (+48 % puis +15 %).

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

- **Couplé gagnant.** Le profit vient surtout des combinaisons classées 9 à 12 dans le top 12 final : +38 %, contre +7 % pour les rangs 1 à 4. C'est justement le classement le moins sûr à T-4. La matrice complète du couplé (toutes les combinaisons, disponible depuis 2024) permettra de lever ce biais.
- **Couplé placé.** Le PMU paie 1 + (TRJ × pool − S) / (3 × mise sur la combinaison), où S est la mise totale sur les 3 combinaisons gagnantes. Le rapport dépend donc du 3e cheval ; il est désormais moyenné sur ce 3e cheval. L'ancienne formule, qui partageait le pool en trois parts égales, surestimait l'espérance : 1,53 annoncée pour 1,09 réalisée.

### Courses étrangères : la cote britannique bat le pool PMU

Le SP (marché des bookmakers sur l'hippodrome) prévoit mieux que le pool PMU, qui est petit (≈ 8 000 € en gagnant) : 299 gagnants observés, 299 prévus par le SP, 207 prévus par le PMU.

Quand la cote PMU dépasse le juste prix du SP, le pari est rentable. En remplaçant le SP final par la **cote d'ouverture** sur l'hippodrome (connue tôt), sur les 832 courses où cette ouverture est complète :

- gagnant : **+17 %** (z 1,5) ;
- placé : **+8 %** (z 1,5).

Le chiffre de +30 % publié avant correction était gonflé : il remplaçait les ouvertures manquantes par le SP final.

Le pool PMU de ces courses se forme surtout dans les dernières minutes. La veille décide donc à **T-2** pour les courses étrangères, avec la cote britannique du moment.

### Placé au trot

Le modèle de place (pool gagnant + pool placé + régularité) ne gagne qu'à l'attelé, avec +5 %. Au monté, en plat et en obstacle, il ne gagne rien. Le seuil choisi sur mars-juillet tient sur août-décembre (+5,6 %).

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
| Kelly | Inapplicable : l'impact sur les petits pools mange l'avantage. Mise plate. |
| Betfair | Bloqué depuis la France et les États-Unis ; pas de marché à cote fixe sur les courses françaises. |

L'avantage fond avec la mise. Pour `placemod_P_trot` : +4,9 % à 5 €, +3,9 % à 20 €. Pour les couplés et `sp_*`, l'avantage s'effondre vers 50 à 100 €.

## Plan d'exécution (si le paper trading confirme)

- **Volume.** 20 à 25 paris par jour au maximum, à la main. Priorité : couplés gagnants en journée en France, puis SP Royaume-Uni et Irlande. Ne pas automatiser les clics : c'est probablement contraire aux conditions d'utilisation du PMU.
- **Mises.** Mise plate de 2 à 5 € ; bankroll de référence 1 500 €.
- **Arrêt.** Arrêter si le ROI est inférieur à -10 % après 1 000 paris.
- **Gain réaliste.** Quelques centaines d'euros par an à ces mises, avec une forte variance.

## Prochaines étapes

1. **Veille quotidienne.** La lancer chaque jour (workflow « Veille des courses ») : relevés T-30 à T-1 et paper trading réglé chaque matin. Elle mesure la part du mouvement final déjà connue à T-4 : c'est le chiffre qui décide de tout.
2. **Hors échantillon 2024-2025.** Stratégies et seuils gelés, sur des données en cours de collecte. C'est le seul vrai test hors échantillon.
3. **Matrice complète du couplé gagnant.** Toutes les combinaisons, avec les tendances : supprime le biais du top 12.
4. **Pools des points de vente (OFFLINE).** Environ 6 fois plus gros et joués par une autre foule : à tester comme référence.
