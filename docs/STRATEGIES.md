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
| `placemod_P_trot` | P | `placemod_P_fav` limité au trot (attelé, monté), où le pool placé juge mal le risque de faute. |
| `sp_G_1.10`, `sp_P_1.05` | G / P | Courses étrangères : probabilités tirées de la cote britannique (SP, Sporting Life ; cote en direct à T-4 en live), comparées aux pools PMU gagnant et placé. **Optimiste** en backtest (SP final). |
| `couple_CG_1.30`, `couple_CP_1.30` | couplé gagnant / placé | 12 combinaisons les plus jouées : probabilité de la paire (modèle gagnant, Harville escompté) × rapport attendu (TRJ × pool / parts / mise sur la combinaison) ≥ 1,30. |
| `matin_G_1.15` | G | Modèle n'utilisant que la cote de référence (≈ T-30 min). |
| `steam_G` | G | Cote finale ≤ 2/3 de la cote de référence (≈ T-30). **Optimiste** en backtest (le mouvement complet n'est connu qu'au départ) ; honnête en live (cote à T-4). |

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

## Pistes explorées (décembre 2026)

Voir [RESULTATS.md](RESULTATS.md) pour les chiffres.

| Piste | Verdict |
|---|---|
| Segments (trot / galop, France / étranger, taille du pool, nombre de partants) | Le modèle de place ne gagne qu'au **trot** → `placemod_P_trot`. |
| Gradient boosting (LightGBM) au lieu de la régression logistique | Même précision, mêmes résultats : pas de gain, dépendance inutile. |
| Vitesse (réduction kilométrique des 3 dernières courses, relative au champ) | Information déjà dans les cotes : apport nul. |
| Kelly | Inutilisable tel quel : les pools sont trop petits, l'impact de la mise mange l'avantage. Mise plate de 5 à 10 €. |
| « Bridge-jumpers » (un cheval écrase le pool placé) | Jouer ce cheval placé perd ≈ 8 % (z ≈ -9). À éviter ; jouer les autres : pas significatif. |
| ZEturf (second pari mutuel) | Consensus PMU + ZEturf un peu plus précis, mais aucun pari rentable. Collecte conservée. |
| Cotes britanniques (SP, via Sporting Life) sur les courses étrangères du PMU | Bien plus précises que le pool PMU → `sp_G_1.10`, `sp_P_1.05`. |
| Couplés gagnant / placé (12 combinaisons publiées) | Pool couplé moins juste que le pool gagnant → `couple_CG_1.30`, `couple_CP_1.30`. |
| Couplés étrangers évalués avec le SP britannique (`sp_CG`, seuil 1,30 fixé d'avance) | Couplé gagnant -13 % (282 paris, z -0,5), couplé placé +33 % (122 paris, z 1,2) : rien de significatif, non retenu. |
| Pools des points de vente (OFFLINE, ≈ 8 fois le pool internet) comme référence | Mélange internet + points de vente à peine plus précis (vraisemblance -1,9014 contre -1,9050) ; jouer au PMU contre ce consensus : gagnant ≈ 0 %, placé -11 %. Non retenu. |
| Mouvements de cotes (PMU T-30 → départ, bookmakers anglais ouverture → SP) | Suivre une baisse perd (payé à la cote finale) ; éviter les chevaux qui dérivent. Voir RESULTATS.md. |
| Betfair | Bloqué (géorestriction France et États-Unis). En France, le pari hippique en ligne est obligatoirement mutuel : aucun bookmaker à cote fixe. |

## Pistes suivantes

- Trio, 2sur4, multi : même principe que les couplés, prélèvement plus élevé.
- Utiliser les relevés T-30 à T-1 pour mesurer la part du mouvement connue à T-4 et refaire le backtest décidé à T-4 (critique n° 1 de l'audit).
- Matrice complète du couplé gagnant (`matrice_cg`).
- Performances détaillées (temps, écarts) via l'endpoint `performances-detaillees`.
