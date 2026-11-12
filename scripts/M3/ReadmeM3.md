# M3 – Benchmark international

> **Question de M3 :** où se situe la Tunisie par rapport à d'autres pays, quels pays lui ressemblent, un choc est-il mondial ou tunisien, et quels pays peuvent servir de **références appuyées par un document** pour la suite du projet (M4, RAG) ?

M3 **ne prévoit rien et ne recommande rien**. Il produit des fichiers de comparaison, calculés une fois, que l'application affiche, que le RAG cite et que M1, M2 et M4 consultent.

| | |
|---|---|
| **Pays comparés** | 14 : Tunisie (pays étudié) + Algérie, Égypte, Libye, Maroc, Jordanie, Turquie, Azerbaïdjan, Moldavie, Italie, Espagne, Thaïlande, Mexique, France |
| **Fenêtre de comparaison** | 2010–2024 (retenue parce que tous les indicateurs clés y ont au moins 80 % des années pour chaque pays) |
| **Indicateurs** | 38, en 4 sources (Ember, OWID, Banque mondiale, calculs TEIP) |
| **Équipe** | Membre A : Sarra · Membre B : Hajer · Membre C : Rawen |
| **Langue** | Les codes (colonnes, `classification`, `status`) restent en anglais ; tout texte affiché à l'écran est dans les colonnes `*_fr`, en français |

---

## 1. Vue d'ensemble : qui produit quoi, qui consomme quoi

![Schéma M3 : qui produit quoi, qui consomme quoi](/scripts/M3/schema_m3.png)

### Qui consomme quoi en un coup d'œil

| Fichier | Application | RAG | M1 | M2 | M4 |
|---|:-:|:-:|:-:|:-:|:-:|
| `country_benchmark` | ✔ | ✔ | | | |
| `country_profiles` | ✔ | ✔ | | | |
| `country_clusters` | ✔ | ✔ | | | ✔ (savoir qui est « comme » la Tunisie) |
| `similarity_ranking` | ✔ | ✔ | | | ✔ |
| `shocks_global_vs_national` | ✔ | ✔ | ✔ | ✔ | |
| `benchmark_forecast_errors` | option | ✔ | ✔ (niveau à battre) | | |
| `country_references` | lecture seule | ✔ | | | ✔ |

---

## 2. Règles communes à tous les fichiers de M3

| Règle | Détail |
|---|---|
| **Clé de jointure** | `country` = code ISO3 (TUN, DZA, EGY, LBY, MAR, JOR, TUR, AZE, MDA, ITA, ESP, THA, MEX, FRA). `country_name` donne le nom anglais. |
| **Traçabilité** | Chaque résultat porte `run_id`, `dataset_version`, `model_version` et `status`. **L'application et le RAG doivent les afficher.** |
| **Statut d'exécution** | `status` ∈ SUCCEEDED, PARTIAL, FAILED (codes anglais, à traduire à l'affichage). Dans `country_references.csv`, la colonne `run_status` joue ce rôle. |
| **Statut d'une référence** | `status` ∈ CANDIDATE, VERIFIED, REJECTED. **Ce statut existe seulement dans `country_references.csv`**, jamais dans les autres fichiers. |
| **Textes en français** | Les colonnes `*_fr` (`group_description_fr`, `summary_fr`, `classification_label_fr`, `comment_fr`, `limits_fr`…) sont prêtes à afficher. Les autres colonnes servent à filtrer et à joindre. |
| **Années provisoires** | Les valeurs de 2025 sont provisoires et hors de la fenêtre de comparaison. |
| **Petit échantillon** | 14 pays : les groupes et les classements sont **indicatifs**. Ne jamais afficher de pourcentage de similarité inventé. |
| **Rien n'est recalculé à l'affichage** | L'application et le RAG lisent les fichiers ; ils ne refont aucun calcul. |

