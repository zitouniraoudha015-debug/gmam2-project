# 03 — Vérification de l'implémentation


## Résultats
- **Tests pytest : 21/21** (3 détecteurs dispo ; IF absent ; un seul détecteur ; aucun détecteur ; STL `not_evaluated` ; mois uniquement Z ; valeur invalide ; doublons ; source manquante ; invariants sur les 27 combinaisons {1,0,absent}³).
- **Contrôles indépendants : 42/42** (le script relit les sources sans réutiliser les loaders du module).

| Contrôle | Résultat |
|---|---|
| Sources M2 (59 fichiers) et projet main (236 fichiers) identiques avant/après (SHA-256) | OK |
| Flags IF / STL / Z du CSV final = flags des fichiers sources (conso et prod) | OK |
| 5 mois STL `not_evaluated` de conso (2016-01, 2016-02, 2016-08, 2016-09, 2020-04) → indisponibles, cellule vide, jamais 0 | OK |
| `*_anomaly` vide ⇔ indisponible, pour les 3 détecteurs | OK |
| Une ligne par mois, grille continue : conso 258 (2005-01→2026-06), prod 225 (2007-10→2026-06) | OK |
| `non_evaluable` ⇔ 0 détecteur (aucun cas réel, cas construit testé) | OK |
| Jamais « confirmée » sans signal IF ; jamais « aucune » sans détecteur | OK |
| `contributing_methods` = détecteurs disponibles ; IF indisponible jamais dans `flagging_detectors` | OK |
| `final_score` = k/n (poids égaux) | OK |
| Comptes = simulation indépendante de la phase 2 | OK |
| Disponibilité = `01_disponibilite_par_mois.csv` | OK |

## Comptes finaux
| Statut | Consommation | Production |
|---|---|---|
| anomalie_confirmee | 1 | 13 |
| anomalie_candidate | 43 | 22 |
| aucune_anomalie_detectee | 214 | 190 |
| non_evaluable | 0 | 0 |

Candidates conso : 6 paires STL+Z (IF indispo), 2 paires (IF silencieux), 26 STL seul, 7 Z seul, 2 IF seul. Candidates prod : 1 paire (IF silencieux), 14 STL seul, 7 IF seul. Liste de diagnostic : **79 lignes** (conso 44, prod 35), priorité 1 : 14, priorité 2 : 9, priorité 3 : 56.

## Ce que cette vérification prouve et ne prouve pas
- Elle prouve que le code applique fidèlement la règle validée et ne déforme pas les sources.
- Elle ne prouve pas que les mois signalés sont de vraies anomalies : aucune vérité terrain. La validation de pertinence (sensibilité aux seuils, stabilité d'IF, injections, COVID) est l'étape 4.
- Le contrôle « Seuil Z » est modeste : le module ne lit que `Annee`, `Mois`, `Z_robuste`, `Anomalie` du fichier Z.


