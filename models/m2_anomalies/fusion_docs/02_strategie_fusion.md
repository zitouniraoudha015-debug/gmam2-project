# 02 — Stratégie de fusion M2 (spécification pour l'implémentation)

> **MISE À JOUR ** : la règle finale compte **4 statuts** : `non_evaluable`, `anomalie_confirmee` (IF + au moins un autre), `anomalie_candidate` (signal unique, ou paire STL+Z sans signal IF ; remplace « probable » et « signal isolé »), `aucune_anomalie_detectee`. Colonnes ajoutées : `candidate_type`, `priority_level`, `flagging_detectors`, `detectors_disagree`, `if_disagrees`. `confidence_level` est remplacé par `evidence_coverage` + `priority_level`. Spécification à jour : `fusion/README.md` ; code : `fusion/fusion_m2.py`.



## 1. Ce que les données imposent

1. **Disponibilité variable** : conso 71 mois à 3 détecteurs, 98 à 2, 89 à 1 ; prod 150 à 3, 75 à 2.
2. **Seuils hétérogènes** : STL |z|>2, Z |z|>3,5, IF quantile walk-forward 95 %. Les scores bruts ne sont pas sur la même échelle.
3. **Dépendance (mesurée sur les mois communs aux 3 détecteurs)** :

| Mesure | Conso (n=71) | Prod (n=150) |
|---|---|---|
| Corrélation z signés STL–Z (tous mois communs) | 0,83 | 0,90 |
| Spearman sur amplitudes : IF–STL / IF–Z / STL–Z | 0,51 / 0,44 / 0,48 | 0,55 / 0,56 / 0,72 |
| Kappa de Cohen des flags : IF–STL / IF–Z / STL–Z | 0,08 / −0,05 / 0,20 | 0,49 / 0,34 / 0,33 |

   ⇒ Les trois détecteurs sont **corrélés positivement** (amplitudes 0,44–0,72) : ils ne sont pas indépendants, donc un vote majoritaire naïf surestime la confiance. STL et Z partagent en plus la même construction (résidu + MAD sur la même série).
   *Précision sur la dépendance* : la redondance STL–Z est très forte sur les z signés, mais modérée-forte sur les amplitudes ; IF n'est pas indépendant non plus (ρ≈0,5). Les kappas conso sont instables (3 flags IF seulement).
4. **Pas de performance comparable** : injections IF (20 %, ±) ≠ STL (8 %, +), Z sans métrique, aucune vérité terrain.

## 2. Stratégies comparées (résultats réels sur les flags existants)

