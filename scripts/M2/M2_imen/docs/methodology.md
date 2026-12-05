# Méthodologie — Model 2, baseline E1 (Isolation Forest V1)

## 1. Objectif d'E1
E1 est la **version de référence (baseline)** de la partie Isolation Forest (IF) du Model 2 : détecter, dans les séries mensuelles d'électricité en Tunisie (consommation et production, traitées séparément), des mois dont le résidu est inhabituel par rapport à ce qui est attendu pour la période.

E1 n'identifie pas de « vraies » anomalies énergétiques : il n'existe pas d'étiquettes fiables. Elle fournit des **mois candidats**, produits dans des conditions de validation temporelle strictes (walk-forward, règle anti-fuite). La variante la plus simple, V1, sert de point de départ pour les variantes suivantes (V2, V3, V4), non réalisées. Ce dossier ne traite que l'Isolation Forest ; la méthode statistique de référence (MAD) est prise en charge par une autre membre du groupe et n'est ni implémentée ni comparée ici.

## 2. Chaîne de traitement

| Étape | Script | Entrée → sortie |
|---|---|---|
| Nettoyage | `src/data_validation.py` | `data/external/*` → `data/processed/consommation_monthly_clean.csv`, `production_monthly_clean.csv` |
| Valeur attendue et résidus | `src/residuals.py` (utilise `src/expected_values.py`) | `data/processed/*` → `results/csv/residus_consommation.csv`, `residus_production.csv` |
| E1 | `src/isolation_forest.py` | `results/csv/residus_*.csv` → `results/csv/e1_v1_*.csv`, `results/figures/e1_v1_*.png` |
| Sorties du contrat | `src/export_contract.py` | `results/csv/*` → `results/contract/*` (voir `docs/data_dictionary.md`) |
| Vérifications | `tests/test_data_and_methods.py`, `tests/test_contract.py` | audit anti-fuite, flags, pool strictement passé, format du contrat |

Données : consommation mensuelle 2005-01 → 2022-03 (207 mois) ; production mensuelle 2007-10 → 2026-06 (225 mois). Les valeurs invalides de la consommation (2016-01, 2016-08, 2016-09, 2020-04) sont remplacées par la moyenne du même mois des années n−1 et n+1 (voir `decisions.md`, D1). Six valeurs suspectes sont conservées et signalées.

