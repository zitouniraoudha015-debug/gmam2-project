# M4 — Agentic Energy Planning and Optimization

Ce dossier constitue le point de départ du travail M4.

## Objectif

Construire progressivement un système d'aide à la décision énergétique pour la Tunisie. Le système utilisera :
- les prévisions de demande de M1 ;
- les références internationales de M3 ;
- le système énergétique de référence de 2024 ;
- les objectifs, contraintes et préférences fournis par le décideur humain.

L'agent devra produire une formulation mathématique structurée, la faire valider, appeler un solveur adapté, puis transformer les résultats numériques en stratégie explicable.

## Fichiers

- `architecture.yml` : architecture fonctionnelle et première spécification mathématique.
- `data/input/` : données sources M1, M3 et référence 2024.
- `data/processed/` : données préparées par M4.
- `src/` : code organisé par blocs fonctionnels.
- `tests/` : tests de validation.
- `docs/` : documentation technique et hypothèses.

## État actuel

**Étape 0 — Architecture et structure du projet :** créée.

Aucun modèle mathématique n'est encore implémenté. Les objectifs, variables et contraintes dans `architecture.yml` sont une spécification conceptuelle à confirmer avec les données disponibles et les choix humains.

## Méthode de travail

Nous avancerons bloc par bloc. Pour chaque bloc :
1. expliquer son rôle dans M4 et sa relation avec M1/M3 ;
2. créer uniquement les fichiers nécessaires ;
3. exécuter le travail ;
4. vérifier les résultats avant de passer au bloc suivant.

## Règles de données

- Ne pas modifier les fichiers sources M1/M3.
- Conserver les unités, années et sources des paramètres.
- Ne pas supposer qu'une valeur observée dans un autre pays est directement applicable à la Tunisie.
- Conserver et documenter les écarts de bilan de l'année de référence.
