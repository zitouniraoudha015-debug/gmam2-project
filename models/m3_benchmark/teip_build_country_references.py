#!/usr/bin/env python3
"""TEIP M3 - step 7: country_references.csv (+ country_references_evidence.csv).
Every line starts as CANDIDATE. A line only becomes VERIFIED when a document + page supports it AND
member A has checked the passage (see verification_todo). Nothing here is invented: distances come from
similarity_ranking.csv (member B), figures from countries_energy.csv, document passages from the PDFs.
Usage: python teip_build_country_references.py --data <folder with similarity_ranking.csv, countries_energy.csv> --out <folder>
"""
import argparse, hashlib
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd

DEFAULT_ROOT = Path(r"C:\Users\Adam\Desktop\TEIP")

def parse_paths():
    ap = argparse.ArgumentParser(description='TEIP M3 step 7: country references')
    ap.add_argument('--input', type=Path, default=DEFAULT_ROOT / 'data' / 'models_input' / 'm3')
    ap.add_argument('--output', type=Path, default=DEFAULT_ROOT / 'data' / 'models_output' / 'm3')
    return ap.parse_args()

a = parse_paths()
data, out = a.input, a.output
out.mkdir(parents=True, exist_ok=True)
sim_path = out / 'hajer' / 'similarity_ranking.csv'
en_path = data / 'countries_energy.csv'
for path in (sim_path,en_path):
    if not path.exists():
        raise SystemExit(f'Missing required input: {path}. Run Sarra and Hajer first.')
sim = pd.read_csv(sim_path)
en = pd.read_csv(en_path)
if not {'country','measure','distance','rank','country_name','dataset_version','run_id'}.issubset(sim.columns):
    raise ValueError('Hajer similarity_ranking.csv schema mismatch')
if not {'indicator','country','year','value'}.issubset(en.columns):
    raise ValueError('countries_energy.csv schema mismatch')
dataset_version = str(sim.dataset_version.iloc[0])
src_run = str(sim.run_id.iloc[0])
S = sim[sim.measure == "structural"].set_index("country"); T = sim[sim.measure == "trajectory"].set_index("country")
V = en.pivot_table(index=["indicator", "country"], columns="year", values="value")
def v(ind, c, y):
    try:
        return float(V.loc[(ind,c),y])
    except KeyError as exc:
        raise ValueError(f'Missing indicator data needed for reference card: {ind} {c} {y}') from exc
def fr(x, nd=1): return f"{x:.{nd}f}".replace(".", ",")

