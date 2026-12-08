# Backtest walk-forward — 2026-12-08 16:11

- Période testée : 2026-03 → 2026-12 (15005 courses, 163132 partants)
- Chaque mois est prédit avec des paramètres appris uniquement sur les mois précédents.
- Mise simulée pour l'impact sur le pool : 5 € par pari (0 = aucun impact).
- ROI = profit / mises, mises de 1 € ; IC95 = ±1,96 écart-type de la moyenne ; z = ROI / écart-type.
- **Attention** : les espérances sont calculées sur les pools *finaux*. En réel on joue ~4 min avant,
  avec des pools incomplets : seul le paper trading mesure cet écart.

## Stratégies

| strategie | pari | paris | paris_par_jour | reussite | rapport_moyen | profit | roi | ic95 | z | roi_1re_moitie | roi_2e_moitie | mois_positifs | drawdown_max | ev_moyenne | optimiste |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tous_G | G | 163132 | 578.5 | 0.092 | 8.53 | -35 223 | -21.6 % | +2.1 % | -20.43 | -21.3 % | -21.9 % | 0/10 | 35 431 |  |  |
| tous_P | P | 163114 | 578.4 | 0.265 | 3.1 | -28 880 | -17.7 % | +0.9 % | -36.71 | -17.4 % | -18.0 % | 0/10 | 28 906 |  |  |
| favori_G | G | 15005 | 53.2 | 0.336 | 2.6 | -1 872 | -12.5 % | +2.1 % | -11.43 | -12.1 % | -12.9 % | 0/10 | 1 878 |  |  |
| favori_P | P | 14999 | 53.2 | 0.619 | 1.5 | -1 046 | -7.0 % | +1.2 % | -10.92 | -6.7 % | -7.2 % | 0/10 | 1 056 |  |  |
| drz_P_1.05 | P | 20446 | 72.5 | 0.302 | 3.17 | -869.5 | -4.2 % | +3.3 % | -2.56 | -2.1 % | -6.3 % | 3/10 | 904.7 | 1.203 |  |
| drz_P_1.10 | P | 13678 | 48.5 | 0.281 | 3.38 | -661.9 | -4.8 % | +4.1 % | -2.3 | -1.5 % | -8.2 % | 4/10 | 747.7 | 1.267 |  |
| drz_P_1.20 | P | 6299 | 22.3 | 0.234 | 3.97 | -449.2 | -7.1 % | +6.5 % | -2.15 | -5.2 % | -9.0 % | 2/10 | 469.5 | 1.413 |  |
| drz_P_fav | P | 6837 | 24.2 | 0.58 | 1.76 | 145 | +2.1 % | +2.2 % | 1.86 | +0.6 % | +3.7 % | 6/10 | 69.9 | 1.162 |  |
| modele_G_1.05 | G | 3069 | 10.9 | 0.167 | 5.99 | 11 | +0.4 % | +11.3 % | 0.06 | -12.7 % | +13.4 % | 6/10 | 208.6 | 1.104 |  |
| modele_G_1.15 | G | 489 | 2.9 | 0.131 | 6.1 | -98.8 | -20.2 % | +21.6 % | -1.83 | -17.9 % | -22.5 % | 3/10 | 123.4 | 1.201 |  |
| modele_G_1.30 | G | 29 | 1.4 | 0.138 | 6.11 | -4.5 | -15.7 % | +82.7 % | -0.37 | +26.9 % | -55.4 % | 1/4 | 14 | 1.345 |  |
| modele_P_1.10 | P | 14568 | 51.7 | 0.291 | 3.4 | -160.6 | -1.1 % | +4.0 % | -0.54 | +0.4 % | -2.6 % | 4/10 | 385.1 | 1.258 |  |
| placemod_P_1.05 | P | 9758 | 34.6 | 0.36 | 2.88 | 364.1 | +3.7 % | +4.0 % | 1.83 | +7.2 % | +0.3 % | 7/10 | 199 | 1.14 |  |
| placemod_P_1.10 | P | 5039 | 17.9 | 0.332 | 3.16 | 246.5 | +4.9 % | +6.2 % | 1.55 | +10.4 % | -0.6 % | 6/10 | 100.9 | 1.204 |  |
| placemod_P_1.20 | P | 1511 | 5.7 | 0.263 | 4 | 75.8 | +5.0 % | +13.3 % | 0.74 | +5.5 % | +4.6 % | 4/10 | 71.3 | 1.355 |  |
| placemod_P_fav | P | 4738 | 16.8 | 0.532 | 1.95 | 182 | +3.8 % | +3.0 % | 2.49 | +4.6 % | +3.1 % | 8/10 | 31.2 | 1.125 | oui |
| placemod_P_trot | P | 3523 | 12.5 | 0.55 | 1.9 | 164.9 | +4.7 % | +3.4 % | 2.7 | +4.3 % | +5.1 % | 9/10 | 30.6 | 1.125 | oui |
| sp_G_1.10 | G | 2150 | 16.4 | 0.107 | 12.25 | 680.9 | +31.7 % | +23.2 % | 2.68 | +48.4 % | +15.0 % | 8/10 | 88.8 | 1.313 | oui |
| sp_P_1.05 | P | 2781 | 20.9 | 0.272 | 4.21 | 403.3 | +14.5 % | +10.2 % | 2.78 | +17.2 % | +11.8 % | 8/10 | 64.6 | 1.264 | oui |
| matin_G_1.15 | G | 27857 | 98.8 | 0.107 | 7.84 | -4 496 | -16.1 % | +5.1 % | -6.17 | -17.8 % | -14.5 % | 0/10 | 4 502 | 1.445 |  |
| steam_G | G | 21012 | 74.5 | 0.194 | 4.71 | -1 856 | -8.8 % | +3.0 % | -5.67 | -7.3 % | -10.4 % | 0/10 | 1 884 |  | oui |
| couple_CG_1.30 | CG | 5895 | 31 | 0.072 | 16.66 | 1 218 | +20.7 % | +12.6 % | 3.21 | +19.8 % | +21.5 % | 6/7 | 156.8 | 1.518 | oui |
| couple_CP_1.30 | CP | 3392 | 17.9 | 0.183 | 6.37 | 563.2 | +16.6 % | +9.1 % | 3.57 | +11.5 % | +21.7 % | 6/7 | 101.1 | 1.495 | oui |

