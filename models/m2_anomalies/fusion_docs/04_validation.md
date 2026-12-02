# 04 — Validation de cohérence de la fusion M2

> **Règle d'or** : nous n'avons **aucune vérité terrain**. Cette étape mesure la **stabilité** et la **cohérence** de la fusion. Elle ne mesure ni précision, ni rappel, ni F1 réels, et n'en invente pas.
> Reproduction : `python fusion/validate_fusion.py --m2-root M2` puis `python fusion/make_figures.py --m2-root M2` (tableaux dans `fusion/output/validation/`, graphiques dans `fusion/output/figures/`).

## 1. Ce qui peut et ne peut pas être validé

| Élément fourni | Utilisable pour valider la fusion ? |
|---|---|
| Événements connus | Seulement COVID (fenêtre 2020-03→06 citée dans la doc STL). Aucune liste exhaustive. Contrôle de bon sens sur 4 mois par série, pas une métrique. |
| Injections IF (`e1_v1_injection_scores_*.csv`) | **Non pour la fusion** : seuls les scores d'IF existent sur les séries injectées. STL n'a que des métriques agrégées et Z n'en a aucune (et son code n'est pas fourni). On ne peut donc pas rejouer les trois détecteurs sur les mêmes injections. |
| Précision/rappel/F1 existants | **Non comparables** : IF = 20 % de mois injectés, signes ±, 1000 tirages, mois évalués par IF seulement (71 conso / 150 prod) ; STL = 8 %, signes +, 100 tirages, mois éligibles hors COVID. Prévalences et populations différentes. Ce sont des tests d'injection, pas des anomalies réelles. |
| Stabilité aux seuils | **Oui** (section 3). |
| Accord entre détecteurs | **Oui**, descriptif (section 4). |
| Conso vs prod | **Oui**, descriptif (section 6). |

Pour une vraie évaluation de la fusion, il faudrait exécuter les trois détecteurs sur les mêmes séries injectées. Le code de Z n'est pas dans les ZIP : c'est la première chose à demander à la personne qui l'a écrit.

## 2. Les seuils hérités sont reproductibles (contrôle d'intégrité)