# ---- evidence (documents). pdf_page = page index in the PDF file; printed_page = number printed on the page.
EV = [
 dict(evidence_id="EV-001", document="TEIP_Proposition_Trois_Systemes-2.pdf", pdf_page=14, printed_page="à vérifier (15 ou 14)",
      passage="Références candidates : Maroc, Espagne, Jordanie. Validation et preuves requises.",
      supports="Maroc, Espagne et Jordanie sont proposés comme pays candidats pour M4",
      limit="Le document dit lui-même : « exemples de pays candidats à examiner, pas des références déjà validées »."),
 dict(evidence_id="EV-002", document="TEIP_Proposition_Trois_Systemes-2.pdf", pdf_page=15, printed_page="à vérifier (16 ou 15)",
      passage="Maroc : candidat pour comparer trajectoire renouvelable ; Espagne : candidat pour intégration et flexibilité ; Jordanie : candidat pour contexte régional.",
      supports="Le rôle proposé pour chacun des trois pays",
      limit="Exemple fictif de format de rapport ; pertinence et sources « à valider avant citation »."),
 dict(evidence_id="EV-003", document="Rapport_Annuel_steg_2020_fr.pdf", pdf_page=28, printed_page="27",
      passage="Le démarrage de l’étude «Réseaux électriques» du projet ELMED : L’étude porte sur l’impact de la nouvelle interconnexion électrique en courant continu (HVDC) sur les réseaux tunisien et italien",
      supports="Existence d'un projet d'interconnexion Tunisie-Italie (levier importations / échanges)",
      limit="Le passage décrit une étude en cours ; il ne dit rien sur la performance du système italien."),
]
EV += [
 dict(evidence_id="EV-004", document="Moroccan_updated_NDC_2021__Fr.pdf (CDN actualisée du Maroc, 2021)", pdf_page=11, printed_page="9",
      passage="Dans le secteur d’électricité le Maroc annonce l’ambition d’atteindre 52% de la puissance électrique installée à partir de sources renouvelables à l’horizon 2030.",
      supports="Objectif officiel marocain de renouvelables (part de la capacité installée, 2030)",
      limit="Objectif en capacité installée, pas en production : ne pas le comparer à la part de production (24,4 % en 2024)."),
 dict(evidence_id="EV-005", document="Moroccan_updated_NDC_2021__Fr.pdf (CDN actualisée du Maroc, 2021)", pdf_page=20, printed_page="18",
      passage="Réaliser 52% de la puissance électrique installée à partir de sources renouvelables, dont 20 % en énergie solaire, 20% en énergie éolienne et 12% en énergie hydraulique d’ici 2030 ; Réaliser une économie d’énergie de 20% d’ici 2030 par rapport à l’évolution tendancielle",
      supports="Répartition solaire / éolien / hydraulique de l'objectif 2030 ; objectif d'économie d'énergie de 20 %",
      limit="Ce sont des objectifs de politique (Stratégie Nationale Énergétique), pas des résultats mesurés."),
 dict(evidence_id="EV-006", document="Jordanie, Stratégie du secteur de l'énergie 2020-2030, ministère de l'Énergie et des Ressources minérales (StrategyEN2020.pdf)", pdf_page=12, printed_page="23",
      passage="1.2. Increase the contribution of renewable energy projects to cover the Kingdom›s electricity requirements to 2400 MW by 2020 growing to 3200 MW by 2030. [...] 2.2. Enhance the current interconnection projects and start new projects. 2.3. Introduce storage projects into the power system",
      supports="Objectif officiel jordanien : 3 200 MW d'énergies renouvelables en 2030 ; interconnexions et stockage prévus",
      limit="Objectif de capacité (MW), pas de part de production. Politique annoncée, pas résultat."),
 dict(evidence_id="EV-007", document="Jordanie, fiche pays, ministère de l'Économie, des Finances et de la Souveraineté industrielle et numérique (DG Trésor), publiée le 21/11/2024", pdf_page="", printed_page="page web, sans numéro",
      passage="En 2022, 68 % de l’électricité était produite à partir de gaz (dont 80% provient d’Israël), 27% à partir d’énergies renouvelables et 5 % à partir de schiste bitumeux",
      supports="Contexte régional et interconnexions de la Jordanie (Égypte, Irak, Arabie saoudite)",
      limit="Page web sans numéro de page : ne peut pas valider seule une référence. Chiffres de 2022 un peu différents de nos données (23,1 % de renouvelables)."),
]
EV += [
 dict(evidence_id="EV-008", document="Jordanie, Stratégie du secteur de l'énergie 2020-2030 (StrategyEN2020.pdf)", pdf_page=4, printed_page="7",
      passage="rise in the contribution of renewable energy (solar and wind) in electricity generation mix to about 1130 MW by the end of 2018 rating 10.8% of the total electric power generated.",
      supports="Point de départ officiel en 2018 : 10,8 % de la production d'électricité",
      limit="Cohérent avec nos données (10,6 % en 2018, écart 0,2 point)."),
 dict(evidence_id="EV-009", document="BERD, Résumé du projet STEG – ELMED, câble sous-marin (version française)", pdf_page=1, printed_page="sans numéro (page 1 du PDF)",
      passage="câble sous-marin de transmission d’électricité à courant continu haute tension (CCHT) d’une capacité de 600 MW et s’étendant sur 200 km entre la Tunisie et l’Italie. [...] ELMED sera exploité et détenu conjointement par la STEG et le gestionnaire du réseau de transport d’électricité italien Terna S.p.A.",
      supports="Projet ELMED : 600 MW, 200 km, détenu et exploité conjointement par la STEG et Terna (Italie)",
      limit="Document de financement (BERD) : décrit le projet, pas la performance du système électrique italien."),
 dict(evidence_id="EV-010", document="BERD, Résumé du projet STEG – ELMED, câble sous-marin (version française)", pdf_page=2, printed_page="sans numéro (page 2 du PDF)",
      passage="ELMED contribuera à l’optimisation de la stabilité des réseaux et de la distribution nécessaire à une meilleure intégration des énergies renouvelables [...] Il a été inclus dans la liste des projets d’intérêt commun en 2017 par la Commission européenne",
      supports="Objectif du projet : stabilité des réseaux et intégration des renouvelables ; projet d'intérêt commun de l'UE",
      limit="Bénéfices attendus, pas mesurés."),
 dict(evidence_id="EV-011", document="Espagne, PNIEC 2023-2030 – Novedades actualización 2024, présentation du ministère MITECO (24/09/2024) (espagne.pdf)", pdf_page=15, printed_page="15",
      passage="+105 GW potencia instalada renovable, hasta 160 GW ; 81% de generación eléctrica renovable ; 22,5 GW de almacenamiento energético",
      supports="Objectifs officiels espagnols 2030 : 81 % de production renouvelable, 22,5 GW de stockage",
      limit="Objectifs de politique (mise à jour 2024), pas des résultats mesurés."),
 dict(evidence_id="EV-012", document="Espagne, PNIEC 2023-2030 – Novedades actualización 2024 (MITECO, 24/09/2024) (espagne.pdf)", pdf_page=17, printed_page="17",
      passage="Almacenamiento y flexibilidad: marco regulatorio, PERTE ERHA [...] Reforma del mercado eléctrico, Mercados de capacidad",
      supports="Mesures nouvelles de stockage, de flexibilité et de réforme du marché de l'électricité",
      limit="Liste de mesures prévues, sans résultat chiffré sur la flexibilité."),
]
EV += [
 dict(evidence_id="EV-013", document="IRENA, Renewable Energy Outlook: Egypt, résumé (2018) (IRENA_Outlook_Egypt_2018_En_summary.pdf)", pdf_page=3, printed_page="1",
      passage="As specified in the ISES to 2035, the Egyptian government has set renewable energy targets of 20% of the electricity mix by 2022 and 42% by 2035.",
      supports="Objectif officiel égyptien de renouvelables (stratégie intégrée de l'énergie durable, ISES 2035)",
      limit="Résumé de 2018 réalisé par une agence intergouvernementale avec le gouvernement égyptien ; la stratégie a pu être révisée depuis."),
 dict(evidence_id="EV-014", document="IRENA, Renewable Energy Outlook: Egypt, résumé (2018) (IRENA_Outlook_Egypt_2018_En_summary.pdf)", pdf_page=5, printed_page="3",
      passage="The strategy developed in 2014 envisages a total share of 16% for coal, 3.3% for nuclear energy and 42% for renewable energy in the installed capacity mix by 2035. [...] imported coal providing a rapid solution to reduce the dependency on imported gas.",
      supports="Objectif de diversifier le mix pour réduire la dépendance au gaz importé (charbon, nucléaire, renouvelables)",
      limit="Objectifs en capacité installée, pas en production ; le texte précise que l'approche était appelée à changer (baisse des coûts des renouvelables, nouvelles découvertes de gaz)."),
 dict(evidence_id="EV-015", document="Algérie, Programme des énergies renouvelables et de l'efficacité énergétique, ministère de l'Énergie et des Mines, mars 2011 (renewable-energy-and-energy-efficiency-development-algery.pdf)", pdf_page=4, printed_page="4",
      passage="d’ici 2030, environ 40% de la production d’électricité destinée à la consommation nationale sera d’origine renouvelable",
      supports="Objectif officiel algérien de 40 % de renouvelables dans la production d'électricité nationale en 2030 (près de 22 000 MW entre 2011 et 2030)",
      limit="Programme de 2011, révisé depuis ; objectif non atteint dans nos données."),
 dict(evidence_id="EV-016", document="Algérie, Programme des énergies renouvelables et de l'efficacité énergétique, mars 2011 (renewable-energy-and-energy-efficiency-development-algery.pdf)", pdf_page=6, printed_page="6",
      passage="L’intégration massive du renouvelable dans le mix énergétique constitue en ce sens un enjeu majeur en vue de préserver les ressources fossiles, de diversifier les filières de production de l’électricité",
      supports="Objectif de diversification du mix électrique pour préserver les ressources fossiles",
      limit="Intention de politique, pas résultat."),
 dict(evidence_id="EV-017", document="Cour des comptes du Maroc, Mise en œuvre du dispositif d'efficacité énergétique (rapport au titre de l'année 2018) (Mise-en-oeuvre-du-dispositif-defficacite-energetique.pdf)", pdf_page=2, printed_page="150",
      passage="Absence de modalités de mesure, de comptabilisation et de suivi des performances [...] il est noté la carence en matière d’approche de suivi et d’évaluation de la stratégie énergétique en général et celle de l’efficacité énergétique en particulier.",
      supports="Le contrôle officiel constate qu'on ne peut pas mesurer les performances d'efficacité énergétique du Maroc",
      limit="Rapport sur 2018 ; la situation a pu évoluer depuis."),
 dict(evidence_id="EV-018", document="Cour des comptes du Maroc, Mise en œuvre du dispositif d'efficacité énergétique (rapport au titre de l'année 2018)", pdf_page=3, printed_page="151",
      passage="Or, En dépit de ces supports financiers, le financement des projets d’efficacité énergétique reste faible.",
      supports="Faiblesse du financement des projets d'efficacité énergétique au Maroc",
      limit="Rapport sur 2018."),
 dict(evidence_id="EV-019", document="Enerdata, article du 05/01/2023 sur le Plan national de l'énergie de la Turquie (presse, non officiel)", pdf_page="", printed_page="article web, sans numéro de page",
      passage="Turkey aims to increase its solar energy capacity more than fivefold to reach 52.9 GW by 2035 [...] natural gas capacity is set to reach 35.5 GW in 2035 (25.9 GW in 2021)",
      supports="Objectifs 2035 du plan national turc : solaire 52,9 GW, éolien 29,6 GW, gaz 35,5 GW",
      limit="Article de presse : le texte officiel du plan est nécessaire. Le plan prévoit aussi plus de capacité gazière (35,5 GW contre 25,9 GW)."),
 dict(evidence_id="EV-020", document="Anadolu Agency, article du 19/01/2023 sur le Plan national de l'énergie de la Turquie (presse, non officiel)", pdf_page="", printed_page="article web, sans numéro de page",
      passage="74.3% of this capacity increase is expected to come from renewable energy sources, primarily solar and wind.",
      supports="Part des renouvelables dans l'augmentation de capacité prévue par le plan turc (2035)",
      limit="Article de presse : le texte officiel du plan est nécessaire."),
 dict(evidence_id="EV-021", document="Moldavie, Hotărâre du Gouvernement approuvant la Stratégie énergétique 2026-2050 (maldova_e5er.pdf.txt)", pdf_page="", printed_page="paragraphes 114 et 225.1 (texte sans pagination)",
      passage="[§114] Republica Moldova a reușit un progres important în reducerea dependenței de singurul său furnizor tradițional (SAP „Gazprom”) și diversificându-și sursele de aprovizionare. [§225.1] dependența ridicată de importurile de gaze naturale, produse petroliere și ponderea mare a acestor resurse de energie în consumul final sunt principalii factori care afectează securitatea aprovizionării cu resurse energetice",
      supports="La stratégie officielle reconnaît la forte dépendance aux importations de gaz (§225.1) et décrit la diversification des sources depuis 2022 (§114, corridor vertical, interconnexion avec la Roumanie)",
      limit="Texte officiel numéroté par paragraphes mais sans numéros de page dans le fichier fourni : ajouter la page du PDF."),
 dict(evidence_id="EV-022", document="Moldavie, Stratégie énergétique 2026-2050 (maldova_e5er.pdf.txt)", pdf_page="", printed_page="texte sans pagination ; paragraphes 184 et 188",
      passage="intensitatea energetică a Republicii Moldova s-a remarcat printr-o scădere constantă în perioada 2016-2020, cu o rată medie anuală de 9% [§184] ; sectorul public și cel rezidențial au realizat doar 40-50% din obiectivul de economisire a energiei în perioada 2019-2021 [§188]",
      supports="Baisse de l'intensité énergétique de 9 % par an en 2016-2020 mais objectifs d'économie atteints à 40-50 % seulement en 2019-2021",
      limit="Texte officiel numéroté par paragraphes mais sans numéros de page dans le fichier fourni : ajouter la page du PDF."),
]
EV += [
 dict(evidence_id="EV-023", document="Türkiye Ulusal Enerji Planı 2022, ministère de l'Énergie et des Ressources naturelles (T_rkiye_Ulusal_Enerji_Plan_.pdf)", pdf_page=25, printed_page="15",
      passage="2035 yılında kurulu güç, rüzgar enerjisinde 29,6 GW (24,6 GW kara, 5 GW deniz), güneş enerjisinde 52,9 GW düzeyine yükselmektedir.",
      supports="Objectif officiel 2035 : éolien 29,6 GW et solaire 52,9 GW",
      limit="Objectifs en capacité installée ; scénario de planification, pas résultat."),
 dict(evidence_id="EV-024", document="Türkiye Ulusal Enerji Planı 2022, ministère de l'Énergie et des Ressources naturelles (T_rkiye_Ulusal_Enerji_Plan_.pdf)", pdf_page=40, printed_page="30",
      passage="2020 yılında üretime %23,1 oranında katkı sağlayan doğal gaz santrallerinin payı uzun dönemde gerilemektedir. [...] 2020 yılında %42,4 olan yenilenebilir enerji kaynaklarının payı 2053 yılına kadar %69,1'e çıkmaktadır.",
      supports="Le plan projette une baisse à long terme de la part du gaz dans la production d'électricité (23,1 % en 2020), horizon 2053",
      limit="Le plan prévoit aussi environ 10 GW de nouvelles centrales à gaz à cycle combiné d'ici 2035 pour la flexibilité (PDF p.26, imprimée 16) : la baisse est de long terme, pas immédiate."),
 dict(evidence_id="EV-025", document="Türkiye Ulusal Enerji Planı 2022, ministère de l'Énergie et des Ressources naturelles (T_rkiye_Ulusal_Enerji_Plan_.pdf)", pdf_page=27, printed_page="17",
      passage="2000-2020 döneminde ülkemizdeki enerji yoğunluğu %25 oranında azalmıştır. [...] Ülkemiz için aynı dönemde [2000-2035] enerji yoğunluğundaki iyileşmenin %51 olarak gerçekleşmesi öngörülmektedir.",
      supports="Politique d'efficacité : intensité énergétique −25 % en 2000-2020, objectif −51 % en 2000-2035 (résumé exécutif p.9, imprimée v : −35,3 % en 2020-2035)",
      limit="Intensité énergétique totale, pas l'intensité électrique du PIB de notre indicateur."),
 dict(evidence_id="EV-026", document="Thailand Power Development Plan 2018-2037 (PDP2018), EPPO, avril 2019 (texte thaï, fichier .txt)", pdf_page="", printed_page="page 6 (marqueur « 6 | Page », section 2.4 ; à confirmer ±1 dans le PDF)",
      passage="Nouvelle capacité 2018-2037 : 56 431 MW dont énergies renouvelables 20 766 MW (texte thaï, section 2.4).",
      supports="Objectif officiel de 20 766 MW de nouvelle capacité renouvelable sur 2018-2037",
      limit="Numéro de page repéré par le marqueur « N | Page » du texte ; à confirmer visuellement dans le PDF. Plan remplacé depuis (révision 2020), objectif en MW."),
 dict(evidence_id="EV-027", document="Thailand Power Development Plan 2018-2037 (PDP2018), EPPO, avril 2019 (texte thaï, fichier .txt)", pdf_page="", printed_page="pages 6 (section 2.4), 13 (section 3.2) et 37 (marqueur « 37 | Page ») ; à confirmer ±1 dans le PDF",
      passage="Achats d'électricité à l'étranger : 5 857 MW de nouvelle capacité sur 2018-2037 dont 3 500 MW sur 2026-2037 ; politique d'achat auprès des pays voisins (accord Laos 9 000 MW) pour réduire les investissements et le combustible nationaux (texte thaï).",
      supports="Les importations d'électricité sont une politique explicite du plan (Laos, Myanmar, Cambodge)",
      limit="Numéros de page repérés par marqueurs ; à confirmer dans le PDF. Capacité achetée, pas part des importations."),
]
DATA_EV = "EV-DATA"  # evidence from our own datasets (no document page)