## Biais favori-outsider (tous partants, cote finale)

| tranche | partants | p_marche_moy | victoires_obs | roi_gagnant | place_obs | roi_place |
|---|---|---|---|---|---|---|
| [1, 2) | 2572 | 0.5195 | 0.5369 | -0.1172 | 0.7803 | -0.0384 |
| [2, 3) | 6420 | 0.3538 | 0.3611 | -0.1166 | 0.6639 | -0.0458 |
| [3, 4) | 8035 | 0.2541 | 0.2499 | -0.1444 | 0.5614 | -0.0837 |
| [4, 6) | 15325 | 0.1803 | 0.1873 | -0.0928 | 0.4803 | -0.0782 |
| [6, 8) | 13103 | 0.1277 | 0.1345 | -0.0766 | 0.3958 | -0.0874 |
| [8, 11) | 16171 | 0.0946 | 0.0956 | -0.11 | 0.3324 | -0.093 |
| [11, 16) | 19691 | 0.0671 | 0.0665 | -0.1277 | 0.2544 | -0.1314 |
| [16, 21) | 13777 | 0.0486 | 0.0465 | -0.1594 | 0.2095 | -0.1136 |
| [21, 31) | 18250 | 0.0352 | 0.0321 | -0.191 | 0.1587 | -0.1589 |
| [31, 51) | 19423 | 0.0228 | 0.0197 | -0.2329 | 0.1122 | -0.1893 |
| [51, 1000) | 30362 | 0.0104 | 0.0066 | -0.4585 | 0.0515 | -0.3831 |

