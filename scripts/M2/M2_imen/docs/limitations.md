# Limites et précautions scientifiques (à reprendre dans le rapport)

## Statut des résultats
1. **Mois détectés = candidats.** Un mois marqué est inhabituel par rapport à la valeur attendue par notre modèle ; ce n'est pas une anomalie confirmée. Il peut s'agir d'une erreur de données, d'une imperfection du modèle ou d'un événement réel.
2. **Pas d'étiquettes fiables.** Précision, rappel et taux de fausses alertes ne peuvent pas être calculés sur les données réelles. L'analyse se limite aux nombres de mois marqués, à leur écart avec le budget nominal et à la stabilité entre graines.
3. **Aucune validation scientifique de la détection n'est revendiquée.** E1 est une référence pour les variantes d'Isolation Forest, pas une méthode validée.

## Seuils et calibration
4. **c n'est pas un taux garanti.** C'est un budget nominal qui fixe un quantile des scores d'apprentissage. Il n'est ni la proportion réelle d'anomalies ni un taux de détection.
5. **Le taux réel de marquage s'écarte de c.** En production, à c = 5 %, l'IF marque 13,3 % des mois évalués. Le taux augmente aussi avec le temps (production, c = 5 % : 5,6 % jusqu'en 2016 contre 15,8 % ensuite ; calcul indicatif). Une cause possible est l'évolution de la dispersion des résidus ; elle n'est pas démontrée.
6. **Calibration à approfondir** : fenêtre glissante, seuil estimé hors échantillon, seuil en valeur absolue. Les choix de c (2, 5, 10 %) et du minimum de 36 mois sont des conventions.

## Méthode
7. **IF sur une seule variable (V1).** Elle isole les valeurs extrêmes du résidu relatif et ne tient compte ni de l'ordre temporel ni de la saisonnalité. Une valeur ajoutée éventuelle d'autres variables (V2, V3, V4) n'est pas testée. Ce dossier ne compare pas l'Isolation Forest à une autre méthode : aucune conclusion de supériorité ou d'équivalence n'est formulée.
8. **La valeur attendue est approximative** : pas de météo, pas de calendrier (Ramadan). La période Covid-19 contamine les références de 2021-2022. Un résidu élevé peut refléter ces lacunes.
9. **Aucun lien causal n'est établi.** Les explications proposées pour les mois candidats (été, confinement) sont des hypothèses non testées.

## Données
10. **Imputations** : quatre mois de consommation ont été remplacés par une interpolation saisonnière. Ils ne sont pas des observations réelles. L'imputation de 2020-04 peut avoir effacé un effet réel du confinement.
11. **Six valeurs suspectes** non vérifiées dans les sources (INS, data.gov.tn). Elles ne sont ni évaluées ni utilisées pour l'apprentissage, mais restent dans les fenêtres de calcul de la valeur attendue : 61 des 71 mois évalués de la consommation (ensemble A) en ont au moins une dans leurs 48 mois précédents (calcul indicatif). Les médianes limitent leur influence sans l'éliminer ; E2 devrait la mesurer.
12. **Provenance** : neuf mois de production (2015-10 → 2016-06) n'ont pas de source indiquée ; les derniers mois de production (jusqu'à 2026-06) n'ont pas été vérifiés comme définitifs.
13. **Petit échantillon** en consommation (71 mois évalués, aucun en 2016), ce qui rend les résultats fragiles (3 à 5 mois marqués selon la graine à c = 5 %).

## Fuite temporelle
14. **La règle D2 réduit le risque de fuite mais ne l'exclut pas sans réserve.** Le test empirique (48 violations avec l'ancienne règle, 0 avec D2 sur 147 instants) porte sur une seule perturbation (valeurs brutes futures multipliées par 1,5) et sur la consommation.
15. **Étiquettes de qualité rétrospectives** (suspect, imputé) : elles sélectionnent les mois, pas le modèle, mais elles ont été définies avec toute la série.
16. **Choix méthodologiques faits en connaissant les données** (paramètres de la valeur attendue, seuils de nettoyage) : risque de choix optimistes, à signaler.
17. **Pour V3**, la règle anti-fuite devra être étendue aux trois mois de retard (non réalisé).