design_path = out / 'metadata' / 'sarra' / 'm3_design.json'
if design_path.is_file():
    import json
    design=json.loads(design_path.read_text(encoding='utf-8'))
    PERIOD='-'.join(map(str,design.get('window',[2010,2024])))
else:
    PERIOD='2010-2024' 
rows = []
def add(country, role, lever, indicators, meas, ev, doc_ids, data_fr, transfer, limits, todo, status="CANDIDATE", scope="", context_ids=()):
    d = S.loc[country] if meas == "structural" else T.loc[country]
    rows.append(dict(country=country, country_name=d.country_name, role=role, lever=lever, period=PERIOD, indicators=";".join(indicators),
        distance=round(float(d.distance), 4), distance_measure=meas if meas == "structural" else "trajectory",
        distance_unit="écart-type (standardisé)" if meas == "structural" else "points de pourcentage par an",
        rank_in_measure=int(d["rank"]), evidence_id=";".join(doc_ids) if doc_ids else DATA_EV,
        source=("; ".join(sorted({e["document"] for e in EV if e["evidence_id"] in doc_ids})) if doc_ids else "similarity_ranking.csv; countries_energy.csv"),
        page=";".join(str(e["pdf_page"]) for e in EV if e["evidence_id"] in doc_ids and str(e["pdf_page"]) != "") if doc_ids else "",
        page_printed=";".join(str(e["printed_page"]) for e in EV if e["evidence_id"] in doc_ids) if doc_ids else "",
        context_evidence_id=";".join(context_ids),
        data_evidence_fr=data_fr, transfer_conditions_fr=transfer, limits_fr=limits, status=status, verified_scope_fr=scope, verification_todo_fr=todo))