## Qualité des probabilités (log-vraisemblance moyenne, plus haut = mieux)

Colonnes marche → modele_matin : vainqueur. Colonnes place_* : être placé (log-loss binaire).

| mois | courses | marche | marche_calibre | modele | cote_matin | modele_matin | place_harville | place_pool | place_modele |
|---|---|---|---|---|---|---|---|---|---|
| 2026-03 | 1 626 | -1.856 | -1.854 | -1.864 | -2.006 | -1.997 | -0.4809 | -0.5176 | -0.4801 |
| 2026-04 | 1 643 | -1.871 | -1.87 | -1.873 | -2.017 | -1.985 | -0.4855 | -0.5193 | -0.4837 |
| 2026-05 | 1 646 | -1.849 | -1.846 | -1.845 | -2.009 | -1.975 | -0.488 | -0.5212 | -0.4866 |
| 2026-06 | 1 626 | -1.861 | -1.861 | -1.856 | -2.001 | -1.965 | -0.483 | -0.5142 | -0.4805 |
| 2026-07 | 1 555 | -1.837 | -1.837 | -1.833 | -1.988 | -1.953 | -0.4931 | -0.5329 | -0.4916 |
| 2026-08 | 1 468 | -1.829 | -1.828 | -1.822 | -1.972 | -1.941 | -0.4963 | -0.5284 | -0.4941 |
| 2026-09 | 1 610 | -1.842 | -1.84 | -1.836 | -1.979 | -1.959 | -0.4813 | -0.5145 | -0.4805 |
| 2026-10 | 1 641 | -1.889 | -1.888 | -1.885 | -2.055 | -2.011 | -0.4851 | -0.5189 | -0.483 |
| 2026-11 | 1 791 | -1.909 | -1.908 | -1.906 | -2.069 | -2.036 | -0.4769 | -0.5073 | -0.4741 |
| 2026-12 | 399 | -1.886 | -1.884 | -1.887 | -2.059 | -2.037 | -0.4717 | -0.4898 | -0.4692 |
| TOTAL | 15 005 | -1.862 | -1.861 | -1.859 | -2.013 | -1.983 | -0.485 | -0.5183 | -0.4832 |

## Paramètres appris par mois

| index | alpha | trj_g | trj_p | n_train |
|---|---|---|---|---|
| 2026-03 | 1.076 | 0.8737 | 0.8984 | 47 821 |
| 2026-04 | 1.078 | 0.874 | 0.8983 | 65 864 |
| 2026-05 | 1.074 | 0.8742 | 0.8983 | 83 783 |
| 2026-06 | 1.075 | 0.8743 | 0.8983 | 101 616 |
| 2026-07 | 1.067 | 0.8745 | 0.8985 | 119 134 |
| 2026-08 | 1.063 | 0.8745 | 0.8987 | 135 544 |
| 2026-09 | 1.063 | 0.8747 | 0.8989 | 150 910 |
| 2026-10 | 1.065 | 0.8747 | 0.8991 | 168 240 |
| 2026-11 | 1.064 | 0.8747 | 0.8992 | 186 309 |
| 2026-12 | 1.062 | 0.8748 | 0.8992 | 206 420 |

## ROI par tranche de cote finale (nombre de paris)