Versions des runs actuels : `m3-20261106T000104Z-668fd845` (A, `dataset_version` 668fd845312a), `m3b-20261106T200237Z-4aed6281` (B), `m3c-20261107T135948Z-c031d102` (C), `m3ref-…` (références). Lire toujours les valeurs dans les colonnes des fichiers.

---

## 3. Membre A – Sarra : les données et les fiches pays

### 3.1 Jeux de données de base construits par A (entrées de M3 et du projet)

| Jeu de données | Contenu exact | Utilité pour M3 et le projet |
|---|---|---|
| **`countries_energy.csv`** | Format long : `country`, `year`, `indicator`, `value`, `unit`, `source_id`, `source_url`, `retrieved_at`, `quality_flag`. 14 pays × 38 indicateurs, 2000–2025, 13 021 lignes. Sources : `ember_yearly` (18 indicateurs), `owid_energy` (7), `teip_derived` (8), `worldbank_wdi` (5). | **Base unique** de toute la comparaison : chaque valeur a son unité, sa source et un indicateur de qualité. Rien n'est calculé sans passer par lui. |
| **`countries_reference.csv`** | 14 lignes : `country`, `country_name`, `region`, `role` (target / comparator), `window_completeness`, `data_gate` (PASS / PARTIAL), `data_gate_reason`. | Liste officielle des pays et **contrôle de qualité des données** : dit si un pays a assez d'indicateurs pour être comparé. |
| **`demand_monthly_countries.csv`** | Demande d'électricité mensuelle et mix, 2020-01 à 2026-06, pour les pays avec une série mensuelle chez Ember (11 pays ; Algérie, Libye et Jordanie n'ont que de l'annuel). | Permet la saisonnalité et les comparaisons mensuelles ; utilisé par C. |
| **`events_calendar.csv`** | Événements qui déplacent la demande : chocs mondiaux, phases COVID, Ramadan, Aïd (8 pays à majorité musulmane). | **Explique** les écarts (2009, 2020, 2022) ; M1 et M2 l'utilisent aussi. |
| **`covid_stringency_monthly.csv`** | Moyenne mensuelle de l'indice de rigueur COVID d'Oxford par pays (observé jusqu'en 2022-12). | Aide à interpréter le choc de 2020 (colonne `covid_stringency_mean`). |

### 3.2 Livrables M3 de A

#### `country_benchmark.csv` : la position de chaque pays sur chaque indicateur

| | |
|---|---|
| **But** | Répondre à « où se situe la Tunisie, et chaque pays, sur cet indicateur ? » |
| **Valeur ajoutée** | Base **descriptive et neutre** de toute la comparaison : avant de regrouper ou de classer, on sait ce que valent les chiffres. Chaque ligne indique sur combien d'années elle repose. |
| **Contenu exact** | 512 lignes (14 pays × 38 indicateurs, avec quelques trous), 18 colonnes : `run_id`, `dataset_version`, `model_version`, `country`, `indicator`, `unit`, `window_start`, `window_end`, `mean_window`, `median_window`, `trend_per_year`, `trend_pct_per_year`, `rank_high_to_low`, `n_countries`, `diff_vs_tun`, `distance_to_tun`, `n_years`, `coverage` |
| **Exemple de ligne** | Maroc, `coal_share_electricity`, moyenne 2010–2024 = 57,7 % de la production, tendance +1,8 point par an, rang 1 sur 14, 15 années sur 15 (`coverage` 1,0) |
| **À savoir** | `n_years` / `coverage` donnent la fiabilité. En dessous de 80 %, une valeur n'est pas utilisée pour comparer. `trend_pct_per_year` n'a pas de sens pour un indicateur déjà exprimé en taux ou en part : lire `trend_per_year`. |
| **Application** | Tableau de comparaison dans une fiche pays : moyenne 2010–2024, tendance, rang parmi les 14, écart à la Tunisie. Mention « données partielles » si `coverage` < 1. |
| **RAG** | Source des chiffres cités (« la Tunisie est au rang 3 sur 14 pour la part du gaz »), toujours avec le `run_id`. |

#### `country_profiles.csv` : le contenu des fiches pays

| | |
|---|---|
| **But** | Fournir le texte et les chiffres prêts à afficher pour la fiche de chaque pays. |
| **Valeur ajoutée** | L'application n'a **rien à rédiger ni à calculer** : le contenu est déjà en français et déjà cohérent avec le benchmark. |
| **Contenu exact** | Format long, 265 lignes, 14 colonnes : `run_id`, `country`, `section`, `field`, `label`, `value`, `unit`, `rank`, `n_countries`, `trend_pct_per_year`, `latest_year`, `latest_value`, `distance_to_tun`, `text`. Une ligne = un pays × une section × un champ. |
| **Exemple** | Tunisie, `section = identity`, `field = region`, `label` « Région », `text` « Afrique du Nord » |
| **Application** | Fiche pays : identité, rôle dans la comparaison, indicateurs clés avec rang et tendance, en lisant `label` et `text`. |
| **RAG** | Texte de présentation cité dans les réponses et dans les rapports PDF. |
###  `country_references.csv` 
| | |
|---|---|
| **But** | Lister les pays qui servent de **référence pour un levier précis** de M4, avec la preuve documentaire. |
| **Valeur ajoutée** | Transforme la comparaison statistique en **recommandations défendables** : chaque ligne cite un document officiel et une page. |
| **Contenu exact** | 14 lignes, 27 colonnes : `reference_id`, `country`, `role`, `lever`, `period`, `indicators`, `distance`, `distance_measure`, `distance_unit`, `rank_in_measure`, `evidence_id`, `source`, `page`, `page_printed`, `data_evidence_fr`, `transfer_conditions_fr`, `limits_fr`, `status`, `verified_scope_fr`, `verification_todo_fr`, `run_id`, `run_status`… |
| **Pourquoi un pays apparaît plusieurs fois** | Une ligne = **un pays pour un levier**. La Turquie a trois lignes (renouvelables, gaz, efficacité), car elle appuie trois leviers avec trois documents différents. 14 lignes, 9 pays. |
| **Leviers** | `renewables_acceleration`, `gas_dependence`, `efficiency`, `interconnection_imports`, `integration_flexibility` |
| **`evidence_id`** | Renvoie à `country_references_evidence.csv` : document, page du PDF, page imprimée, passage cité, ce qu'il prouve et sa limite. |

| Levier | Pays vérifiés |
|---|---|
| Renouvelables | Maroc, Jordanie, Turquie, Thaïlande |
| Dépendance au gaz | Moldavie, Égypte, Algérie, Turquie |
| Efficacité | Moldavie, Turquie · Maroc **écarté** (REJECTED) |
| Interconnexion et imports | Italie (ELMED), Thaïlande |
| Flexibilité du réseau | Espagne |

**Statuts :** 13 lignes `VERIFIED`, 1 `REJECTED`. `VERIFIED` = un document officiel, à une page précise, établit l'objectif ou le plan (pas son résultat : lire `verified_scope_fr`). `REJECTED` = le document contredit le levier (Maroc en efficacité : la Cour des comptes constate l'absence de mesure des performances). `CANDIDATE` = pas encore de preuve avec page.

