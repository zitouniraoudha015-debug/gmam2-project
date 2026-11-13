# E1 — Résultats et interprétation (Isolation Forest V1, walk-forward)

Source des chiffres : `results/csv/e1_v1_summary.csv` et `results/csv/e1_v1_scores_*.csv` (sauf mention « indicatif », pour les calculs faits à partir des CSV sans script versionné). Les mois marqués sont des **candidats** ; aucun n'est une anomalie confirmée. Ce rapport décrit uniquement le comportement de l'Isolation Forest V1 : aucune comparaison avec une autre méthode n'est faite ici.

## 1. Résultats chiffrés — ensemble A (principal)

### Consommation (71 mois évalués, 2011-04 → 2022-03)

| c | Marquages attendus (c × n) | Mois marqués (graine 42) | Taux réel |
|---|---|---|---|
| 2 % | 1,4 | 0 | 0,0 % |
| 5 % | 3,6 | 3 | 4,2 % |
| 10 % | 7,1 | 6 | 8,5 % |

### Production (150 mois évalués, 2014-01 → 2026-06)

| c | Marquages attendus (c × n) | Mois marqués (graine 42) | Taux réel |
|---|---|---|---|
| 2 % | 3,0 | 8 | 5,3 % |
| 5 % | 7,5 | 20 | 13,3 % |
| 10 % | 15,0 | 35 | 23,3 % |

### Stabilité sur 20 graines (graines 42 à 61)

| Série | c | Mois marqués (min – max) | Jaccard moyen entre graines |
|---|---|---|---|
| Consommation | 2 % | 0 – 0 | 1,000 (ensembles vides) |
| Consommation | 5 % | 3 – 5 | 0,789 |
| Consommation | 10 % | 5 – 6 | 0,926 |
| Production | 2 % | 8 – 8 | 1,000 |
| Production | 5 % | 19 – 24 | 0,900 |
| Production | 10 % | 33 – 36 | 0,952 |

## 2. Résultats chiffrés — ensemble B (large, graine 42)

| Série | n évalués | c | Attendus | Mois marqués | Taux réel |
|---|---|---|---|---|---|
| Consommation | 78 | 2 % | 1,6 | 0 | 0,0 % |
| Consommation | 78 | 5 % | 3,9 | 5 | 6,4 % |
| Consommation | 78 | 10 % | 7,8 | 6 | 7,7 % |
| Production | 153 | 2 % | 3,1 | 8 | 5,2 % |
| Production | 153 | 5 % | 7,7 | 22 | 14,4 % |
| Production | 153 | 10 % | 15,3 | 35 | 22,9 % |

La stabilité entre graines n'est pas calculée pour l'ensemble B.

## 3. Mois candidats (ensemble A, c = 5 %, graine 42)

- **Consommation** (3 mois) : 2011-08 (résidu négatif), 2019-10 et 2021-06 (résidus positifs). Deux autres mois, 2018-10 et 2020-03, sont marqués par une partie des graines seulement (respectivement 35 % et 45 %).
- **Production** (20 mois) : 2014-09, 2016-12, 2018-07, 2018-08, 2019-06, 2019-07, 2019-08, 2019-10, 2020-04, 2020-09, 2021-07, 2022-01, 2022-02, 2022-06, 2023-05, 2023-07, 2023-09, 2023-10, 2025-11, 2025-12. Douze ont un résidu positif et huit un résidu négatif (indicatif). Dix-sept sont marqués par les 20 graines ; 2016-12, 2019-06 et 2019-10 le sont par 19 graines sur 20. Six autres mois sont marqués par une partie des graines seulement (2015-10, 2016-09, 2019-01, 2019-09, 2022-12, 2023-04).

Avertissement de provenance : **2021-06** (consommation) provient d'une année dont les 12 valeurs ont plus de 2 décimales (probablement estimées) ; ce candidat est marqué `TO_REVIEW_DATA_FIRST` et doit être vérifié avant toute interprétation. À l'inverse, 2019-10 est marqué dans les deux séries (consommation 20 graines sur 20, production 19 sur 20), ce qui rend moins plausible une simple erreur de saisie — sans identifier une cause.

Hypothèses à examiner, **non testées ici** (pas de données météo ni de calendrier) : plusieurs mois à résidu positif de la production sont estivaux (2018-07, 2019-06 à 2019-08, 2023-07), ce qui peut refléter une sensibilité à la chaleur ou une imperfection de la valeur attendue en été ; 2020-04 (résidu négatif) coïncide avec la période de restrictions liées à la Covid-19. Aucune explication n'a été examinée pour la consommation.

## 4. Interprétation