| tranche | drz_P_1.10 | drz_P_fav | favori_P | modele_G_1.05 | placemod_P_1.10 | placemod_P_fav |
|---|---|---|---|---|---|---|
| 1-3 | +3.4 % (2206) | +0.7 % (3440) | -4.4 % (8393) | -8.5 % (332) | +7.9 % (974) | +3.8 % (1950) |
| 3-6 | +2.7 % (2733) | +3.6 % (3397) | -10.3 % (6476) | -3.4 % (956) | +3.5 % (1364) | +3.6 % (2723) |
| 6-11 | +6.0 % (1866) |  (0) | -9.6 % (114) | +3.1 % (875) | +13.3 % (942) | +13.6 % (65) |
| 11-21 | -6.4 % (1999) |  (0) | +1.6 % (6) | +3.0 % (608) | -4.7 % (790) |  (0) |
| 21+ | -16.2 % (4870) |  (0) | +16.7 % (10) | +8.8 % (298) | +3.5 % (969) |  (0) |

## ROI par discipline (stratégies principales)

| strategie | discipline | paris | roi |
|---|---|---|---|
| drz_P_1.10 | ATTELE | 6117 | -3.6 % |
| drz_P_1.10 | CROSS | 23 | -2.7 % |
| drz_P_1.10 | HAIE | 376 | -25.3 % |
| drz_P_1.10 | MONTE | 838 | -1.7 % |
| drz_P_1.10 | PLAT | 6150 | -4.8 % |
| drz_P_1.10 | STEEPLECHASE | 174 | -21.2 % |
| drz_P_fav | ATTELE | 4435 | +0.9 % |
| drz_P_fav | CROSS | 21 | -13.6 % |
| drz_P_fav | HAIE | 162 | -4.6 % |
| drz_P_fav | MONTE | 602 | +0.6 % |
| drz_P_fav | PLAT | 1503 | +6.2 % |
| drz_P_fav | STEEPLECHASE | 114 | +14.3 % |
| favori_P | ATTELE | 6365 | -6.4 % |
| favori_P | CROSS | 55 | -0.3 % |
| favori_P | HAIE | 662 | -9.0 % |
| favori_P | MONTE | 816 | -7.9 % |
| favori_P | PLAT | 6718 | -7.4 % |
| favori_P | STEEPLECHASE | 383 | -4.3 % |
| modele_G_1.05 | ATTELE | 1709 | +3.1 % |
| modele_G_1.05 | CROSS | 6 | -100.0 % |
| modele_G_1.05 | HAIE | 112 | -60.5 % |
| modele_G_1.05 | MONTE | 266 | +33.5 % |
| modele_G_1.05 | PLAT | 913 | -6.8 % |
| modele_G_1.05 | STEEPLECHASE | 63 | +8.4 % |
| placemod_P_1.10 | ATTELE | 2363 | +7.8 % |
| placemod_P_1.10 | CROSS | 5 | -13.1 % |
| placemod_P_1.10 | HAIE | 75 | +12.8 % |
| placemod_P_1.10 | MONTE | 278 | +13.6 % |
| placemod_P_1.10 | PLAT | 2265 | +1.4 % |
| placemod_P_1.10 | STEEPLECHASE | 53 | -31.9 % |
| placemod_P_fav | ATTELE | 3119 | +5.1 % |
| placemod_P_fav | CROSS | 12 | -33.5 % |
| placemod_P_fav | HAIE | 82 | -2.7 % |
| placemod_P_fav | MONTE | 404 | +1.8 % |
| placemod_P_fav | PLAT | 1060 | +1.2 % |
| placemod_P_fav | STEEPLECHASE | 61 | +18.1 % |

## Coefficients du modèle (dernier mois, échelle d'origine)

| index | coef |
|---|---|
| lp_mkt | 0.97 |
| lsp | 0.1589 |
| mus_moy | 0.0106 |
| mus_top3 | -0.23 |
| mus_vict | 0.0168 |
| mus_faute | 0.0296 |
| mus_der | 0.0095 |
| mus_annee | 0.0138 |
| tx_vict | 0.3456 |
| tx_place | -0.0726 |
| lgains_course | 0.0142 |
| lgains_annee | -0.0052 |
| age | -0.0237 |
| inedit | -0.0316 |
| drv_tx | -0.3146 |
| drv_t3 | 0.3704 |
| ent_tx | 0.0762 |
| ent_t3 | 0.1221 |
| driver_change | -0.0406 |
| deferre4 | 0.0825 |
| oeilleres_on | -0.0521 |
| avis_pos | -0.0872 |
| avis_neg | -0.3 |
| recul | -0.1094 |
| poids_rel | -0.0097 |
| corde_rel | 0.0152 |
| ljours_repos | -0.0101 |
| repos_inconnu | 0.0052 |
| lp_prec | -0.012 |
| prec_inconnu | 0.0052 |