**`run_status` = PARTIAL** tant que ces points ne sont pas confirmés : pages de la Thaïlande (repérées à une page près), Moldavie (passages repérés par paragraphe, sans numéro de page), pages imprimées de Kabil.

| | |
|---|---|
| **Application** | Lecture seule : par levier, pays, statut, source, page, limites. Ligne REJECTED affichée comme « écartée ». |
| **RAG** | **Seule source de recommandation par pays.** N'utiliser comme appui que les lignes VERIFIED. |

---

#### Métadonnées de A (`data/metadata/`)

| Fichier | Rôle |
|---|---|
| `m3_design.json` | Cadre de l'analyse : pays étudié, fenêtre 2010–2024, règle de choix de la fenêtre, 10 indicateurs clés, 5 indicateurs de similarité, seuils de qualité |
| `m3_window_check.csv` | Prouve que le choix de fenêtre ne change pas le résultat (les 5 voisins restent presque les mêmes) |
| `m3_columns.csv` | Dictionnaire des colonnes de `country_benchmark` |

---

## 4. Membre B – Hajer : regroupement et similarité

**Principe :** trouver quels pays ressemblent à la Tunisie, de deux façons.

| | **Structure** (`measure = structural`) | **Trajectoire** (`measure = trajectory`) |
|---|---|---|
| Ce qu'on compare | Ce que les pays **sont** : part du gaz, demande par habitant, PIB par habitant, part de l'industrie, intensité CO₂ de l'électricité (moyennes 2010–2024) | Comment la demande **évolue** : croissance annuelle d'électricité 2011–2024, année par année |
| Mesure | Distance euclidienne standardisée (plus petite = plus proche) | Corrélation (plus grande = plus proche) et écart moyen en points de pourcentage |
| Sert à | Trouver des pays dont les solutions se transposent (M4) | Voir qui réagit aux mêmes cycles et chocs (M1, M2) |