ren = lambda c: f"part des renouvelables dans l'électricité : {fr(v('renewables_share_electricity',c,2010))} % en 2010 → {fr(v('renewables_share_electricity',c,2024))} % en 2024"
gas = lambda c: f"part du gaz dans l'électricité : {fr(v('gas_share_electricity',c,2010))} % → {fr(v('gas_share_electricity',c,2024))} %"
eff = lambda c: f"électricité par unité de PIB : {fr(v('electricity_intensity_of_gdp',c,2010),2)} → {fr(v('electricity_intensity_of_gdp',c,2024),2)}"
imp = lambda c: f"importations nettes (% de la demande) : {fr(v('net_electricity_imports_share_demand',c,2010))} % → {fr(v('net_electricity_imports_share_demand',c,2024))} %"
TUNR, TUNG, TUNE, TUNI = (ren("TUN"), gas("TUN"), eff("TUN"), imp("TUN"))
ctx = lambda s: f"Tunisie : {s}"

# renewables_acceleration
add("MAR","référence technologique + voisin de trajectoire","renewables_acceleration",["renewables_share_electricity","wind_share_electricity","electricity_demand_growth"],"trajectory",None,["EV-004","EV-005"],
    f"Maroc : {ren('MAR')}. {ctx(TUNR)}.","Comparer l'ambition et le rythme d'ajout renouvelable, pas le mix : le Maroc part d'un mix peu gazier.",
    "Structurellement loin de la Tunisie (rang 9/13 ; part du gaz très différente). L'objectif de 52 % est en capacité installée, pas en production. Distance de trajectoire = croissance de la demande seulement.",
    "Confirmer le passage (CDN 2021, PDF p.11 et p.20) ; citer aussi Kabil (EV-001, EV-002) comme origine de la proposition.",
    status="VERIFIED",
    scope="Vérifié : le Maroc a un objectif officiel de 52 % de renouvelables en capacité installée en 2030 (20 % solaire, 20 % éolien, 12 % hydraulique). Non vérifié : l'atteinte de cet objectif.",
    context_ids=("EV-001","EV-002"))
