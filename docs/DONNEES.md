# Données

Une ligne par course ou par partant, un fichier par jour : `<racine>/<table>/<AAAA>/<AAAA-MM-JJ>.csv.gz`.
Dans GitHub, la racine est la branche `donnees`.

## Source

API publique `online.turfinfo.api.pmu.fr/rest/client/1/programme/…` (spécialisation INTERNET, pools de pmu.fr) :

| Endpoint | Contenu |
|---|---|
| `JJMMAAAA` | programme : réunions, courses, heure, discipline, arrivée |
| `JJMMAAAA/R1/C1/participants` | partants, musique, gains, driver, entraîneur, cote de référence (`dernierRapportReference`, relevée ≈ 30 min avant le départ : ce n'est pas la cote du matin) et cote directe (`dernierRapportDirect`) |
| `JJMMAAAA/R1/C1/combinaisons` | mises totales par cheval des pools e-Simple gagnant / e-Simple placé (12 plus grosses) |
| `JJMMAAAA/R1/C1/rapports-definitifs` | dividendes payés pour 1 € |

## Tables

**courses** : `course_id` (`2026-12-07_R1C1`), `date`, `reunion`, `course`, `pays`, `hippodrome`, `discipline` (ATTELE, MONTE, PLAT, HAIE, STEEPLECHASE, CROSS), `categorie`, `distance`, `montant_prix`, `depart` / `depart_ts`, `arrivee` (`4-16-12`), `incidents`, `quinte`, `offre_sg` / `offre_sp`, `nb_partants`, `pool_g` / `pool_p` (€), `nb_places_payees`, `resultats`.

**partants** : identité (`num`, `nom`, `id_cheval`, `age`, `sexe`), entourage (`driver`, `entraineur`, `proprietaire`), équipement (`deferre`, `oeilleres`), conditions (`handicap_distance`, `handicap_poids`, `place_corde`), carrière (`musique`, `nb_courses`, `nb_victoires`, `nb_places`, `gains_*`), marché (`cote_ref` = cote de référence ≈ T-30 min, `cote` = finale, `mise_g` / `mise_p` en €), résultat (`arrivee`, `incident`, `temps`, `red_km`, `div_g` / `div_p` = rapport pour 1 €, 0 si perdant).

**cotes** (live) : un relevé par cheval à T-30, T-10 et T-4 min : `ts`, `minutes_avant`, `releve`, `cote`, `mise_g`, `mise_p`, `pool_g`, `pool_p`.

**cotes_couples**, **cotes_cg** (live) : à chaque relevé (T-30, T-10, T-4), les 12 combinaisons publiées des couplés (mises) et la matrice complète du couplé gagnant (rapports probables), pour mesurer la dérive jusqu'au départ.

**paper** (live) : un signal par stratégie et par cheval à T-4 : cote et pools vus, probabilités, `ev`, puis après règlement `cote_finale`, `retour` (pour 1 €, impact de `mise_ref` inclus), `gain`.

**couples** : 12 combinaisons les plus jouées des pools e-Couplé gagnant (`CG`) et e-Couplé placé (`CP`) : `course_id`, `pari`, `combi` (`4-16`), `mise` et `total` (€), `div` (€ pour 1 €, 0 si perdante). Collecté avec chaque journée (aucune requête en plus).

## Sources de comparaison (`python -m turf externes`)

| Table | Source | Contenu |
|---|---|---|
| **zeturf** | `www.zeturf.fr/fr/course-du-jour/AAAA-MM-JJ/R1C1-x/api/cotes` | Second pari mutuel (masse séparée du PMU) : `zt_ref` (matin), `zt_sg` (gagnant final), `zt_spmin`/`zt_spmax` (fourchette placé), `zt_zs`/`zt_zc` (paris maison). Courses françaises et une partie de l'étranger. |
| **offline** | API PMU, `specialisation=OFFLINE` | Masse des points de vente (séparée, ≈ 6 fois la masse internet) : `cote_off` (cote finale), `pool_g_off`, `pool_p_off`. |
| **matrice_cg** | API PMU, `…/rapports/E_COUPLE_GAGNANT` | Rapport probable final de **toutes** les paires du couplé gagnant (entier, plafonné à 999), `tendance`, `grosse_prise`, `total`. Disponible depuis 2024. |
| **sl** | `www.sportinglife.com/racing/results/…` | Cotes de départ (SP) du marché britannique pour les courses étrangères offertes au PMU (Royaume-Uni, Irlande, États-Unis, Émirats, Hong Kong…) : `num`, `nom_sl`, `sp` (décimale), `sl_pos`. |

Appariement : ZEturf par date/R/C (contrôlé par la corrélation des cotes), Sporting Life par hippodrome + heure de départ (±10 min) puis numéro de dossard (noms identiques à 100 % sur l'échantillon contrôlé).

**Betfair** : les fichiers BSP gratuits (`promo.betfair.com`) sont bloqués hors des pays autorisés (France et États-Unis compris) : inutilisable ici.

## Règles PMU utilisées

- Simple placé : 3 places payées à partir de 8 partants, 2 de 4 à 7, aucune en dessous.
- Rapport placé : bénéfice du pool partagé en parts égales entre les chevaux placés, puis divisé par les mises sur chacun ; arrondi aux 10 centimes inférieurs ; minimum 1,05 €.
- Non-partants remboursés : exclus des analyses.