> ⚠️ Les deux distances **n'ont pas la même unité** : ne jamais les mélanger. Toujours filtrer sur `measure` d'abord.

#### `country_clusters.csv` : les groupes de pays

| | |
|---|---|
| **But** | Dire dans quel groupe se trouve chaque pays. |
| **Valeur ajoutée** | Le groupe de la Tunisie **n'est pas présupposé** : il sort du calcul (k-means, vérifié par une classification hiérarchique de Ward) et est testé pour sa stabilité. |
| **Contenu exact** | 14 lignes, 22 colonnes : `country`, `country_name`, `group`, `group_description_fr`, `stability`, `group_k3`, `group_k3_description_fr`, `group_hierarchical`, `agrees_with_hierarchical`, `silhouette_country`, `k`, `silhouette_mean`, `ari_kmeans_vs_hierarchical`, `pc1`, `pc2`, `variables`, `window`, `status`, `run_id`, `dataset_version`, `model_version`, `stability_definition` |
| **Résultat** | k = 2, silhouette moyenne 0,47. **G1** : 11 pays dont la Tunisie (PIB et demande par habitant sous la moyenne, électricité plus carbonée). **G2** : Italie, Espagne, France (profil inverse). Avec k = 3 : G1 gazier, G2 mixte, G3 européen. Stabilité de la Tunisie 0,979 ; la Turquie (0,79) est à la frontière. |
| **Application** | Carte ou nuage de points (`pc1`, `pc2`) coloré par `group`, la Tunisie repérée, texte `group_description_fr`, indicateur `stability`. |
| **RAG** | Réponses du type « quels pays sont dans le même groupe que la Tunisie, et pourquoi ? » |

#### `similarity_ranking.csv` : le classement de similarité

| | |
|---|---|
| **But** | Classer les 13 pays du plus proche au plus éloigné de la Tunisie. |
| **Valeur ajoutée** | Deux classements complémentaires, avec explication en français et **test de stabilité** : un pays n'est « proche » que s'il reste dans le top 5 quand on perturbe le calcul. |
| **Contenu exact** | 26 lignes (13 pays × 2 mesures), 28 colonnes dont : `country`, `measure`, `rank`, `distance`, `closest_variables_fr`, `most_different_variable_fr`, `summary_fr`, `in_top5`, `top5_share_tests`, `correlation`, `rmse_pp`, `largest_gap_year`, `status`, `run_id` |
| **Résultat** | Structure : Moldavie 0,73, Égypte 1,05, Algérie 1,15, Jordanie 1,32, Thaïlande 1,49. Trajectoire : Maroc (corrélation 0,72), Égypte, Jordanie, Thaïlande, Turquie. |
| **Application** | Deux onglets « Structure » et « Trajectoire », avec `summary_fr` et une mention « stable » si `top5_share_tests` est élevé. |
| **RAG** | Choix des pays à citer comme comparables, avec `in_top5` et `summary_fr`. |

