# M3 – B : benchmark structurel (étapes 1 à 4), version 2.1 (`model_version` = `m3-structural-1.1`)

Entrées : `country_benchmark.csv` (run `m3-20261106T000104Z-668fd845`, dataset `668fd845312a`), `countries_reference.csv`, `countries_energy.csv`. Fenêtre : 2010–2024.
Relancer : `python m3b_structural_benchmark.py --data <dossier des 3 CSV> --out <sortie>`.

## Changements par rapport à la v1 (remarques de relecture)
1. **Trajectoire corrigée.** Elle est maintenant calculée comme demandé, sur la série annuelle `electricity_demand_growth` de chaque pays, **2011–2024** (14 années, aucune valeur provisoire) : corrélation de Pearson avec la Tunisie et distance = écart quadratique moyen en points de pourcentage. Le classement est par distance ; la corrélation est dans une colonne à part (`correlation`, `rank_by_correlation`). Test de stabilité : retrait d'une année à la fois (14 tests, `stability_tests.csv`). L'ancienne mesure par pente linéaire est supprimée. Statut des lignes trajectoire : **SUCCEEDED**.
2. **Codes `measure`** : `structural` et `trajectory`.
3. **Textes lisibles en français** : `closest_variables_fr`, `most_different_variable_fr`, `summary_fr` (les codes restent dans `closest_variables`, `most_different_variable`).
4. **Description des groupes** : `group_description_fr` (k=2) et `group_k3_description_fr`, calculées à partir des moyennes standardisées de chaque groupe (`group_profiles.csv`).
5. **Figure PCA** en français.
6. **Contrôles de cohérence ajoutés** (`harmonization_checks.csv`) : le hash sha256 de `countries_energy.csv` égale `dataset_version`, et les moyennes 2010–2024 recalculées depuis les séries annuelles coïncident avec `country_benchmark.csv` (écart max 4,7·10⁻⁷ sur 512 lignes).

## Corrections de la version 2.1
- `model_version` passe à `m3-structural-1.1` (la v1 avait la même valeur avec une méthode différente).
- `descriptive_benchmark.csv` : `trend_pct_per_year` est vide pour `electricity_demand_growth` et `gdp_growth` (un pourcentage d'un taux de croissance n'a pas de sens).
- `similarity_ranking.csv` : `rank_by_correlation` et `largest_gap_year` sont des entiers.
- **Lecture de `distance`** : sans unité (distance standardisée) pour `measure = structural` ; en points de pourcentage pour `measure = trajectory`. Toujours filtrer sur `measure` avant de trier ou de comparer ; ne jamais mélanger les deux.
- Aucun résultat n'a changé : toutes les autres valeurs sont identiques à la v2.

## Utilisation par l'application
Filtrer `similarity_ranking.csv` sur `measure`, puis afficher les colonnes `*_fr` pour les textes. Les codes de `status` (`SUCCEEDED`, `PARTIAL`, `FAILED`) restent en anglais dans les fichiers et sont traduits à l'affichage.

## Résultats
**Structurel** (5 indicateurs, distance euclidienne standardisée) : Moldavie 0,73 · Égypte 1,05 · Algérie 1,15 · Jordanie 1,32 · Thaïlande 1,49 · Mexique 1,52. Top 5 identique à celui de la relectrice. Moldavie et Égypte : top 5 dans 11/11 variantes ; Algérie et Jordanie : 10/11 ; Thaïlande : 7/11 (quasi-égalité avec le Mexique).

**Trajectoire** (croissance annuelle de la demande, 2011–2024) : Maroc 2,77 · Égypte 3,17 · Jordanie 3,63 · Thaïlande 3,69 · Turquie 3,77 · Algérie 3,81. Top 5 identique à celui de la relectrice. Stabilité : Maroc et Égypte 14/14, Jordanie 14/14, Thaïlande 12/14, Turquie 8/14. Attention : la Turquie, l'Algérie et l'Azerbaïdjan sont séparés de moins de 0,25 point ; les rangs 5 à 7 sont donc fragiles.
Distance et corrélation ne disent pas la même chose : la Libye a la plus forte corrélation (0,72) mais de loin la plus grande distance (10,5 points, série très volatile) ; le Mexique est corrélé négativement (−0,50). La Moldavie, proche par la structure, est loin par l'évolution (rang 12).

**Regroupement** (inchangé) : k=2 (silhouette 0,47) : G2 = Italie, Espagne, France ; G1 = les 11 autres dont la Tunisie. k=3 : G1 = Tunisie, Algérie, Égypte, Azerbaïdjan, Moldavie, Thaïlande ; G2 = Libye, Maroc, Jordanie, Turquie, Mexique ; G3 = Italie, Espagne, France. K-means et Ward identiques à tous les k ; stabilité 0,98 (Turquie 0,79, silhouette ≈ 0). ARI moyen des 22 perturbations : 0,93.

## Publication
- `data/clean/` : `country_clusters.csv`, `similarity_ranking.csv` (livrables).
- `data/metadata/` : `stability_tests.csv`, `group_profiles.csv`, `clustering_k_selection.csv`, `harmonization_checks.csv`.
- Dossier d'analyse (hors `data/clean/`) : `pca_clusters.png`, `pca_scores.csv`, `pca_loadings.csv`, `coverage_map.csv`, `descriptive_benchmark.csv`.

## Limites
- La trajectoire repose sur un seul indicateur (croissance de la demande) et 14 observations par pays : à lire avec prudence, d'où la colonne de stabilité.
- Seule la fenêtre 2010–2024 est recalculée ici ; les autres fenêtres de `m3_window_check.csv` ne sont pas re-testées.
- 14 pays : les groupes aident à lire, ils ne prouvent rien.