- Z robuste : `Anomalie = |Z_robuste| > 3,5` reproduit **207/207** (conso) et **225/225** (prod) flags.
- STL : `alert_stl = |z| > 2` reproduit **220/220** et **225/225** ; `strong` ⇔ |z| > 3 : **220/220**, **225/225**.
- Formule des deux z : `0,6745 × (r − médiane) / MAD`, calculée **globalement** sur le résidu en **GWh** (STL : `residual_gwh` ; Z : `Residu`, reproduit à 10⁻³ près). *Ceci documente la formule du Z robuste, absente des ZIP. La construction de `Seuil` (valeur attendue) reste inconnue.*
- IF travaille aussi sur un **résidu** (`residual_pct` de `residus_*.csv`), pas sur la série brute. Les trois détecteurs sont donc tous « à base de résidus », ce qui explique la dépendance mesurée (corrélations d'amplitude 0,44–0,72).

## 3. Sensibilité aux seuils (fusion recalculée avec chaque variante)

| Variante | Conso conf+cand | Prod conf+cand | Jaccard vs base (conso / prod) | Confirmées de base encore confirmées (conso / prod) |
|---|---|---|---|---|
| **Base** (IF 5 %, STL \|z\|>2, Z>3,5) | 1+43 = 44 | 13+22 = 35 | 1 / 1 | 1/1 / 13/13 |
| STL strong seul (\|z\|>3) | 1+24 = 25 | 9+13 = 22 | 0,57 / 0,63 | 1/1 / 9/13 |
| IF budget 2 % | 0+42 = 42 | 7+22 = 29 | 0,96 / 0,83 | 0/1 / 7/13 |
| IF budget 10 % | 4+40 = 44 | 15+33 = 48 | 1,00 / 0,73 | 1/1 / 13/13 |
| Z \|z\|>3,0 | 1+45 = 46 | 13+23 = 36 | 0,96 / 0,97 | 1/1 / 13/13 |
| Z \|z\|>4,0 | 1+39 = 40 | 13+22 = 35 | 0,91 / 1,00 | 1/1 / 13/13 |
| STRICT (IF 2 %, STL strong, Z>4) | 0+18 = 18 | 6+7 = 13 | 0,41 / 0,37 | 0/1 / 6/13 |
| PERMISSIF (IF 10 %, STL medium, Z>3) | 4+42 = 46 | 15+34 = 49 | 0,96 / 0,71 | 1/1 / 13/13 |

Lecture :
- **Le nombre de candidates dépend surtout du seuil STL** (conso 44 → 25 avec strong seul). Le seuil de Z compte peu.
- **Les confirmées dépendent du budget d'IF** : en prod, 7 des 13 restent confirmées avec IF à 2 %. L'unique confirmée de conso (2019-10) devient candidate (IF 2 %) mais reste signalée dans toutes les variantes.
- **Noyau robuste** (signalé dans les 8 variantes, y compris STRICT) : **conso 18 mois** : 2012-02, 2012-03, 2013-03, 2014-03, 2016-07, 2017-12, 2018-11, 2018-12, 2019-10, 2020-05, 2020-07, 2020-08, 2020-12, 2021-05, 2021-07, 2021-08, 2022-06, 2023-07 ; **prod 13 mois** : 2014-09, 2018-07, 2018-08, 2019-07, 2019-08, 2020-04, 2020-08, 2021-07, 2022-02, 2022-06, 2023-06, 2023-07, 2023-10. **Confirmées dans toutes les variantes (prod, 6)** : 2014-09, 2018-07, 2018-08, 2020-04, 2023-07, 2023-10 ; aucune en conso. Union de toutes les variantes : 46 (conso), 49 (prod). Ces mois du noyau sont ceux à examiner en premier ; les autres sont sensibles au choix des seuils.

## 4. Accord entre détecteurs (kappa de Cohen, Jaccard)

| Série | Paire (mois à 3 détecteurs) | n | Les deux signalent | Jaccard | κ |
|---|---|---|---|---|---|
| Conso | IF–STL | 71 | 1 | 0,08 | 0,08 |
| Conso | IF–Z | 71 | 0 | 0,00 | −0,05 |
| Conso | STL–Z | 71 | 2 | 0,15 | 0,20 |
| Conso | STL–Z (tous mois communs) | 169 | 8 | 0,25 | 0,33 |
| Prod | IF–STL | 150 | 13 | 0,39 | 0,49 |
| Prod | IF–Z | 150 | 5 | 0,24 | 0,34 |
| Prod | STL–Z | 150 | 6 | 0,23 | 0,33 |

- Accord faible à modéré ; en conso, presque nul entre IF et les autres (seulement 71 mois et 3 flags IF : instable).
- Sur les mois à 3 détecteurs : **conso 15 mois signalés dont 12 par un seul détecteur** ; **prod 33 signalés dont 19 par un seul**. Les détecteurs captent des choses différentes, ou du bruit : sans labels, impossible de trancher. C'est la raison d'être de la hiérarchie confirmée / paire / signal unique.
- En prod, **tous les flags Z (6) sont aussi des flags STL** : le seuil de Z est plus strict, et il n'ajoute pas de signal propre dans cette série.

## 5. Sanity check COVID (4 mois par série ; pas une métrique)

| Mois | Conso | Prod |
|---|---|---|
| 2020-03 | candidate (STL seul, z = −2,17) | aucune |
| 2020-04 | **aucune** : STL non évalué (valeur corrigée non vérifiée), Z seul avec \|Z\| = 3,37 < 3,5 | **confirmée** (IF+STL+Z ; z = −6,06 / −4,08) |
| 2020-05 | candidate (paire STL+Z, z = 19,2 / 16,6, IF indisponible) | aucune |
| 2020-06 | aucune | aucune |

La production d'avril 2020 est bien confirmée. En conso, avril 2020 est un **angle mort** (un seul détecteur disponible, juste sous son seuil) : cet exemple illustre pourquoi « aucune détectée » ≠ « normal ». Le pic de mai 2020 (2306 GWh pour ~1280–1500 attendus) est extrême et mérite un contrôle de la donnée source.

## 6. Consommation vs production

| | Conso | Prod |
|---|---|---|
| Mois à 3 détecteurs | 71 / 258 | 150 / 225 |
| Taux de signal (conf+cand) / mois évaluables | 17,1 % | 15,6 % |
| Confirmées / mois à 3 détecteurs | 1,4 % | 8,7 % |
| Taux de flags IF / STL / Z | 4,2 / 15,9 / 7,2 % | 13,3 / 12,4 / 2,7 % |

La production est plus « confirmable » parce qu'IF y couvre 150 mois (contre 71) ; **la comparaison des taux de confirmation entre séries n'est pas à armes égales** (populations différentes).

## 7. Biais saisonnier hérité (point important pour le diagnostic)

Les z sont calculés avec **une seule dispersion globale** sur des résidus en GWh. En production, la dispersion des résidus (MAD) est **67 GWh en été (juin–août) contre 35 hors été**, alors qu'en % elle est quasi uniforme (3,1 % contre 2,6 %). Résultat : STL signale **32,7 % des mois d'été contre 5,9 % hors été**, et **54 % des mois signalés par la fusion** (19/35) tombent en juin–août (25 % attendus). Pour 7 des 13 confirmées de production, c'est un mois d'été.

Test de sensibilité (résidus relatifs en %, STL et Z recalculés avec la même formule ; détecteurs originaux inchangés) :

| | Conso | Prod |
|---|---|---|
| Taux d'alerte STL été / hors été (GWh) | 25,9 / 12,7 % | 32,7 / 5,9 % |
| Taux d'alerte STL été / hors été (%) | 18,5 / 12,0 % | 16,4 / 5,3 % |
| Part des mois signalés en juin–août (base → variante %) | 36 → 35 % | 54 → 39 % |
| Confirmées + candidates variante % | 1+33 | 10+18 |
| Jaccard vs base | 0,63 | 0,75 |
| Confirmées de base toujours signalées | 1/1 | 13/13 (10 encore confirmées) |

Conclusion prudente : **une partie de la concentration estivale vient de l'échelle** (hétéroscédasticité), pas forcément d'anomalies réelles ; une surreprésentation estivale subsiste (39 % contre 25 %), qui peut refléter de vrais événements (canicules, pics de demande) ou d'autres effets. Le diagnostic doit **regarder avec méfiance les signaux STL de juin–août** ; les 13 confirmées de production restent signalées dans la variante en %. Cette fusion **n'est pas corrigée** de ce biais (non modifié : détecteurs originaux préservés) ; le corriger relèverait de l'équipe STL/Z (z saisonnier ou en %).

## 8. Pistes exploratoires pour le diagnostic (hypothèses, pas de preuves)

- Signaux **Z seul** en consommation : 3 sur 7 en mars (2011-03, 2013-03, 2014-03), les autres en mai et décembre → effet calendaire possible (Ramadan/Aïd) ; les variables calendaires ne sont disponibles qu'à partir de 2020, donc non testable ici.
- Signaux **STL seul** : 14/26 en conso et 10/14 en prod en juin–août (cf. section 7).
- Sur la période 2020-01→2026-06 seulement (78 mois, 21 signalés / 57 autres ; Mann-Whitney brut, 6 tests) : en conso, les mois signalés ont davantage de jours de canicule (p = 0,006) et un indice de rigueur COVID plus élevé (p = 0,004) ; les médianes des jours de canicule sont toutes deux nulles, l'effet est donc faible et à confirmer. Rien de significatif pour la production (p ≥ 0,08) ni pour le Ramadan.
- Paires de signes opposés **2012-02 (564 GWh, attendu ≈ 927–1028) / 2012-03 (2057, attendu ≈ 1118–1298)** : compatible avec un décalage de déclaration entre mois ; la somme (2621) dépasse pourtant l'attendu (≈ 2225) de 18 %, donc ce n'est pas un simple décalage. À vérifier à la source.

## 9. Comparaison des stratégies de fusion (descriptive)

| Stratégie | Conso : décidables / signalés | Prod : décidables / signalés | Remarque |
|---|---|---|---|
| A' part ≥ 0,5 des disponibles (poids égaux) | 258 / 32 | 225 / 16 | Compte un seul signal comme majorité si n = 1 |
| B majorité ≥ 2 flags | 169 / 9 | 225 / 14 | 89 mois conso indécidables |
| C Stouffer naïf sur z STL+Z | 169 / 31 | 225 / 32 | Suppose l'indépendance (faux : corrélation 0,83–0,90) ; surdétecte ; ignore IF |
| **D règle retenue (conf + paires)** | 258 / 9 | 225 / 14 | Mêmes mois que B, avec hiérarchie et gestion explicite des indisponibles |
| **D liste de diagnostic (conf + cand)** | 258 / 44 | 225 / 35 | Orientée rappel (décision de l'équipe) : inclut les signaux uniques |

Aucune de ces stratégies ne peut être classée par performance (pas de labels) ; le choix repose sur la défendabilité statistique (dépendance, nombre variable de détecteurs, traçabilité).


