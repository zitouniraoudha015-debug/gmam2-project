# fusion/ — Fusion des 3 détecteurs M2

## Règle (4 statuts)
IF, STL, Z valent 1 (signale), 0 (ne signale pas) ou vide (indisponible, jamais 0). n = détecteurs disponibles, k = signalants.

| Statut | Condition |
|---|---|
| `non_evaluable` | n = 0 |
| `anomalie_confirmee` | IF signale et k ≥ 2 (accord de deux familles : IF + résidu) |
| `anomalie_candidate` | k ≥ 1 sans confirmation par IF : signal unique ou paire STL + Z, IF absent ou silencieux |
| `aucune_anomalie_detectee` | n ≥ 1 et k = 0 (absence de signal, pas preuve de normalité) |

« Confirmée » = confirmation **statistique** inter-familles, pas preuve d'anomalie réelle. STL et Z sont de la même famille (résidu robuste + MAD).

## Sorties (`output/`)
- `anomalies_finales_consommation.csv`, `anomalies_finales_production.csv` : une ligne par mois.
- `liste_anomalies_a_diagnostiquer.csv` : confirmées + candidates, triées par `priority_level` (1 confirmée, 2 paire STL+Z, 3 signal unique).
- `run_info_fusion.json` : version, règle, comptes, SHA-256 des sources.
- `verification_log.txt` : journal des 42 contrôles.
- `validation/` : 14 tableaux de validation de cohérence (voir `04_validation.md`).
- `figures/` : 4 graphiques PNG.

## Colonnes principales
`date, month, type_serie, if_/stl_/z_robust_available, if_/stl_/z_robust_anomaly (vide = indisponible), detectors_available, detectors_anomalous, final_score (part des détecteurs disponibles qui signalent, poids égaux ; indicatif), final_status, contributing_methods, explanation, candidate_type, priority_level, evidence_coverage (complete/partielle/minimale/aucune), available_detectors, flagging_detectors, unavailable_detectors, unavailable_reasons, detectors_disagree, if_disagrees, if_score, if_threshold, if_margin, stl_z, stl_alert_level, z_robust_value, warnings`.

- `detectors_disagree` : au moins un détecteur disponible signale et au moins un autre disponible ne signale pas.
- `if_disagrees` : IF disponible, STL et Z disponibles et d'accord entre eux, mais IF dit l'inverse.
- `warnings` : `serie_proxy_STL` (consommation 2022-04→2026-06, série proxy) ; `fenetre_COVID` (2020-03→06).


## documentation
Documentation détaillée : `docs/` (inventaire, stratégie, vérification, validation). 
