# Stratégies

Toutes misent 1 € par sélection dans le backtest. Chaque probabilité est apprise sur le passé seulement (walk-forward mensuel).

## Le principe : la « value » en pari mutuel

Un pari a une espérance positive si `P(gagner) × rapport > 1`. Au PMU :

- `rapport ≈ TRJ × pool / mises sur le cheval` (TRJ ≈ 0,875 en gagnant, ≈ 0,90 en placé) ;
- le pool donne aussi **l'avis de la foule** : `p_marché = mises sur le cheval / pool`.

Si la foule avait toujours raison, chaque pari perdrait le prélèvement (≈ -12,5 %). Les gains possibles viennent de là où la foule se trompe **de façon mesurable** :

1. **Biais favori-outsider** : les outsiders sont surjoués, les favoris sous-joués. Corrigé par la calibration `p^α` (α > 1).
2. **Écart entre pools** : le pool placé et le pool gagnant ne sont pas joués par les mêmes personnes. Un cheval proportionnellement moins joué au placé peut payer trop cher… ou être réellement fragile (disqualifications au trot). C'est ce que tranche le modèle de place.
3. **Information non intégrée** : forme récente, driver/entraîneur en réussite, ferrure, repos, etc. (modèle façon Benter : le marché + ce qu'il sous-pondère).
4. **Argent tardif** : les gros parieurs informés jouent dans les dernières minutes.

## Stratégies testées

| Nom | Pari | Règle |
|---|---|---|
| `tous_G`, `tous_P` | G / P | Témoins : 1 € sur chaque partant. Mesurent le prélèvement réel. |
| `favori_G`, `favori_P` | G / P | Favori du pool gagnant. |
| `biais_G_1.00` | G | Marché calibré (α) : EV ≥ 1. |
| `drz_P_x` | P | « Dr Z » (Ziemba) : probabilités du pool gagnant calibrées → probabilité de place par Harville escompté → EV avec les mises du pool placé (formule exacte du partage PMU, arrondis, minimum 1,05). |
| `modele_G_x` | G | Logit conditionnel : log p_marché, part du pool placé, musique, carrière, driver/entraîneur (taux lissés, jours antérieurs seulement), ferrure, œillères, recul, poids, corde, repos, cote de la course précédente. |
| `modele_P_1.10` | P | Modèle gagnant + Harville vs pool placé (sans l'information du pool placé). |
| `placemod_P_x` | P | Régression logistique « être placé » : Harville brut, probabilité implicite du pool placé, régularité (fautes, top 3), discipline. EV = P(placé) × rapport moyen attendu si placé. |
| `matin_G_1.15` | G | Modèle n'utilisant que la cote du matin (information connue tôt). |
| `steam_G` | G | Cote finale ≤ 2/3 de la cote du matin. **Optimiste** en backtest (le mouvement complet n'est connu qu'au départ) ; honnête en live (cote à T-4). |

## Lire les résultats

- `roi` : profit / mises. `ic95` : ± intervalle à 95 %. `z` : significativité (|z| < 2 = indiscernable du hasard).
- `roi_1re_moitie` / `roi_2e_moitie` : stabilité dans le temps. Une stratégie qui ne tient que sur une moitié est suspecte.
- `mois_positifs` : régularité.
- Tester plusieurs seuils et stratégies multiplie les faux positifs : une stratégie n'est retenue qu'après confirmation **en paper trading**.

## Démarche pour affiner

1. Rattraper 3 ans d'historique, relancer le backtest (`--mise 5`).
2. Repérer les stratégies au ROI proche de 0 ou positif, stables sur les deux moitiés, et les découper (discipline, nombre de partants, taille du pool, tranche de cote).
3. Les laisser tourner en paper trading (veille) plusieurs semaines : comparer EV vue à T-4 et rapport payé (`BILAN_PAPER.md`, section dérive).
4. Seulement ensuite, de petites mises réelles.

## Pistes suivantes

- Comparer le pool PMU au pool ZEturf (masses séparées) : un second « bookmaker » pour la même course.
- Utiliser les relevés T-30/T-10/T-4 pour modéliser la dérive de cote jusqu'au départ.
- Couplé / 2sur4 / multi : mêmes pools publiés (`combinaisons`), prélèvement plus élevé mais biais potentiellement plus forts.
- Performances détaillées (temps, écarts, réductions kilométriques) via l'endpoint `performances-detaillees`.