add("MAR","référence technologique","efficiency",["electricity_intensity_of_gdp"],"structural",None,["EV-017","EV-018"],
    f"Maroc : {eff('MAR')}. {ctx(TUNE)}.","Objectif officiel d'économie d'énergie de 20 % d'ici 2030 (par rapport à l'évolution tendancielle).",
    "Nos données ne montrent pas de baisse de l'intensité électrique du PIB au Maroc (hausse de 0,04), et la Cour des comptes constate l'absence de mesure des performances et un financement faible. Le Maroc n'est donc pas retenu comme référence en efficacité.",
    "Aucune : ligne écartée. À rouvrir seulement si un rapport de résultats chiffrés est fourni.",
    status="REJECTED",
    scope="Rejeté : l'objectif officiel de 20 % d'économie d'ici 2030 (CDN 2021) existe, mais le contrôle officiel (Cour des comptes, rapport 2018) note l'absence de mesure et de suivi des performances et un financement faible, et nos données ne montrent pas de baisse de l'intensité.",
    context_ids=("EV-005","EV-001"))
add("JOR","voisin structurel","renewables_acceleration",["renewables_share_electricity","solar_share_electricity","gdp_per_capita_constant_usd"],"structural",None,["EV-006","EV-008"],
    f"Jordanie : {ren('JOR')}. {ctx(TUNR)}.","Pays gazier de revenu proche (rang 4/13) qui a multiplié ses renouvelables ; transfert plausible sur le solaire et l'éolien.",
    "Écart important sur la part du gaz (1,27 écart-type, plus grand écart des cinq indicateurs structurels) : mix moins gazier que la Tunisie. L'objectif officiel est en MW ; la stratégie date de 2020 et nos données montrent déjà 24 % en 2024.",
    "Confirmer le passage (PDF p.12 imprimée 23 ; p.4 imprimée 7).",
    status="VERIFIED",
    scope="Vérifié : objectif officiel de 3 200 MW d'énergies renouvelables en 2030 et point de départ de 10,8 % en 2018, cohérent avec nos données (10,6 %). Non vérifié : le détail des projets réalisés.",
    context_ids=("EV-001","EV-002","EV-007"))