## Coefficients du modèle de place

| index | coef |
|---|---|
| constante | -1.275 |
| lpp_brut | 0.7329 |
| lq_place | 0.4415 |
| lp_mkt | -0.0499 |
| k3 | -0.0286 |
| mus_faute | -0.0076 |
| mus_top3 | -0.3243 |
| mus_moy | -0.0137 |
| tx_place | 0.1928 |
| deferre4 | 0.0417 |
| drv_t3 | 0.1794 |
| ent_t3 | 0.2247 |
| inedit | -0.0162 |
| attele | 0.0036 |
| monte | -0.0135 |
| obstacle | 0.0071 |
| lgains_course | 0.0126 |

## Descriptions

- `tous_G` : Témoin : 1 € gagnant sur chaque partant (mesure le prélèvement).
- `tous_P` : Témoin : 1 € placé sur chaque partant.
- `favori_G` : Favori du pool gagnant, simple gagnant.
- `favori_P` : Favori du pool gagnant, simple placé.
- `drz_P_1.05` : « Dr Z » : probas du pool gagnant (calibrées, Harville escompté) vs pool placé, EV placé ≥ 1,05.
- `drz_P_1.10` : Dr Z, EV placé ≥ 1,10.
- `drz_P_1.20` : Dr Z, EV placé ≥ 1,20.
- `drz_P_fav` : Dr Z restreint aux favoris (recommandation de Ziemba) : EV placé ≥ 1,05 et cote ≤ 5.
- `modele_G_1.05` : Modèle (marché + forme), EV gagnant ≥ 1,05.
- `modele_G_1.15` : Modèle, EV gagnant ≥ 1,15.
- `modele_G_1.30` : Modèle, EV gagnant ≥ 1,30.
- `modele_P_1.10` : Modèle gagnant + Harville vs pool placé (ignore l'information du pool placé), EV ≥ 1,10.
- `placemod_P_1.05` : Modèle de place (pools gagnant + placé + régularité), EV placé ≥ 1,05.
- `placemod_P_1.10` : Modèle de place, EV placé ≥ 1,10.
- `placemod_P_1.20` : Modèle de place, EV placé ≥ 1,20.
- `placemod_P_fav` : Modèle de place restreint aux chevaux de cote ≤ 6 : EV placé ≥ 1,05.
- `placemod_P_trot` : placemod_P_fav limité au trot (attelé, monté) : là où le pool placé juge mal le risque de faute.
- `sp_G_1.10` : Courses étrangères : cote PMU ≥ 1,10 × juste prix déduit de la cote britannique (SP final en backtest, cote en direct à T-4 en live).
- `sp_P_1.05` : Courses étrangères : probabilités de la cote britannique (Harville) contre le pool placé PMU, EV ≥ 1,05.
- `matin_G_1.15` : Modèle n'utilisant que la cote de référence du matin ; EV estimée sur cette cote ≥ 1,15.
- `steam_G` : Argent tardif : cote finale ≤ 2/3 de la cote du matin et ≤ 15.
- `couple_CG_1.30` : Couplé gagnant, 12 combinaisons publiées : P(paire) du modèle × rapport attendu ≥ 1,30.
- `couple_CP_1.30` : Couplé placé, 12 combinaisons publiées : P(paire dans les 3) du modèle × rapport attendu ≥ 1,30.
