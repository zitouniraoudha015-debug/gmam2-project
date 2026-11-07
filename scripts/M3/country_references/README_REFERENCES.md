# Étape 7 – country_references (v0.3)
14 lignes : 13 VERIFIED, 1 REJECTED, 0 CANDIDATE. run_status = PARTIAL (voir ci-dessous).
VERIFIED = document officiel + localisation précise ; une stratégie prouve un objectif, pas un résultat (voir verified_scope_fr).
REJECTED : MAR efficacité (Cour des comptes : pas de mesure des performances, financement faible).
À confirmer par A avant publication :
- Moldavie (MDA gaz, MDA efficacité) : localisation par paragraphe (§114, §225.1, §184, §188) car le fichier texte n'a pas de numéros de page ; ajouter la page du PDF.
- Thaïlande (THA renouvelables, THA importations) : localisation par marqueur « N | Page » du texte thaï ; confirmer visuellement dans le PDF.
- Data from Kabil (EV-001/002) : pages imprimées à vérifier.
Turquie : plan officiel 2022 ; page imprimée = page PDF − 10.
Régénérer : python teip_build_country_references.py --data <dossier> --out <dossier>