| Stratégie | Idée | Verdict |
|---|---|---|
| **A. Vote pondéré par F1** | poids ∝ F1 d'injection | **Rejetée** : F1 non comparables (protocole, population, prévalence), Z sans F1, injection ≠ anomalies réelles → poids non défendables. |
| **A'. Part pondérée des détecteurs disponibles** | Σ wᵢ·flagᵢ / Σ wᵢ·dispoᵢ | **Retenue comme score de lecture** (`final_score`), poids égaux (voir §3). Gère n variable. Seul, ne distingue pas confirmation indépendante. |
| **B. Majorité ≥2 flags** | règle du README | Conso : **89 mois indécidables** ; ignore la dépendance ; on peut tout de même confirmer via STL+Z redondants. Donne 9 anomalies conso / 14 prod. |
| **C. Fusion de scores (Stouffer/Fisher, z normalisés)** | combiner les z | Suppose l'indépendance : avec ρ=0,85, un test nominal à 5 % rejette à ~15 %. IF n'a pas de z calibré. Résultat : 31 / 32 alertes (conso/prod), **sur-détection**. Rejetée. |
| **D. Règle par familles indépendantes + niveaux de confiance** | IF = famille « multivariée walk-forward » ; STL+Z = famille « résidu robuste » ; statut selon accord inter-familles et nombre de détecteurs dispo | **Retenue** (avec A' pour le score). Interprétable, traçable, gère n=0..3, intègre la dépendance. |
| E. Stacking / régression logistique | apprendre les poids | **Exclue** : aucun label. |

Principe : on ne choisit pas la méthode la plus complexe ; D est une règle de décision explicite, A' un indicateur.

## 3. Poids

- **Pas de poids basés sur des F1.** Aucun F1 comparable.
- **`final_score` = part des détecteurs disponibles qui signalent** = Σ wᵢ·fᵢ / Σ wᵢ·aᵢ avec wᵢ égaux (1/3).
- **Justification des poids égaux** : poids de redondance wᵢ ∝ 1/Σⱼ max(ρᵢⱼ,0) (ρ = Spearman des amplitudes sur les mois communs). Résultat : IF 0,334 / STL 0,327 / Z 0,339 (conso) et 0,350 / 0,325 / 0,324 (prod), intervalles bootstrap par blocs annuels (2000 tirages) très serrés (0,31–0,37). Les dépendances sont quasi symétriques ⇒ poids égaux. Pas de choix arbitraire.
- **Mais** le statut (règle D) ne s'appuie pas sur ces poids : il compte les **familles** (IF vs {STL, Z}), pour ne pas compter deux fois le résidu.

## 4. Règle de décision (D)

Pour chaque mois et série : fᵢ ∈ {1, 0, NA} pour IF, STL, Z (NA = indisponible, **jamais 0**). n = nb de détecteurs disponibles, k = nb de flags.

| Priorité | Condition | `final_status` |
|---|---|---|
| 1 | n = 0 | `non_evaluable` |
| 2 | IF = 1 et k ≥ 2 (IF + au moins un résidu) | `anomalie_confirmee` |
| 3 | STL = 1 et Z = 1 (IF ≠ 1) | `anomalie_probable` |
| 4 | k = 1 | `signal_isole` (à vérifier) |
| 5 | k = 0 | `aucune_anomalie_detectee` |

- Confirmation = **deux familles indépendantes** d'accord. Sans IF disponible, le maximum est `anomalie_probable` (pas de confirmation indépendante) → mention explicite dans `explanation`.
- Si n = 1, le maximum est `signal_isole` ; avec k = 0, `aucune_anomalie_detectee` mais confiance `faible`.
- « Aucune anomalie détectée » ≠ normal. Colonne `evidence_coverage` : `complete` (n=3), `partielle` (n=2), `minimale` (n=1), `aucune`.
- STL `not_evaluated` (5 mois conso) → `stl_available = False`. Mois STL conso 2022-04→2026-06 : flag `proxy_series = True` (série proxy) dans `warnings`.

**Niveaux de confiance** (`confidence_level`) : `elevee` = confirmee ; `moyenne` = probable ; `faible` = signal_isole ; pour les mois sans flag : `elevee` si n=3, `moyenne` si n=2, `faible` si n=1 (absence de signal, jamais une preuve de normalité) ; `n/a` si non évaluable.

## 5. Colonnes finales (spéc. pour le LLM 3)

Obligatoires : `date, type_serie, if_available, if_anomaly, stl_available, stl_anomaly, z_robust_available, z_robust_anomaly, detectors_available, detectors_anomalous, final_score, final_status, contributing_methods, explanation`.
Ajouts : `confidence_level, evidence_coverage, families_flagged, if_score, if_threshold, stl_z, stl_alert_level, z_robust_value, warnings, unavailable_reasons`.
Valeurs indisponibles = **vide/NaN**, `*_anomaly` jamais 0 par défaut. `contributing_methods` = détecteurs **disponibles** (ex. `STL;Z (IF indisponible)`).

Exemples d'`explanation` : « 3 détecteurs dispo, 3 anomalies » ; « STL et Z signalent, IF indisponible (historique insuffisant) → probable, non confirmé » ; « 1 seul détecteur dispo (STL, série proxy), aucun signal : pas de preuve de normalité ».

## 6. Résultats de la règle sur les données réelles (indicatifs, avant validation)

| Statut | Conso (258 mois) | Prod (225 mois) |
|---|---|---|
| anomalie_confirmee | 1 | 13 |
| anomalie_probable | 8 | 1 |
| signal_isole | 35 | 21 |
| aucune_anomalie_detectee | 214 | 190 |
| non_evaluable | 0 | 0 |

- Conso `probable` : 2012-02, 2012-03, 2017-11, 2017-12, 2018-11, 2018-12, 2020-05, 2021-05 ; `confirmee` : 2019-10. 6 de ces 8 `probable` sont hors portée d'IF (ex. 2012-02/03 : trou IF).
- Prod anomalies : 2014-09, 2018-07/08, 2019-07/08, 2020-04, 2020-09, 2021-07, 2022-06, 2023-05/06/07/09/10.
- **Sensibilité** (STL strong |z|>3 au lieu de >2) : anomalies confirmees+probables conso 9→7, prod 14→10 ; la règle est donc sensible au seuil STL ; ce point est à reprendre dans la validation.