**Consommation.** Très peu de mois sont marqués (au plus 6 sur 71), et aucun à c = 2 %. À c = 5 %, le nombre de mois marqués varie de 3 à 5 selon la graine (Jaccard moyen de 0,789) : une partie de la liste dépend de la graine, et les mois 2018-10 et 2020-03 sont des cas limites. L'effectif est petit et inégalement réparti dans le temps (aucun mois évalué en 2016) : ces résultats sont indicatifs.

**Production.** L'Isolation Forest marque nettement plus de mois que le budget nominal à chaque valeur de c (8 pour 3 attendus, 20 pour 7,5, 35 pour 15). La liste est stable entre graines (Jaccard moyen de 0,90 à 1,00). Les mois marqués comprennent des résidus positifs et négatifs, ce qui est cohérent avec un score qui ne tient pas compte du signe.

**Budget nominal et taux réel.** Le taux de marquage réel dépasse c en production, surtout à c = 5 % (13,3 %) et à c = 10 % (23,3 %). Il augmente aussi avec le temps (indicatif, calculé à partir des CSV, ensemble A) :

| Série | c | Mois jusqu'en 2016 | Mois à partir de 2017 |
|---|---|---|---|
| Production | 5 % | 5,6 % (36 mois) | 15,8 % (114 mois) |
| Production | 10 % | 11,1 % | 27,2 % |
| Consommation | 5 % | 2,2 % (46 mois) | 8,0 % (25 mois) |
| Consommation | 10 % | 2,2 % | 20,0 % |

Cela suggère que la dispersion des résidus évolue dans le temps et qu'un seuil appris sur le passé devient trop bas. Cette explication n'est pas démontrée : la distribution peut aussi avoir des queues lourdes, les valeurs attendues peuvent se dégrader, ou le seuil, calculé sur des scores d'apprentissage, peut différer de celui qui s'appliquerait à des points hors échantillon (non testé). Le budget c n'est donc pas un taux garanti, et la calibration reste à approfondir.

**Portée de V1.** Avec une seule variable, l'Isolation Forest isole les valeurs extrêmes du résidu relatif. Ces résultats ne disent pas si ce détecteur fait mieux ou moins bien qu'une autre méthode : cette comparaison n'est pas traitée dans ce dossier. V1 sert de point de départ aux variantes V2, V3 et V4, non réalisées.

## 5. Limites des résultats
- Aucune étiquette fiable : on ne peut pas calculer de précision, de rappel ni de taux de faux positifs.
- Seuils expérimentaux : c est un budget nominal, non un taux de détection garanti ; le taux réel de marquage s'en écarte (surtout en production) et varie dans le temps.
- Petit échantillon en consommation (71 mois), non uniforme dans le temps ; liste partiellement dépendante de la graine à c = 5 %.
- Calibration des seuils non approfondie (fenêtre glissante, seuil basé sur des scores hors échantillon non testés).
- Les mois marqués dépendent de la méthode de calcul de la valeur attendue et peuvent refléter ses imperfections (météo, calendrier, Covid-19) autant que des événements réels.
- La règle anti-fuite D2 est vérifiée par un test empirique, avec des réserves (voir `docs/limitations.md`).
- Un autre environnement logiciel peut donner des scores légèrement différents de ceux obtenus avec scikit-learn 1.9.1.

## 6. Test par injection d'anomalies et confinement de 2020
Source : `results/contract/detection_performance.csv` et `known_events_check.csv` (graine 42, c = 5 %, 1000 tirages, 20 % des mois injectés ; chaque pic est injecté seul dans un historique propre).

| Série | Injection | Rappel | Précision | Fausses alertes |
|---|---|---|---|---|
| Consommation | +5 % | 0,16 | 0,45 | 4,2 % |
| Consommation | +10 % | 0,30 | 0,62 | 4,2 % |
| Consommation | +20 % | 0,80 | 0,83 | 4,2 % |
| Consommation | −20 % | 0,96 | 0,85 | 4,2 % |
| Production | +10 % | 0,44 | 0,45 | 13,4 % |
| Production | +20 % | 0,95 | 0,64 | 13,4 % |

Lecture : une anomalie de ±5 % est presque indétectable avec ces résidus ; ±20 % est détectée dans la majorité des cas ; en production, le seuil c = 5 % donne beaucoup de fausses alertes (cohérent avec le taux de marquage de 13,3 %). Un mois réel marqué compte comme fausse alerte même s'il est peut-être une vraie anomalie.

**Confinement de 2020 (test du PDF).** Production : 2020-04 est détecté (−17,3 %, 20 graines sur 20). Consommation : non évaluable — 2020-04 est une valeur imputée, 2020-05 une valeur suspecte, et 2020-03 n'est marqué que par 45 % des graines. Le test ne peut donc pas conclure pour la consommation.

## 7. Figures
Les courbes sont interrompues aux mois non évalués (aucun segment ne relie 2015 à 2017 ou 2020 à 2021) ; les mois à provenance douteuse sont ombrés en orange.