#### Métadonnées et analyses de B

| Fichier | Rôle |
|---|---|
| `stability_tests.csv` | Les 22 perturbations (on retire un indicateur, une année…) : les groupes et le top 5 tiennent-ils ? |
| `clustering_k_selection.csv` | Choix du nombre de groupes (silhouette, accord k-means / Ward) |
| `group_profiles.csv` | Profil moyen de chaque groupe, variable par variable |
| `harmonization_checks.csv` | Contrôles de cohérence des données avant le calcul |
| `analyse/pca_scores.csv`, `pca_loadings.csv`, `pca_clusters.png` | Lecture visuelle (ACP) des groupes |
| `analyse/coverage_map.csv` | Quels indicateurs existent pour quels pays |
| `analyse/descriptive_benchmark.csv` | Vue descriptive par thème (140 lignes) |

---

## 5. Membre C – Rawen : chocs et prévision

#### `shocks_global_vs_national.csv` : un choc est-il mondial ou tunisien ?

| | |
|---|---|
| **But** | Pour 2009, 2020 et 2022, dire si l'écart de la Tunisie à sa tendance est partagé par les autres pays ou propre à la Tunisie. |
| **Valeur ajoutée** | Évite de traiter comme une anomalie tunisienne un choc mondial (2020). C'est la garde-fou de M1 et M2. |
| **Contenu exact** | 42 lignes (14 pays × 3 années), 24 colonnes : `country`, `shock_year`, `trend_gap_pct`, `gap_direction`, `classification`, `classification_label_fr`, `threshold_pct`, `trend_method`, `n_countries`, `n_same_as_tun`, `share_same_as_tun`, `n_opposite_to_tun`, `n_configs_same`, `n_configs`, `covid_stringency_mean`, `data_quality`, `comment_fr`, `status`, `run_id`… |
| **La règle** | `tunisia_stable` : la Tunisie reste dans le seuil (2 %). `global` : au moins la moitié des 14 pays dévient dans le sens de la Tunisie. `national` : la Tunisie est seule dans son sens. `partial` : les cas intermédiaires. La tendance est calculée sur les 8 années précédant le choc (2022 : 2012–2019). La règle est une proposition à confirmer en groupe. |
| **Résultat pour la Tunisie** | **2009** : +4,99 %, `national`, fragile (3 configurations sur 8). **2020** : −6,64 %, `global`, 11 pays dans le même sens, robuste (8 sur 8). **2022** : +1,75 %, `tunisia_stable` (7 sur 8). |
| **Application** | Frise des chocs : écart à la tendance, verdict `classification_label_fr`, commentaire, avertissement si `n_configs_same` < `n_configs`. |
| **RAG** | Explique un écart (« 2020 est un choc mondial, pas une anomalie tunisienne ») avec le `comment_fr`. |

#### `benchmark_forecast_errors.csv` : la difficulté de prévoir la demande

