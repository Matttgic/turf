# Données

Une ligne par course ou par partant, un fichier par jour : `<racine>/<table>/<AAAA>/<AAAA-MM-JJ>.csv.gz`.
Dans GitHub, la racine est la branche `donnees`.

## Source

API publique `online.turfinfo.api.pmu.fr/rest/client/1/programme/…` (spécialisation INTERNET, pools de pmu.fr) :

| Endpoint | Contenu |
|---|---|
| `JJMMAAAA` | programme : réunions, courses, heure, discipline, arrivée |
| `JJMMAAAA/R1/C1/participants` | partants, musique, gains, driver, entraîneur, cote du matin (`dernierRapportReference`) et cote directe (`dernierRapportDirect`) |
| `JJMMAAAA/R1/C1/combinaisons` | mises totales par cheval des pools e-Simple gagnant / e-Simple placé (12 plus grosses) |
| `JJMMAAAA/R1/C1/rapports-definitifs` | dividendes payés pour 1 € |

## Tables

**courses** : `course_id` (`2026-12-07_R1C1`), `date`, `reunion`, `course`, `pays`, `hippodrome`, `discipline` (ATTELE, MONTE, PLAT, HAIE, STEEPLECHASE, CROSS), `categorie`, `distance`, `montant_prix`, `depart` / `depart_ts`, `arrivee` (`4-16-12`), `incidents`, `quinte`, `offre_sg` / `offre_sp`, `nb_partants`, `pool_g` / `pool_p` (€), `nb_places_payees`, `resultats`.

**partants** : identité (`num`, `nom`, `id_cheval`, `age`, `sexe`), entourage (`driver`, `entraineur`, `proprietaire`), équipement (`deferre`, `oeilleres`), conditions (`handicap_distance`, `handicap_poids`, `place_corde`), carrière (`musique`, `nb_courses`, `nb_victoires`, `nb_places`, `gains_*`), marché (`cote_ref` = matin, `cote` = finale, `mise_g` / `mise_p` en €), résultat (`arrivee`, `incident`, `temps`, `red_km`, `div_g` / `div_p` = rapport pour 1 €, 0 si perdant).

**cotes** (live) : un relevé par cheval à T-30, T-10 et T-4 min : `ts`, `minutes_avant`, `releve`, `cote`, `mise_g`, `mise_p`, `pool_g`, `pool_p`.

**paper** (live) : un signal par stratégie et par cheval à T-4 : cote et pools vus, probabilités, `ev`, puis après règlement `cote_finale`, `retour` (pour 1 €, impact de `mise_ref` inclus), `gain`.

## Règles PMU utilisées

- Simple placé : 3 places payées à partir de 8 partants, 2 de 4 à 7, aucune en dessous.
- Rapport placé : bénéfice du pool partagé en parts égales entre les chevaux placés, puis divisé par les mises sur chacun ; arrondi aux 10 centimes inférieurs ; minimum 1,05 €.
- Non-partants remboursés : exclus des analyses.