## 3. Valeur attendue, résidu et variable utilisée
Pour chaque mois t, la valeur attendue est **causale** (elle n'utilise que des mois antérieurs à t) :

- niveau récent = médiane des 12 mois précédant t ;
- indice saisonnier du même mois k années plus tôt (k = 1, 2, 3) = valeur de ce mois / médiane des 12 mois qui le précédaient ;
- attendu(t) = niveau récent × médiane des indices (au moins 2 indices).

`résidu = réel − attendu` et **`residual_pct = 100 × résidu / attendu`**. C'est la seule variable fournie à E1 (V1).

Justification : le résidu relatif est désaisonnalisé (un niveau élevé en été n'est pas en soi inhabituel) et comparable entre périodes de niveaux différents. Limite : la valeur attendue ignore la météo et le calendrier (par exemple le Ramadan).

## 4. Isolation Forest : principe
L'Isolation Forest construit de nombreux arbres qui coupent les données au hasard (variable et seuil tirés au hasard). Un point inhabituel est isolé en peu de coupes, un point banal en demande davantage. Le score est

`s = 2^(−E[h] / c(n))`

où E[h] est la profondeur moyenne d'isolement du point sur tous les arbres et c(n) la profondeur moyenne attendue pour n points. Le script utilise `a = −score_samples` (fonction scikit-learn) : **a est compris entre 0 et 1, et plus il est grand, plus le point est isolé**.

Paramètres : 200 arbres ; `max_samples='auto'` (soit min(256, n), c'est-à-dire toutes les lignes d'apprentissage, qui sont au plus 188) ; `contamination='auto'` (sans effet : le seuil est fixé par le script) ; graine principale 42 ; 20 graines (42 à 61) pour mesurer la stabilité.

Avec **une seule variable**, l'IF isole les valeurs extrêmes du résidu relatif ; elle ne comprend ni l'ordre temporel ni la saisonnalité, et dépend entièrement de la variable fournie. Le score ne contient pas le signe du résidu ; il est ajouté a posteriori (colonne `sign`).

## 5. Walk-forward
Pour chaque mois évalué t :

1. **Jeu d'apprentissage** T_t : les mois s < t autorisés (voir §6 et §7), avec au moins 36 lignes. La fenêtre s'élargit au fil du temps.
2. L'IF est entraînée sur T_t uniquement ; le modèle est ré-entraîné chaque mois.
3. **Seuil** : quantile (1 − c) des scores des lignes de T_t, sans jamais utiliser le mois t.
4. On calcule le score de t, qui n'a pas servi à l'apprentissage. Il est marqué si son score dépasse strictement le seuil.

## 6. Ensembles A et B
Deux classes de mois, d'après `data_flag` et `reference_uses_flagged` dans `residus_*.csv` :

- **O** : `data_flag = ok`. Mois autorisés pour l'apprentissage.
- **P** : O, avec `reference_uses_flagged = False` et sans fuite D2. Mois dont on évalue le score.

| Ensemble | Définition | Rôle |
|---|---|---|
| **A (commun)** | mois s et ses trois mois précédents en classe O | principal ; compatible avec les futures variantes V2 et V3 ; 20 graines |
| **B (large)** | aucune condition sur les mois précédents | complémentaire, V1 seul ; une seule graine |

Effectifs (mois évalués, au moins 36 lignes d'apprentissage) :

| Série | Ensemble A | Ensemble B |
|---|---|---|
| Consommation | 71 mois (2011-04 → 2022-03) | 78 mois (2011-01 → 2022-03) |
| Production | 150 mois (2014-01 → 2026-06) | 153 mois (2013-10 → 2026-06) |

Lignes d'apprentissage : de 36 à 142 (consommation, A) et de 36 à 185 (production, A). En consommation, l'ensemble A ne contient aucun mois de 2016 et peu de mois en 2017 et 2020 (indication non versionnée, calculée à partir du CSV : 3 mois en 2017, 3 en 2020).

## 7. Règle anti-fuite (D2)
La valeur imputée d vaut `moyenne(x[d−12], x[d+12])` : elle contient donc x[d+12], une information postérieure à d. Elle entre ensuite dans les valeurs attendues des mois suivants. Le résidu d'un mois s dépend des 48 mois précédents (12 pour le niveau, plus 3 × 12 pour les références).

À l'instant de décision t, le résidu d'un mois s (s ≤ t) est considéré comme **contaminé par le futur** si une imputation d vérifie
`s − 48 mois ≤ d ≤ s − 1 mois` et `d + 12 mois ≥ t`.
Ces lignes sont exclues, aussi bien comme mois évalué (s = t) que comme ligne d'apprentissage (s < t).

**Vérification** (`tests/test_data_and_methods.py`, `test_end_to_end_no_future_information`) : pour chacun des 147 instants t de 2010-01 à 2022-03, on multiplie par 1,5 toutes les valeurs **brutes** postérieures ou égales à t, on relance le nettoyage et le calcul des résidus, et on vérifie que la valeur attendue de t et les résidus des lignes d'apprentissage ne changent pas (tolérance 1e-9). Résultat : **48 violations avec l'ancienne règle, 0 avec la règle D2**.

Réserves : le test porte sur un seul type de perturbation et sur la consommation (la production n'a aucune imputation) ; il ne prouve pas l'absence de toute dépendance au futur. Les limites sont détaillées dans `limitations.md`.

## 8. Choix des seuils
Le paramètre c (2 %, 5 %, 10 %) est un **budget de marquage** : il fixe le quantile des scores d'apprentissage au-dessus duquel un mois est marqué. Ce n'est ni le taux réel d'anomalies, ni un taux de détection garanti. Le nombre de mois effectivement marqués peut s'écarter de c × n, car le seuil est appris sur le passé et la distribution des résidus change dans le temps (voir `results/reports/e1_results_interpretation.md`). Les trois valeurs de c sont des conventions.

## 9. Critères d'analyse des résultats
Pour chaque série, ensemble et valeur de c (`results/csv/e1_v1_summary.csv`) :

- nombre de mois marqués, comparé au nombre attendu c × n (taux de marquage réel) ;
- stabilité de l'IF sur 20 graines (ensemble A) : nombre minimal et maximal de mois marqués, indice de Jaccard moyen entre paires de graines (convention du code : 1,0 si les deux ensembles sont vides), et fréquence de marquage de chaque mois (`if_freq_seeds_*`) ;
- signe des résidus des mois marqués et répartition dans le temps (indicatifs, calculés à partir des CSV).

Aucune comparaison avec une autre méthode n'est faite dans ce dossier ; les résultats décrivent le comportement de l'IF V1 seule.

## 10. Reproduction
Depuis le dossier `M2_imen/` :
```bash
python -m pip install -r requirements.txt
python src/data_validation.py
python src/residuals.py
python src/isolation_forest.py        # environ 11 à 15 minutes sur un seul cœur
python src/export_contract.py
python tests/test_data_and_methods.py
python tests/test_contract.py
```
Dépendances : pandas, numpy, scikit-learn, matplotlib, openpyxl. Versions utilisées pour vérifier la reproduction : Python 3.12.3, pandas 3.0.6, numpy 2.5.4, scikit-learn 1.9.1, matplotlib 3.11.2, openpyxl 3.1.5. Les scripts retrouvent leurs fichiers à partir de leur propre emplacement : ils fonctionnent quel que soit le dossier courant.

## 11. Ajouts : flags, injection d'anomalies, sorties du contrat
- **Flags** (`data_flag`, `provenance_flag`, `data_note`) calculés dans `data_validation.py`, propagés jusqu'aux CSV d'E1 (voir D8).
- **Injection** : pour la graine principale, chaque mois évalué est aussi scoré avec sa valeur réelle × (1 ± 5, 10, 20 %) (`e1_v1_injection_scores_*.csv`). `export_contract.py` tire 1000 fois 20 % des mois à « injecter » et calcule précision, rappel, F1 et fausses alertes (D10). Le modèle et le seuil sont ceux du passé propre ; chaque injection est évaluée seule.
- **Sorties du contrat** : alerte = IF à c = 5 % ; gravité `high` si marqué aussi à c = 2 % ; `n_detectors` = 0 ou 1 (vote 2/3 à l'intégration) ; colonnes non calculables vides (D9).
