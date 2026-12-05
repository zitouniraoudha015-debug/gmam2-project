# 01 — Inventaire et compréhension des 3 détecteurs M2


## 1. Fichiers pertinents

| Détecteur | Résultats (entrée de la fusion) | Docs / code |
|---|---|---|
| **IF** | `M2/M2_imen/results/contract/anomalies_tunisia.csv` (conso, 71 lignes) ; `anomalies_tunisia_production.csv` (prod, 150) ; `detection_performance.csv` ; `diagnostic_alerts.csv` ; `run_metadata.json` ; `results/csv/e1_v1_*` | `src/isolation_forest.py`, `export_contract.py`, `docs/methodology.md`, `limitations.md`, `decisions.md` |
| **STL** | `M2/STL_decomposition/output/{consumption,production}/detector_stl.csv` (225 lignes chacun), `detection_performance_stl.csv`, `run_info_stl.json` | `README.md`, code `STL_decomposition/*.py` |
| **Z robuste** | `M2/z_robust/output_consumption_z_robust.xlsx` (feuille `detecteur1`, 207 l.), `output_production_z_robust.xlsx` (`Sheet1`, 225 l.) | **Aucun code, aucun README** |



## 2. Fonctionnement réel de chaque détecteur

**Isolation Forest (IF)** — 200 arbres, walk-forward strict : pour chaque mois t, entraînement sur le passé seulement (min 36 mois), seuil = quantile (1−c) des scores d'entraînement, t marqué si score > seuil. Alerte du contrat = c = 5 %. `alert_if_c02` / `alert_if_c10` = autres budgets (2 %/10 %). Règle anti-fuite D2 + exclusion des mois dont la référence est marquée ⇒ **couverture partielle**. Le score `if_score` est **propre à chaque mois** (seuil variable `if_threshold`) → non comparable en échelle à un z. Le doc précise : *« mois candidats », pas de vraies anomalies*.

**STL** — STL robuste (période 12, seasonal 13) sur la série seule (sans covariables). Résidu → `z_robust = 0.6745·(r − médiane)/MAD`. `medium` si |z|>2, `strong` si |z|>3 ; **`alert_stl` = True pour medium OU strong**. 5 mois de conso `corrected_unverified` → `alert_level = not_evaluated`, `alert_stl` vide.

**Z robuste** — colonnes `Residu`, `Z_robuste`, `Anomalie`. D'après les données : seuil effectif **|Z| ≈ 3,5** (min |Z| des mois marqués = 3,57 ; max |Z| des non marqués = 3,45). ⚠ La colonne **`Seuil` n'est PAS un seuil** : c'est une valeur attendue (`Residu = Conso − Seuil`). Méthode exacte du « Seuil » (fenêtre ?) **non documentée**.

⚠ Même nom ≠ même sens : `z_robust` (STL, seuil 2) vs `Z_robuste` (détecteur Z, seuil 3,5) ; `alert_*` IF = quantile de scores, STL/Z = seuil sur z.

## 3. Disponibilité par mois (voir `01_disponibilite_par_mois.csv`)

| Série | Période union | IF | STL | Z |
|---|---|---|---|---|
| Consommation | 2005-01 → 2026-06 (258 mois) | 2011-04→2022-03, **71 mois** (trous internes) | 2007-10→2026-06, 225 mois dont **5 non évalués** → 220 | 2005-01→2022-03, 207 mois |
| Production | 2007-10 → 2026-06 (225 mois) | 2014-01→2026-06, **150 mois** (continu) | 225 | 225 |

Motifs de combinaison (I=IF, S=STL, Z) :

| Disponibles | Consommation | Production |
|---|---|---|
| I+S+Z (3) | 71 | 150 |
| S+Z (2) | 98 | 75 (2007-10→2013-12) |
| 1 seul | **89** (51 STL seul après 2022-03 ; 38 Z seul avant 2007-10) | 0 |
| Aucun | 0 dans l'union ; à traiter pour les 5 mois STL `not_evaluated` hors Z | 0 |

Points d'attention :
- Consommation 2022-04→2026-06 : seul STL, sur une série **proxy** (`proxy_generation_equivalent` : production ≈ demande Ember), pas de la consommation observée.
- Consommation : pour 89 mois, **le vote 2/3 est mathématiquement impossible**.
- Trous IF internes en conso (ex. 2012-02→06, 2013-02/03, 2014-02/03…) : mois exclus (anti-fuite/références), **pas des mois normaux**.

## 4. Accord entre détecteurs (mois communs aux 3)

| | IF | STL | Z |
|---|---|---|---|
| Conso (71 mois) : nb flagués | 3 | 11 | 4 |
| Prod (150 mois) : nb flagués | 20 | 26 | 6 |

- Conso : IF presque indépendant de STL/Z (φ ≈ 0,1 et −0,05) ; 0 mois flagué par les 3 ; 3 mois par ≥2.
- Prod : φ ≈ 0,4–0,5 entre paires ; 5 mois par les 3 ; 14 par ≥2.
- **STL vs Z : corr des z = 0,83 (conso) et 0,90 (prod)**. Z ne flague (prod) que des mois déjà flagués par STL (Z seul = 0). ⇒ **forte dépendance** (même logique résidu + MAD), vote majoritaire naïf = double comptage probable.

## 5. Métriques de performance existantes (NON comparables)

| | IF | STL |
|---|---|---|
| Protocole | 1000 tirages, 20 % des mois injectés, signes ± | 100 tirages, 8 % des mois injectés, **positifs seulement** |
| Population | uniquement mois évalués par IF (71 / 150) | tous mois éligibles, COVID 2020-03→06 exclu |
| Règle | c = 5 % | medium_or_strong (|z|>2) ou strong (|z|>3) |
| Exemple +10 % conso : P / R / F1 | 0,66 / 0,35 / 0,45 | 0,20 / 0,34 / 0,25 |
| Exemple +10 % prod | 0,51 / 0,58 / 0,54 | 0,37 / 0,57 / 0,45 |
| Z robuste | **aucune métrique fournie** | |

Ce sont des **tests d'injection**, pas une précision réelle (pas de labels). Protocoles, populations et prévalences différents → aucun classement des détecteurs n'est valide à partir de ces chiffres. Pas de fichier d'« événements connus » exploitable trouvé (seulement COVID 2020-03→06 mentionné dans STL/decisions).