add("ESP","référence technologique","integration_flexibility",["renewables_share_electricity","wind_share_electricity","solar_share_electricity","net_electricity_imports_share_demand"],"structural",None,["EV-011","EV-012"],
    f"Espagne : {ren('ESP')}. {ctx(TUNR)}.","Utile pour l'intégration des renouvelables variables et la flexibilité du réseau, pas comme voisin structurel.",
    "Très éloignée structurellement (rang 12/13) : PIB par habitant et demande par habitant bien supérieurs. À citer comme référence technologique uniquement. Présentation ministérielle (diapositives), pas le texte complet du plan.",
    "Confirmer les diapositives 15 et 17 de la présentation MITECO du 24/09/2024.",
    status="VERIFIED",
    scope="Vérifié : objectifs officiels 2030 de 81 % de production renouvelable et de 22,5 GW de stockage, avec mesures de flexibilité. Non vérifié : les résultats obtenus sur la flexibilité.",
    context_ids=("EV-001","EV-002"))
add("TUR","référence technologique","renewables_acceleration",["renewables_share_electricity","gas_share_electricity"],"structural",None,["EV-023"],
    f"Turquie : {ren('TUR')} ; {gas('TUR')}. {ctx(TUNR)} ; {ctx(TUNG)}.","Compare une baisse du gaz couplée à la hausse des renouvelables ; la Turquie est aussi proche par la trajectoire de demande (rang 5).",
    "Objectif en capacité installée. Le plan prévoit aussi environ 10 GW de gaz à cycle combiné d'ici 2035 pour la flexibilité. Classée à la frontière des deux groupes (stabilité 0,79).","Valider PDF p.25 (imprimée 15).",
    status="VERIFIED",scope="Vérifié : le plan officiel 2022 vise 29,6 GW d'éolien et 52,9 GW de solaire en 2035. Non vérifié : la réalisation de ces objectifs.",context_ids=("EV-019","EV-020"))