## Reproductibilité
18. Résultats vérifiés avec scikit-learn 1.9.1 et les graines 42 à 61 ; un autre environnement peut donner des écarts. Les flags (imputé, suspect, provenance) sont calculés par `data_validation.py` et vérifiés par un test de régression sur les mois documentés.
19. Plusieurs indications du rapport ne proviennent pas d'un script versionné : les taux de marquage avant et après 2017, la répartition annuelle des mois évalués en consommation et le nombre de mois évalués contenant un suspect dans leurs 48 mois précédents. Elles sont à présenter comme indicatives, ou à recalculer par un script avant d'être citées comme résultats.

## Paragraphe prêt à intégrer au rapport
« L'expérience E1 applique l'Isolation Forest au résidu relatif mensuel de la consommation et de la production d'électricité, en walk-forward : à chaque mois, le modèle et le seuil sont estimés uniquement sur des mois antérieurs. Les seuils sont des budgets de marquage fixés sur les scores d'apprentissage ; ils ne correspondent ni à un taux réel d'anomalies ni à un taux de détection garanti, et le taux réel de marquage s'en écarte, notamment pour la production. Les mois marqués sont des candidats à examiner, non des anomalies confirmées : en l'absence d'étiquettes fiables, aucune performance de détection ne peut être revendiquée. Une règle d'exclusion limite l'utilisation d'information future liée à l'imputation de quatre mois de consommation ; elle a été vérifiée par un test empirique, avec les réserves indiquées. La stabilité entre 20 graines est bonne pour la production et plus limitée pour la consommation. E1 constitue une référence pour les variantes ultérieures d'Isolation Forest. »

## Ajouts (audit et alignement sur le PDF)
20. **Consommation 2021 : valeurs probablement non brutes.** Les 12 valeurs de 2021 ont plus de 2 décimales (les autres ≤ 2) ; la source primaire n'est pas documentée (« [Compléter…] » dans le fichier brut). Le candidat **2021-06** est donc fragile (`TO_REVIEW_DATA_FIRST`) : à vérifier avant toute interprétation.
21. **Mois douteux par paires.** Les mois imputés/suspects sont voisins deux à deux ; plusieurs sommes de paires valent ≈ 2 mois normaux. Hypothèse (non vérifiée) : report d'un mois sur l'autre. L'anomalie « confinement 2020 » n'est pas évaluable en consommation (2020-04 imputé à 1249 GWh, probablement trop haut ; 2020-05 suspect) ; elle est détectée en production (2020-04 : −17,3 %, marqué par 20 graines sur 20).
22. **Production ≠ consommation** : la production inclut exports et pertes (rapport consommation/production entre 0,45 et 1,78 selon les mois). Un mois de production marqué n'est pas une anomalie de consommation ; la série du projet est la consommation.
23. **Test par injection** : pics isolés dans un historique propre (optimiste pour des anomalies persistantes) ; un mois réel marqué compte comme fausse alerte ; graine principale seule. Ce n'est pas une performance sur de vraies anomalies (pas d'étiquettes).
24. **Détection sans explication.** Aucune météo ni calendrier d'événements : tous les types sont `unexplained`, `z_robust` et `explained_share` sont vides, le statut des fichiers d'anomalies est PARTIAL. Le diagnostic (événement, météo) reste à faire à l'intégration.
25. **Série différente de celle du PDF** (Ember, 78 mois) : recouvrement 2020-01 → 2022-03 seulement ; définitions différentes (data.gov.tn HT+MT+BT contre demande nationale Ember). À trancher en réunion.
26. **L'IF univariée détecte des valeurs extrêmes du résidu** (corrélation de Spearman ≈ 0,83 à 0,85 entre `if_score` et |résidu − médiane|) ; la version multivariée du PDF (température, degrés-jours, Ramadan, jours ouvrés) n'est pas possible sans ces données.
27. **Taux de marquage supérieur à c en production** probablement lié à une dispersion des résidus croissante (écart-type annuel : ≈ 2,4 % en 2015, ≈ 11 % en 2023, calcul indicatif à partir des CSV). Le seuil appris sur le passé devient trop bas ; une calibration par fenêtre glissante ou sur résidu normalisé reste à tester. C'est pourquoi `detection_performance.csv` donne aussi les fausses alertes par valeur de c.
