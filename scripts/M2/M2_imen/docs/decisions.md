# Journal des décisions — Model 2 (M2_imen), partie Isolation Forest

## D1 — Nettoyage des données
- **Données brutes** : `data/external/` (copies des fichiers d'origine, jamais modifiées).
- **Production** : 225 mois (2007-10 → 2026-06), sans trou, doublon ni valeur manquante, aucune valeur modifiée. Neuf mois (2015-10 → 2016-06) ont « — » comme source dans le fichier brut : ils sont conservés, leur provenance reste à documenter.
- **Consommation** : 207 mois (2005-01 → 2022-03), sans trou ni doublon. Une valeur est jugée **invalide** si elle est ≤ 0 ou supérieure à 5 fois la médiane de son année. Quatre valeurs sont concernées et **imputées** par la moyenne du même mois des années n−1 et n+1 :

  | Mois | Valeur d'origine (GWh) | Valeur imputée (GWh) |
  |---|---|---|
  | 2016-01 | 0 | 1 211,57 |
  | 2016-08 | 0 | 1 465,84 |
  | 2016-09 | 11 152,10 | 1 330,57 |
  | 2020-04 | −260,3 | 1 249,38 |

- **Six valeurs suspectes** sont conservées sans modification : 2012-02, 2012-03, 2016-02, 2018-11, 2018-12, 2020-05 (rapport à la médiane annuelle hors [0,70 ; 1,35]). Il peut s'agir d'erreurs de données ou de comportements réels ; aucune hypothèse n'est confirmée.
- Les fichiers `data/processed/*_monthly_clean.csv` portent désormais la valeur nettoyée **et** `data_flag`, `provenance_flag`, `data_note`, `source`, `raw_row` (voir D8). Les listes de mois écrites en dur ont été supprimées ; un test de régression vérifie que les flags retrouvent exactement les 4 mois imputés et les 6 mois suspects ci-dessus.
- Observation (audit, hypothèse NON vérifiée dans les sources) : les mois imputés/suspects vont par paires de mois voisins (2012-02/03, 2016-01/02, 2016-08/09, 2018-11/12, 2020-04/05) ; plusieurs sommes de paires correspondent à ≈ 2 mois normaux (ex. 2016-02 = 2366 GWh ≈ janvier + février), ce qui évoque un report d'un mois sur l'autre plutôt qu'un événement. Ces mois sont donc plutôt à lire comme un problème de données. Conséquence : pour 2020-04 la valeur imputée (1249 GWh) est probablement trop haute et le confinement n'est pas évaluable en consommation (la production, elle, baisse de 17 % en 2020-04).
- Limites : l'imputation utilise l'année suivante (information future) ; l'imputation de 2020-04 (confinement Covid-19) a pu effacer un événement réel (voir observation ci-dessus) ; la règle de détection utilise la médiane de toute l'année, ce qui convient à un contrôle qualité mais pas à une détection en temps réel.

## D2 — Règle anti-fuite temporelle
- **Constat.** Une valeur imputée d contient l'information x[d+12]. Elle entre dans les valeurs attendues des mois suivants (le résidu d'un mois dépend des 48 mois précédents). Ce risque concerne aussi les lignes d'apprentissage, pas seulement le mois évalué : une première formulation du protocole ne considérait que le mois évalué, ce qui était inexact.
- **Règle.** À l'instant de décision t, le résidu du mois s ≤ t est exclu si une imputation d vérifie `s − 48 mois ≤ d ≤ s − 1 mois` et `d + 12 mois ≥ t`. Elle s'applique à l'évaluation (s = t) et à l'apprentissage (s < t). La fenêtre de 48 mois est une borne supérieure prudente de la dépendance du calcul (12 + 3 × 12 mois).
- **Vérification.** Test bout-en-bout (`tests/test_data_and_methods.py`) : pour 147 instants t (2010-01 → 2022-03), les valeurs brutes postérieures ou égales à t sont multipliées par 1,5, puis le nettoyage et les résidus sont recalculés. Résultat : 48 violations avec l'ancienne règle, 0 avec D2.
- **Conséquence.** Les ensembles évaluables de la consommation passent à 71 mois (A) et 78 mois (B) ; la production est inchangée (150 et 153).
- **Réserves.** Le test couvre une seule perturbation et la consommation uniquement ; il ne démontre pas l'absence de toute dépendance au futur. Les étiquettes de qualité (suspect, imputé) sont rétrospectives et servent à sélectionner les mois, pas à alimenter le modèle. Pour une future variante V3, la règle devra être étendue aux trois mois de retard.