add("THA","voisin structurel","renewables_acceleration",["renewables_share_electricity","power_co2_intensity"],"structural",None,["EV-026"],
    f"Thaïlande : {ren('THA')}. {ctx(TUNR)}.","Voisin structurel (rang 5) avec intensité CO₂ presque identique à la Tunisie.",
    "Rang 5 fragile (7 variantes sur 11 dans le test de stabilité). Le plan 2018-2037 a été révisé en 2020.","Confirmer la page du PDF (repérage par marqueur « N | Page »).",
    status="VERIFIED",scope="Vérifié : le plan officiel PDP2018 prévoit 20 766 MW de nouvelle capacité renouvelable sur 2018-2037. Non vérifié : la réalisation, et l'objectif de part de renouvelables (non retrouvé dans le texte).")
# gas dependence
GASCFG = {
 "MDA": dict(why="Voisin structurel n°1 ; mix très gazier.", ev=["EV-021"], status="VERIFIED", scope="Vérifié : la stratégie officielle 2026-2050 reconnaît la forte dépendance de la Moldavie aux importations de gaz (§225.1) et décrit la diversification des sources depuis 2022 (§114). Non vérifié : l'ampleur de la baisse réelle de la dépendance.",
   lim="Sert au test « gaz cher » (stress) comme pays à structure comparable. Localisation par paragraphe, sans numéro de page.",
   todo="Ajouter le numéro de page du PDF pour les §114 et §225.1 (repérage actuel par paragraphe)."),
 "EGY": dict(why="Voisin structurel n°2 ; mix gazier.", ev=["EV-013","EV-014"], status="VERIFIED",
   scope="Vérifié : la stratégie intégrée de l'énergie durable égyptienne (ISES 2035) vise 42 % de renouvelables en capacité installée en 2035 et la réduction de la dépendance au gaz importé. Non vérifié : l'atteinte de ces objectifs.",
   lim="Document de 2018 (résumé IRENA) ; nos données ne montrent pas de baisse de la part du gaz dans l'électricité. Sert au test « gaz cher » comme pays à structure comparable.",
   todo="Valider les pages 3 et 5 du PDF (imprimées 1 et 3)."),
 "DZA": dict(why="Voisin structurel n°3 ; mix presque entièrement gazier comme la Tunisie.", ev=["EV-015","EV-016"], status="VERIFIED",
   scope="Vérifié : le programme officiel algérien de 2011 vise environ 40 % d'électricité renouvelable en 2030 et la diversification du mix pour préserver les ressources fossiles. Non vérifié : l'atteinte de l'objectif (nos données : renouvelables encore marginales).",
   lim="Programme de 2011, objectif non atteint dans nos données ; sert au test « gaz cher » comme pays à structure comparable.",
   todo="Valider les pages 4 et 6 du PDF."),
}
for c, g in GASCFG.items():
    add(c,"voisin structurel","gas_dependence",["gas_share_electricity","gdp_per_capita_constant_usd","electricity_demand_per_capita"],"structural",None,g["ev"],
        f"{S.loc[c].country_name} : {gas(c)}. {ctx(TUNG)}.",g["why"],g["lim"],g["todo"],status=g["status"],scope=g["scope"])
add("TUR","référence technologique","gas_dependence",["gas_share_electricity"],"structural",None,["EV-024"],
    f"Turquie : {gas('TUR')}. {ctx(TUNG)}.","Montre une baisse de la part du gaz de 28 points en quatorze ans.",
    "Structure différente (rang 7/13). Le plan prévoit environ 10 GW de nouvelles centrales à gaz d'ici 2035 (flexibilité) ; la baisse de la part du gaz est un horizon de long terme (2053).","Valider PDF p.40 (imprimée 30) et p.26 (imprimée 16).",
    status="VERIFIED",scope="Vérifié : le plan officiel 2022 projette une baisse à long terme de la part du gaz dans la production d'électricité (23,1 % en 2020). Non vérifié : une baisse à court terme ; le plan ajoute aussi du gaz pour la flexibilité.",context_ids=("EV-019",))
