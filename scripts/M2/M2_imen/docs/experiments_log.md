# Journal des expériences — Model 2 / Isolation Forest

## E0 — Valeur attendue causale et résidus (préparatoire)
- Code : `src/expected_values.py`, `src/residuals.py` ; sorties : `results/csv/residus_*.csv`, `results/figures/expected_vs_actual.png`.
- Résultat descriptif : MAPE de 5,41 % (consommation) et 4,30 % (production), contre 5,90 % et 5,17 % pour « même mois l'an dernier » (voir D3).
- Statut : adoptée comme entrée d'E1 (résidus inchangés).

## E1 — Isolation Forest V1, walk-forward (baseline)
- **Exécution** : environ 11 à 14 minutes sur un cœur (20 graines). Environnement de vérification : Python 3.12.3, scikit-learn 1.9.1, pandas 3.0.6, numpy 2.5.4.
- **Code** : `src/isolation_forest.py` ; audit : `tests/test_data_and_methods.py`.
- **Question** : comment se comporte l'Isolation Forest appliquée à `residual_pct` seul, en validation temporelle stricte : nombre de mois marqués par rapport au budget nominal c, et stabilité entre graines ?
- **Protocole** : walk-forward à fenêtre croissante (au moins 36 lignes) ; seuil = quantile (1 − c) des scores d'apprentissage, c ∈ {2 %, 5 %, 10 %} ; IF avec 200 arbres, graine principale 42, et 20 graines (42 à 61) pour la stabilité (ensemble A) ; règle anti-fuite D2.
- **Données** :
  - ensemble A (principal) : consommation 71 mois (2011-04 → 2022-03), production 150 mois (2014-01 → 2026-06) ;
  - ensemble B (complémentaire, une graine) : consommation 78 mois (2011-01 → 2022-03), production 153 mois (2013-10 → 2026-06).
- **Sorties** : `results/csv/e1_v1_scores_{consommation,production}_{A_commun,B_large}.csv`, `results/csv/e1_v1_summary.csv`, `results/figures/e1_v1_{consommation,production}.png`, `results/reports/e1_results_interpretation.md`.
- **Résultats principaux** (détail dans `results/reports/e1_results_interpretation.md`) :
  - consommation A : 0, 3 et 6 mois marqués pour c = 2, 5 et 10 % (attendus : 1,4 ; 3,6 ; 7,1) ;
  - production A : 8, 20 et 35 mois marqués (attendus : 3,0 ; 7,5 ; 15,0), soit un taux réel de 5,3 %, 13,3 % et 23,3 % ;
  - stabilité (20 graines, c = 5 %) : 3 à 5 mois marqués en consommation (Jaccard moyen 0,789), 19 à 24 en production (Jaccard moyen 0,900) ;
  - le taux réel de marquage augmente avec le temps (production, c = 5 % : 5,6 % jusqu'en 2016 contre 15,8 % ensuite ; indicatif).
- **Vérification anti-fuite** : 48 violations avec l'ancienne règle, 0 avec D2, sur 147 instants (voir D2).
- **Retrait de la composante MAD** (périmètre, voir D7) : le code, les colonnes `mad_*` et les comparaisons ont été retirés du script, des CSV, de la figure et des documents. Le script a été relancé en entier ; sur les quatre fichiers de scores, les 15 colonnes conservées (score, seuils, drapeaux, fréquences sur 20 graines, résidus, signe, `data_flag`, `n_train`) sont **identiques** à la version précédente, ainsi que les colonnes d'Isolation Forest de `e1_v1_summary.csv`.
- **Conclusion** : l'IF V1 produit des listes de mois candidats stables en production et plus fragiles en consommation (petit échantillon). Le taux réel de marquage dépasse le budget c en production et croît avec le temps : la calibration des seuils reste à approfondir. Les mois marqués sont des candidats, non des anomalies confirmées. Aucune comparaison avec une autre méthode n'est faite dans ce dossier.
- **Écarts avec le protocole annoncé initialement** : consommation 71 et 78 mois au lieu de 83 et 99 (effet de D2).

## Prévu, non réalisé
V2, V3, V4 (V2 multivarié exige météo et calendrier) ; E2 (influence des mois imputés et suspects sur l'apprentissage) ; E3 (diagnostic des mois suspects, notamment les paires et 2021) ; étude de la calibration des seuils (fenêtre glissante, résidu normalisé) ; diagnostic événement/météo ; `energy_balance.csv`.

## E1b — Réexécution après alignement sur le contrat (flags, injection, export)
- Le script a été relancé en entier (20 graines). Résidus, scores, seuils, drapeaux et `e1_v1_summary.csv` sont **identiques** à E1 ; seule la colonne `provenance_flag` s'ajoute aux fichiers de scores.
- Nouveau : `e1_v1_injection_scores_*.csv`, `results/contract/*` (D9, D10).
- **Test par injection (graine 42, c = 5 %, 1000 tirages, 20 % des mois injectés)** — rappel / précision / fausses alertes :
  - consommation : +5 % → rappel 0,16, précision 0,45 ; +10 % → 0,30 / 0,62 ; +20 % → 0,80 / 0,83 ; −20 % → 0,96 / 0,85 ; fausses alertes 4,2 % ;
  - production : +10 % → 0,44 / 0,45 ; +20 % → 0,95 / 0,64 ; fausses alertes 13,4 %.
  - Lecture : les écarts de ±5 % sont presque indétectables ; ±20 % sont détectés ; en production, c = 5 % produit beaucoup de fausses alertes (cf. calibration).
- **Confinement 2020** : en production, 2020-04 est marqué (−17,3 %, 20 graines sur 20) ; en consommation, 2020-04 (imputé) et 2020-05 (suspect) ne sont pas évalués, et 2020-03 est marqué par 45 % des graines seulement.
