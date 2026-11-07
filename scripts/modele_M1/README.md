⚡ README : Simulateur Récursif & What-If (STEG - M1)

📌 1. Introduction & Objectif

Ce modele implémente un système de simulation prédictive de la consommation électrique (en GWh) pour la STEG. Il permet non seulement de prédire la consommation pour des mois futurs lointains (ex: 2027) en utilisant une approche récursive (Recursive Forecasting), mais offre aussi une interface interactive de type What-If pour tester l'impact de la modification manuelle de n'importe quelle variable (température, population, PIB, etc.).

🔄 2. Comment fonctionne la Prédiction Récursive (Recursive Forecasting) ?

Pour prédire un mois futur lointain où les données réelles de consommation n'existent pas encore, le script utilise une boucle temporelle mensuelle (Step-by-step Loop) :

Le principe : Le modèle avance de mois en mois depuis la dernière date historique connue (ex: Décembre 2025) jusqu'à la date cible choisie (ex: Juillet 2027).

Mise à jour des Lags :

demand_lag1 (la consommation du mois précédent) est alimentée dynamiquement par la prédiction du mois précédent.

demand_lag12 (la consommation du même mois de l'année précédente) est récupérée soit de l'historique, soit des prédictions passées de la boucle.

demand_roll3 est calculée automatiquement à partir de la moyenne mobile des 3 derniers mois prédits.

🌦️ 3. Comment sont gérées les autres variables (Météo, Économie, etc.) ?

Pour les variables non-récursives (comme la météo et l'économie), le script évite d'utiliser bêtement les valeurs du dernier mois (ce qui lierait par exemple la météo de l'hiver à un mois d'été) en appliquant une stratégie de correspondance saisonnière (Seasonal Mapping) :

La Météo (temp_mean, cdd_18, etc.) : Lorsqu'on simule un mois futur (ex: Juillet 2027), le script va chercher et dupliquer automatiquement les caractéristiques météorologiques exactes du même mois de l'année de référence 2025 (donc Juillet 2025).

Données Macro-économiques & Démographiques (population, gdp, etc.) : Reposent sur les bases historiques ou les projections alignées.

Nettoyage automatique du COVID (covid_stringency, etc.) : Le script intègre un filtre automatique qui force toutes les variables liées au COVID à 0 pour toutes les années futures (2026 et au-delà), éliminant ainsi les biais pandémiques obsolètes.

🌙 4. Gestion Intelligente du Calendrier (Ramadan & Fêtes)

Contrairement au calendrier grégorien, le calendrier hégirien se décale d'environ 11 jours par an. Le script intègre une fonction dédiée (get_dynamic_calendar_features) :

Elle estime de manière dynamique et précise le ratio de présence de Ramadan (ramadan_share) pour les mois concernés des années 2026 et 2027 (par exemple, répartissant le partage entre février et mars selon les dates réelles prévues).

Elle ajuste les jours fériés et les impacts contextuels du calendrier.

🎛️ 5. Le Mécanisme "What-If" (Simulation Interactive)

Une fois que le modèle a calculé la prédiction de base (Baseline) pour le mois cible (affichant toutes les valeurs ligne par ligne pour que l'utilisateur ait une visibilité totale) :

Le script demande à l'utilisateur s'il souhaite effectuer une simulation What-If.

L'utilisateur peut entrer le nom de n'importe quelle colonne (ex: temp_min_mean ou population) et lui assigner une nouvelle valeur.

Le modèle recalcule instantanément la nouvelle consommation (Consommation simulée) et affiche l'écart exact en GWh et en pourcentage (Écart GWh et Écart %).