# efficiency
EFFCFG = {
 "MDA": dict(role="voisin structurel", note="Voisin structurel n°1 ; forte baisse de l'intensité électrique du PIB.", ev=["EV-022"], status="VERIFIED",
   lim="Une baisse de l'intensité du PIB peut venir de la structure de l'économie et non de l'efficacité ; la stratégie indique −9 %/an en 2016-2020 (§184) mais seulement 40-50 % de l'objectif d'économie atteint en 2019-2021 (§188).",
   scope="Vérifié : la stratégie officielle documente une baisse de l'intensité énergétique de 9 % par an en 2016-2020 (§184) et un plan d'efficacité dont l'objectif n'a été atteint qu'à 40-50 % (§188). Non vérifié : la part de la baisse due aux politiques d'efficacité.",
   todo="Ajouter le numéro de page du PDF pour les §184 et §188 (repérage actuel par paragraphe)."),
 "TUR": dict(role="référence technologique", note="Baisse nette de l'intensité électrique du PIB.", ev=["EV-025"], status="VERIFIED",
   lim="Le plan parle d'intensité énergétique totale, pas d'intensité électrique ; une baisse peut venir de la structure de l'économie.",
   scope="Vérifié : le plan officiel 2022 constate −25 % d'intensité énergétique en 2000-2020 et vise −51 % en 2000-2035 (−35,3 % sur 2020-2035). Non vérifié : l'atteinte de l'objectif ou la part due aux politiques.",
   todo="Valider PDF p.27 (imprimée 17) et p.9 (imprimée v)."),
}
for c, g in EFFCFG.items():
    add(c,g["role"],"efficiency",["electricity_intensity_of_gdp","electricity_demand_per_capita"],"structural",None,g["ev"],
        f"{S.loc[c].country_name} : {eff(c)}. {ctx(TUNE)}.",g["note"],g["lim"],g["todo"],status=g["status"],scope=g["scope"])
# imports / interconnection
add("ITA","partenaire d'interconnexion","interconnection_imports",["net_electricity_imports_share_demand"],"structural",None,["EV-009","EV-010"],
    f"Italie : {imp('ITA')}. {ctx(TUNI)}.","Pertinente pour le projet ELMED, détenu conjointement par la STEG et Terna ; pas un voisin structurel.",
    "Éloignée structurellement (rang 11/13) ; les documents décrivent le projet, pas la performance du système italien. À citer comme partenaire d'interconnexion, pas comme modèle.",
    "Confirmer le résumé BERD (pages 1 et 2) ; le rapport STEG 2020 p.28 reste en appui.",
    status="VERIFIED",
    scope="Vérifié : ELMED relie la Tunisie et l'Italie (600 MW, 200 km), détenu et exploité conjointement par la STEG et Terna. Non vérifié : tout effet sur les importations tunisiennes.",
    context_ids=("EV-003",))
add("THA","voisin structurel","interconnection_imports",["net_electricity_imports_share_demand"],"structural",None,["EV-027"],
    f"Thaïlande : {imp('THA')}. {ctx(TUNI)}.","Pays qui a augmenté sa part d'importations d'électricité de façon comparable (+9 points).",
    "Capacité d'achat à l'étranger, pas la part des importations dans la demande.","Confirmer les pages du PDF (repérage par marqueur « N | Page »).",
    status="VERIFIED",scope="Vérifié : le PDP2018 prévoit 5 857 MW d'achats d'électricité à l'étranger sur 2018-2037 (dont 3 500 MW sur 2026-2037) et une politique d'achat auprès des pays voisins (accord Laos 9 000 MW). Non vérifié : l'évolution réelle de la part importée.")

df = pd.DataFrame(rows)
# All positive recommendations begin CANDIDATE; verification requires explicit review.
df['proposed_status'] = df['status']
df.loc[df.status == 'VERIFIED','status'] = 'CANDIDATE'
review_path = data / 'reference_evidence_review.csv'
if review_path.exists():
    review=pd.read_csv(review_path)
    required={'evidence_id','reviewed_by','verified','reviewed_page'}
    if not required.issubset(review.columns):
        raise ValueError(f'{review_path} must have {sorted(required)}')
    approved=set(review.loc[
        review.verified.astype(str).str.lower().isin(['true','1','yes'])
        & review.reviewed_by.notna()
        & review.reviewed_page.notna(), 'evidence_id'].astype(str))
    for i,r in df.iterrows():
        ids=[e for e in str(r.evidence_id).split(';') if e and e != DATA_EV]
        if r.proposed_status=='VERIFIED' and ids and all(e in approved for e in ids):
            df.at[i,'status']='VERIFIED'
else:
    print('[M3 References] No review CSV: positive reference claims remain CANDIDATE.')
df.insert(0, "reference_id", [f"REF-{i+1:03d}" for i in range(len(df))])
ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
h = hashlib.sha1((dataset_version + src_run + "".join(df.reference_id)).encode()).hexdigest()[:8]
df["run_id"] = f"m3ref-{ts}-{h}"; df["dataset_version"] = dataset_version; df["model_version"] = "m3-references-0.3"
df["source_similarity_run"] = src_run
df["run_status"] = "SUCCEEDED" if (df.status != "CANDIDATE").all() else "PARTIAL"
df.to_csv(out / "country_references.csv", index=False)
ev_df=pd.DataFrame(EV)
ev_df['review_status']=ev_df.evidence_id.map(lambda e: 'VERIFIED' if review_path.exists() and e in approved else 'CANDIDATE')
ev_df.to_csv(out / "country_references_evidence.csv", index=False)
print(df[["reference_id","country","lever","role","distance_measure","distance","evidence_id","page","status"]].to_string(index=False))