| | |
|---|---|
| **But** | Mesurer l'erreur que feraient des **méthodes simples** de prévision sur chaque pays, avec le même protocole. |
| **Valeur ajoutée** | Donne à M1 un **niveau à battre** pour la Tunisie et dit si la demande tunisienne est plus ou moins difficile à prévoir que celle des autres pays. |
| **Contenu exact** | 206 lignes, 22 colonnes : `country`, `granularity` (annual / monthly), `method`, `method_label_fr`, `horizon` (1 ou 12), `scope` (all_years / excl_2020_2022), `n_folds`, `MASE`, `MAPE_pct`, `mase_vs_reference`, `beats_reference`, `is_reference`, `is_true_forecast`, `best_true_forecast`, `test_period`, `comment_fr`, `status`, `run_id`… |
| **Méthodes testées** | Annuel : naïf, naïf avec dérive, lissage exponentiel, ARIMA(1,1,0) avec dérive, régression sur PIB et population (valeurs observées : pas une vraie prévision). Mensuel : saisonnier naïf, régression tendance-mois. |
| **Lecture du MASE** | Erreur de la méthode divisée par l'erreur d'une prévision naïve sur l'historique. Sous 1 : meilleure que le naïf. Comparable entre pays, contrairement au pourcentage d'erreur. |
| **Résultat pour la Tunisie** | Annuel : le lissage exponentiel est la meilleure vraie prévision (MASE 0,80, soit 0,70 fois l'erreur du naïf). Mensuel (1 mois) : régression tendance-mois 0,85 contre 1,06 pour le saisonnier naïf. |
| **Application** | Écran optionnel : comparaison des méthodes pour un pays et position de la Tunisie. |
| **RAG** | Justifie le choix d'une référence de prévision (« un modèle doit faire mieux que MASE 0,80 »). |

> Ce fichier **ne prévoit rien pour le futur** : il mesure la qualité de prévisions passées. La prévision de la Tunisie est dans les fichiers de M1.

#### Métadonnées et compléments de C

| Fichier | Rôle |
|---|---|
| `shocks_all_configurations.csv` (336 lignes) | Toutes les configurations testées (tendance sur 8 ans ou toutes années hors chocs, seuils 1, 2, 3, 5 %) : c'est là qu'apparaît `partial` |
| `shocks_stability.csv` | Pour chaque année, dans combien de configurations la classification se confirme |
| `seasonality_profiles.csv`, `seasonality_summary.csv` | Profil saisonnier mensuel de chaque pays, mois de pic et de creux (complémentaire) |
| `elasticity_demand_gdp.csv`, `elasticity_summary.csv` | Lien entre croissance du PIB et de la demande (complémentaire ; 36 lignes instables, signalées par `low_gdp_growth_unstable`) |

---


## 6. Proposition: Ce que l'utilisateur voit dans l'application (page Comparaison)

| Écran | Ce que voit l'utilisateur | Fichier lu | Colonnes clés |
|---|---|---|---|
| **Groupes de pays** | Carte ou nuage de points coloré par groupe, la Tunisie repérée, description du groupe, stabilité | `country_clusters` | `group`, `group_description_fr`, `stability`, `pc1`, `pc2` |
| **Classement de similarité** | Deux onglets (Structure, Trajectoire), classement 1 à 13, explication et mention « stable » | `similarity_ranking` | `measure`, `rank`, `distance`, `summary_fr`, `in_top5` |
| **Chocs** | Frise 2009 / 2020 / 2022 : écart à la tendance, verdict global, national ou stable, avertissement si fragile | `shocks_global_vs_national` | `shock_year`, `trend_gap_pct`, `classification_label_fr`, `comment_fr` |
| **Fiche pays** | Texte de présentation, indicateurs avec moyenne, tendance, rang, écart à la Tunisie | `country_profiles`, `country_benchmark` | `section`, `label`, `text`, `rank_high_to_low`, `diff_vs_tun`, `coverage` |
| **Erreurs de prévision** (option) | Comparaison des méthodes, position de la Tunisie | `benchmark_forecast_errors` | `method_label_fr`, `MASE`, `best_true_forecast` |
| **Références pays** | Pays par levier, statut, source et page, limites | `country_references` | `lever`, `status`, `source`, `page`, `limits_fr` |

### Règles d'affichage obligatoires

1. **Traçabilité visible** : `run_id`, version des données et statut sur chaque écran de comparaison. Un statut PARTIAL doit rester visible.
2. **Filtrer sur `measure`** avant d'afficher un classement ; deux onglets, jamais un seul tableau.
3. **Français à l'écran** : afficher les colonnes `*_fr`, garder les codes anglais pour filtrer.
4. **Données partielles** : mention quand `coverage` < 1.
5. **Résultat fragile** : avertissement quand `n_configs_same` < `n_configs` (chocs) ou `top5_share_tests` faible (similarité).
6. **Références** : statut, source, page et limites toujours visibles ; une ligne `REJECTED` s'affiche comme écartée ; ne jamais présenter un `CANDIDATE` comme confirmé.
7. **L'application ne recalcule rien** et n'invente aucun pourcentage de similarité.

---

## 7. Proposition: Comment le RAG utilise M3

Le RAG retrouve des passages de documents et rédige avec citations. **Il ne calcule rien et n'invente aucune valeur.**

| Étape | Ce que fait le RAG avec M3 |
|---|---|
| 1. Identifier la demande | Une question de comparaison de pays est routée vers M3 |
| 2. Lire un résultat | Il lit le fichier concerné, identifié par son `run_id` |
| 3. Chercher les preuves | Il cherche les passages de documents officiels (page PDF et page imprimée) qui éclairent le résultat |
| 4. Rédiger | Réponse en français, avec valeurs lues dans les fichiers, citations, `run_id`, version des données |
| 5. Sans source | Il répond : « je ne trouve pas de source » |

| Question type | Fichier lu | Réponse produite |
|---|---|---|
| Quels pays ressemblent à la Tunisie ? | `similarity_ranking` | Top 5 par structure et par trajectoire, avec `summary_fr` et stabilité |
| Dans quel groupe est la Tunisie ? | `country_clusters` | Groupe G1, description, voisins, stabilité 0,979 |
| 2020 est-elle une anomalie tunisienne ? | `shocks_global_vs_national` | Non : choc mondial (−6,64 %, 11 pays dans le même sens), avec `comment_fr` |
| Quelle référence pour accélérer les renouvelables ? | `country_references` + `country_references_evidence` | Maroc, Jordanie, Turquie, Thaïlande : document, page et limites |
| Le Maroc est-il une référence en efficacité ? | `country_references` | Non, ligne écartée : Cour des comptes, page 2–3 du PDF |
| À quel point la demande tunisienne est-elle prévisible ? | `benchmark_forecast_errors` | Lissage exponentiel MASE 0,80, 30 % mieux que le naïf |
| Où se situe la Tunisie sur la part du gaz ? | `country_benchmark` | Rang sur 14, écart, tendance et couverture |

### Ce que le RAG produit (sorties)

- **Réponses sourcées** : texte en français, chaque valeur renvoyant à un fichier et à un `run_id`, chaque référence à un document et à une page.
- **Rapports PDF** : section **« Pays de référence retenus »** alimentée par `country_references` (lignes VERIFIED uniquement comme appui), accompagnée de la section chocs et comparaisons. Traçabilité : `run_id`, `dataset_version`, `model_version`, documents et pages.

### Règles pour le RAG

1. N'utiliser comme **appui d'une recommandation** que les lignes `VERIFIED`. Citer un `CANDIDATE` comme non vérifié, un `REJECTED` comme écarté.
2. Citer `verified_scope_fr` : un plan ou une stratégie prouve un **objectif**, pas un résultat.
3. Reprendre `limits_fr` et `verification_todo_fr` dans les rapports.
4. Citer la **page du PDF et la page imprimée** (elles diffèrent).
5. Ne jamais déduire un pourcentage de similarité ni une cause que les fichiers ne donnent pas.

---

## 8. Limites connues 

- **14 pays** : groupes et classements indicatifs.
- **Choc de 2009** : classification fragile (3 configurations sur 8).
- **Références** : Moldavie repérée par paragraphe sans numéro de page ; Thaïlande à une page près ; pages imprimées de Kabil à confirmer ; un plan prouve un objectif, pas un résultat.
- Le solaire tunisien de 2023 à 2025 n'est pas expliqué (la capacité d'Ember reprend celle d'IRENA) : ne pas en déduire de facteur de charge.