## D3 — Valeur attendue causale
- Attendu(t) = médiane des 12 mois précédents × médiane des indices saisonniers des mois correspondants des 3 années précédentes (au moins 2 indices). Il faut 36 mois d'historique. Cette méthode est **causale** (aucune donnée de t ni postérieure).
- Contrôle descriptif : MAPE de 5,41 % pour la consommation (135 mois) et 4,30 % pour la production (189 mois), contre respectivement 5,90 % et 5,17 % pour « même mois l'an dernier ». Ces mois ne sont pas ceux d'E1 et ce calcul n'applique pas la règle D2.
- Limites : ni météo ni calendrier (Ramadan) ; la période Covid-19 affecte les références de 2021-2022. Les paramètres (3 années, médiane sur 12 mois) ont été choisis en connaissant l'ensemble des données.

## D4 — Traitement des mois signalés
- Pour l'expérience principale, seuls les mois `data_flag = ok` sont évalués et utilisés pour l'apprentissage. Les valeurs imputées ne sont jamais considérées comme des observations réelles, et les valeurs suspectes ne sont pas des anomalies connues : elles ne servent pas d'étiquettes.
- Les suspects restent toutefois dans les fenêtres de calcul de la valeur attendue : 61 des 71 mois évalués de la consommation (ensemble A) en ont au moins un dans leurs 48 mois précédents (calcul indicatif à partir des CSV). Leur influence n'est pas mesurée.
- Les valeurs invalides, imputées et suspectes restent dans les CSV avec leur `data_flag`, pour des expériences complémentaires (E2 : influence sur l'apprentissage ; E3 : diagnostic de qualité des données), **non réalisées à ce jour**.

## D5 — Protocole E1 (Isolation Forest V1)
- Variable : `residual_pct` seul (V1). Walk-forward avec fenêtre d'apprentissage croissante, au moins 36 lignes, ré-entraînement mensuel.
- Seuil : quantile (1 − c) des scores d'apprentissage, c ∈ {2 %, 5 %, 10 %}, jamais calculé avec le mois évalué.
- Ensemble A (principal, compatible V2/V3, 20 graines) et ensemble B (complémentaire, V1 seul, une graine).
- IF : 200 arbres, `max_samples='auto'`, `contamination='auto'` (sans effet), graine principale 42 ; stabilité sur 20 graines (42 à 61) pour l'ensemble A.

## D6 — E1 retenue comme baseline Isolation Forest
- E1 est adoptée comme **référence de comparaison** pour les variantes futures de l'Isolation Forest (V2, V3, V4), et non comme méthode validée de détection d'anomalies.
- Les mois marqués sont des **candidats** ; aucun n'est une anomalie confirmée.
- Points ouverts : calibration des seuils (le taux réel de marquage dépasse c en production) ; V2, V3, V4 ; E2, E3 ; anomalies synthétiques (injection de pics, par exemple à chaque mois évaluable, et de décalages sur 3 mois) ; explication des mois candidats avec des données météo et de calendrier ; documentation de la provenance des données.

## D7 — Périmètre de ce dossier : Isolation Forest uniquement
- Ce dossier est consacré à l'Isolation Forest. La méthode statistique de référence (MAD) relève d'une autre membre du groupe : elle n'est ni implémentée ni comparée ici.
- Conséquence : aucune conclusion d'équivalence, d'infériorité ou de supériorité de l'Isolation Forest par rapport à une autre méthode n'est formulée dans ce dossier. Les résultats d'E1 décrivent uniquement le comportement de l'IF V1.
- Les scores, seuils, drapeaux et statistiques d'Isolation Forest sont inchangés par ce retrait (vérification dans `docs/experiments_log.md`).

## D8 — Flags de qualité et de provenance dans les données traitées
- `data_validation.py` écrit `data_flag` (ok / imputed_value / suspect_value), `provenance_flag`, `data_note`, `source`, `raw_row` dans `data/processed/*.csv` ; `residuals.py` et `isolation_forest.py` les lisent (une seule source de vérité).
- `provenance_flag = non_raw_precision` : les 12 valeurs de consommation de **2021** ont plus de 2 décimales (toutes les autres ≤ 2) : valeurs probablement calculées ou estimées, source primaire à retrouver ; la feuille « Sources » du fichier brut contient encore « [Compléter : producteur, date de consultation, URL] ». Ces mois ne sont **pas** exclus (les résultats d'E1 restent inchangés) mais toute alerte sur 2021 (2021-06) est marquée `TO_REVIEW_DATA_FIRST`.
- `provisional_ins` (consommation 2022-01 → 03) et `source_missing` (production 2015-10 → 2016-06).
- `data_note` signale les paires de mois voisins douteux (hypothèse non vérifiée, voir D1).
- Vérification : après ce changement, résidus et scores d'E1 sont **identiques** à la version précédente (seule la colonne `provenance_flag` est ajoutée aux fichiers de scores).

## D9 — Sorties au format du contrat de l'équipe (PDF du 4 nov. 2026)
- `src/export_contract.py` produit `results/contract/` (voir `docs/data_dictionary.md` et `docs/pdf_compliance.md`) : `anomalies_tunisia.csv` (consommation), `anomalies_tunisia_production.csv`, `diagnostic_alerts.csv`, `evidence.csv`, `detection_performance.csv`, `known_events_check.csv`, `run_metadata.json`.
- `run_id = m2if-<hash des fichiers bruts>-s42` ; `dataset_version` = SHA-256 (12 car.) des deux fichiers bruts ; `model_version = m2-isolation-forest-v1.1.0`.
- Statut PARTIAL pour les fichiers d'anomalies, d'alertes et de preuves : `z_robust`, `explained_share` et le type météo/événement ne peuvent pas être calculés ici. Les colonnes non calculables sont **vides**, jamais 0.
- Alerte officielle = IF à c = 5 % (graine 42). Gravité : `high` si marqué aussi à c = 2 %, `medium` sinon. `n_detectors` ne compte que ce module (0 ou 1) ; le vote 2 sur 3 se fera à l'intégration. `energy_balance.csv` n'est pas produit (pas de données STEG).
- Les preuves (`evidence.csv`) sont la **provenance** des données (document, ligne du fichier brut) ; la page n'est pas documentée.

## D10 — Test par injection d'anomalies synthétiques
- Pour chaque mois évalué (ensemble A, graine 42), la valeur réelle est aussi scorée multipliée par (1 ± 5, 10, 20 %) avec le modèle et le seuil appris sur le passé propre. 1000 tirages : 20 % des mois reçoivent l'injection, les autres restent réels ; précision, rappel, F1 et taux de fausses alertes sont moyennés (`detection_performance.csv`).
- Limites : chaque pic est injecté **seul** dans un historique propre (optimiste pour des anomalies groupées ou persistantes) ; un mois réel marqué compte comme fausse alerte (il peut être une vraie anomalie) ; la graine principale seule est utilisée.

## D11 — Alignement avec le PDF et jeu de données
- Le PDF demande d'utiliser les données Ember (78 mois). Ce dossier garde sa propre série (consommation 2005–2022, production 2007–2026) : choix **à confirmer en réunion**. Le recouvrement avec la fenêtre Ember est 2020-01 → 2022-03. Le code peut être relancé sur une autre série pourvu qu'elle ait le même format mensuel.
