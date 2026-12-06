# Influences on electricity consumption and production anomalies — Tunisia

Each dossier covers the anomaly window and preceding lead period.
Evidence is aligned in time; it is not proof of causality.

Evidence records loaded into retrieval: 31388.
Embedding method: hash.

## Data coverage and limitations

News and institutional documents are candidate evidence. Temporal alignment does not establish causality.

| Year | Episodes | Google News | Media Cloud | Official evidence | Total |
|---|---:|---:|---:|---:|---:|
| 2011 | 2 | 0 | 0 | 0 | 0 |
| 2012 | 3 | 0 | 0 | 0 | 0 |
| 2013 | 2 | 1304 | 125 | 0 | 1429 |
| 2014 | 3 | 1614 | 181 | 0 | 1795 |
| 2015 | 0 | 0 | 0 | 0 | 0 |
| 2016 | 4 | 1573 | 314 | 0 | 1887 |
| 2017 | 2 | 1387 | 271 | 0 | 1658 |
| 2018 | 3 | 1950 | 994 | 0 | 2944 |
| 2019 | 5 | 1799 | 1130 | 0 | 2929 |
| 2020 | 7 | 2375 | 1649 | 0 | 4024 |
| 2021 | 5 | 2362 | 1713 | 0 | 4075 |
| 2022 | 6 | 2003 | 1353 | 0 | 3356 |
| 2023 | 4 | 1605 | 815 | 0 | 2420 |
| 2024 | 3 | 1186 | 762 | 0 | 1948 |
| 2025 | 3 | 1371 | 1183 | 0 | 2554 |

- Google News and Media Cloud records are headlines and metadata unless document text was extracted.
- BCT, INS, STEG, Ministry and JORT records depend on successful downloads and text extraction.
- Check source_collection_log.csv for failures.
- Downloaded documents are not automatically numerical indicators.
- Annual GDP, inflation or unemployment values must not be forward-filled into monthly observations without an explicit methodological decision.
- ACLED coverage depends on the dates and geographic completeness of the supplied export.
- Missing plant outages, maintenance, fuel interruptions and grid events may explain anomalies not represented in these sources.
- Non-significance does not prove that a driver had no effect.

Operational events on record: 0 (0 verified).

## Consommation

Episodes by M2 severity: confirmed 1, strong 8, moderate 15, weak 5.

Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.

Across confirmed and strong consommation anomalies, oil_yoy_abs_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.

### CONFIRMED anomalies (1)

#### CONS-2019-10: consommation, above expected

- Window: 2019-08 to 2019-10 (2 lead months + 1 anomalous month(s): 2019-10)
- **M2 severity: CONFIRMED** (max abs STL z = 3.4; months confirmed by M2: 1; M2 priority 1; up to 2 of 3 detectors agree)
- Evidence level: **UNEXPLAINED_BY_AVAILABLE_DRIVERS**

**Climate** temperature anomaly mean 0.6 °C (range 0.3 to 1.0), CDD 722, HDD 1, hot days 8.

**Economy** Brent mean 60.5 USD (YoY -22 %); start-year GDP growth 1.6 %, inflation 6.7 %, unemployment 17.2 %.

European gas price 4.3 USD/MMBtu (YoY -51 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 4% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 299 events, 9 fatalities in the window; 99.7 events/month vs 82.3 in the prior 24 months. Main types: Protests (263), Riots (25), Battles (6). Main regions: Kairouan (39), Gafsa (35), Tunis (33).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2019-07-10 | Pic de chaleur : après la SONEDE, la STEG appelle à éviter la sur-consommation d'électricité (realites.com.tn) [electricity_sector, heat_cold] score 0.53  https://www.realites.com.tn/2019/07/pic-de-chaleur-apres-la-sonede-la-steg-appelle-a-eviter-la-sur-consommation-delectricite/
- 2019-06-25 | Gaz et électricité : la STEG aurait augmenté ses tarifs (realites.com.tn) [electricity_sector, fuel_gas_supply, law_energy] score 0.40  https://www.realites.com.tn/2019/06/gaz-et-electricite-la-steg-aurait-augmente-ses-tarifs/
- 2019-08-12 | Coupures d'électricité au jour de l'Aïd Al Idha : tout sera rétabli ce lundi selon la STEG (realites.com.tn) [electricity_outage, electricity_sector] score 0.32  https://www.realites.com.tn/2019/08/coupures-delectricite-au-jour-de-laid-al-idha-tout-sera-retabli-ce-lundi-selon-la-steg/
- 2019-09-06 | Coupure d'électrcité sur plusieurs zones d’El Menzah et la cité Ettadhamen à cause d'un incendie (lapresse.tn) [electricity_outage] score 0.30  https://lapresse.tn/23040/coupure-delectrcite-sur-plusieurs-zones-del-menzah-et-la-cite-ettadhamen-a-cause-dun-incendie/
- 2019-06-08 | Tunisie: Annulation de la grève des agents de la STEG (realites.com.tn) [electricity_sector, unrest_strike] score 0.27  https://www.realites.com.tn/2019/06/tunisie-annulation-de-la-greve-des-agents-de-la-steg/
- 2019-09-03 | Kairouan: 2 établissements scolaires privés de l’électricité pour non paiement des factures de la STEG (realites.com.tn) [electricity_sector] score 0.27  https://www.realites.com.tn/2019/09/kairouan-2-etablissements-scolaires-prives-de-lelectricite-pour-non-paiement-des-factures-de-la-steg/
- 2019-08-14 | Coupure d’eau et d’électricité durant l’Aïd : l’UGTT appelle à une enquête et à poursuivre les auteurs (tunivisions.net) [electricity_outage, electricity_sector] score 0.26  https://tunivisions.net/28237/coupure-deau-et-delectricite-durant-laid-lugtt-appelle-a-une-enquete-et-a-poursuivre-les-auteurs/
- 2019-10-28 | La STEG appelle les citoyens à s’éloigner des poteaux et câbles électriques (gnet.tn) [electricity_sector] score 0.25  https://news.gnet.tn/la-steg-appelle-les-citoyens-a-seloigner-des-poteaux-et-cables-electriques/

**Policy, law and regime**
- 2019-10-13 [regime] Presidential runoff (Saied elected) (reference list, UNVERIFIED)
- headline 2019-10-25 | Une grève des camionneurs amplifie la crise contre le gouvernement au Chili - L’actualité (L’actualité) [regime_politics] score 0.31  https://news.google.com/rss/articles/CBMirwFBVV95cUxOOWlDX3VNU1NLdmJGb0ZoY2NjSHUyU3ljV2h0VFZyNjZYMVRROEZGVlVZRkd2T2lrUU1DSUZKMVE3Y3o0LWpMNXNCRjA2dloxajBra0k3eU5VMWg1WkVONWhtLXo0RnFYTF8xV2pPSjE0c0dvYXdaZThJSnMxWm5DZmxUOEI3T1ZxQ3ZYZElseTdJenp6LUhkMnJadU41Y2JUd2lxeDlSTXkyTlVpZVRz?oc=5
- headline 2019-07-31 | Évolution des tarifs réglementés de vente d’électricité et de gaz naturel au 1er août 2019 - énergie-info (énergie-info) [law_energy] score 0.29  https://news.google.com/rss/articles/CBMiugFBVV95cUxPSVRBRnpfYURub1l6Ty15Tl9VcW12WXV4RHRZWlVNZll3cjlrTzVzVlRORHVQYlNiUGFCLVozS0dQdXVQYUNHWEgzNDdrV1NOUVhPOE41dzZJMTI4MjJOTDhjZVNJbHd2ZGJRbGhIUHhRVlJETEpocHp4WjU1elJOc0JCQ2cwNGxkVjltYzdDaDBZT3Z5ZXFHVTV2ODY0NFF5cVMwdnV1Q2YtNGJ4QVJ3a1UtTXNnajFST1E?oc=5
- headline 2019-10-20 | Gouvernement, mais lequel ? (leconomistemaghrebin.com) [regime_politics] score 0.29  https://www.leconomistemaghrebin.com/2019/10/20/gouvernement-mais-lequel/
- headline 2019-06-26 | Seule la consommation excessive est concernée par l'augmentation de la tarification de l’électricité (gnet.tn) [law_energy] score 0.18  https://news.gnet.tn/seule-la-consommation-excessive-est-concernee-par-laugmentation-de-la-tarification-de-lelectricite/
- headline 2019-06-08 | les nouvelles mesures du gouvernement (leconomistemaghrebin.com) [regime_politics] score 0.18  https://www.leconomistemaghrebin.com/2019/06/08/energie-et-mines-les-nouvelles-mesures-du-gouvernement/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2019-07-10 | media_cloud | Pic de chaleur : après la SONEDE, la STEG appelle à éviter la sur-consommation d'électricité | Publisher: realites.com.tn | https://www.realites.com.tn/2019/07/pic-de-chaleur-apres-la-sonede-la-steg-appelle-a-eviter-la-sur-consommation-delectricite/
- 2019-06-25 | media_cloud | Gaz et électricité : la STEG aurait augmenté ses tarifs | Publisher: realites.com.tn | https://www.realites.com.tn/2019/06/gaz-et-electricite-la-steg-aurait-augmente-ses-tarifs/
- 2019-08-12 | media_cloud | Coupures d'électricité au jour de l'Aïd Al Idha : tout sera rétabli ce lundi selon la STEG | Publisher: realites.com.tn | https://www.realites.com.tn/2019/08/coupures-delectricite-au-jour-de-laid-al-idha-tout-sera-retabli-ce-lundi-selon-la-steg/
- 2019-09-06 | media_cloud | Coupure d'électrcité sur plusieurs zones d’El Menzah et la cité Ettadhamen à cause d'un incendie | Publisher: lapresse.tn | https://lapresse.tn/23040/coupure-delectrcite-sur-plusieurs-zones-del-menzah-et-la-cite-ettadhamen-a-cause-dun-incendie/
- 2019-06-08 | media_cloud | Tunisie: Annulation de la grève des agents de la STEG | Publisher: realites.com.tn | https://www.realites.com.tn/2019/06/tunisie-annulation-de-la-greve-des-agents-de-la-steg/
- 2019-09-03 | media_cloud | Kairouan: 2 établissements scolaires privés de l’électricité pour non paiement des factures de la STEG | Publisher: realites.com.tn | https://www.realites.com.tn/2019/09/kairouan-2-etablissements-scolaires-prives-de-lelectricite-pour-non-paiement-des-factures-de-la-steg/
- 2019-08-14 | media_cloud | Coupure d’eau et d’électricité durant l’Aïd : l’UGTT appelle à une enquête et à poursuivre les auteurs | Publisher: tunivisions.net | https://tunivisions.net/28237/coupure-deau-et-delectricite-durant-laid-lugtt-appelle-a-une-enquete-et-a-poursuivre-les-auteurs/
- 2019-10-28 | media_cloud | La STEG appelle les citoyens à s’éloigner des poteaux et câbles électriques | Publisher: gnet.tn | https://news.gnet.tn/la-steg-appelle-les-citoyens-a-seloigner-des-poteaux-et-cables-electriques/

### STRONG anomalies (8)

#### CONS-2012-02: consommation, mixed

- Window: 2011-12 to 2012-03 (2 lead months + 2 anomalous month(s): 2012-02;2012-03)
- **M2 severity: STRONG** (max abs STL z = 17.6; months confirmed by M2: 0; M2 priority 2; up to 2 of 3 detectors agree)
- Evidence level: **UNEXPLAINED_BY_AVAILABLE_DRIVERS**

**Climate** temperature anomaly mean -0.9 °C (range -3.0 to 0.2), CDD 1, HDD 761, hot days 0.

**Economy** Brent mean 115.8 USD (YoY 14 %); start-year GDP growth 4.2 %, inflation 4.6 %, unemployment 17.6 %.

European gas price 11.5 USD/MMBtu (YoY 24 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 0% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** not available (ACLED starts 2013-01).

**News** none retrieved for this window (not scraped yet, or no match).

**Policy, law and regime**
- no dated event from the reference list falls in this window.

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality. Caveats: news coverage too thin to verify.

#### CONS-2016-07: consommation, below expected

- Window: 2016-05 to 2016-07 (2 lead months + 1 anomalous month(s): 2016-07)
- **M2 severity: STRONG** (max abs STL z = 3.5; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **UNEXPLAINED_BY_AVAILABLE_DRIVERS**

**Climate** temperature anomaly mean 0.3 °C (range 0.0 to 0.5), CDD 656, HDD 5, hot days 7.

**Economy** Brent mean 46.6 USD (YoY -23 %); start-year GDP growth 1.1 %, inflation 3.6 %, unemployment 15.6 %.

European gas price 4.6 USD/MMBtu (YoY -31 %).

**Calendar** Ramadan covers 33% of the window's days and Eid holidays 3% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 128 events, 17 fatalities in the window; 42.7 events/month vs 41.6 in the prior 24 months. Main types: Protests (87), Riots (15), Explosions/Remote violence (12). Main regions: Tunis (21), Kasserine (17), Kebili (13).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2016-05-05 | Coupure d'électricité dans toute la Guyane - franceguyane.fr (franceguyane.fr) [electricity_outage, electricity_sector] score 0.34  https://news.google.com/rss/articles/CBMimgFBVV95cUxNTE1PejRzSnpic3I3MVR2bzJyRGNUWEE2MDdheHN1aGhoMVpPdHNzOHhnekdIczNLY2MwNmZxamhzQnVWejl6R1FVaG16SUNEZURPN0RaelY5cWtGeDZ3Sk5mUExoRnVVa1VpWWhRUHFWQmttX3FwTllQcWk0emFlS2doSlphd2pKVmxPZ0ZKajVuM0V5djNkaVdR?oc=5
- 2016-08-28 | Coupures d'électricité - franceguyane.fr (franceguyane.fr) [electricity_outage, electricity_sector] score 0.25  https://news.google.com/rss/articles/CBMilgFBVV95cUxQclYzR0pWZ3dsV3AwTnN0alRNMzlvQzZXZEVWSG1ZZnZPWFJXaEQzeW9fUEV3Nk9lT01FWGFZSUFjVElzZXltUmotZUhlMFoyYllkZlB6VDdPSEF2ekQzRG9EZUx2c0RHZElfNkc0YjNyQWlPVWcwZmtuVXJ4R05BanEwdmltOWZFblhaVXBhc2xaV3paOHc?oc=5
- 2016-07-20 | quand la STEG fait le contraire de ce qu’elle recommande (realites.com.tn) [electricity_sector] score 0.24  http://www.realites.com.tn/2016/07/photo-du-jour-quand-la-steg-fait-le-contraire-de-ce-quelle-recommande/
- 2016-05-14 | Côte d’Ivoire: les surfacturations d’électricité seront remboursées aux abonnés - RFI (RFI) [electricity_sector] score 0.24  https://news.google.com/rss/articles/CBMiqAFBVV95cUxQSkJWMWV4bzZZdVlELTZfRDZ4V2VhbDBtWjhUbzFZWkM4cjVJOTRVWVJkY2dNeVJkSVZlLVhQSHQ3bjNQSGtqRF84LUVFdU1CU3E4NTRneWg2dXRsTWI4c0poTktERGhRdzlhY3Y3NlZOYURjQzNMZGxnelhxaklZY1I4MlpsanhMOWRtS0V6Z3pOYVVKUF9uRDNFelh0LUZHck5hYVRiQTI?oc=5
- 2016-06-22 | Saint-Malo: Grosse coupure, la ville sans électricité pendant 1 heure - Ouest-France (Ouest-France) [electricity_outage, electricity_sector] score 0.24  https://news.google.com/rss/articles/CBMixAFBVV95cUxOUmprb1NVMy1yaE5yQ18tY1dtQk1EcnlkSmVTUmR1NXNVRUlZVXc2YTNLazg4RDJFSDl1SHAwd1psSjFqajFTWi1qcndBS0FVV3N2RXp5bTlScno0RlU4cWhIZ1hLaG8yenRsUWY3MVhvUlJad2tfUWlZSER2U3pZOFFCSHZpalNsUkRZS0JHZkkxQnBLVkY4VllsYTktc3dnOVB4cGpNZTQxNUd5eFlEUVhXdEhmeGl6TU9CTDFxUnJ4MlJV?oc=5
- 2016-06-24 | STEG: Des crédits de 940 millions de dinars (realites.com.tn) [electricity_sector, law_money] score 0.22  http://www.realites.com.tn/2016/06/steg-des-credits-de-940-millions-de-dinars/
- 2016-06-29 | La dette des clients de la STEG explose (realites.com.tn) [electricity_sector, law_money] score 0.22  http://www.realites.com.tn/2016/06/la-dette-des-clients-de-la-steg-explose/
- 2016-06-17 | D’où vient l’électricité ? - 1jour1actu.com (1jour1actu.com) [electricity_sector] score 0.22  https://news.google.com/rss/articles/CBMif0FVX3lxTE8weTUtYXhJQ2d6SnRiNFF6ZHdheVpYaHZVZGd4ZUZmNzJNWlR2THhrV3h0dzZpRW1qclZSc2JQbjBRUC1aSnJ4N0pWLVlBUFBPYm1qY0ZoYkZMWmtOQlIwNk5DalhfY3FEME5XUU5sVTc1WmkwdmpQa0I1YUpTaDA?oc=5

**Policy, law and regime**
- 2016-05-20 [law_money] IMF Extended Fund Facility approved (reference list, UNVERIFIED)
- headline 2016-07-02 | Dette publique de la Tunisie (leconomistemaghrebin.com) [law_money] score 0.23  http://www.leconomistemaghrebin.com/2016/07/02/dette-publique-tunisie-taux-perspectives/
- headline 2016-06-14 | Les manifestations contre le gouvernement continuent en France lors de l'Euro 2016 - VOA Afrique (VOA Afrique) [regime_politics] score 0.18  https://news.google.com/rss/articles/CBMitAFBVV95cUxOS2N2V1I3XzYtQlpMbmxFV3lSS3NVU3RLLUlYVjhoSHRhbWRVRjNiQ084TUdMaGFlUlR3bnB6aUpWamVxaVY2SUtSUHRhcFo1YUlDNnkyZkU0OFZkT2pVdWhtbDVCeXJOaDJmc1kxZ3NCV0N3c0FYTEl1U3I2aVNKNWNiT3hKb2JrWnppYXQwc05Fak9lY0ZpeW80U25RaS1pUjlMaThpMWRsdUlyd2V2dEREaTjSAbcBQVVfeXFMTTZyYnM1T2IzSWg2a3FZTmtIam5iZUJVV1VaNWxsTUlFd3FITGNra082QW5XekItVFJBRGZqZmZ2WGhqY1FPS0NXNHlESmtOaklVQWRCdXViUkp3S2tZcVRudkwzeVBPUjFxbWprcEplN3htMnlpZ0ZwYWpNb055WGJCU3RMQW0xTFhDdXpKRHdOVXNlRUtiOE9EYzY5UnVJeTg1UnlzUHBLNkhTWVZxWjhxTEFiNHFR?oc=5
- headline 2016-08-17 | Journal de l'Afrique - Violences en RDC : un mort à Beni au cours d'une manifestation anti-gouvernement - France 24 (France 24) [regime_politics] score 0.16  https://news.google.com/rss/articles/CBMisgFBVV95cUxNa1J2TnJaNDdLSHd2X3ZTUkFJX2dyLWl3QWNBeHB6SzZTdUNwMHNSb2w0eThxODY4R001MlFHSXFlTkFYVWtIRDR0WGpsanhHWU5Pb2RFQXZhcHVaNEkxOUNsMmRnVl9yRGlwd1Z6WGVvc2NmMUxCX2pNQzVtcEptMmY2dW5pTDRBalNwWGhpb1ZnM1Z2ZTJMQ2FzMzBWSW1WSG95WktDVG1weE8tQnB0MF9B?oc=5
- headline 2016-07-22 | Les Ivoiriens en colère contre la hausse des tarifs de l'électricité - RFI (RFI) [law_energy] score 0.16  https://news.google.com/rss/articles/CBMirAFBVV95cUxNaDVhSHB5Y2w3ZUxxZUR4WHFYMUtWbHVzNlV4U0RCLURzRVJuUm83dTVfMHN4YlJhUmF1Rmd6dGwtNzBHdm1XMzJ0RUlHNnhOczlhZlZ6NlhmV2dBcG5Pa3lJSTVjM1RNdmY1czlEUm1xcUg2UmlOX0Q5SkJydGNhaEFmZ09ZQVpiX240UTJ4SndFSS1kVF90WjhnbnpaMXVEbHQ4eXJ2TUtXcFdu?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2016-05-05 | google_news_rss | Coupure d'électricité dans toute la Guyane - franceguyane.fr | Publisher: franceguyane.fr | https://news.google.com/rss/articles/CBMimgFBVV95cUxNTE1PejRzSnpic3I3MVR2bzJyRGNUWEE2MDdheHN1aGhoMVpPdHNzOHhnekdIczNLY2MwNmZxamhzQnVWejl6R1FVaG16SUNEZURPN0RaelY5cWtGeDZ3Sk5mUExoRnVVa1VpWWhRUHFWQmttX3FwTllQcWk0emFlS2doSlphd2pKVmxPZ0ZKajVuM0V5djNkaVdR?oc=5
- 2016-08-28 | google_news_rss | Coupures d'électricité - franceguyane.fr | Publisher: franceguyane.fr | https://news.google.com/rss/articles/CBMilgFBVV95cUxQclYzR0pWZ3dsV3AwTnN0alRNMzlvQzZXZEVWSG1ZZnZPWFJXaEQzeW9fUEV3Nk9lT01FWGFZSUFjVElzZXltUmotZUhlMFoyYllkZlB6VDdPSEF2ekQzRG9EZUx2c0RHZElfNkc0YjNyQWlPVWcwZmtuVXJ4R05BanEwdmltOWZFblhaVXBhc2xaV3paOHc?oc=5
- 2016-07-20 | media_cloud | quand la STEG fait le contraire de ce qu’elle recommande | Publisher: realites.com.tn | http://www.realites.com.tn/2016/07/photo-du-jour-quand-la-steg-fait-le-contraire-de-ce-quelle-recommande/
- 2016-05-14 | google_news_rss | Côte d’Ivoire: les surfacturations d’électricité seront remboursées aux abonnés - RFI | Publisher: RFI | https://news.google.com/rss/articles/CBMiqAFBVV95cUxQSkJWMWV4bzZZdVlELTZfRDZ4V2VhbDBtWjhUbzFZWkM4cjVJOTRVWVJkY2dNeVJkSVZlLVhQSHQ3bjNQSGtqRF84LUVFdU1CU3E4NTRneWg2dXRsTWI4c0poTktERGhRdzlhY3Y3NlZOYURjQzNMZGxnelhxaklZY1I4MlpsanhMOWRtS0V6Z3pOYVVKUF9uRDNFelh0LUZHck5hYVRiQTI?oc=5
- 2016-06-22 | google_news_rss | Saint-Malo: Grosse coupure, la ville sans électricité pendant 1 heure - Ouest-France | Publisher: Ouest-France | https://news.google.com/rss/articles/CBMixAFBVV95cUxOUmprb1NVMy1yaE5yQ18tY1dtQk1EcnlkSmVTUmR1NXNVRUlZVXc2YTNLazg4RDJFSDl1SHAwd1psSjFqajFTWi1qcndBS0FVV3N2RXp5bTlScno0RlU4cWhIZ1hLaG8yenRsUWY3MVhvUlJad2tfUWlZSER2U3pZOFFCSHZpalNsUkRZS0JHZkkxQnBLVkY4VllsYTktc3dnOVB4cGpNZTQxNUd5eFlEUVhXdEhmeGl6TU9CTDFxUnJ4MlJV?oc=5
- 2016-06-24 | media_cloud | STEG: Des crédits de 940 millions de dinars | Publisher: realites.com.tn | http://www.realites.com.tn/2016/06/steg-des-credits-de-940-millions-de-dinars/
- 2016-06-29 | media_cloud | La dette des clients de la STEG explose | Publisher: realites.com.tn | http://www.realites.com.tn/2016/06/la-dette-des-clients-de-la-steg-explose/
- 2016-06-17 | google_news_rss | D’où vient l’électricité ? - 1jour1actu.com | Publisher: 1jour1actu.com | https://news.google.com/rss/articles/CBMif0FVX3lxTE8weTUtYXhJQ2d6SnRiNFF6ZHdheVpYaHZVZGd4ZUZmNzJNWlR2THhrV3h0dzZpRW1qclZSc2JQbjBRUC1aSnJ4N0pWLVlBUFBPYm1qY0ZoYkZMWmtOQlIwNk5DalhfY3FEME5XUU5sVTc1WmkwdmpQa0I1YUpTaDA?oc=5

#### CONS-2018-09: consommation, mixed

- Window: 2018-07 to 2018-12 (2 lead months + 4 anomalous month(s): 2018-09;2018-10;2018-11;2018-12)
- **M2 severity: STRONG** (max abs STL z = 13.1; months confirmed by M2: 0; M2 priority 2; up to 2 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_UNREST**

**Climate** temperature anomaly mean 0.1 °C (range -1.3 to 1.5), CDD 996, HDD 220, hot days 12.

**Economy** Brent mean 71.5 USD (YoY 28 %); start-year GDP growth 2.6 %, inflation 7.3 %, unemployment 15.5 %.

European gas price 8.4 USD/MMBtu (YoY 39 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 2% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 458 events, 23 fatalities in the window; 76.3 events/month vs 56.8 in the prior 24 months. Main types: Protests (296), Riots (109), Strategic developments (24). Main regions: Kasserine (59), Tunis (58), Gafsa (44).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2018-07-14 | STEG: coupures d’électricité dans plusieurs régions dimanche (realites.com.tn) [electricity_outage, electricity_sector] score 0.43  https://www.realites.com.tn/2018/07/steg-coupures-delectricite-dans-plusieurs-regions-dimanche/
- 2018-06-29 | STEG: augmentation en vue des prix de l'électricité (realites.com.tn) [electricity_sector, prices_economy] score 0.34  https://www.realites.com.tn/2018/06/steg-augmentation-en-vue-des-prix-de-lelectricite/
- 2018-05-05 | Gabès et Sfax: coupure d'électricité ce week-end (realites.com.tn) [electricity_outage, electricity_sector] score 0.34  https://www.realites.com.tn/2018/05/gabes-et-sfax-coupure-delectricite-ce-week-end/
- 2018-07-13 | STEG : l'électricité de nos voisins pour faire face à la surconsommation (realites.com.tn) [electricity_sector] score 0.31  https://www.realites.com.tn/2018/07/steg-lelectricite-de-nos-voisins-pour-faire-face-a-la-surconsommation/
- 2018-09-30 | Production d’électricité: Photovoltaïque et valorisation des déchets comme solutions (letemps.com.tn) [electricity_sector] score 0.31  http://www.letemps.com.tn/article/110408/production-d%E2%80%99%C3%A9lectricit%C3%A9-photovolta%C3%AFque-et-valorisation-des-d%C3%A9chets-comme-solutions
- 2018-05-28 | Comment la climatisation va faire exploser la demande mondiale d'électricité - BFM (BFM) [electricity_sector] score 0.29  https://news.google.com/rss/articles/CBMi4gFBVV95cUxNdEJETl9DTGQwQi1xdjh6NTFtTHo1aFE3WVZua2pMTWg1NllPWm9mZUN1aGVRQTFSVURlaGFsR3J0dHFFNC0zMlg1b1lHM3BzYzBNZ1VYWnMwWEhHR19ueTE0ZDB5RmZjQV9xYzVrY2RjaTRYbkduMFhteFhJVU1HVHdRNWN5SXhQS056cE1oNG5YdFZfZjhsbFFpV0xfWGI0MDFiaWczSTVHMzRvLUNxNTBxVVhqM250NkNiUUQ1QUwxOG8wOE85ZEVneWVIWlYzZUpQRUxneEtwNGhhNXI4UGV3?oc=5
- 2018-08-14 | Pour introduire l'électricité chez lui, un citoyen ramène un énorme serpent au siège de la STEG (realites.com.tn) [electricity_sector] score 0.28  https://www.realites.com.tn/2018/08/pour-introduire-lelectricite-chez-lui-un-citoyen-ramene-un-enorme-serpent-au-siege-de-la-steg/
- 2018-07-19 | Mornaguia: La société italienne Ansaldo construit une 4ème station de production d'électricité (realites.com.tn) [electricity_sector] score 0.28  https://www.realites.com.tn/2018/07/mornaguia-la-societe-italienne-ansaldo-construit-une-4eme-station-de-production-delectricite/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2018-07-25 | De nouvelles mesures pour une Loi de Finances 2019 pro-croissance (leconomistemaghrebin.com) [law_money] score 0.55  https://www.leconomistemaghrebin.com/2018/07/25/loi-finances-2019-mesures/
- headline 2018-12-12 | La loi de finances 2019 n'arrange pas les professions libérales (leconomistemaghrebin.com) [law_money] score 0.52  https://www.leconomistemaghrebin.com/2018/12/12/loi-finances-2019-professions-liberales/
- headline 2018-12-12 | L'UGTT ne regarde pas d'un bon œil la loi de finances 2019 (leconomistemaghrebin.com) [law_money] score 0.51  https://www.leconomistemaghrebin.com/2018/12/12/lugtt-loi-de-finances-2019/
- headline 2018-06-30 | Bénin: la Cour constitutionnelle valide une loi limitant le droit de grève - RFI (RFI) [regime_politics] score 0.37  https://news.google.com/rss/articles/CBMimAFBVV95cUxNbEhBYzc4eERkVlYtTlpLcnJuQTZsaWdBQy1LUi1nZEp0N0JVOHFGdmE2S0d1SW8tZDZYU3BqS29oYkpHYjFCeENSYjQ0ZDhObVFVSVBwZjF2WTN6MmFsMFRiWENpcWYwUktoaFNOQW81T0lGc0pVYWNEaTJXdE1nS1VyZmVSSUZqVUVXcU5sU0tCNUNoZkNvbg?oc=5
- headline 2018-12-04 | Tarifs de la STEG: le patronat veut une sortie de crise rapide (leconomistemaghrebin.com) [law_energy] score 0.25  https://www.leconomistemaghrebin.com/2018/12/04/entreprises-steg/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2018-07-14 | media_cloud | STEG: coupures d’électricité dans plusieurs régions dimanche | Publisher: realites.com.tn | https://www.realites.com.tn/2018/07/steg-coupures-delectricite-dans-plusieurs-regions-dimanche/
- 2018-06-29 | media_cloud | STEG: augmentation en vue des prix de l'électricité | Publisher: realites.com.tn | https://www.realites.com.tn/2018/06/steg-augmentation-en-vue-des-prix-de-lelectricite/
- 2018-05-05 | media_cloud | Gabès et Sfax: coupure d'électricité ce week-end | Publisher: realites.com.tn | https://www.realites.com.tn/2018/05/gabes-et-sfax-coupure-delectricite-ce-week-end/
- 2018-07-13 | media_cloud | STEG : l'électricité de nos voisins pour faire face à la surconsommation | Publisher: realites.com.tn | https://www.realites.com.tn/2018/07/steg-lelectricite-de-nos-voisins-pour-faire-face-a-la-surconsommation/
- 2018-09-30 | media_cloud | Production d’électricité: Photovoltaïque et valorisation des déchets comme solutions | Publisher: letemps.com.tn | http://www.letemps.com.tn/article/110408/production-d%E2%80%99%C3%A9lectricit%C3%A9-photovolta%C3%AFque-et-valorisation-des-d%C3%A9chets-comme-solutions
- 2018-05-28 | google_news_rss | Comment la climatisation va faire exploser la demande mondiale d'électricité - BFM | Publisher: BFM | https://news.google.com/rss/articles/CBMi4gFBVV95cUxNdEJETl9DTGQwQi1xdjh6NTFtTHo1aFE3WVZua2pMTWg1NllPWm9mZUN1aGVRQTFSVURlaGFsR3J0dHFFNC0zMlg1b1lHM3BzYzBNZ1VYWnMwWEhHR19ueTE0ZDB5RmZjQV9xYzVrY2RjaTRYbkduMFhteFhJVU1HVHdRNWN5SXhQS056cE1oNG5YdFZfZjhsbFFpV0xfWGI0MDFiaWczSTVHMzRvLUNxNTBxVVhqM250NkNiUUQ1QUwxOG8wOE85ZEVneWVIWlYzZUpQRUxneEtwNGhhNXI4UGV3?oc=5
- 2018-08-14 | media_cloud | Pour introduire l'électricité chez lui, un citoyen ramène un énorme serpent au siège de la STEG | Publisher: realites.com.tn | https://www.realites.com.tn/2018/08/pour-introduire-lelectricite-chez-lui-un-citoyen-ramene-un-enorme-serpent-au-siege-de-la-steg/
- 2018-07-19 | media_cloud | Mornaguia: La société italienne Ansaldo construit une 4ème station de production d'électricité | Publisher: realites.com.tn | https://www.realites.com.tn/2018/07/mornaguia-la-societe-italienne-ansaldo-construit-une-4eme-station-de-production-delectricite/

#### CONS-2020-05: consommation, above expected

- Window: 2020-03 to 2020-05 (2 lead months + 1 anomalous month(s): 2020-05)
- **M2 severity: STRONG** (max abs STL z = 19.2; months confirmed by M2: 0; M2 priority 2; up to 2 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_WEATHER+OIL_PRICE+UNREST+RAMADAN_EID;PERIOD_CONFOUNDED_GAS_PRICE**

**Climate** temperature anomaly mean 0.8 °C (range 0.1 to 1.9), CDD 194, HDD 145, hot days 2.

**Economy** Brent mean 26.6 USD (YoY -62 %); start-year GDP growth -9.0 %, inflation 5.6 %, unemployment 17.7 %.

European gas price 2.1 USD/MMBtu (YoY -56 %).

**Calendar** Ramadan covers 33% of the window's days and Eid holidays 3% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 323 events, 2 fatalities in the window; 107.7 events/month vs 92.3 in the prior 24 months. Main types: Protests (285), Riots (32), Explosions/Remote violence (3). Main regions: Tunis (28), Kairouan (26), Sidi Bouzid (26).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2020-03-17 | Le paiement des factures d'électricité est disponible en ligne (STEG) (leconomistemaghrebin.com) [electricity_sector] score 0.37  https://www.leconomistemaghrebin.com/2020/03/17/paiement-factures-electricite-disponible-ligne-steg/
- 2020-02-22 | STEG : Des coupures d’électricité prévues pour ce dimanche 23 février 2020 à Sousse (gnet.tn) [electricity_outage, electricity_sector] score 0.37  https://news.gnet.tn/steg-des-coupures-delectricite-prevues-pour-ce-dimanche-23-fevrier-2020-a-sousse/
- 2020-06-12 | La STEG demande au gouvernement un financement urgent (leconomistemaghrebin.com) [electricity_sector, regime_politics] score 0.37  https://www.leconomistemaghrebin.com/2020/06/12/la-steg-demande-au-gouvernement-un-financement-urgent/
- 2020-03-16 | Coronavirus-STEG: Le paiement des factures d'électricité est disponible en ligne (lapresse.tn) [electricity_sector] score 0.36  https://lapresse.tn/53203/covid-19-le-paiement-des-factures-delectricite-est-disponible-en-ligne-steg/
- 2020-06-11 | Hausse des tarifs de l'électricité, la STEG précise (realites.com.tn) [electricity_sector, law_energy] score 0.34  https://www.realites.com.tn/2020/06/hausse-des-tarifs-de-lelectricite-la-steg-precise/
- 2020-06-18 | SONATRACH - STEG (leconomistemaghrebin.com) [electricity_sector] score 0.33  https://www.leconomistemaghrebin.com/2020/06/18/sonatrach-steg-renouvellement-contrat-dachat-vente-gaz-naturel/
- 2020-04-03 | La consommation d’électricité baisse de 50 % - lexpress.mu (lexpress.mu) [electricity_sector] score 0.33  https://news.google.com/rss/articles/CBMifEFVX3lxTFBKT0V0T1FrQVlJb1k1WWRwdG11SWh5aFoyZUl4ZnJkUVdIaXFDanoyMEZsbXF1Rk9JZWNtbFJiUEROczJBLW5HbFFlV2dONnk0NDlDdUJxdWN5QWRMdlQzYkVYTTE3b3FuS3dLOWtRVy1pUjNmMmF5MUs5NHQ?oc=5
- 2020-06-24 | Paris : 210.000 foyers touchés par une coupure d'électricité d'ampleur - TF1 Info (TF1 Info) [electricity_outage, electricity_sector] score 0.32  https://news.google.com/rss/articles/CBMigwJBVV95cUxQM3NfUERmaE1pZkloUElWTGc3cHJ5bW5vY3ZNNnFRMXNfVDJBQ2JUZEFER2lQZ003ZHJsUnNlQ2FMU2NqZEJoaG9jY3MwdUg0VEJiZ0FYSnZHc1VQcEN1aWN6ZUhxSjhOSXRXUjk2ckJ4WHlvbVI3aGFhcmY4dW0wd0dKeHhuellpaVFTT2NhM0FoTnJRZ0R3LVFCeXN4cnlaanROU09tVmNScTR4MGFnbXJ0VWVhcE1UemRUNkxaWC1hTTBUbFAzdVl0S3pNRlNSTlZuRjZuSEZXMW9EMmw2Z0p5MG9zUVBQdGx2dElNbHdHd1dsLUdic0x6cThxUnQ2S05F?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2020-05-28 | Tarif Bleu EDF : le Tarif Réglementé de l’électricité en France - Choisir.com (Choisir.com) [law_energy] score 0.40  https://news.google.com/rss/articles/CBMirAFBVV95cUxOTnhnUGNGdFVpZzllWGVIYWNTa0d4dGN5ejhYLU9lV0U4SzlJZGF4MkhDMTRzazdRWGpESlZtdzVQZnR4Y09ndXc0RHlVdkN3TmJNSW91YWZIbHhUM1M4VWg3ZTFiNHNtZVowaFY5bFZ3VkM2RV90M1laR1ZDc0VQbWNHRlNMTVQ4VDlQN1ZoTUN5dlFuaFVEOVAwVnlRakNlVFdiRVp3M2JSdUI2?oc=5
- headline 2020-05-11 | TPN : tout savoir sur le Tarif de première nécessité de l’électricité - Choisir.com (Choisir.com) [law_energy] score 0.36  https://news.google.com/rss/articles/CBMinwFBVV95cUxNb29YRnk1MEpRMEU0VU1NUUoyYkRVN0s4bzdFWlN4RnJUSUpaUWRWYUdTTGNPaVBuQXlwMmphV0FaU19mdy0tSUVYYzgtQzNiYlBJeGVVTkwyMGtQVXFTVDc1MTlsaXhwT2tnV0ExMmI2ZWFmUHpTODJrbVd0cjY1dmx1V2ZtaDlxOFd2Mlp4elRQSEZ2Vm5zU0hLMFRRZkU?oc=5
- headline 2020-07-01 | La coordination de Kamour accorde un délai de 48h au gouvernement (realites.com.tn) [regime_politics] score 0.25  https://www.realites.com.tn/2020/07/la-coordination-de-kamour-accorde-un-delai-de-48h-au-gouvernement/
- headline 2020-05-07 | Une négociation entre EDF et Total sur l'électricité nucléaire au tarif Arenh est-elle encore possible ? - L'Usine Nouvelle (L'Usine Nouvelle) [law_energy] score 0.23  https://news.google.com/rss/articles/CBMi4gFBVV95cUxNc2JkYV82MFZYX2pEWFFBSjJQdHdIaWxuYldXOURGdXdrcUo4U016UVQ3N0VfMlpIZnFidzBlYXlXMXJtZEpULUQ2Y3ZGeVRrbkVYc1lSeE9IbHdBSU1EOFdsWGlfWUhaYXEwMEVxWmlNMmMzX3FwbDlsamVkS09HZUFoZjVSUFB4eDdJTUxZY19BckNPWFd1SWI5b3I3aW5MUTdLYlpvbGxOVlI1ZXU5ZHRNV2NyYjZNSzZjVTZvX01OYUQ3RE5BaTZTMVl3TjVLT0ZvSGJ2WUt3Y1JBRGtodWpn?oc=5
- headline 2020-05-20 | Les tarifs de l’électricité vont augmenter, mais le pire est évité - Le Journal de Saint-Barth (Le Journal de Saint-Barth) [law_energy] score 0.20  https://news.google.com/rss/articles/CBMi2gFBVV95cUxPTmx6U1BTYUxOZmVmVU9MR2RWWW1uWFRYZERFOFltemFvNnp3ZkVRSXN2amgtTEgwZG55di1feEZXTWVDQWlUWmF6MWNiU1MxMDM5VEVHWTVzTWJodTBrMFBSb2lSeWVnZUN3Sktra2JtdUZadnY2T3ZyVjExRm5qS010czgxaTRrYW9qcnpxR2F6YXV1d2swUGJNRkxQS1BsYUZwRDFiblNCQUFVUGQtS3hOM01lNi1JZWtLVlg1ZWF4QUwwdjlBYW5vbDh3ZVpjcU1IeXFwSTN0QQ?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality. Caveats: COVID restrictions overlap this window.


**Retrieved source records**

- 2020-03-17 | media_cloud | Le paiement des factures d'électricité est disponible en ligne (STEG) | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/03/17/paiement-factures-electricite-disponible-ligne-steg/
- 2020-02-22 | media_cloud | STEG : Des coupures d’électricité prévues pour ce dimanche 23 février 2020 à Sousse | Publisher: gnet.tn | https://news.gnet.tn/steg-des-coupures-delectricite-prevues-pour-ce-dimanche-23-fevrier-2020-a-sousse/
- 2020-06-12 | media_cloud | La STEG demande au gouvernement un financement urgent | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/06/12/la-steg-demande-au-gouvernement-un-financement-urgent/
- 2020-03-16 | media_cloud | Coronavirus-STEG: Le paiement des factures d'électricité est disponible en ligne | Publisher: lapresse.tn | https://lapresse.tn/53203/covid-19-le-paiement-des-factures-delectricite-est-disponible-en-ligne-steg/
- 2020-06-11 | media_cloud | Hausse des tarifs de l'électricité, la STEG précise | Publisher: realites.com.tn | https://www.realites.com.tn/2020/06/hausse-des-tarifs-de-lelectricite-la-steg-precise/
- 2020-06-18 | media_cloud | SONATRACH - STEG | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/06/18/sonatrach-steg-renouvellement-contrat-dachat-vente-gaz-naturel/
- 2020-04-03 | google_news_rss | La consommation d’électricité baisse de 50 % - lexpress.mu | Publisher: lexpress.mu | https://news.google.com/rss/articles/CBMifEFVX3lxTFBKT0V0T1FrQVlJb1k1WWRwdG11SWh5aFoyZUl4ZnJkUVdIaXFDanoyMEZsbXF1Rk9JZWNtbFJiUEROczJBLW5HbFFlV2dONnk0NDlDdUJxdWN5QWRMdlQzYkVYTTE3b3FuS3dLOWtRVy1pUjNmMmF5MUs5NHQ?oc=5
- 2020-06-24 | google_news_rss | Paris : 210.000 foyers touchés par une coupure d'électricité d'ampleur - TF1 Info | Publisher: TF1 Info | https://news.google.com/rss/articles/CBMigwJBVV95cUxQM3NfUERmaE1pZkloUElWTGc3cHJ5bW5vY3ZNNnFRMXNfVDJBQ2JUZEFER2lQZ003ZHJsUnNlQ2FMU2NqZEJoaG9jY3MwdUg0VEJiZ0FYSnZHc1VQcEN1aWN6ZUhxSjhOSXRXUjk2ckJ4WHlvbVI3aGFhcmY4dW0wd0dKeHhuellpaVFTT2NhM0FoTnJRZ0R3LVFCeXN4cnlaanROU09tVmNScTR4MGFnbXJ0VWVhcE1UemRUNkxaWC1hTTBUbFAzdVl0S3pNRlNSTlZuRjZuSEZXMW9EMmw2Z0p5MG9zUVBQdGx2dElNbHdHd1dsLUdic0x6cThxUnQ2S05F?oc=5

#### CONS-2020-07: consommation, below expected

- Window: 2020-05 to 2020-08 (2 lead months + 2 anomalous month(s): 2020-07;2020-08)
- **M2 severity: STRONG** (max abs STL z = 6.9; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **CONFOUNDED_COVID**

**Climate** temperature anomaly mean 0.8 °C (range -0.1 to 1.9), CDD 1052, HDD 0, hot days 15.

**Economy** Brent mean 39.4 USD (YoY -38 %); start-year GDP growth -9.0 %, inflation 5.6 %, unemployment 17.7 %.

European gas price 2.0 USD/MMBtu (YoY -47 %).

**Calendar** Ramadan covers 19% of the window's days and Eid holidays 6% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 651 events, 0 fatalities in the window; 162.8 events/month vs 94.8 in the prior 24 months. Main types: Protests (579), Riots (68), Violence against civilians (3). Main regions: Tunis (73), Gafsa (71), Kairouan (47).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2020-09-30 | Gabès : Panne technique à la station d’électricité (STEG) de Ghannouch (realites.com.tn) [electricity_outage, electricity_sector] score 0.42  https://www.realites.com.tn/2020/09/gabes-panne-technique-a-la-station-delectricite-steg-de-ghannouch/
- 2020-09-21 | Perspectives de production d'électricité (lapresse.tn) [electricity_sector] score 0.39  https://lapresse.tn/73967/perspectives-de-production-delectricite-integration-des-technologies-des-energies-renouvelables/
- 2020-03-17 | Le paiement des factures d'électricité est disponible en ligne (STEG) (leconomistemaghrebin.com) [electricity_sector] score 0.37  https://www.leconomistemaghrebin.com/2020/03/17/paiement-factures-electricite-disponible-ligne-steg/
- 2020-06-12 | La STEG demande au gouvernement un financement urgent (leconomistemaghrebin.com) [electricity_sector, regime_politics] score 0.37  https://www.leconomistemaghrebin.com/2020/06/12/la-steg-demande-au-gouvernement-un-financement-urgent/
- 2020-03-16 | Coronavirus-STEG: Le paiement des factures d'électricité est disponible en ligne (lapresse.tn) [electricity_sector] score 0.36  https://lapresse.tn/53203/covid-19-le-paiement-des-factures-delectricite-est-disponible-en-ligne-steg/
- 2020-06-11 | Hausse des tarifs de l'électricité, la STEG précise (realites.com.tn) [electricity_sector, law_energy] score 0.34  https://www.realites.com.tn/2020/06/hausse-des-tarifs-de-lelectricite-la-steg-precise/
- 2020-06-18 | SONATRACH - STEG (leconomistemaghrebin.com) [electricity_sector] score 0.33  https://www.leconomistemaghrebin.com/2020/06/18/sonatrach-steg-renouvellement-contrat-dachat-vente-gaz-naturel/
- 2020-04-03 | La consommation d’électricité baisse de 50 % - lexpress.mu (lexpress.mu) [electricity_sector] score 0.33  https://news.google.com/rss/articles/CBMifEFVX3lxTFBKT0V0T1FrQVlJb1k1WWRwdG11SWh5aFoyZUl4ZnJkUVdIaXFDanoyMEZsbXF1Rk9JZWNtbFJiUEROczJBLW5HbFFlV2dONnk0NDlDdUJxdWN5QWRMdlQzYkVYTTE3b3FuS3dLOWtRVy1pUjNmMmF5MUs5NHQ?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2020-08-20 | Le nouveau Casting du gouvernement serait-il la clé de voûte pour sortir de la crise politique en Tunisie? Voix libre ou libre voie? (leaders.com.tn) [regime_politics] score 0.47  http://www.leaders.com.tn/article/30449-le-nouveau-casting-du-gouvernement-serait-il-la-cle-de-voute-pour-sortir-de-la-crise-politique-en-tunisie-voix-libre-ou-libre-voie
- headline 2020-05-28 | Tarif Bleu EDF : le Tarif Réglementé de l’électricité en France - Choisir.com (Choisir.com) [law_energy] score 0.40  https://news.google.com/rss/articles/CBMirAFBVV95cUxOTnhnUGNGdFVpZzllWGVIYWNTa0d4dGN5ejhYLU9lV0U4SzlJZGF4MkhDMTRzazdRWGpESlZtdzVQZnR4Y09ndXc0RHlVdkN3TmJNSW91YWZIbHhUM1M4VWg3ZTFiNHNtZVowaFY5bFZ3VkM2RV90M1laR1ZDc0VQbWNHRlNMTVQ4VDlQN1ZoTUN5dlFuaFVEOVAwVnlRakNlVFdiRVp3M2JSdUI2?oc=5
- headline 2020-09-23 | Le décret royal sur l'autoconsommation d'électricité relance l'énergie solaire en Espagne - Idealista (Idealista) [law_energy] score 0.38  https://news.google.com/rss/articles/CBMi5AFBVV95cUxOTWRuSTJLekhucWRBTlF3WkNNMXQzMGRhTHc3X19BdkxLVUpFdnhmalN6Q2xoN0lTQUpoc1lpRExCMzJ6MDRVZnVBYjkxei10N0VWWktWWlZJUW1QcWxiNm8wV1FoQzNnRURuRkd2RmRveW1hNFVCNGNNdUM2OUlJRjBMeTRyd242dFV2R1p4QlBwbDBYR01aTWpWLVRoMFZtYW5JODl1S0xGR29zdlFqVGtkc2RIaW54Q1pieWczVklFOWVuMnpPMU91djZxWWdWUmw3WVo0WFgzZm1sOFBSNGFjRmzSAeoBQVVfeXFMUG1idUNQMGN2dm40OW9rVWVLQlV2UGhsSG9iSWwxODZCSFFMRE1Vb1JkYmJPM1J6WmJTazB1dEFJNWZxeWRPcElUVDFzbk14a0tJV0FJWWJBTnBhY3FrTE5na2x1ZkNkd3N5WXA2VFBNMWt2d3dSV0tJSFZKNVRwZXFKVnhlc0hGSlNfZ2tQX2cxenVIdVJDdlJWUWxnTGoxTUZuNUpER05ySzFFaXFzbWo5ajFIdFg4SjBGU2J4T0p4bFV4aXZfd2RZNUlSeE9UQU83S2FPWWxLX1pCNGxqYU42SmpsRXRpU0tB?oc=5
- headline 2020-05-11 | TPN : tout savoir sur le Tarif de première nécessité de l’électricité - Choisir.com (Choisir.com) [law_energy] score 0.36  https://news.google.com/rss/articles/CBMinwFBVV95cUxNb29YRnk1MEpRMEU0VU1NUUoyYkRVN0s4bzdFWlN4RnJUSUpaUWRWYUdTTGNPaVBuQXlwMmphV0FaU19mdy0tSUVYYzgtQzNiYlBJeGVVTkwyMGtQVXFTVDc1MTlsaXhwT2tnV0ExMmI2ZWFmUHpTODJrbVd0cjY1dmx1V2ZtaDlxOFd2Mlp4elRQSEZ2Vm5zU0hLMFRRZkU?oc=5
- headline 2020-08-26 | Gouvernement Mechichi (leconomistemaghrebin.com) [regime_politics] score 0.33  https://www.leconomistemaghrebin.com/2020/08/26/gouvernement-mechichi-chantiers-urgents-attendent-lintervention/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality. Caveats: COVID restrictions overlap this window.


**Retrieved source records**

- 2020-09-30 | media_cloud | Gabès : Panne technique à la station d’électricité (STEG) de Ghannouch | Publisher: realites.com.tn | https://www.realites.com.tn/2020/09/gabes-panne-technique-a-la-station-delectricite-steg-de-ghannouch/
- 2020-09-21 | media_cloud | Perspectives de production d'électricité | Publisher: lapresse.tn | https://lapresse.tn/73967/perspectives-de-production-delectricite-integration-des-technologies-des-energies-renouvelables/
- 2020-03-17 | media_cloud | Le paiement des factures d'électricité est disponible en ligne (STEG) | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/03/17/paiement-factures-electricite-disponible-ligne-steg/
- 2020-06-12 | media_cloud | La STEG demande au gouvernement un financement urgent | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/06/12/la-steg-demande-au-gouvernement-un-financement-urgent/
- 2020-03-16 | media_cloud | Coronavirus-STEG: Le paiement des factures d'électricité est disponible en ligne | Publisher: lapresse.tn | https://lapresse.tn/53203/covid-19-le-paiement-des-factures-delectricite-est-disponible-en-ligne-steg/
- 2020-06-11 | media_cloud | Hausse des tarifs de l'électricité, la STEG précise | Publisher: realites.com.tn | https://www.realites.com.tn/2020/06/hausse-des-tarifs-de-lelectricite-la-steg-precise/
- 2020-06-18 | media_cloud | SONATRACH - STEG | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/06/18/sonatrach-steg-renouvellement-contrat-dachat-vente-gaz-naturel/
- 2020-04-03 | google_news_rss | La consommation d’électricité baisse de 50 % - lexpress.mu | Publisher: lexpress.mu | https://news.google.com/rss/articles/CBMifEFVX3lxTFBKT0V0T1FrQVlJb1k1WWRwdG11SWh5aFoyZUl4ZnJkUVdIaXFDanoyMEZsbXF1Rk9JZWNtbFJiUEROczJBLW5HbFFlV2dONnk0NDlDdUJxdWN5QWRMdlQzYkVYTTE3b3FuS3dLOWtRVy1pUjNmMmF5MUs5NHQ?oc=5

#### CONS-2021-05: consommation, below expected

- Window: 2021-03 to 2021-08 (2 lead months + 4 anomalous month(s): 2021-05;2021-06;2021-07;2021-08)
- **M2 severity: STRONG** (max abs STL z = 10.0; months confirmed by M2: 0; M2 priority 2; up to 2 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_OIL_PRICE;PERIOD_CONFOUNDED_GAS_PRICE**

**Climate** temperature anomaly mean 1.0 °C (range -0.5 to 2.1), CDD 1188, HDD 175, hot days 28.

**Economy** Brent mean 69.6 USD (YoY 117 %); start-year GDP growth 4.7 %, inflation 5.7 %, unemployment 16.6 %.

European gas price 10.1 USD/MMBtu (YoY 392 %).

**Calendar** Ramadan covers 16% of the window's days and Eid holidays 4% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 620 events, 14 fatalities in the window; 103.3 events/month vs 132.0 in the prior 24 months. Main types: Protests (501), Riots (104), Explosions/Remote violence (7). Main regions: Tunis (107), Kairouan (52), Gafsa (38).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2021-08-10 | Tunisie - Canicule : Enregistrement d'un pic de consommation de l'électricité (kapitalis.com) [electricity_sector, heat_cold] score 0.58  http://kapitalis.com/tunisie/2021/08/10/tunisie-canicule-enregistrement-dun-pic-de-consommation-de-lelectricite/
- 2021-08-11 | Tunisie : La Consommation d’électricité atteint son pic, la STEG recommande la rationalisation et une climatisation à 26° (gnet.tn) [electricity_sector] score 0.57  https://news.gnet.tn/tunisie-la-consommation-delectricite-atteint-son-pic-la-steg-recommande-la-rationalisation-et-une-climatisation-a-26/
- 2021-08-09 | Tunisie : Longue coupure d’électricité ce lundi au quartier des Jardins d’El-Menzah I (gnet.tn) [electricity_outage, electricity_sector] score 0.46  https://news.gnet.tn/tunisie-longue-coupure-delectricite-ce-lundi-au-quartier-des-jardins-del-menzah-i/
- 2021-01-02 | STEG: Coupure de courant dimanche à Sousse (realites.com.tn) [electricity_outage, electricity_sector] score 0.41  https://www.realites.com.tn/2021/01/steg-coupure-de-courant-dimanche-a-sousse/
- 2021-09-19 | Steg: La production de près de 4 centrales électriques consacrée à la couverture des besoins croissants d'énergie (leconomistemaghrebin.com) [electricity_sector] score 0.39  https://www.leconomistemaghrebin.com/2021/09/19/steg-production-4-centrales-electriques-consacree-couverture-besoins-croissants-energie-lutilisation-climatiseurs/
- 2021-06-08 | STEG - ITFC (leconomistemaghrebin.com) [electricity_sector] score 0.33  https://www.leconomistemaghrebin.com/2021/06/08/steg-itfc-adoption-projet-loi-relatif-convention-mourabaha/
- 2021-04-11 | Disparition d'Ady Steg - | Fondation Shoah (| Fondation Shoah) [electricity_sector] score 0.33  https://news.google.com/rss/articles/CBMibkFVX3lxTE1wOVVxaDhKbW9nQkRMTmw4RHg1Y2lQS0FIMFh4cFo2V1BDVld2QUtrVFN5MTNKNmQxcU9rVDA5VERSV1dQaWpLSmdWOThZQ0FpbG9odFRoUGJXc0cwMXpBTVRrc1VCVW1Td2JCVnBB?oc=5
- 2021-02-23 | Record historique pour la production d’électricité renouvelable en 2020 ! - Enedis (Enedis) [electricity_sector] score 0.33  https://news.google.com/rss/articles/CBMitwFBVV95cUxQRkhCUFUzYS1nS2xpb0kzTnpoV1gxUFdFZk1zQlRnVExLWWtvQkdqUGlmdnRqbWhEZkVSWmIyRmVjcElQVS1RVlpvYjRGVlVWZjJEdUN2TXhEMmJjMUJNbFJXMjRENHlKV3RvR3UwOUNXWWRWZm1NQzd0RGxrTjRlUGF3WGlxRTJNaUV1bHFzalRxSGVuVDFvdDAwU2U5ODQ1WUtxREMyMmo1czlhX0EwOW1ZbkhUdkU?oc=5

**Policy, law and regime**
- 2021-07-25 [regime] President suspends parliament and dismisses government (reference list, UNVERIFIED)
- headline 2021-02-03 | Tunisie-FMI | Réaliser des performances, équilibrer les finances publiques (lapresse.tn) [law_money] score 0.47  https://lapresse.tn/86492/tunisie-fmi-realiser-des-performances-equilibrer-les-finances-publiques/
- headline 2021-06-13 | Violence de Sidi Hassine : Jilani Hammami dénonce les agissements du gouvernement Mechichi (realites.com.tn) [regime_politics] score 0.29  https://www.realites.com.tn/2021/06/violence-de-sidi-hassine-jilani-hammami-denonce-les-agissements-du-gouvernement-mechichi/
- headline 2021-03-01 | Le gouvernement grec laisse mourir un prisonnier en grève de la faim - Rapports de Force (Rapports de Force) [regime_politics] score 0.26  https://news.google.com/rss/articles/CBMisAFBVV95cUxNU1M4WkV0ZG55Q2h2QUNlR0hkcThmRGFyTlpBWGU0WUl2VThjSGR4dG5SQmFnUEVQRzJWclo2Z3dEQUpmQ0pmOUJLUUM3TU1CODhZdDVKNEd6Wll5a0N0SHFvc2hOaWdVWkQ0UUNrWnZGQ3plcERLVS1mM213Z29kWlo0OXZOb1JqR3VrSmt2ZS1vWDBxUVJtX1hpQi1SNnFkcTNuR19kZnJic1Ftdnh4NQ?oc=5
- headline 2021-04-14 | Tunisie : Après "l’incursion de la police dans les locaux de la TAP, poursuite du sit-in et boycott des activités du gouvernement" (Syndicats) (gnet.tn) [regime_politics] score 0.25  https://news.gnet.tn/tunisie-apres-lincursion-de-la-police-dans-les-locaux-de-la-tap-poursuite-du-sit-in-et-boycott-des-activites-du-gouvernement-syndicats/
- headline 2021-07-10 | Photovoltaïque : Des acteurs de la filière "inquiets" après la baisse de la subvention accordée aux équipements PV (lapresse.tn) [law_money] score 0.25  https://lapresse.tn/102859/photovoltaique-des-acteurs-de-la-filiere-inquiets-apres-la-baisse-de-la-subvention-accordee-aux-equipements-pv/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2021-08-10 | media_cloud | Tunisie - Canicule : Enregistrement d'un pic de consommation de l'électricité | Publisher: kapitalis.com | http://kapitalis.com/tunisie/2021/08/10/tunisie-canicule-enregistrement-dun-pic-de-consommation-de-lelectricite/
- 2021-08-11 | media_cloud | Tunisie : La Consommation d’électricité atteint son pic, la STEG recommande la rationalisation et une climatisation à 26° | Publisher: gnet.tn | https://news.gnet.tn/tunisie-la-consommation-delectricite-atteint-son-pic-la-steg-recommande-la-rationalisation-et-une-climatisation-a-26/
- 2021-08-09 | media_cloud | Tunisie : Longue coupure d’électricité ce lundi au quartier des Jardins d’El-Menzah I | Publisher: gnet.tn | https://news.gnet.tn/tunisie-longue-coupure-delectricite-ce-lundi-au-quartier-des-jardins-del-menzah-i/
- 2021-01-02 | media_cloud | STEG: Coupure de courant dimanche à Sousse | Publisher: realites.com.tn | https://www.realites.com.tn/2021/01/steg-coupure-de-courant-dimanche-a-sousse/
- 2021-09-19 | media_cloud | Steg: La production de près de 4 centrales électriques consacrée à la couverture des besoins croissants d'énergie | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2021/09/19/steg-production-4-centrales-electriques-consacree-couverture-besoins-croissants-energie-lutilisation-climatiseurs/
- 2021-06-08 | media_cloud | STEG - ITFC | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2021/06/08/steg-itfc-adoption-projet-loi-relatif-convention-mourabaha/
- 2021-04-11 | google_news_rss | Disparition d'Ady Steg - | Fondation Shoah | Publisher: | Fondation Shoah | https://news.google.com/rss/articles/CBMibkFVX3lxTE1wOVVxaDhKbW9nQkRMTmw4RHg1Y2lQS0FIMFh4cFo2V1BDVld2QUtrVFN5MTNKNmQxcU9rVDA5VERSV1dQaWpLSmdWOThZQ0FpbG9odFRoUGJXc0cwMXpBTVRrc1VCVW1Td2JCVnBB?oc=5
- 2021-02-23 | google_news_rss | Record historique pour la production d’électricité renouvelable en 2020 ! - Enedis | Publisher: Enedis | https://news.google.com/rss/articles/CBMitwFBVV95cUxQRkhCUFUzYS1nS2xpb0kzTnpoV1gxUFdFZk1zQlRnVExLWWtvQkdqUGlmdnRqbWhEZkVSWmIyRmVjcElQVS1RVlpvYjRGVlVWZjJEdUN2TXhEMmJjMUJNbFJXMjRENHlKV3RvR3UwOUNXWWRWZm1NQzd0RGxrTjRlUGF3WGlxRTJNaUV1bHFzalRxSGVuVDFvdDAwU2U5ODQ1WUtxREMyMmo1czlhX0EwOW1ZbkhUdkU?oc=5

#### CONS-2022-06: consommation, above expected

- Window: 2022-04 to 2022-06 (2 lead months + 1 anomalous month(s): 2022-06)
- **M2 severity: STRONG** (max abs STL z = 5.0; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_WEATHER+OIL_PRICE;PERIOD_CONFOUNDED_GAS_PRICE**

**Climate** temperature anomaly mean 1.5 °C (range -0.3 to 3.4), CDD 480, HDD 47, hot days 10.

**Economy** Brent mean 113.5 USD (YoY 65 %); start-year GDP growth 2.8 %, inflation 8.3 %, unemployment 15.3 %.

European gas price 31.6 USD/MMBtu (YoY 268 %).

**Calendar** Ramadan covers 33% of the window's days and Eid holidays 3% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 198 events, 0 fatalities in the window; 66.0 events/month vs 130.0 in the prior 24 months. Main types: Protests (184), Riots (14). Main regions: Tunis (49), Gafsa (23), Kairouan (18).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2022-06-11 | Tunisie : la Steg annonce une coupure d'électricité dimanche à Monastir (kapitalis.com) [electricity_outage, electricity_sector] score 0.59  https://kapitalis.com/tunisie/2022/06/11/tunisie-la-steg-annonce-une-coupure-delectricite-dimanche-a-monastir/
- 2022-02-15 | STEG : Coupure d'électricité à Gabès les 15 et 18 février (realites.com.tn) [electricity_outage, electricity_sector] score 0.52  https://www.realites.com.tn/2022/02/steg-coupure-delectricite-a-gabes-les-15-et-18-fevrier/
- 2022-02-15 | Steg : Coupure d'électricité à Gabès mardi 15 et vendredi 18 février 2022 (lapresse.tn) [electricity_outage, electricity_sector] score 0.47  https://lapresse.tn/123202/steg-coupure-delectricite-a-gabes-mardi-15-et-vendredi-18-fevrier-2022/
- 2022-02-05 | Tunisie-Steg : Coupures d’électricité, dimanche 6 février, dans 3 gouvernorats (kapitalis.com) [electricity_outage, electricity_sector] score 0.46  http://kapitalis.com/tunisie/2022/02/05/tunisie-steg-coupures-delectricite-dimanche-6-fevrier-dans-3-gouvernorats/
- 2022-06-04 | Tunisie : Coupures d’électricité, dimanche 5 juin 2022, dans 3 gouvernorats (Steg) (kapitalis.com) [electricity_outage, electricity_sector] score 0.45  https://kapitalis.com/tunisie/2022/06/04/tunisie-coupures-delectricite-dimanche-5-juin-2022-dans-3-gouvernorats-steg/
- 2022-04-09 | STEG : Coupures d’électricité prévues ce dimanche à Sfax (realites.com.tn) [electricity_outage, electricity_sector] score 0.42  https://www.realites.com.tn/2022/04/steg-coupures-delectricite-prevues-ce-dimanche-a-sfax/
- 2022-04-16 | Steg-Tunisie : Les zones concernées par les coupures d’électricité prévues dimanche 17 avril 2022 (kapitalis.com) [electricity_outage, electricity_sector] score 0.40  http://kapitalis.com/tunisie/2022/04/16/steg-tunisie-les-zones-concernees-par-les-coupures-delectricite-prevues-dimanche-17-avril-2022/
- 2022-07-02 | Pourquoi | Consommation d’électricité sous-évaluée (lapresse.tn) [electricity_sector] score 0.38  https://lapresse.tn/134348/pourquoi-consommation-delectricite-sous-evaluee/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2022-02-14 | La justice sous haute surveillance: Regards sur le décret-loi 2022 – 11 du 12 février 2022 portant création du Conseil supérieur provisoire de la Magistrature (leaders.com.tn) [law_energy] score 0.38  https://www.leaders.com.tn/article/32963-la-justice-sous-haute-surveillance-regards-sur-le-decret-loi-2022-11-du-12-fevrier-2022-portant-creation-du-conseil-superieur-provisoire-de-la-magistrature
- headline 2022-02-13 | Tunisie : Kaïs Saïed ne recule pas et signe de décret portant création du CSPM (kapitalis.com) [law_energy] score 0.37  http://kapitalis.com/tunisie/2022/02/13/tunisie-kais-saied-ne-recule-pas-et-signe-de-decret-portant-creation-du-cspm/
- headline 2022-06-11 | Tunisie : Taboubi continue de torpiller le projet d'accord avec le FMI (kapitalis.com) [law_money] score 0.31  https://kapitalis.com/tunisie/2022/06/11/tunisie-taboubi-continue-de-torpiller-le-projet-daccord-avec-le-fmi/
- headline 2022-06-01 | Tunisie : L’UTIPEF rejette la décision du gouvernement de généraliser la classe préparatoire à partir de l’année prochaine (gnet.tn) [regime_politics] score 0.30  https://news.gnet.tn/tunisie-lutipef-rejette-la-decision-du-gouvernement-de-generaliser-la-classe-preparatoire-a-partir-de-lannee-prochaine/
- headline 2022-06-09 | Tunisie : Hmaïdi annonce le prolongement de la grève d'une deuxième semaine, si le décret présidentiel n'est pas annulé (gnet.tn) [law_energy] score 0.27  https://news.gnet.tn/tunisie-hmaidi-annonce-le-prolongement-de-la-greve-dune-deuxieme-semaine-si-le-decret-presidentiel-nest-pas-annule/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2022-06-11 | media_cloud | Tunisie : la Steg annonce une coupure d'électricité dimanche à Monastir | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/06/11/tunisie-la-steg-annonce-une-coupure-delectricite-dimanche-a-monastir/
- 2022-02-15 | media_cloud | STEG : Coupure d'électricité à Gabès les 15 et 18 février | Publisher: realites.com.tn | https://www.realites.com.tn/2022/02/steg-coupure-delectricite-a-gabes-les-15-et-18-fevrier/
- 2022-02-15 | media_cloud | Steg : Coupure d'électricité à Gabès mardi 15 et vendredi 18 février 2022 | Publisher: lapresse.tn | https://lapresse.tn/123202/steg-coupure-delectricite-a-gabes-mardi-15-et-vendredi-18-fevrier-2022/
- 2022-02-05 | media_cloud | Tunisie-Steg : Coupures d’électricité, dimanche 6 février, dans 3 gouvernorats | Publisher: kapitalis.com | http://kapitalis.com/tunisie/2022/02/05/tunisie-steg-coupures-delectricite-dimanche-6-fevrier-dans-3-gouvernorats/
- 2022-06-04 | media_cloud | Tunisie : Coupures d’électricité, dimanche 5 juin 2022, dans 3 gouvernorats (Steg) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/06/04/tunisie-coupures-delectricite-dimanche-5-juin-2022-dans-3-gouvernorats-steg/
- 2022-04-09 | media_cloud | STEG : Coupures d’électricité prévues ce dimanche à Sfax | Publisher: realites.com.tn | https://www.realites.com.tn/2022/04/steg-coupures-delectricite-prevues-ce-dimanche-a-sfax/
- 2022-04-16 | media_cloud | Steg-Tunisie : Les zones concernées par les coupures d’électricité prévues dimanche 17 avril 2022 | Publisher: kapitalis.com | http://kapitalis.com/tunisie/2022/04/16/steg-tunisie-les-zones-concernees-par-les-coupures-delectricite-prevues-dimanche-17-avril-2022/
- 2022-07-02 | media_cloud | Pourquoi | Consommation d’électricité sous-évaluée | Publisher: lapresse.tn | https://lapresse.tn/134348/pourquoi-consommation-delectricite-sous-evaluee/

#### CONS-2023-05: consommation, mixed

- Window: 2023-03 to 2023-07 (2 lead months + 3 anomalous month(s): 2023-05;2023-06;2023-07)
- **M2 severity: STRONG** (max abs STL z = 5.7; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_WEATHER+OIL_PRICE;PERIOD_CONFOUNDED_GAS_PRICE**

**Climate** temperature anomaly mean 1.2 °C (range -0.9 to 4.1), CDD 800, HDD 119, hot days 21.

**Economy** Brent mean 78.7 USD (YoY -31 %); start-year GDP growth 0.2 %, inflation 9.3 %, unemployment 15.1 %.

European gas price 11.5 USD/MMBtu (YoY -68 %).

**Calendar** Ramadan covers 20% of the window's days and Eid holidays 5% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 270 events, 6 fatalities in the window; 54.0 events/month vs 83.2 in the prior 24 months. Main types: Protests (224), Riots (31), Strategic developments (6). Main regions: Tunis (55), Kairouan (30), Sfax (27).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2023-07-10 | STEG : premier pic de demande d'électricité de la saison enregistré (realites.com.tn) [electricity_sector] score 0.63  https://realites.com.tn/fr/steg-premier-pic-de-demande-delectricite-de-la-saison-enregistre/
- 2023-07-20 | Coupure d'électricité et sur-consommation: la solution de la STEG (realites.com.tn) [electricity_outage, electricity_sector] score 0.62  https://realites.com.tn/fr/coupure-delectricite-et-sur-consommation-la-solution-de-la-steg/
- 2023-07-09 | STEG: La Tunisie a connu samedi son 1er pic de consommation électrique de l'été (lapresse.tn) [electricity_sector] score 0.47  https://lapresse.tn/162884/la-tunisie-a-connu-samedi-son-1er-pic-de-consommation-electrique-de-lete-steg/
- 2023-07-11 | Consommation d'électricité: la Tunisie bat un nouveau record (realites.com.tn) [electricity_sector] score 0.41  https://realites.com.tn/fr/consommation-delectricite-la-tunisie-bat-un-nouveau-record/
- 2023-07-15 | Tunisie: la production d’électricité a baissé de 5% (leconomistemaghrebin.com) [electricity_sector] score 0.40  https://www.leconomistemaghrebin.com/2023/07/15/tunisie-la-production-delectricite-a-baisse-de-5/
- 2023-08-15 | Tunisie : baisse de la production globale d’électricité (-8%) (kapitalis.com) [electricity_sector] score 0.40  https://kapitalis.com/tunisie/2023/08/15/tunisie-baisse-de-la-production-globale-delectricite-8/
- 2023-07-13 | STEG: coupure de courant à Monastir ce dimanche (realites.com.tn) [electricity_outage, electricity_sector] score 0.39  https://realites.com.tn/fr/steg-coupure-de-courant-a-monastir-ce-dimanche/
- 2023-07-20 | Nouveau pic de consommation d'énergie (lapresse.tn) [untagged] score 0.39  https://lapresse.tn/163593/nouveau-pic-de-consommation-denergie-la-steg-fait-recourt-au-delestage-electrique-periodique/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2023-04-26 | La Tunisie a de bonnes raisons de rejeter l’accord avec le FMI (kapitalis.com) [law_money] score 0.36  https://kapitalis.com/tunisie/2023/04/26/la-tunisie-a-de-bonnes-raisons-de-rejeter-laccord-avec-le-fmi/
- headline 2023-06-22 | Tunisie: 9,8 milliards de dinars évités grâce à la maîtrise de l'énergie en 12 ans (leconomistemaghrebin.com) [law_money] score 0.33  https://www.leconomistemaghrebin.com/2023/06/22/tunisie-98-milliards-de-dinars-evites-grace-a-la-maitrise-de-lenergie-en-12-ans/
- headline 2023-06-23 | Accord entre la Tunisie et le FMI sur un programme de réformes "juste" (leconomistemaghrebin.com) [law_money] score 0.32  https://www.leconomistemaghrebin.com/2023/06/23/accord-entre-la-tunisie-et-le-fmi-sur-un-programme-de-reformes-juste/
- headline 2023-04-26 | Prix de l'électricité en France : tarif officiel du kWh | Février 2026 - Effy | Rénovation énergétique (Effy | Rénovation énergétique) [law_energy] score 0.32  https://news.google.com/rss/articles/CBMiY0FVX3lxTE1pS21Eenk5LXhEZVBtNm9kb2Q0bVRkZFlBWGhTY3BZNE5mREVuMml0LWtVQ0VsWHJvMG40aEhEOGlXQldKZVBrOUtGTHJHeVlkbmFQX05BeUV3YkRLRkZvbTZDbw?oc=5
- headline 2023-04-11 | Le FMI ne ferme pas la porte devant la Tunisie (kapitalis.com) [law_money] score 0.31  https://kapitalis.com/tunisie/2023/04/11/le-fmi-ne-ferme-pas-la-porte-devant-la-tunisie/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2023-07-10 | media_cloud | STEG : premier pic de demande d'électricité de la saison enregistré | Publisher: realites.com.tn | https://realites.com.tn/fr/steg-premier-pic-de-demande-delectricite-de-la-saison-enregistre/
- 2023-07-20 | media_cloud | Coupure d'électricité et sur-consommation: la solution de la STEG | Publisher: realites.com.tn | https://realites.com.tn/fr/coupure-delectricite-et-sur-consommation-la-solution-de-la-steg/
- 2023-07-09 | media_cloud | STEG: La Tunisie a connu samedi son 1er pic de consommation électrique de l'été | Publisher: lapresse.tn | https://lapresse.tn/162884/la-tunisie-a-connu-samedi-son-1er-pic-de-consommation-electrique-de-lete-steg/
- 2023-07-11 | media_cloud | Consommation d'électricité: la Tunisie bat un nouveau record | Publisher: realites.com.tn | https://realites.com.tn/fr/consommation-delectricite-la-tunisie-bat-un-nouveau-record/
- 2023-07-15 | media_cloud | Tunisie: la production d’électricité a baissé de 5% | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2023/07/15/tunisie-la-production-delectricite-a-baisse-de-5/
- 2023-08-15 | media_cloud | Tunisie : baisse de la production globale d’électricité (-8%) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2023/08/15/tunisie-baisse-de-la-production-globale-delectricite-8/
- 2023-07-13 | media_cloud | STEG: coupure de courant à Monastir ce dimanche | Publisher: realites.com.tn | https://realites.com.tn/fr/steg-coupure-de-courant-a-monastir-ce-dimanche/
- 2023-07-20 | media_cloud | Nouveau pic de consommation d'énergie | Publisher: lapresse.tn | https://lapresse.tn/163593/nouveau-pic-de-consommation-denergie-la-steg-fait-recourt-au-delestage-electrique-periodique/

### MODERATE anomalies (15)

#### CONS-2011-08: consommation, mixed

- Window: 2011-06 to 2011-09 (2 lead months + 2 anomalous month(s): 2011-08;2011-09)
- **M2 severity: MODERATE** (max abs STL z = 2.0; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_RAMADAN_EID**

**Climate** temperature anomaly mean -0.1 °C (range -0.8 to 0.8), CDD 1070, HDD 0, hot days 11.

**Economy** Brent mean 113.5 USD (YoY 49 %); start-year GDP growth -2.0 %, inflation 3.2 %, unemployment 18.3 %.

European gas price 10.7 USD/MMBtu (YoY 32 %).

**Calendar** Ramadan covers 24% of the window's days and Eid holidays 2% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** not available (ACLED starts 2013-01).

**News** none retrieved for this window (not scraped yet, or no match).

**Policy, law and regime**
- no dated event from the reference list falls in this window.

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality. Caveats: news coverage too thin to verify.

#### CONS-2013-11: consommation, below expected

- Window: 2013-09 to 2013-11 (2 lead months + 1 anomalous month(s): 2013-11)
- **M2 severity: MODERATE** (max abs STL z = 2.2; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **UNEXPLAINED_BY_AVAILABLE_DRIVERS**

**Climate** temperature anomaly mean 0.7 °C (range -0.3 to 2.4), CDD 438, HDD 77, hot days 1.

**Economy** Brent mean 109.5 USD (YoY -2 %); start-year GDP growth 2.4 %, inflation 5.3 %, unemployment 15.9 %.

European gas price 11.3 USD/MMBtu (YoY -1 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 4% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 94 events, 31 fatalities in the window; 31.3 events/month vs n/a in the prior 24 months. Main types: Protests (50), Battles (12), Riots (11). Main regions: Tunis (21), Kasserine (12), Kef (7).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2013-11-13 | Des ajustements prévus au niveau des factures de consommation de la STEG (leconomistemaghrebin.com) [electricity_sector] score 0.30  http://www.leconomistemaghrebin.com/2013/11/13/des-ajustements-prevus-au-niveau-des-factures-de-consommation-de-la-steg/
- 2013-10-02 | Entreprises : STEG International à la recherche d’un nouvel élan - Webmanagercenter (Webmanagercenter) [electricity_sector] score 0.27  https://news.google.com/rss/articles/CBMitAFBVV95cUxPS0Q5aF94QU50UGNNb3VBNHpYM1h6TnRtUkhWaS1VRFJ3TFVwblZLZW9rMURaenloSDNTeVRRTlJ4dXlYT1pCVWJGM0piSmtQQVNJbzZDOUJCTlZpZm5qQVpkYzhOR3JvdExiYjZhZXJuNFlMX3V4WmE2cjJPU0VPQXFkTkswdDdWcUx0WHdqQk55c2gzQVU4RzBDdU1kbklIblJQMTJSQTBPS1lJZHJHb3ZEREw?oc=5
- 2013-09-29 | Tunisia leads Arab countries in sustainable energy - Utilities Middle East (Utilities Middle East) [untagged] score 0.27  https://news.google.com/rss/articles/CBMingFBVV95cUxQVkx1Q2FYTjNIblpTSXFZUGFwLUtzcklFM3lpRjcyVlNsdTNGVXg0UmpTYlpjZXNZQjJINmZSclNQNHdTc1lnQjBCTTFUeVgyYWw1d2dNY1phZEpvM0hYLXpTT2NUQkJUNmdHYzJzS01QYk9yb0c1Z1lYTURMa2tEVU9lM3p2cUNHUnRoTmZoSDJIN0R5OVNVSG5RdGhfQQ?oc=5
- 2013-09-20 | Tunisie : Les agents et les cadres de la STEG observent un sit-in de protestation (leconomistemaghrebin.com) [electricity_sector, unrest_strike] score 0.27  http://www.leconomistemaghrebin.com/2013/09/20/les-agents-et-les-cadres-de-la-steg-observent-un-sit-in-de-protestation/
- 2013-10-02 | Congo: panne d'électricité à Brazzaville - RFI (RFI) [electricity_outage, electricity_sector] score 0.26  https://news.google.com/rss/articles/CBMikAFBVV95cUxQdzVIcE9rZ0dwSHpyZ3BVTVAwNWFRRnZSOV8zUWZ2TTdBOUJ2NEFrUXdocFRIZU1NWnR2MXJXc1FURXBRSE1WOXFJUGJEdXQzcWEwZnBIOUVZNlUxdEpjeGdiRHVraWppY1RCVGt1QzVNLVJwSFl3YUtqMFFmYXlkZjI4MENJanI4aW8xLVRSWkM?oc=5
- 2013-10-07 | Tunisie : Le PDG de la STEG annonce l'annulation de la facture intermédiaire (leconomistemaghrebin.com) [electricity_sector] score 0.25  http://www.leconomistemaghrebin.com/2013/10/07/le-pdg-de-la-steg-annonce-lannulation-de-la-facture-intermediaire/
- 2013-09-08 | Incendie d'un garage : dix lieux-dits privés d'électricité - L'Yonne Républicaine (L'Yonne Républicaine) [electricity_sector] score 0.23  https://news.google.com/rss/articles/CBMivAFBVV95cUxOZE1KbnlyOHVuOUtwZW1sTk9wS2NCTDQyc2h4ZWlEMkNoWHFzU0xNNnU5bEFiMzhaRkFYZDRqR2RQUHRqdFN1TjFCUnV5QkZ3QUdCdWtadTIzcmVMNUhCUm9EYmlSbi1qbGZ1LVd4VkFBNkgwR05DRzNZWl9HRXRaVzJSell2MEJnMlZpYnR4ZGtldU5EODZUdTMtUmJ3eG5ILWRjcWtvNFVPT3hlQ0N4bnBra1kwMTFVMllEaw?oc=5
- 2013-10-22 | Tunisie : 8ème convention d'affaires Batimaghreb (leconomistemaghrebin.com) [untagged] score 0.23  http://www.leconomistemaghrebin.com/2013/10/22/8eme-convention-daffaires-de-batimaghreb/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2013-11-14 | UTICA : création d’un comité de suivi de la Loi de finances et du budget 2014 (leconomistemaghrebin.com) [law_money] score 0.50  http://www.leconomistemaghrebin.com/2013/11/14/utica-creation-dun-comite-de-suivi-de-la-loi-de-finances-et-du-budget-2014/
- headline 2013-09-20 | Tunisie : Vers la suppression de la subvention destinée aux industries énergivores (leconomistemaghrebin.com) [law_money] score 0.39  http://www.leconomistemaghrebin.com/2013/09/20/vers-la-suppression-de-la-subvention-destinee-aux-industries-energivores/
- headline 2013-11-21 | Nidhal Ouerfelli : le montant de la subvention de l’énergie sera revu à la baisse (leconomistemaghrebin.com) [law_money] score 0.39  http://www.leconomistemaghrebin.com/2013/11/21/nidhal-ouerfelli-la-subvention-de-lenergie-sera-revu-a-la-baisse/
- headline 2013-11-14 | France/Tunisie : subvention de 1,3 million de DT pour les régions déshéritées (leconomistemaghrebin.com) [law_money] score 0.38  http://www.leconomistemaghrebin.com/2013/11/14/francetunisie-subvention-de-13-million-de-dt-pour-les-regions-desheritees/
- headline 2013-10-23 | La Tunisie en attente d’une promesse de départ du gouvernement - Mali Actu (Mali Actu) [regime_politics] score 0.29  https://news.google.com/rss/articles/CBMiiwFBVV95cUxOWXdvU3g0LXpLVXJqclpwV053VURDSXVqeTB5d2hGN1BRNkdxTVdFNHpHeV9YWjlJbTVPTVZDdVc2UTZZeHo1cFBfNUg1QjFSZjlnZEc0T1lUQ0k4M0RWU191enUxVmZIUUZfcHZkOWZ4N0I0T1FxbmE1cWtFVUJlVVJ1NUwtaDJUdUdj0gGTAUFVX3lxTE9TTXFBaHlXaV9GMXAzYkt5VDY0SlJBTUdvZDliT0dRd2hDaUVSdjlBRjZybEpEMnhtMnV1S1NQdGwxblpUWEc0TE9HN0lpR3pRWkRfclBNbWFiSkpXUkJiUGkzWkktLTd1NmFPd2M5UlphZXNEdEswT184YkVTcXlNS25IQjNMQXdTcVJlZUxMX05PNA?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2013-11-13 | media_cloud | Des ajustements prévus au niveau des factures de consommation de la STEG | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2013/11/13/des-ajustements-prevus-au-niveau-des-factures-de-consommation-de-la-steg/
- 2013-10-02 | google_news_rss | Entreprises : STEG International à la recherche d’un nouvel élan - Webmanagercenter | Publisher: Webmanagercenter | https://news.google.com/rss/articles/CBMitAFBVV95cUxPS0Q5aF94QU50UGNNb3VBNHpYM1h6TnRtUkhWaS1VRFJ3TFVwblZLZW9rMURaenloSDNTeVRRTlJ4dXlYT1pCVWJGM0piSmtQQVNJbzZDOUJCTlZpZm5qQVpkYzhOR3JvdExiYjZhZXJuNFlMX3V4WmE2cjJPU0VPQXFkTkswdDdWcUx0WHdqQk55c2gzQVU4RzBDdU1kbklIblJQMTJSQTBPS1lJZHJHb3ZEREw?oc=5
- 2013-09-29 | google_news_rss | Tunisia leads Arab countries in sustainable energy - Utilities Middle East | Publisher: Utilities Middle East | https://news.google.com/rss/articles/CBMingFBVV95cUxQVkx1Q2FYTjNIblpTSXFZUGFwLUtzcklFM3lpRjcyVlNsdTNGVXg0UmpTYlpjZXNZQjJINmZSclNQNHdTc1lnQjBCTTFUeVgyYWw1d2dNY1phZEpvM0hYLXpTT2NUQkJUNmdHYzJzS01QYk9yb0c1Z1lYTURMa2tEVU9lM3p2cUNHUnRoTmZoSDJIN0R5OVNVSG5RdGhfQQ?oc=5
- 2013-09-20 | media_cloud | Tunisie : Les agents et les cadres de la STEG observent un sit-in de protestation | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2013/09/20/les-agents-et-les-cadres-de-la-steg-observent-un-sit-in-de-protestation/
- 2013-10-02 | google_news_rss | Congo: panne d'électricité à Brazzaville - RFI | Publisher: RFI | https://news.google.com/rss/articles/CBMikAFBVV95cUxQdzVIcE9rZ0dwSHpyZ3BVTVAwNWFRRnZSOV8zUWZ2TTdBOUJ2NEFrUXdocFRIZU1NWnR2MXJXc1FURXBRSE1WOXFJUGJEdXQzcWEwZnBIOUVZNlUxdEpjeGdiRHVraWppY1RCVGt1QzVNLVJwSFl3YUtqMFFmYXlkZjI4MENJanI4aW8xLVRSWkM?oc=5
- 2013-10-07 | media_cloud | Tunisie : Le PDG de la STEG annonce l'annulation de la facture intermédiaire | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2013/10/07/le-pdg-de-la-steg-annonce-lannulation-de-la-facture-intermediaire/
- 2013-09-08 | google_news_rss | Incendie d'un garage : dix lieux-dits privés d'électricité - L'Yonne Républicaine | Publisher: L'Yonne Républicaine | https://news.google.com/rss/articles/CBMivAFBVV95cUxOZE1KbnlyOHVuOUtwZW1sTk9wS2NCTDQyc2h4ZWlEMkNoWHFzU0xNNnU5bEFiMzhaRkFYZDRqR2RQUHRqdFN1TjFCUnV5QkZ3QUdCdWtadTIzcmVMNUhCUm9EYmlSbi1qbGZ1LVd4VkFBNkgwR05DRzNZWl9HRXRaVzJSell2MEJnMlZpYnR4ZGtldU5EODZUdTMtUmJ3eG5ILWRjcWtvNFVPT3hlQ0N4bnBra1kwMTFVMllEaw?oc=5
- 2013-10-22 | media_cloud | Tunisie : 8ème convention d'affaires Batimaghreb | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2013/10/22/8eme-convention-daffaires-de-batimaghreb/

#### CONS-2016-11: consommation, mixed

- Window: 2016-09 to 2016-12 (2 lead months + 2 anomalous month(s): 2016-11;2016-12)
- **M2 severity: MODERATE** (max abs STL z = 2.1; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **UNEXPLAINED_BY_AVAILABLE_DRIVERS**

**Climate** temperature anomaly mean 0.9 °C (range -0.1 to 1.5), CDD 410, HDD 173, hot days 1.

**Economy** Brent mean 48.5 USD (YoY 10 %); start-year GDP growth 1.1 %, inflation 3.6 %, unemployment 15.6 %.

European gas price 5.2 USD/MMBtu (YoY -8 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 3% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 215 events, 4 fatalities in the window; 53.8 events/month vs 44.6 in the prior 24 months. Main types: Protests (157), Riots (31), Explosions/Remote violence (15). Main regions: Tunis (41), Kasserine (27), Medenine (27).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2016-12-03 | STEG: Kasserine privée d’électricité, demain (realites.com.tn) [electricity_sector] score 0.48  http://www.realites.com.tn/2016/12/steg-kasserine-privee-delectricite-demain/?pk_campaign=feed&pk_kwd=steg-kasserine-privee-delectricite-demain
- 2016-12-12 | Coupure générale d'électricité - franceguyane.fr (franceguyane.fr) [electricity_outage, electricity_sector] score 0.38  https://news.google.com/rss/articles/CBMioAFBVV95cUxNY0RBVzY1UVNfZFRXRHF0blp6a19xM0c3THVQZ0FNUGhRWTVfTFZibTVwU3lFc3V6T29jRW56VGxfNTNEN2FuUVRRN3M4Y05hdjFGVDE0RF9QSEpleVVCOUd4VWFLcVZfb25pemcwS2tNenJ3bXBoX3FCQ0hUV0N5Mnp2LVRfYnNWb05obUk3VllVUXhDMEpIUTBwYUtmOHlh?oc=5
- 2016-11-02 | 2 morts dans une clinique à Tunis à cause d’une coupure de l’électricité (realites.com.tn) [electricity_outage, electricity_sector] score 0.32  http://www.realites.com.tn/2016/11/2-morts-dans-une-clinique-a-tunis-a-cause-dune-coupure-de-lelectricite/?pk_campaign=feed&pk_kwd=2-morts-dans-une-clinique-a-tunis-a-cause-dune-coupure-de-lelectricite
- 2016-11-03 | La STEG sous le poids d’une dette astronomique (realites.com.tn) [electricity_sector, law_money] score 0.29  http://www.realites.com.tn/2016/11/la-steg-sous-le-poids-dune-dette-astronomique/?pk_campaign=feed&pk_kwd=la-steg-sous-le-poids-dune-dette-astronomique
- 2016-11-29 | Tunisia 2020 (leconomistemaghrebin.com) [untagged] score 0.28  http://www.leconomistemaghrebin.com/2016/11/29/tunisia-2020-programme-officiel/
- 2016-12-25 | Nouveau PDG pour la STEG (realites.com.tn) [electricity_sector] score 0.26  http://www.realites.com.tn/2016/12/la-steg-a-son-nouveau-pdg/?pk_campaign=feed&pk_kwd=la-steg-a-son-nouveau-pdg
- 2016-11-23 | Raoul, le parrain repenti du trafic d’électricité à Abidjan raconte - Le Monde.fr (Le Monde.fr) [electricity_sector] score 0.25  https://news.google.com/rss/articles/CBMizwFBVV95cUxQUzIwR0xqdHNDZ3p6U0tLaFVQdVc1TnVFbk1FaGRTN0NEb3c4SXZzcmpNUlNiampnTU4xaGJCSUQyb2RrUXdJcTgzSnhteE12S0hOT08ycmpJcjZmODZPTjRrRjUwb3VjWjdrN19zOUwxV0UxdEFQRlZ0S3ROY0YxWWRTOUM2N2tLbl9FRE15d25LX0hMTWVzOWlwWEcxZUdPN251SUVzX0pGeVZsVW9yM0VKZFo1YmhoUnUyRGFxSFBBTFo4LUtKaGtreUlRVEk?oc=5
- 2016-08-28 | Coupures d'électricité - franceguyane.fr (franceguyane.fr) [electricity_outage, electricity_sector] score 0.25  https://news.google.com/rss/articles/CBMilgFBVV95cUxQclYzR0pWZ3dsV3AwTnN0alRNMzlvQzZXZEVWSG1ZZnZPWFJXaEQzeW9fUEV3Nk9lT01FWGFZSUFjVElzZXltUmotZUhlMFoyYllkZlB6VDdPSEF2ekQzRG9EZUx2c0RHZElfNkc0YjNyQWlPVWcwZmtuVXJ4R05BanEwdmltOWZFblhaVXBhc2xaV3paOHc?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2016-12-03 | Loi de finances 2017 (realites.com.tn) [law_money] score 0.70  http://www.realites.com.tn/2016/12/loi-de-finances-2017-les-avocats-encore-en-rogne/?pk_campaign=feed&pk_kwd=loi-de-finances-2017-les-avocats-encore-en-rogne
- headline 2016-12-13 | Adoption de la loi de Finances 2017 … Et après ! (realites.com.tn) [law_money] score 0.58  http://www.realites.com.tn/2016/12/adoption-de-la-loi-de-finances-2017-et-apres/?pk_campaign=feed&pk_kwd=adoption-de-la-loi-de-finances-2017-et-apres
- headline 2016-12-03 | Accord gouvernement-UGTT: le FMI serait-il contre? (realites.com.tn) [law_money, regime_politics] score 0.34  http://www.realites.com.tn/2016/12/accord-gouvernement-ugtt-le-fmi-serait-il-contre/?pk_campaign=feed&pk_kwd=accord-gouvernement-ugtt-le-fmi-serait-il-contre
- headline 2016-11-04 | des factures « électrisantes » faute de subvention de l’Etat (realites.com.tn) [law_money] score 0.32  http://www.realites.com.tn/2017/07/steg-des-factures-electrisantes-faute-de-subvention-de-letat/
- headline 2016-07-02 | Dette publique de la Tunisie (leconomistemaghrebin.com) [law_money] score 0.23  http://www.leconomistemaghrebin.com/2016/07/02/dette-publique-tunisie-taux-perspectives/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2016-12-03 | media_cloud | STEG: Kasserine privée d’électricité, demain | Publisher: realites.com.tn | http://www.realites.com.tn/2016/12/steg-kasserine-privee-delectricite-demain/?pk_campaign=feed&pk_kwd=steg-kasserine-privee-delectricite-demain
- 2016-12-12 | google_news_rss | Coupure générale d'électricité - franceguyane.fr | Publisher: franceguyane.fr | https://news.google.com/rss/articles/CBMioAFBVV95cUxNY0RBVzY1UVNfZFRXRHF0blp6a19xM0c3THVQZ0FNUGhRWTVfTFZibTVwU3lFc3V6T29jRW56VGxfNTNEN2FuUVRRN3M4Y05hdjFGVDE0RF9QSEpleVVCOUd4VWFLcVZfb25pemcwS2tNenJ3bXBoX3FCQ0hUV0N5Mnp2LVRfYnNWb05obUk3VllVUXhDMEpIUTBwYUtmOHlh?oc=5
- 2016-11-02 | media_cloud | 2 morts dans une clinique à Tunis à cause d’une coupure de l’électricité | Publisher: realites.com.tn | http://www.realites.com.tn/2016/11/2-morts-dans-une-clinique-a-tunis-a-cause-dune-coupure-de-lelectricite/?pk_campaign=feed&pk_kwd=2-morts-dans-une-clinique-a-tunis-a-cause-dune-coupure-de-lelectricite
- 2016-11-03 | media_cloud | La STEG sous le poids d’une dette astronomique | Publisher: realites.com.tn | http://www.realites.com.tn/2016/11/la-steg-sous-le-poids-dune-dette-astronomique/?pk_campaign=feed&pk_kwd=la-steg-sous-le-poids-dune-dette-astronomique
- 2016-11-29 | media_cloud | Tunisia 2020 | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2016/11/29/tunisia-2020-programme-officiel/
- 2016-12-25 | media_cloud | Nouveau PDG pour la STEG | Publisher: realites.com.tn | http://www.realites.com.tn/2016/12/la-steg-a-son-nouveau-pdg/?pk_campaign=feed&pk_kwd=la-steg-a-son-nouveau-pdg
- 2016-11-23 | google_news_rss | Raoul, le parrain repenti du trafic d’électricité à Abidjan raconte - Le Monde.fr | Publisher: Le Monde.fr | https://news.google.com/rss/articles/CBMizwFBVV95cUxQUzIwR0xqdHNDZ3p6U0tLaFVQdVc1TnVFbk1FaGRTN0NEb3c4SXZzcmpNUlNiampnTU4xaGJCSUQyb2RrUXdJcTgzSnhteE12S0hOT08ycmpJcjZmODZPTjRrRjUwb3VjWjdrN19zOUwxV0UxdEFQRlZ0S3ROY0YxWWRTOUM2N2tLbl9FRE15d25LX0hMTWVzOWlwWEcxZUdPN251SUVzX0pGeVZsVW9yM0VKZFo1YmhoUnUyRGFxSFBBTFo4LUtKaGtreUlRVEk?oc=5
- 2016-08-28 | google_news_rss | Coupures d'électricité - franceguyane.fr | Publisher: franceguyane.fr | https://news.google.com/rss/articles/CBMilgFBVV95cUxQclYzR0pWZ3dsV3AwTnN0alRNMzlvQzZXZEVWSG1ZZnZPWFJXaEQzeW9fUEV3Nk9lT01FWGFZSUFjVElzZXltUmotZUhlMFoyYllkZlB6VDdPSEF2ekQzRG9EZUx2c0RHZElfNkc0YjNyQWlPVWcwZmtuVXJ4R05BanEwdmltOWZFblhaVXBhc2xaV3paOHc?oc=5

#### CONS-2017-08: consommation, above expected

- Window: 2017-06 to 2017-08 (2 lead months + 1 anomalous month(s): 2017-08)
- **M2 severity: MODERATE** (max abs STL z = 2.8; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **UNEXPLAINED_BY_AVAILABLE_DRIVERS**

**Climate** temperature anomaly mean 1.0 °C (range 0.8 to 1.2), CDD 944, HDD 0, hot days 22.

**Economy** Brent mean 48.9 USD (YoY 6 %); start-year GDP growth 2.3 %, inflation 5.3 %, unemployment 15.3 %.

European gas price 5.1 USD/MMBtu (YoY 15 %).

**Calendar** Ramadan covers 28% of the window's days and Eid holidays 3% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 149 events, 7 fatalities in the window; 49.7 events/month vs 59.9 in the prior 24 months. Main types: Protests (76), Riots (40), Strategic developments (11). Main regions: Tunis (32), Kasserine (17), Kebili (17).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2017-08-04 | Consommation record de l’électricité: La STEG recourt à l’importation (realites.com.tn) [electricity_sector] score 0.43  http://www.realites.com.tn/2017/08/consommation-record-de-lelectricite-la-steg-recourt-a-limportation/
- 2017-07-06 | La STEG face aux défis de la surconsommation estivale d’électricité (realites.com.tn) [electricity_sector] score 0.37  http://www.realites.com.tn/2017/07/la-steg-face-aux-defis-de-la-surconsommation-estivale-delectricite/
- 2017-07-04 | Saint-Saëns. L'accident d'une ambulance provoque une coupure d'électricité - Actu.fr (Actu.fr) [electricity_outage, electricity_sector] score 0.31  https://news.google.com/rss/articles/CBMixgFBVV95cUxORzd6TWxfTzBIZUdCdjJyMkxNelM4UWliczVsWGc0ajc2dTdreC1VZmZkUFFDX1lvb1ZtdFZEQVY2QS10eEctaFZhSlNBVUNWQkUyQjdvTGUyUEdUS1NNRmQ2b28xbkEyM2NfaDlrU3pRZ0dpUFQzY2VXdnN4NmE4QThhM1FrLUV5S29LR21BNjIxRjJoVHFKTG9ZNlZXbHltMU1jdXlUWG9HdHlVaGw1U3FHY3QtUHNiX1hLRjRkdUZlVGl1UEE?oc=5
- 2017-08-03 | TuNur, un projet de production et d'exportation d’électricité vers l’Europe (leconomistemaghrebin.com) [electricity_sector] score 0.31  http://www.leconomistemaghrebin.com/2017/08/03/tunisie-tunur-projet-de-production-dexportation-delectricite-vers-leurope/
- 2017-08-18 | Le magasin Carrefour Cité Europe est fermé en raison d'une coupure d'électricité interne ! - radio6.fr (radio6.fr) [electricity_outage, electricity_sector, fuel_gas_supply] score 0.29  https://news.google.com/rss/articles/CBMixAFBVV95cUxPekxTQkNyWVdRTHBTSkpqTW9tZ1dFSlJwUXpqd2NOaGlwM1JmSWtYR21iX1haQlR1cXVHMlhRMWpyQzhGb1oyYlpxRVoxNEhnVXk3R1hWUzBkem9yZndvQk9uUlMyV3d5ZHBDMGpfUFZCQzdBX2dmQldDZm9YZFlZd3Atczh6LWZiV0R6Rkw4NU9XRnhLakpDNXdpd1ZyRzJ4Qi1YZGd6UFBhNG16LVhwa3dlMTBWU0tXa1U4eExRVHZPdWVQ?oc=5
- 2017-09-25 | Gambie: pénurie d'eau et d'électricité - BBC (BBC) [electricity_sector, fuel_gas_supply] score 0.27  https://news.google.com/rss/articles/CBMiVkFVX3lxTE5jbXZvVmwtU1ZwTG14X3hfNGZ2NENjMVMzbnZUV01vMXpuX1BVcXZoWXJ5bWlwdWw4b2RJNFZ4Y3RxVDBLcl9xVnlUaFNUckp5TkREeThB0gFbQVVfeXFMT2FxX3dYa1c0bGtYT2hEdEtNRHo0UUVIZUIzS1RFQWh0UlRDOGM4ajJtbjZHQTFlWmlKY2VDSVBqa1pqRXNpZDFxaFBGTHJKWXNFNXlrVmJVOTNiSQ?oc=5
- 2017-09-15 | Pour fermer 25 réacteurs nucléaires, il faudra réduire la consommation d’électricité - Reporterre, le média de l'écologie (Reporterre, le média de l'écologie) [electricity_sector] score 0.27  https://news.google.com/rss/articles/CBMimgFBVV95cUxPX1FZczdnLWI0elRYR1ZPUm9yd0g4SndNdTh5QTRzYXpzdE5zdUE5VjhrZTVyQnRBMnozejJXdFNGUFN5SVJXZG5FcEJ4UzNKOU9tbmZnN3ZlcXpxSktjQTFNMmc4bFdxSmtWSWtsY1lpRkxoOG5KWXVBZVhUOXhSbXdBaklJWnd5QzV2SFlLNlU3cnI1NF9yOGZB?oc=5
- 2017-09-28 | Toujours privés d'électricité : signalez la panne - guadeloupe.franceantilles.fr (guadeloupe.franceantilles.fr) [electricity_outage, electricity_sector] score 0.23  https://news.google.com/rss/articles/CBMivwFBVV95cUxPZnVPMDB5SGo2V1VVVmxralJFdm80dUFaM09pWGlPSFJPN0tYMV9kRkFYamJJbDh6d1Y1R2tVVmtXTHdEVnBzLUdMcWtiaHh3N1pFWE9aNnRTZ25NYVpybkZvZlAwVDRXb056c3A3akFZM1RXUXFwWjA0dU5wSE5KcDFqakVhR2FPWXhoVDFWaml1dWVMYkxGaGlmbV9vLXV3RnJjSFNPeGh0LUZPQ3VLZ21Db2hzSFNsUk5aZXZERQ?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2017-08-10 | la loi de finances 2018 doit être audacieuse (leconomistemaghrebin.com) [law_money] score 0.57  http://www.leconomistemaghrebin.com/2017/08/10/kais-allani-loi-de-finances-2018-etre-audacieuse/
- headline 2017-07-29 | Que reproche-t-on à la lettre d’intention signée entre le FMI et la Tunisie ? (realites.com.tn) [law_money] score 0.24  http://www.realites.com.tn/2017/08/que-reproche-t-on-a-la-lettre-dintention-signee-entre-le-fmi-et-la-tunisie/
- headline 2017-08-30 | Electricité : AD Majoris inaugure le décret sur l'autoconsommation - Les Echos (Les Echos) [law_energy] score 0.19  https://news.google.com/rss/articles/CBMipAFBVV95cUxOREtKZmxWQVhkb3pBV0dJeFd0QUFpczFaOHJSOGs4YnA3R0pVQlJkTHR1RHZaS1JKaUE2R1VLcmVCb2Z5bGZoaTN2TjByY1B2TDBTX1FWZC13a0cwMmhic2poU3BEU2k5UGI4a1liMjNmMnBmNEF5V3pGUnZZbVAtTnNWUzZPODJzalFSYzdmRFQzRWpNbHk2OUQ2bmRHM2szRnk4dg?oc=5
- headline 2017-06-21 | entente entre l’UGTT et le gouvernement (realites.com.tn) [regime_politics] score 0.16  http://www.realites.com.tn/2017/06/kebili-entente-entre-lugtt-et-le-gouvernement/
- headline 2017-07-22 | نشطاء يسخرون من عمود كهرباء يتوسط طريق جديد: «الحكومة عندها بُعد نظر» - المصري اليوم (المصري اليوم) [regime_politics] score 0.12  https://news.google.com/rss/articles/CBMiX0FVX3lxTE5NNkU4WFhGbkxZSDc3ZUZ5ekFQajRSTjQtSEx4b2xueEJEdDRHSXdBSWF6U05UbTBQMmlXbFd2YjBYVHprQThOSEctM2h4bWFybjFFQ2h3c2xBelpfRlEw?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2017-08-04 | media_cloud | Consommation record de l’électricité: La STEG recourt à l’importation | Publisher: realites.com.tn | http://www.realites.com.tn/2017/08/consommation-record-de-lelectricite-la-steg-recourt-a-limportation/
- 2017-07-06 | media_cloud | La STEG face aux défis de la surconsommation estivale d’électricité | Publisher: realites.com.tn | http://www.realites.com.tn/2017/07/la-steg-face-aux-defis-de-la-surconsommation-estivale-delectricite/
- 2017-07-04 | google_news_rss | Saint-Saëns. L'accident d'une ambulance provoque une coupure d'électricité - Actu.fr | Publisher: Actu.fr | https://news.google.com/rss/articles/CBMixgFBVV95cUxORzd6TWxfTzBIZUdCdjJyMkxNelM4UWliczVsWGc0ajc2dTdreC1VZmZkUFFDX1lvb1ZtdFZEQVY2QS10eEctaFZhSlNBVUNWQkUyQjdvTGUyUEdUS1NNRmQ2b28xbkEyM2NfaDlrU3pRZ0dpUFQzY2VXdnN4NmE4QThhM1FrLUV5S29LR21BNjIxRjJoVHFKTG9ZNlZXbHltMU1jdXlUWG9HdHlVaGw1U3FHY3QtUHNiX1hLRjRkdUZlVGl1UEE?oc=5
- 2017-08-03 | media_cloud | TuNur, un projet de production et d'exportation d’électricité vers l’Europe | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2017/08/03/tunisie-tunur-projet-de-production-dexportation-delectricite-vers-leurope/
- 2017-08-18 | google_news_rss | Le magasin Carrefour Cité Europe est fermé en raison d'une coupure d'électricité interne ! - radio6.fr | Publisher: radio6.fr | https://news.google.com/rss/articles/CBMixAFBVV95cUxPekxTQkNyWVdRTHBTSkpqTW9tZ1dFSlJwUXpqd2NOaGlwM1JmSWtYR21iX1haQlR1cXVHMlhRMWpyQzhGb1oyYlpxRVoxNEhnVXk3R1hWUzBkem9yZndvQk9uUlMyV3d5ZHBDMGpfUFZCQzdBX2dmQldDZm9YZFlZd3Atczh6LWZiV0R6Rkw4NU9XRnhLakpDNXdpd1ZyRzJ4Qi1YZGd6UFBhNG16LVhwa3dlMTBWU0tXa1U4eExRVHZPdWVQ?oc=5
- 2017-09-25 | google_news_rss | Gambie: pénurie d'eau et d'électricité - BBC | Publisher: BBC | https://news.google.com/rss/articles/CBMiVkFVX3lxTE5jbXZvVmwtU1ZwTG14X3hfNGZ2NENjMVMzbnZUV01vMXpuX1BVcXZoWXJ5bWlwdWw4b2RJNFZ4Y3RxVDBLcl9xVnlUaFNUckp5TkREeThB0gFbQVVfeXFMT2FxX3dYa1c0bGtYT2hEdEtNRHo0UUVIZUIzS1RFQWh0UlRDOGM4ajJtbjZHQTFlWmlKY2VDSVBqa1pqRXNpZDFxaFBGTHJKWXNFNXlrVmJVOTNiSQ?oc=5
- 2017-09-15 | google_news_rss | Pour fermer 25 réacteurs nucléaires, il faudra réduire la consommation d’électricité - Reporterre, le média de l'écologie | Publisher: Reporterre, le média de l'écologie | https://news.google.com/rss/articles/CBMimgFBVV95cUxPX1FZczdnLWI0elRYR1ZPUm9yd0g4SndNdTh5QTRzYXpzdE5zdUE5VjhrZTVyQnRBMnozejJXdFNGUFN5SVJXZG5FcEJ4UzNKOU9tbmZnN3ZlcXpxSktjQTFNMmc4bFdxSmtWSWtsY1lpRkxoOG5KWXVBZVhUOXhSbXdBaklJWnd5QzV2SFlLNlU3cnI1NF9yOGZB?oc=5
- 2017-09-28 | google_news_rss | Toujours privés d'électricité : signalez la panne - guadeloupe.franceantilles.fr | Publisher: guadeloupe.franceantilles.fr | https://news.google.com/rss/articles/CBMivwFBVV95cUxPZnVPMDB5SGo2V1VVVmxralJFdm80dUFaM09pWGlPSFJPN0tYMV9kRkFYamJJbDh6d1Y1R2tVVmtXTHdEVnBzLUdMcWtiaHh3N1pFWE9aNnRTZ25NYVpybkZvZlAwVDRXb056c3A3akFZM1RXUXFwWjA0dU5wSE5KcDFqakVhR2FPWXhoVDFWaml1dWVMYkxGaGlmbV9vLXV3RnJjSFNPeGh0LUZPQ3VLZ21Db2hzSFNsUk5aZXZERQ?oc=5

#### CONS-2017-11: consommation, mixed

- Window: 2017-09 to 2017-12 (2 lead months + 2 anomalous month(s): 2017-11;2017-12)
- **M2 severity: MODERATE** (max abs STL z = 2.6; months confirmed by M2: 0; M2 priority 2; up to 2 of 3 detectors agree)
- Evidence level: **UNEXPLAINED_BY_AVAILABLE_DRIVERS**

**Climate** temperature anomaly mean -1.0 °C (range -1.5 to -0.2), CDD 299, HDD 295, hot days 2.

**Economy** Brent mean 60.2 USD (YoY 24 %); start-year GDP growth 2.3 %, inflation 5.3 %, unemployment 15.3 %.

European gas price 6.5 USD/MMBtu (YoY 26 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 3% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 215 events, 7 fatalities in the window; 53.8 events/month vs 61.6 in the prior 24 months. Main types: Protests (132), Riots (52), Battles (10). Main regions: Tunis (48), Kasserine (21), Sfax (20).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2017-08-04 | Consommation record de l’électricité: La STEG recourt à l’importation (realites.com.tn) [electricity_sector] score 0.43  http://www.realites.com.tn/2017/08/consommation-record-de-lelectricite-la-steg-recourt-a-limportation/
- 2017-07-06 | La STEG face aux défis de la surconsommation estivale d’électricité (realites.com.tn) [electricity_sector] score 0.37  http://www.realites.com.tn/2017/07/la-steg-face-aux-defis-de-la-surconsommation-estivale-delectricite/
- 2017-07-04 | Saint-Saëns. L'accident d'une ambulance provoque une coupure d'électricité - Actu.fr (Actu.fr) [electricity_outage, electricity_sector] score 0.31  https://news.google.com/rss/articles/CBMixgFBVV95cUxORzd6TWxfTzBIZUdCdjJyMkxNelM4UWliczVsWGc0ajc2dTdreC1VZmZkUFFDX1lvb1ZtdFZEQVY2QS10eEctaFZhSlNBVUNWQkUyQjdvTGUyUEdUS1NNRmQ2b28xbkEyM2NfaDlrU3pRZ0dpUFQzY2VXdnN4NmE4QThhM1FrLUV5S29LR21BNjIxRjJoVHFKTG9ZNlZXbHltMU1jdXlUWG9HdHlVaGw1U3FHY3QtUHNiX1hLRjRkdUZlVGl1UEE?oc=5
- 2017-08-03 | TuNur, un projet de production et d'exportation d’électricité vers l’Europe (leconomistemaghrebin.com) [electricity_sector] score 0.31  http://www.leconomistemaghrebin.com/2017/08/03/tunisie-tunur-projet-de-production-dexportation-delectricite-vers-leurope/
- 2017-11-09 | COP23 vs l'augmentation de la consommation française d'électricité - Fondation IFRAP (Fondation IFRAP) [electricity_sector] score 0.30  https://news.google.com/rss/articles/CBMirgFBVV95cUxNRFhrRWlnc2FiQUpZZllDeGV1V3B0MVhScTlOVGIzczlYRDFnOGRLMUZlWXhFeFdoR2V0WXFGQ3htODFxTjVHRGFlOEx2N25IVUdrUHZfVUdzZnl4U3NHdkJfNW1FWUN4b1hBczNNalY5T0o4VVRsSll6NVptSGIySGdGMGJhOTU0OWlXNGVfWWxfOXpzMk1icDJPSi1wLTAyWTFfa29DLUxzckFNc0E?oc=5
- 2017-08-18 | Le magasin Carrefour Cité Europe est fermé en raison d'une coupure d'électricité interne ! - radio6.fr (radio6.fr) [electricity_outage, electricity_sector, fuel_gas_supply] score 0.29  https://news.google.com/rss/articles/CBMixAFBVV95cUxPekxTQkNyWVdRTHBTSkpqTW9tZ1dFSlJwUXpqd2NOaGlwM1JmSWtYR21iX1haQlR1cXVHMlhRMWpyQzhGb1oyYlpxRVoxNEhnVXk3R1hWUzBkem9yZndvQk9uUlMyV3d5ZHBDMGpfUFZCQzdBX2dmQldDZm9YZFlZd3Atczh6LWZiV0R6Rkw4NU9XRnhLakpDNXdpd1ZyRzJ4Qi1YZGd6UFBhNG16LVhwa3dlMTBWU0tXa1U4eExRVHZPdWVQ?oc=5
- 2017-09-25 | Gambie: pénurie d'eau et d'électricité - BBC (BBC) [electricity_sector, fuel_gas_supply] score 0.27  https://news.google.com/rss/articles/CBMiVkFVX3lxTE5jbXZvVmwtU1ZwTG14X3hfNGZ2NENjMVMzbnZUV01vMXpuX1BVcXZoWXJ5bWlwdWw4b2RJNFZ4Y3RxVDBLcl9xVnlUaFNUckp5TkREeThB0gFbQVVfeXFMT2FxX3dYa1c0bGtYT2hEdEtNRHo0UUVIZUIzS1RFQWh0UlRDOGM4ajJtbjZHQTFlWmlKY2VDSVBqa1pqRXNpZDFxaFBGTHJKWXNFNXlrVmJVOTNiSQ?oc=5
- 2017-11-16 | Factures STEG des mosquées: il est temps d'arrêter l'hémorragie (tunisiefocus.com) [electricity_sector] score 0.27  http://www.tunisiefocus.com/culture/factures-steg-mosquees-temps-darreter-lhemorragie-180618/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2017-08-10 | la loi de finances 2018 doit être audacieuse (leconomistemaghrebin.com) [law_money] score 0.57  http://www.leconomistemaghrebin.com/2017/08/10/kais-allani-loi-de-finances-2018-etre-audacieuse/
- headline 2017-07-29 | Que reproche-t-on à la lettre d’intention signée entre le FMI et la Tunisie ? (realites.com.tn) [law_money] score 0.24  http://www.realites.com.tn/2017/08/que-reproche-t-on-a-la-lettre-dintention-signee-entre-le-fmi-et-la-tunisie/
- headline 2017-11-28 | Le gouvernement face aux grèves de fin d’année (realites.com.tn) [regime_politics] score 0.22  https://www.realites.com.tn/2017/11/gouvernement-face-aux-greves-de-fin-dannee/
- headline 2017-10-19 | Menace de grève dans les raffineries de Normandie : la CGT lance un ultimatum au gouvernement - Actu.fr (Actu.fr) [regime_politics] score 0.21  https://news.google.com/rss/articles/CBMirwFBVV95cUxNUEVMd3hqVGktUXdidVp3d0tidjRrZlUyQVVhUm5FT3ZPcEhDUE1zMTZqQ0pjSWJIbS1nQllCcDM5ZXM3VjVBSFVMVVduZmdIMXlCWmx1NFJIWFpfRVROQ21wLXhBd1kyOXVQdkpaQnlHSGl0c0I4YzNiVDd5VDlrZTZNY0xNLUdhdDRaenJfUWdBUTJqTjAxdm1vN0hPVmhmTDBzOFJkbG81UUZPckJz?oc=5
- headline 2017-08-30 | Electricité : AD Majoris inaugure le décret sur l'autoconsommation - Les Echos (Les Echos) [law_energy] score 0.19  https://news.google.com/rss/articles/CBMipAFBVV95cUxOREtKZmxWQVhkb3pBV0dJeFd0QUFpczFaOHJSOGs4YnA3R0pVQlJkTHR1RHZaS1JKaUE2R1VLcmVCb2Z5bGZoaTN2TjByY1B2TDBTX1FWZC13a0cwMmhic2poU3BEU2k5UGI4a1liMjNmMnBmNEF5V3pGUnZZbVAtTnNWUzZPODJzalFSYzdmRFQzRWpNbHk2OUQ2bmRHM2szRnk4dg?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2017-08-04 | media_cloud | Consommation record de l’électricité: La STEG recourt à l’importation | Publisher: realites.com.tn | http://www.realites.com.tn/2017/08/consommation-record-de-lelectricite-la-steg-recourt-a-limportation/
- 2017-07-06 | media_cloud | La STEG face aux défis de la surconsommation estivale d’électricité | Publisher: realites.com.tn | http://www.realites.com.tn/2017/07/la-steg-face-aux-defis-de-la-surconsommation-estivale-delectricite/
- 2017-07-04 | google_news_rss | Saint-Saëns. L'accident d'une ambulance provoque une coupure d'électricité - Actu.fr | Publisher: Actu.fr | https://news.google.com/rss/articles/CBMixgFBVV95cUxORzd6TWxfTzBIZUdCdjJyMkxNelM4UWliczVsWGc0ajc2dTdreC1VZmZkUFFDX1lvb1ZtdFZEQVY2QS10eEctaFZhSlNBVUNWQkUyQjdvTGUyUEdUS1NNRmQ2b28xbkEyM2NfaDlrU3pRZ0dpUFQzY2VXdnN4NmE4QThhM1FrLUV5S29LR21BNjIxRjJoVHFKTG9ZNlZXbHltMU1jdXlUWG9HdHlVaGw1U3FHY3QtUHNiX1hLRjRkdUZlVGl1UEE?oc=5
- 2017-08-03 | media_cloud | TuNur, un projet de production et d'exportation d’électricité vers l’Europe | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2017/08/03/tunisie-tunur-projet-de-production-dexportation-delectricite-vers-leurope/
- 2017-11-09 | google_news_rss | COP23 vs l'augmentation de la consommation française d'électricité - Fondation IFRAP | Publisher: Fondation IFRAP | https://news.google.com/rss/articles/CBMirgFBVV95cUxNRFhrRWlnc2FiQUpZZllDeGV1V3B0MVhScTlOVGIzczlYRDFnOGRLMUZlWXhFeFdoR2V0WXFGQ3htODFxTjVHRGFlOEx2N25IVUdrUHZfVUdzZnl4U3NHdkJfNW1FWUN4b1hBczNNalY5T0o4VVRsSll6NVptSGIySGdGMGJhOTU0OWlXNGVfWWxfOXpzMk1icDJPSi1wLTAyWTFfa29DLUxzckFNc0E?oc=5
- 2017-08-18 | google_news_rss | Le magasin Carrefour Cité Europe est fermé en raison d'une coupure d'électricité interne ! - radio6.fr | Publisher: radio6.fr | https://news.google.com/rss/articles/CBMixAFBVV95cUxPekxTQkNyWVdRTHBTSkpqTW9tZ1dFSlJwUXpqd2NOaGlwM1JmSWtYR21iX1haQlR1cXVHMlhRMWpyQzhGb1oyYlpxRVoxNEhnVXk3R1hWUzBkem9yZndvQk9uUlMyV3d5ZHBDMGpfUFZCQzdBX2dmQldDZm9YZFlZd3Atczh6LWZiV0R6Rkw4NU9XRnhLakpDNXdpd1ZyRzJ4Qi1YZGd6UFBhNG16LVhwa3dlMTBWU0tXa1U4eExRVHZPdWVQ?oc=5
- 2017-09-25 | google_news_rss | Gambie: pénurie d'eau et d'électricité - BBC | Publisher: BBC | https://news.google.com/rss/articles/CBMiVkFVX3lxTE5jbXZvVmwtU1ZwTG14X3hfNGZ2NENjMVMzbnZUV01vMXpuX1BVcXZoWXJ5bWlwdWw4b2RJNFZ4Y3RxVDBLcl9xVnlUaFNUckp5TkREeThB0gFbQVVfeXFMT2FxX3dYa1c0bGtYT2hEdEtNRHo0UUVIZUIzS1RFQWh0UlRDOGM4ajJtbjZHQTFlWmlKY2VDSVBqa1pqRXNpZDFxaFBGTHJKWXNFNXlrVmJVOTNiSQ?oc=5
- 2017-11-16 | media_cloud | Factures STEG des mosquées: il est temps d'arrêter l'hémorragie | Publisher: tunisiefocus.com | http://www.tunisiefocus.com/culture/factures-steg-mosquees-temps-darreter-lhemorragie-180618/

#### CONS-2019-05: consommation, below expected

- Window: 2019-03 to 2019-06 (2 lead months + 2 anomalous month(s): 2019-05;2019-06)
- **M2 severity: MODERATE** (max abs STL z = 2.8; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_RAMADAN_EID**

**Climate** temperature anomaly mean 0.0 °C (range -1.4 to 1.9), CDD 363, HDD 174, hot days 7.

**Economy** Brent mean 68.2 USD (YoY -6 %); start-year GDP growth 1.6 %, inflation 6.7 %, unemployment 17.2 %.

European gas price 4.5 USD/MMBtu (YoY -36 %).

**Calendar** Ramadan covers 24% of the window's days and Eid holidays 2% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 538 events, 17 fatalities in the window; 134.5 events/month vs 74.5 in the prior 24 months. Main types: Protests (452), Riots (47), Strategic developments (13). Main regions: Tunis (69), Kasserine (50), Gafsa (48).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2019-07-10 | Pic de chaleur : après la SONEDE, la STEG appelle à éviter la sur-consommation d'électricité (realites.com.tn) [electricity_sector, heat_cold] score 0.53  https://www.realites.com.tn/2019/07/pic-de-chaleur-apres-la-sonede-la-steg-appelle-a-eviter-la-sur-consommation-delectricite/
- 2019-06-25 | Gaz et électricité : la STEG aurait augmenté ses tarifs (realites.com.tn) [electricity_sector, fuel_gas_supply, law_energy] score 0.40  https://www.realites.com.tn/2019/06/gaz-et-electricite-la-steg-aurait-augmente-ses-tarifs/
- 2019-03-21 | Quand EDF tente de limiter la consommation d'électricité des Indiens - Le Point (Le Point) [electricity_sector] score 0.35  https://news.google.com/rss/articles/CBMixAFBVV95cUxQcHJsaUNTVjdVMDRFckhoLWVVTWdHbXhRNGNNUVdxTl9vUEhfUE9GNDZDWlpKa2kycXU4Zk9lOXc1b0pOeERwQTBkZTVyV0tTNHMyYVlXN2s1ekZFaXZRTUF4V2hOTkRfNnQ2MnRtMGc3OVJYczBYN05XZmowWEhfOGh0dzdVcmhvbmN1QVl2SEozZ09aTlFXZHdyU0cxd3NhbzZPNXZidldEeUlSSjcxS1A4ZDhCeGJSSTdfamlVc3dOM3U0?oc=5
- 2019-05-14 | A Dieppe, une coupure d'électricité programmée vendredi 17 mai - Actu.fr (Actu.fr) [electricity_outage, electricity_sector] score 0.31  https://news.google.com/rss/articles/CBMipwFBVV95cUxQdkFKQXFKU1ZuVDVxXzBkSnl2VVpzMUM1VmVZM29DTnlGX1JZZWVOVEo3WmdzU3M0M1l3R3J3cnZYYkZ0bnB3aUxxblZ3WndrZEI0Q25La1NhcVRlZ1FweGpyZkRMZmI4THk4U1liWE91U05OM0I1SEpBdFVzTklVMmVYZWo1bmF5MXBPamxHRUJFNGtwMHRlZXktekJtRGJ0OHJkSXFRbw?oc=5
- 2019-05-14 | Bretagne : une production d’électricité d’origine renouvelable (EnR) en hausse de 12 % - Bretagne Économique (Bretagne Économique) [electricity_sector] score 0.28  https://news.google.com/rss/articles/CBMixAFBVV95cUxOVkZzUDhtUmhRUkZTZ2hrd3lRanpJOXRsd1Z2djR5eWZjSUoxTjVnOGkwQ0xGNG9PVVpiWUNvNzZmQUhnVGpad2J5TE5jZWpyU21OcVoyWmhZMngzektHem50ZFl6ZGxheU1Ramtwd3BtZGNDZFNjWnhLNDE3T3hMY2FwWVdPdzZuUmpWc0s5YV94SmZpU2xKeldSZWlRS05vNWdES2NPbjRsM3FMZWtuZUJqbW9vdnptM1NoVnFEeHdPUGpJ?oc=5
- 2019-05-10 | Une première depuis 1882 pour la production britannique d’électricité… - Connaissance des Énergies (Connaissance des Énergies) [electricity_sector] score 0.28  https://news.google.com/rss/articles/CBMitgFBVV95cUxNQ3RWXy1vU0J1UWc2U09EN2U3THVqTi1rVzFJd1MtT2lMdkhVMDRiRFNFa1lHTE10ZVJRRUFfNzV1UE5aOXM1TUR6QjhiT0xRQ1hBaDN0Z2NFVHRxcVFMVFJQMWxMa3ZMcEdmaFdvc01fVDYyenpBc2xzcFJ1eWstanFhcnFoMEl6RUZiZ3ZhMkVQc194ZE9QN3B1NkM4V3JzR094Mi1HR3pHWU84VkdfZDVWTmtvZw?oc=5
- 2019-06-08 | Tunisie: Annulation de la grève des agents de la STEG (realites.com.tn) [electricity_sector, unrest_strike] score 0.27  https://www.realites.com.tn/2019/06/tunisie-annulation-de-la-greve-des-agents-de-la-steg/
- 2019-05-28 | Tunisie: les agents de la STEG en grève de deux jours (realites.com.tn) [electricity_sector, unrest_strike] score 0.27  https://www.realites.com.tn/2019/05/tunisie-les-agents-de-la-steg-en-greve-de-deux-jours/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2019-05-31 | ​Hausse du tarif réglementé : comment est calculé le prix de l’électricité ? - lanouvellerepublique.fr (lanouvellerepublique.fr) [law_energy] score 0.33  https://news.google.com/rss/articles/CBMikwFBVV95cUxPR3NkdmRHUHl6MU9FMW9HMEYwTlRZZ1FxeTNpSVhfbDhQYXpaQnBTM09sVTA2Yjd4RHhOcHNUdG9BWi12MlMyUE96MGFDaFBSRkhFazdIWV9OczUzenhnTjhvRk1XSXd5X2d6UnBhTzJzZnBJTjlXRnFYZGNYN20wZ1JyWjJ3UjBYNU03UldVNU8tdmc?oc=5
- headline 2019-07-31 | Évolution des tarifs réglementés de vente d’électricité et de gaz naturel au 1er août 2019 - énergie-info (énergie-info) [law_energy] score 0.29  https://news.google.com/rss/articles/CBMiugFBVV95cUxPSVRBRnpfYURub1l6Ty15Tl9VcW12WXV4RHRZWlVNZll3cjlrTzVzVlRORHVQYlNiUGFCLVozS0dQdXVQYUNHWEgzNDdrV1NOUVhPOE41dzZJMTI4MjJOTDhjZVNJbHd2ZGJRbGhIUHhRVlJETEpocHp4WjU1elJOc0JCQ2cwNGxkVjltYzdDaDBZT3Z5ZXFHVTV2ODY0NFF5cVMwdnV1Q2YtNGJ4QVJ3a1UtTXNnajFST1E?oc=5
- headline 2019-05-31 | Prix de l’électricité : non, le tarif en France n’est pas parmi les plus bas d’Europe - Ouest-France (Ouest-France) [law_energy] score 0.28  https://news.google.com/rss/articles/CBMi2wFBVV95cUxNbk9IR2pEaUxLenl6ZkJBNjVWWFJhUXUzOHpfQ0dOYTlFclF3YzRhLWVGakVIdVk5UkFYR1FDMTRHZFc1OXJNUkh0NU5CNGZVT3FTZFE1aFVscF9xeVRYTFlKVnpuNm11NWxPMFYzTXE5MmpMcjNkMTFlUktSakROX2NPTExSNExIaXhwT3NLbURvQXE5TjBldzh6R2FFelo3R2JzOW5MSE9hVlBqSGVWNEFmNG9iWF9TZHBiclI3dnc4Z05kcmJ4eVY3RmVSWlBNUDNkVkcyWW1hZnM?oc=5
- headline 2019-04-10 | Douaniers : plus d’un mois de grève et sans réponse du gouvernement - Force Ouvrière (Force Ouvrière) [regime_politics] score 0.19  https://news.google.com/rss/articles/CBMiigFBVV95cUxNQ1VraTRoOEdNMFF5Q05YOFlfQ2QyTzR3WmlfdEwyQnFKMFIwZkpjcGlLQ0FQTlZCNEZ4bWJWUy1MTGZKMlZVbjRHdE02cElJakRtbzdtQmptOUNpd0FzX0c3ZVRKV2xnaGRFLWhnVmMxVW9Qa1BVMktBZ2d4OWJ5ZWNmZEtzWEpoYVE?oc=5
- headline 2019-05-31 | Tarifs de l’électricité : de quels avantages bénéficient vraiment les salariés d’EDF ? - Le Parisien (Le Parisien) [law_energy] score 0.19  https://news.google.com/rss/articles/CBMiswFBVV95cUxNSDlSYnRCdGV1YVR4S0hhem1YdFdra19FSkxiT2hKNVdnaG8td1NOVHZYSExReU5fdVUxd2N1eldBa3NOTDA0NlBaSVZnT0l0TS1HUWlTMHlfM1A3Y3BqZVo0QlJZMGN5U21oNlY4Z0VEUnNaU3pJMXhHQVhpSzFEamtPQlZoakVjd2FFRzBFcG1Fd0JsR0I5QVRabENOWmpEcXdBXy1uTWdSVzZPUER0WEp1VQ?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2019-07-10 | media_cloud | Pic de chaleur : après la SONEDE, la STEG appelle à éviter la sur-consommation d'électricité | Publisher: realites.com.tn | https://www.realites.com.tn/2019/07/pic-de-chaleur-apres-la-sonede-la-steg-appelle-a-eviter-la-sur-consommation-delectricite/
- 2019-06-25 | media_cloud | Gaz et électricité : la STEG aurait augmenté ses tarifs | Publisher: realites.com.tn | https://www.realites.com.tn/2019/06/gaz-et-electricite-la-steg-aurait-augmente-ses-tarifs/
- 2019-03-21 | google_news_rss | Quand EDF tente de limiter la consommation d'électricité des Indiens - Le Point | Publisher: Le Point | https://news.google.com/rss/articles/CBMixAFBVV95cUxQcHJsaUNTVjdVMDRFckhoLWVVTWdHbXhRNGNNUVdxTl9vUEhfUE9GNDZDWlpKa2kycXU4Zk9lOXc1b0pOeERwQTBkZTVyV0tTNHMyYVlXN2s1ekZFaXZRTUF4V2hOTkRfNnQ2MnRtMGc3OVJYczBYN05XZmowWEhfOGh0dzdVcmhvbmN1QVl2SEozZ09aTlFXZHdyU0cxd3NhbzZPNXZidldEeUlSSjcxS1A4ZDhCeGJSSTdfamlVc3dOM3U0?oc=5
- 2019-05-14 | google_news_rss | A Dieppe, une coupure d'électricité programmée vendredi 17 mai - Actu.fr | Publisher: Actu.fr | https://news.google.com/rss/articles/CBMipwFBVV95cUxQdkFKQXFKU1ZuVDVxXzBkSnl2VVpzMUM1VmVZM29DTnlGX1JZZWVOVEo3WmdzU3M0M1l3R3J3cnZYYkZ0bnB3aUxxblZ3WndrZEI0Q25La1NhcVRlZ1FweGpyZkRMZmI4THk4U1liWE91U05OM0I1SEpBdFVzTklVMmVYZWo1bmF5MXBPamxHRUJFNGtwMHRlZXktekJtRGJ0OHJkSXFRbw?oc=5
- 2019-05-14 | google_news_rss | Bretagne : une production d’électricité d’origine renouvelable (EnR) en hausse de 12 % - Bretagne Économique | Publisher: Bretagne Économique | https://news.google.com/rss/articles/CBMixAFBVV95cUxOVkZzUDhtUmhRUkZTZ2hrd3lRanpJOXRsd1Z2djR5eWZjSUoxTjVnOGkwQ0xGNG9PVVpiWUNvNzZmQUhnVGpad2J5TE5jZWpyU21OcVoyWmhZMngzektHem50ZFl6ZGxheU1Ramtwd3BtZGNDZFNjWnhLNDE3T3hMY2FwWVdPdzZuUmpWc0s5YV94SmZpU2xKeldSZWlRS05vNWdES2NPbjRsM3FMZWtuZUJqbW9vdnptM1NoVnFEeHdPUGpJ?oc=5
- 2019-05-10 | google_news_rss | Une première depuis 1882 pour la production britannique d’électricité… - Connaissance des Énergies | Publisher: Connaissance des Énergies | https://news.google.com/rss/articles/CBMitgFBVV95cUxNQ3RWXy1vU0J1UWc2U09EN2U3THVqTi1rVzFJd1MtT2lMdkhVMDRiRFNFa1lHTE10ZVJRRUFfNzV1UE5aOXM1TUR6QjhiT0xRQ1hBaDN0Z2NFVHRxcVFMVFJQMWxMa3ZMcEdmaFdvc01fVDYyenpBc2xzcFJ1eWstanFhcnFoMEl6RUZiZ3ZhMkVQc194ZE9QN3B1NkM4V3JzR094Mi1HR3pHWU84VkdfZDVWTmtvZw?oc=5
- 2019-06-08 | media_cloud | Tunisie: Annulation de la grève des agents de la STEG | Publisher: realites.com.tn | https://www.realites.com.tn/2019/06/tunisie-annulation-de-la-greve-des-agents-de-la-steg/
- 2019-05-28 | media_cloud | Tunisie: les agents de la STEG en grève de deux jours | Publisher: realites.com.tn | https://www.realites.com.tn/2019/05/tunisie-les-agents-de-la-steg-en-greve-de-deux-jours/

#### CONS-2019-08: consommation, below expected

- Window: 2019-06 to 2019-08 (2 lead months + 1 anomalous month(s): 2019-08)
- **M2 severity: MODERATE** (max abs STL z = 2.9; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **UNEXPLAINED_BY_AVAILABLE_DRIVERS;PERIOD_CONFOUNDED_GAS_PRICE**

**Climate** temperature anomaly mean 1.4 °C (range 1.0 to 1.9), CDD 983, HDD 0, hot days 22.

**Economy** Brent mean 62.4 USD (YoY -15 %); start-year GDP growth 1.6 %, inflation 6.7 %, unemployment 17.2 %.

European gas price 3.6 USD/MMBtu (YoY -53 %).

**Calendar** Ramadan covers 4% of the window's days and Eid holidays 8% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 239 events, 12 fatalities in the window; 79.7 events/month vs 82.3 in the prior 24 months. Main types: Protests (199), Riots (22), Battles (7). Main regions: Gafsa (38), Tunis (29), Kairouan (26).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2019-07-10 | Pic de chaleur : après la SONEDE, la STEG appelle à éviter la sur-consommation d'électricité (realites.com.tn) [electricity_sector, heat_cold] score 0.53  https://www.realites.com.tn/2019/07/pic-de-chaleur-apres-la-sonede-la-steg-appelle-a-eviter-la-sur-consommation-delectricite/
- 2019-06-25 | Gaz et électricité : la STEG aurait augmenté ses tarifs (realites.com.tn) [electricity_sector, fuel_gas_supply, law_energy] score 0.40  https://www.realites.com.tn/2019/06/gaz-et-electricite-la-steg-aurait-augmente-ses-tarifs/
- 2019-08-12 | Coupures d'électricité au jour de l'Aïd Al Idha : tout sera rétabli ce lundi selon la STEG (realites.com.tn) [electricity_outage, electricity_sector] score 0.32  https://www.realites.com.tn/2019/08/coupures-delectricite-au-jour-de-laid-al-idha-tout-sera-retabli-ce-lundi-selon-la-steg/
- 2019-05-14 | A Dieppe, une coupure d'électricité programmée vendredi 17 mai - Actu.fr (Actu.fr) [electricity_outage, electricity_sector] score 0.31  https://news.google.com/rss/articles/CBMipwFBVV95cUxQdkFKQXFKU1ZuVDVxXzBkSnl2VVpzMUM1VmVZM29DTnlGX1JZZWVOVEo3WmdzU3M0M1l3R3J3cnZYYkZ0bnB3aUxxblZ3WndrZEI0Q25La1NhcVRlZ1FweGpyZkRMZmI4THk4U1liWE91U05OM0I1SEpBdFVzTklVMmVYZWo1bmF5MXBPamxHRUJFNGtwMHRlZXktekJtRGJ0OHJkSXFRbw?oc=5
- 2019-09-06 | Coupure d'électrcité sur plusieurs zones d’El Menzah et la cité Ettadhamen à cause d'un incendie (lapresse.tn) [electricity_outage] score 0.30  https://lapresse.tn/23040/coupure-delectrcite-sur-plusieurs-zones-del-menzah-et-la-cite-ettadhamen-a-cause-dun-incendie/
- 2019-05-14 | Bretagne : une production d’électricité d’origine renouvelable (EnR) en hausse de 12 % - Bretagne Économique (Bretagne Économique) [electricity_sector] score 0.28  https://news.google.com/rss/articles/CBMixAFBVV95cUxOVkZzUDhtUmhRUkZTZ2hrd3lRanpJOXRsd1Z2djR5eWZjSUoxTjVnOGkwQ0xGNG9PVVpiWUNvNzZmQUhnVGpad2J5TE5jZWpyU21OcVoyWmhZMngzektHem50ZFl6ZGxheU1Ramtwd3BtZGNDZFNjWnhLNDE3T3hMY2FwWVdPdzZuUmpWc0s5YV94SmZpU2xKeldSZWlRS05vNWdES2NPbjRsM3FMZWtuZUJqbW9vdnptM1NoVnFEeHdPUGpJ?oc=5
- 2019-05-10 | Une première depuis 1882 pour la production britannique d’électricité… - Connaissance des Énergies (Connaissance des Énergies) [electricity_sector] score 0.28  https://news.google.com/rss/articles/CBMitgFBVV95cUxNQ3RWXy1vU0J1UWc2U09EN2U3THVqTi1rVzFJd1MtT2lMdkhVMDRiRFNFa1lHTE10ZVJRRUFfNzV1UE5aOXM1TUR6QjhiT0xRQ1hBaDN0Z2NFVHRxcVFMVFJQMWxMa3ZMcEdmaFdvc01fVDYyenpBc2xzcFJ1eWstanFhcnFoMEl6RUZiZ3ZhMkVQc194ZE9QN3B1NkM4V3JzR094Mi1HR3pHWU84VkdfZDVWTmtvZw?oc=5
- 2019-06-08 | Tunisie: Annulation de la grève des agents de la STEG (realites.com.tn) [electricity_sector, unrest_strike] score 0.27  https://www.realites.com.tn/2019/06/tunisie-annulation-de-la-greve-des-agents-de-la-steg/

**Policy, law and regime**
- 2019-07-25 [regime] President Essebsi dies (reference list, UNVERIFIED)
- headline 2019-05-31 | ​Hausse du tarif réglementé : comment est calculé le prix de l’électricité ? - lanouvellerepublique.fr (lanouvellerepublique.fr) [law_energy] score 0.33  https://news.google.com/rss/articles/CBMikwFBVV95cUxPR3NkdmRHUHl6MU9FMW9HMEYwTlRZZ1FxeTNpSVhfbDhQYXpaQnBTM09sVTA2Yjd4RHhOcHNUdG9BWi12MlMyUE96MGFDaFBSRkhFazdIWV9OczUzenhnTjhvRk1XSXd5X2d6UnBhTzJzZnBJTjlXRnFYZGNYN20wZ1JyWjJ3UjBYNU03UldVNU8tdmc?oc=5
- headline 2019-07-31 | Évolution des tarifs réglementés de vente d’électricité et de gaz naturel au 1er août 2019 - énergie-info (énergie-info) [law_energy] score 0.29  https://news.google.com/rss/articles/CBMiugFBVV95cUxPSVRBRnpfYURub1l6Ty15Tl9VcW12WXV4RHRZWlVNZll3cjlrTzVzVlRORHVQYlNiUGFCLVozS0dQdXVQYUNHWEgzNDdrV1NOUVhPOE41dzZJMTI4MjJOTDhjZVNJbHd2ZGJRbGhIUHhRVlJETEpocHp4WjU1elJOc0JCQ2cwNGxkVjltYzdDaDBZT3Z5ZXFHVTV2ODY0NFF5cVMwdnV1Q2YtNGJ4QVJ3a1UtTXNnajFST1E?oc=5
- headline 2019-05-31 | Prix de l’électricité : non, le tarif en France n’est pas parmi les plus bas d’Europe - Ouest-France (Ouest-France) [law_energy] score 0.28  https://news.google.com/rss/articles/CBMi2wFBVV95cUxNbk9IR2pEaUxLenl6ZkJBNjVWWFJhUXUzOHpfQ0dOYTlFclF3YzRhLWVGakVIdVk5UkFYR1FDMTRHZFc1OXJNUkh0NU5CNGZVT3FTZFE1aFVscF9xeVRYTFlKVnpuNm11NWxPMFYzTXE5MmpMcjNkMTFlUktSakROX2NPTExSNExIaXhwT3NLbURvQXE5TjBldzh6R2FFelo3R2JzOW5MSE9hVlBqSGVWNEFmNG9iWF9TZHBiclI3dnc4Z05kcmJ4eVY3RmVSWlBNUDNkVkcyWW1hZnM?oc=5
- headline 2019-04-10 | Douaniers : plus d’un mois de grève et sans réponse du gouvernement - Force Ouvrière (Force Ouvrière) [regime_politics] score 0.19  https://news.google.com/rss/articles/CBMiigFBVV95cUxNQ1VraTRoOEdNMFF5Q05YOFlfQ2QyTzR3WmlfdEwyQnFKMFIwZkpjcGlLQ0FQTlZCNEZ4bWJWUy1MTGZKMlZVbjRHdE02cElJakRtbzdtQmptOUNpd0FzX0c3ZVRKV2xnaGRFLWhnVmMxVW9Qa1BVMktBZ2d4OWJ5ZWNmZEtzWEpoYVE?oc=5
- headline 2019-05-31 | Tarifs de l’électricité : de quels avantages bénéficient vraiment les salariés d’EDF ? - Le Parisien (Le Parisien) [law_energy] score 0.19  https://news.google.com/rss/articles/CBMiswFBVV95cUxNSDlSYnRCdGV1YVR4S0hhem1YdFdra19FSkxiT2hKNVdnaG8td1NOVHZYSExReU5fdVUxd2N1eldBa3NOTDA0NlBaSVZnT0l0TS1HUWlTMHlfM1A3Y3BqZVo0QlJZMGN5U21oNlY4Z0VEUnNaU3pJMXhHQVhpSzFEamtPQlZoakVjd2FFRzBFcG1Fd0JsR0I5QVRabENOWmpEcXdBXy1uTWdSVzZPUER0WEp1VQ?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2019-07-10 | media_cloud | Pic de chaleur : après la SONEDE, la STEG appelle à éviter la sur-consommation d'électricité | Publisher: realites.com.tn | https://www.realites.com.tn/2019/07/pic-de-chaleur-apres-la-sonede-la-steg-appelle-a-eviter-la-sur-consommation-delectricite/
- 2019-06-25 | media_cloud | Gaz et électricité : la STEG aurait augmenté ses tarifs | Publisher: realites.com.tn | https://www.realites.com.tn/2019/06/gaz-et-electricite-la-steg-aurait-augmente-ses-tarifs/
- 2019-08-12 | media_cloud | Coupures d'électricité au jour de l'Aïd Al Idha : tout sera rétabli ce lundi selon la STEG | Publisher: realites.com.tn | https://www.realites.com.tn/2019/08/coupures-delectricite-au-jour-de-laid-al-idha-tout-sera-retabli-ce-lundi-selon-la-steg/
- 2019-05-14 | google_news_rss | A Dieppe, une coupure d'électricité programmée vendredi 17 mai - Actu.fr | Publisher: Actu.fr | https://news.google.com/rss/articles/CBMipwFBVV95cUxQdkFKQXFKU1ZuVDVxXzBkSnl2VVpzMUM1VmVZM29DTnlGX1JZZWVOVEo3WmdzU3M0M1l3R3J3cnZYYkZ0bnB3aUxxblZ3WndrZEI0Q25La1NhcVRlZ1FweGpyZkRMZmI4THk4U1liWE91U05OM0I1SEpBdFVzTklVMmVYZWo1bmF5MXBPamxHRUJFNGtwMHRlZXktekJtRGJ0OHJkSXFRbw?oc=5
- 2019-09-06 | media_cloud | Coupure d'électrcité sur plusieurs zones d’El Menzah et la cité Ettadhamen à cause d'un incendie | Publisher: lapresse.tn | https://lapresse.tn/23040/coupure-delectrcite-sur-plusieurs-zones-del-menzah-et-la-cite-ettadhamen-a-cause-dun-incendie/
- 2019-05-14 | google_news_rss | Bretagne : une production d’électricité d’origine renouvelable (EnR) en hausse de 12 % - Bretagne Économique | Publisher: Bretagne Économique | https://news.google.com/rss/articles/CBMixAFBVV95cUxOVkZzUDhtUmhRUkZTZ2hrd3lRanpJOXRsd1Z2djR5eWZjSUoxTjVnOGkwQ0xGNG9PVVpiWUNvNzZmQUhnVGpad2J5TE5jZWpyU21OcVoyWmhZMngzektHem50ZFl6ZGxheU1Ramtwd3BtZGNDZFNjWnhLNDE3T3hMY2FwWVdPdzZuUmpWc0s5YV94SmZpU2xKeldSZWlRS05vNWdES2NPbjRsM3FMZWtuZUJqbW9vdnptM1NoVnFEeHdPUGpJ?oc=5
- 2019-05-10 | google_news_rss | Une première depuis 1882 pour la production britannique d’électricité… - Connaissance des Énergies | Publisher: Connaissance des Énergies | https://news.google.com/rss/articles/CBMitgFBVV95cUxNQ3RWXy1vU0J1UWc2U09EN2U3THVqTi1rVzFJd1MtT2lMdkhVMDRiRFNFa1lHTE10ZVJRRUFfNzV1UE5aOXM1TUR6QjhiT0xRQ1hBaDN0Z2NFVHRxcVFMVFJQMWxMa3ZMcEdmaFdvc01fVDYyenpBc2xzcFJ1eWstanFhcnFoMEl6RUZiZ3ZhMkVQc194ZE9QN3B1NkM4V3JzR094Mi1HR3pHWU84VkdfZDVWTmtvZw?oc=5
- 2019-06-08 | media_cloud | Tunisie: Annulation de la grève des agents de la STEG | Publisher: realites.com.tn | https://www.realites.com.tn/2019/06/tunisie-annulation-de-la-greve-des-agents-de-la-steg/

#### CONS-2020-03: consommation, below expected

- Window: 2020-01 to 2020-03 (2 lead months + 1 anomalous month(s): 2020-03)
- **M2 severity: MODERATE** (max abs STL z = 2.2; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **CONFOUNDED_COVID;oil_price**

**Climate** temperature anomaly mean 0.8 °C (range 0.1 to 2.0), CDD 4, HDD 416, hot days 0.

**Economy** Brent mean 50.4 USD (YoY -19 %); start-year GDP growth -9.0 %, inflation 5.6 %, unemployment 17.7 %.

European gas price 3.1 USD/MMBtu (YoY -50 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 0% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 261 events, 6 fatalities in the window; 87.0 events/month vs 90.8 in the prior 24 months. Main types: Protests (214), Riots (25), Strategic developments (9). Main regions: Tunis (33), Gafsa (29), Kasserine (26).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2020-03-17 | Le paiement des factures d'électricité est disponible en ligne (STEG) (leconomistemaghrebin.com) [electricity_sector] score 0.37  https://www.leconomistemaghrebin.com/2020/03/17/paiement-factures-electricite-disponible-ligne-steg/
- 2020-02-22 | STEG : Des coupures d’électricité prévues pour ce dimanche 23 février 2020 à Sousse (gnet.tn) [electricity_outage, electricity_sector] score 0.37  https://news.gnet.tn/steg-des-coupures-delectricite-prevues-pour-ce-dimanche-23-fevrier-2020-a-sousse/
- 2020-03-16 | Coronavirus-STEG: Le paiement des factures d'électricité est disponible en ligne (lapresse.tn) [electricity_sector] score 0.36  https://lapresse.tn/53203/covid-19-le-paiement-des-factures-delectricite-est-disponible-en-ligne-steg/
- 2020-04-03 | La consommation d’électricité baisse de 50 % - lexpress.mu (lexpress.mu) [electricity_sector] score 0.33  https://news.google.com/rss/articles/CBMifEFVX3lxTFBKT0V0T1FrQVlJb1k1WWRwdG11SWh5aFoyZUl4ZnJkUVdIaXFDanoyMEZsbXF1Rk9JZWNtbFJiUEROczJBLW5HbFFlV2dONnk0NDlDdUJxdWN5QWRMdlQzYkVYTTE3b3FuS3dLOWtRVy1pUjNmMmF5MUs5NHQ?oc=5
- 2020-02-01 | Le PDG de la STEG: "Pas d'augmentation du prix de l'électricité dans le proche avenir" (realites.com.tn) [electricity_sector, prices_economy] score 0.31  https://www.realites.com.tn/2020/02/le-pdg-de-la-steg-pas-daugmentation-du-prix-de-lelectricite-dans-le-proche-avenir/
- 2020-04-29 | Accès aux données de consommation d’électricité et de gaz naturel - economie.gouv.fr (economie.gouv.fr) [electricity_sector, fuel_gas_supply] score 0.30  https://news.google.com/rss/articles/CBMixAFBVV95cUxQaWpoY0xVT2VYSzNrLV9ZWTduYnhqYkZwUndINnNVMFQ3QS0yaDc0Mmc3dkQ4TElQMmZ1c1hWVEV6VUdJZXFfcWhjczd0OVVqTkhIRTdkUUNiSjBIUTVqUjFVcDFkSk5VXzFUVHhxcDFwN1FpdVdfM0twTVlqTTlUNXVBOThrN2V6T3BQRlo5SlNaLVJZOVZFeUFzS2RBRjBKbDVBNWtqdzlwWjVaMTBQa29weHJxWVZORDhJQ2ZuTEUtS3Jz?oc=5
- 2020-04-17 | octroi d'un financement de 300 millions d'euros à la STEG (leconomistemaghrebin.com) [electricity_sector] score 0.30  https://www.leconomistemaghrebin.com/2020/04/17/berd-octroie-financement-300-millions-euros_steg/
- 2020-04-02 | La consommation d’électricité en baisse à La Réunion - Linfo.re (Linfo.re) [electricity_sector] score 0.29  https://news.google.com/rss/articles/CBMinwFBVV95cUxQTEp1T2ZjMXJ5cXBrWUlFQnNpUUFZLVpXdkl0bHBxWDhVUmZlN0VETXhtckFyc1RLV0tCU3llOFctVWdVT1MxRTVpRmNwTWZlQml3amFVOGJCLVRJaWdkRWZweFg2S1Rvd1JEd2dTMUlwMTRQak1YVDlBbjRCSlJkX0JPQjdkVEgwLU1ET3ZqV3FsSFBCSjVVX0lvWXFZdms?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2019-12-23 | Vers la fin du tarif réglementé de l’électricité pour particuliers ? - Choisir.com (Choisir.com) [law_energy] score 0.34  https://news.google.com/rss/articles/CBMiswFBVV95cUxNa0ZDSXJnSkF0eFlQQWxWLXVXOUtuMDFVb2hzcXppZE1ONTRCcTBYUVktTkZlenBjc1B6QWtCTmk5alg1ZVM3VG9heFRRWndLZWdzR1Ryb0lqT2lsTWtRUWpUcmJ3UzRSXzdHcnBwWV9CRFo3eUlhS3gzeUE0c2xjWmhYY3k5RUFZZ0R2YVlBYmU2Z1h5bzNTcHdPU3BRSXV4bkhfUWp2VnI2NF9URTlFLXR6UQ?oc=5
- headline 2020-04-07 | PRISE EN CHARGE DES FACTURES D’EAU ET D’ÉLECTRICITÉ : Les mises au point du gouvernement - Enqueteplus (Enqueteplus) [regime_politics] score 0.20  https://news.google.com/rss/articles/CBMi4gFBVV95cUxNb3pEOGo4Y3RnUFBIbU9vUlNhdUs2eGZ4MWZLNVk5VU9uM2VOVHlMZmswaEpQRDh4R19vN2F3aU42c0tSQnhtR0FGOVI4ekdQd2Z0ZVlDYm1PNVM2VzdQSG0zZFB6Y01mSVd1NmF0bDY1eEwwU1lQM2twa2tYc1FKR21GZW5hbGEzbjN1YUJ4N0lKRGstNjJZV1ZFQ0Zfa3haeEdwbTJqN3BPQ0FYMWEtOUlCZHBQd3ZqMGVyak9VM0twRTJLQTdRWWNPekFaVkdVeGYyQkFMS043aUtBM0xKdi1B?oc=5
- headline 2019-12-17 | Taboubi appelle Ennahdha à laisser les coudées franches à Jemli afin qu’il forme son gouvernement (gnet.tn) [regime_politics] score 0.19  https://news.gnet.tn/taboubi-appelle-ennahdha-a-laisser-les-coudees-franches-a-jemli-afin-quil-forme-son-gouvernement/
- headline 2020-03-02 | Habib Ayadi: De l’option à la nécessité d’un gouvernement des compétences (leaders.com.tn) [regime_politics] score 0.19  http://www.leaders.com.tn/article/29265-habib-ayadi-de-l-option-a-la-necessite-d-un-gouvernement-des-competences
- headline 2019-12-05 | Habib Jemli : "J'annoncerai au début de la semaine prochaine les partis qui composent le gouvernement tout en étant prêt à toute éventualité" (lapresse.tn) [regime_politics] score 0.18  https://lapresse.tn/38627/habib-jemli-jannoncerai-au-debut-de-la-semaine-prochaine-les-partis-qui-composent-le-gouvernement-tout-en-etant-pret-a-toute-eventualite/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality. Caveats: COVID restrictions overlap this window.


**Retrieved source records**

- 2020-03-17 | media_cloud | Le paiement des factures d'électricité est disponible en ligne (STEG) | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/03/17/paiement-factures-electricite-disponible-ligne-steg/
- 2020-02-22 | media_cloud | STEG : Des coupures d’électricité prévues pour ce dimanche 23 février 2020 à Sousse | Publisher: gnet.tn | https://news.gnet.tn/steg-des-coupures-delectricite-prevues-pour-ce-dimanche-23-fevrier-2020-a-sousse/
- 2020-03-16 | media_cloud | Coronavirus-STEG: Le paiement des factures d'électricité est disponible en ligne | Publisher: lapresse.tn | https://lapresse.tn/53203/covid-19-le-paiement-des-factures-delectricite-est-disponible-en-ligne-steg/
- 2020-04-03 | google_news_rss | La consommation d’électricité baisse de 50 % - lexpress.mu | Publisher: lexpress.mu | https://news.google.com/rss/articles/CBMifEFVX3lxTFBKT0V0T1FrQVlJb1k1WWRwdG11SWh5aFoyZUl4ZnJkUVdIaXFDanoyMEZsbXF1Rk9JZWNtbFJiUEROczJBLW5HbFFlV2dONnk0NDlDdUJxdWN5QWRMdlQzYkVYTTE3b3FuS3dLOWtRVy1pUjNmMmF5MUs5NHQ?oc=5
- 2020-02-01 | media_cloud | Le PDG de la STEG: "Pas d'augmentation du prix de l'électricité dans le proche avenir" | Publisher: realites.com.tn | https://www.realites.com.tn/2020/02/le-pdg-de-la-steg-pas-daugmentation-du-prix-de-lelectricite-dans-le-proche-avenir/
- 2020-04-29 | google_news_rss | Accès aux données de consommation d’électricité et de gaz naturel - economie.gouv.fr | Publisher: economie.gouv.fr | https://news.google.com/rss/articles/CBMixAFBVV95cUxQaWpoY0xVT2VYSzNrLV9ZWTduYnhqYkZwUndINnNVMFQ3QS0yaDc0Mmc3dkQ4TElQMmZ1c1hWVEV6VUdJZXFfcWhjczd0OVVqTkhIRTdkUUNiSjBIUTVqUjFVcDFkSk5VXzFUVHhxcDFwN1FpdVdfM0twTVlqTTlUNXVBOThrN2V6T3BQRlo5SlNaLVJZOVZFeUFzS2RBRjBKbDVBNWtqdzlwWjVaMTBQa29weHJxWVZORDhJQ2ZuTEUtS3Jz?oc=5
- 2020-04-17 | media_cloud | octroi d'un financement de 300 millions d'euros à la STEG | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/04/17/berd-octroie-financement-300-millions-euros_steg/
- 2020-04-02 | google_news_rss | La consommation d’électricité en baisse à La Réunion - Linfo.re | Publisher: Linfo.re | https://news.google.com/rss/articles/CBMinwFBVV95cUxQTEp1T2ZjMXJ5cXBrWUlFQnNpUUFZLVpXdkl0bHBxWDhVUmZlN0VETXhtckFyc1RLV0tCU3llOFctVWdVT1MxRTVpRmNwTWZlQml3amFVOGJCLVRJaWdkRWZweFg2S1Rvd1JEd2dTMUlwMTRQak1YVDlBbjRCSlJkX0JPQjdkVEgwLU1ET3ZqV3FsSFBCSjVVX0lvWXFZdms?oc=5

#### CONS-2021-11: consommation, above expected

- Window: 2021-09 to 2021-11 (2 lead months + 1 anomalous month(s): 2021-11)
- **M2 severity: MODERATE** (max abs STL z = 2.5; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_OIL_PRICE;PERIOD_CONFOUNDED_GAS_PRICE**

**Climate** temperature anomaly mean 0.3 °C (range -1.0 to 2.3), CDD 402, HDD 82, hot days 3.

**Economy** Brent mean 79.7 USD (YoY 93 %); start-year GDP growth 4.7 %, inflation 5.7 %, unemployment 16.6 %.

European gas price 27.2 USD/MMBtu (YoY 495 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 0% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 271 events, 0 fatalities in the window; 90.3 events/month vs 128.3 in the prior 24 months. Main types: Protests (251), Riots (13), Strategic developments (4). Main regions: Tunis (54), Sfax (25), Sidi Bouzid (20).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2021-08-10 | Tunisie - Canicule : Enregistrement d'un pic de consommation de l'électricité (kapitalis.com) [electricity_sector, heat_cold] score 0.58  http://kapitalis.com/tunisie/2021/08/10/tunisie-canicule-enregistrement-dun-pic-de-consommation-de-lelectricite/
- 2021-08-11 | Tunisie : La Consommation d’électricité atteint son pic, la STEG recommande la rationalisation et une climatisation à 26° (gnet.tn) [electricity_sector] score 0.57  https://news.gnet.tn/tunisie-la-consommation-delectricite-atteint-son-pic-la-steg-recommande-la-rationalisation-et-une-climatisation-a-26/
- 2021-08-09 | Tunisie : Longue coupure d’électricité ce lundi au quartier des Jardins d’El-Menzah I (gnet.tn) [electricity_outage, electricity_sector] score 0.46  https://news.gnet.tn/tunisie-longue-coupure-delectricite-ce-lundi-au-quartier-des-jardins-del-menzah-i/
- 2021-09-19 | Steg: La production de près de 4 centrales électriques consacrée à la couverture des besoins croissants d'énergie (leconomistemaghrebin.com) [electricity_sector] score 0.39  https://www.leconomistemaghrebin.com/2021/09/19/steg-production-4-centrales-electriques-consacree-couverture-besoins-croissants-energie-lutilisation-climatiseurs/
- 2021-10-25 | Pourquoi la demande d'électricité devrait accélérer d'ici à 2050 - Les Echos (Les Echos) [electricity_sector] score 0.32  https://news.google.com/rss/articles/CBMizwFBVV95cUxNSzNRZERUeUV0dTE4M0t4bFBkZWZRbmRodUc3b3pXMlJkYjlmd3ZmNVpZQnNIdUdWZnFkaUIwM1NENlpwZkIzRnNWWTB4aUVyQ3R3T2Npd0lRam9zdW1WcFF4Y0VPZE95MGVXNzdsOUgwQUxwcDFyRm8wWDIzV0ZMU2U5NmJEX29VOVBYTG9KbXcwT2R2NWxlSXE2WmtCd1Bnb1gzdW44Z2liMHQ3a3VoYkxLT3VoaVl4cm9RbTJyLUNPV0JjekNhcTY0M2t4RGs?oc=5
- 2021-11-24 | Décentraliser la production d’électricité, est-ce plus démocratique ? - Socialter (Socialter) [electricity_sector] score 0.31  https://news.google.com/rss/articles/CBMiigFBVV95cUxNVmplbWY5Vm9OZHplQ1RVNC1QbGJldmFzMDBxd2NCd3RwNGV0bzdHSThPQk03QzMwMlcyV3VqNEJUREQ2aGtYaEVnc0stSkdjVjhTTmtfODBJemVWWXJ6S3FONXg5M2xuTEtYQ2hydVVGRkZ3UUdMZV9UcWg3RVU2cnhkeExlZzFJYUE?oc=5
- 2021-10-20 | Naissance de Hitachi Energy (realites.com.tn) [untagged] score 0.30  https://www.realites.com.tn/2021/10/naissance-de-hitachi-energy/
- 2021-09-01 | STEG : Horaires d’été maintenus jusqu’au 14 septembre (realites.com.tn) [electricity_sector] score 0.29  https://www.realites.com.tn/2021/09/steg-horaires-dete-maintenus-jusquau-14-septembre/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2021-11-17 | "Pas besoin de parlement pour avoir une loi de finances (leconomistemaghrebin.com) [law_money, regime_politics] score 0.57  https://www.leconomistemaghrebin.com/2021/11/17/anis-wahabi-besoin-parlement-loi-finances/
- headline 2021-10-02 | Tunisie : la flambée des prix de l’énergie, 1er test pour le gouvernement Bouden (kapitalis.com) [regime_politics] score 0.41  http://kapitalis.com/tunisie/2021/10/02/tunisie-la-flambee-des-prix-de-lenergie-1er-test-pour-le-gouvernement-bouden/
- headline 2021-11-13 | FMI-Tunisie : Les réformes de la dernière chance (realites.com.tn) [law_money] score 0.38  https://www.realites.com.tn/2021/11/fmi-tunisie-les-reformes-de-la-derniere-chance/
- headline 2021-12-03 | Yadh Elloumi : «Kais Saied pourrait bien changer le nom de la Tunisie par décret présidentiel ?» (kapitalis.com) [law_energy] score 0.32  http://kapitalis.com/tunisie/2021/12/03/yadh-elloumi-kais-saied-pourrait-bien-changer-le-nom-de-la-tunisie-par-decret-presidentiel/
- headline 2021-12-16 | Tunisie : Les agents de la Fédération générale de la santé en colère contre le gouvernement Bouden (kapitalis.com) [regime_politics] score 0.29  http://kapitalis.com/tunisie/2021/12/16/tunisie-les-agents-de-la-federation-generale-de-la-sante-en-colere-contre-le-gouvernement-bouden/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2021-08-10 | media_cloud | Tunisie - Canicule : Enregistrement d'un pic de consommation de l'électricité | Publisher: kapitalis.com | http://kapitalis.com/tunisie/2021/08/10/tunisie-canicule-enregistrement-dun-pic-de-consommation-de-lelectricite/
- 2021-08-11 | media_cloud | Tunisie : La Consommation d’électricité atteint son pic, la STEG recommande la rationalisation et une climatisation à 26° | Publisher: gnet.tn | https://news.gnet.tn/tunisie-la-consommation-delectricite-atteint-son-pic-la-steg-recommande-la-rationalisation-et-une-climatisation-a-26/
- 2021-08-09 | media_cloud | Tunisie : Longue coupure d’électricité ce lundi au quartier des Jardins d’El-Menzah I | Publisher: gnet.tn | https://news.gnet.tn/tunisie-longue-coupure-delectricite-ce-lundi-au-quartier-des-jardins-del-menzah-i/
- 2021-09-19 | media_cloud | Steg: La production de près de 4 centrales électriques consacrée à la couverture des besoins croissants d'énergie | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2021/09/19/steg-production-4-centrales-electriques-consacree-couverture-besoins-croissants-energie-lutilisation-climatiseurs/
- 2021-10-25 | google_news_rss | Pourquoi la demande d'électricité devrait accélérer d'ici à 2050 - Les Echos | Publisher: Les Echos | https://news.google.com/rss/articles/CBMizwFBVV95cUxNSzNRZERUeUV0dTE4M0t4bFBkZWZRbmRodUc3b3pXMlJkYjlmd3ZmNVpZQnNIdUdWZnFkaUIwM1NENlpwZkIzRnNWWTB4aUVyQ3R3T2Npd0lRam9zdW1WcFF4Y0VPZE95MGVXNzdsOUgwQUxwcDFyRm8wWDIzV0ZMU2U5NmJEX29VOVBYTG9KbXcwT2R2NWxlSXE2WmtCd1Bnb1gzdW44Z2liMHQ3a3VoYkxLT3VoaVl4cm9RbTJyLUNPV0JjekNhcTY0M2t4RGs?oc=5
- 2021-11-24 | google_news_rss | Décentraliser la production d’électricité, est-ce plus démocratique ? - Socialter | Publisher: Socialter | https://news.google.com/rss/articles/CBMiigFBVV95cUxNVmplbWY5Vm9OZHplQ1RVNC1QbGJldmFzMDBxd2NCd3RwNGV0bzdHSThPQk03QzMwMlcyV3VqNEJUREQ2aGtYaEVnc0stSkdjVjhTTmtfODBJemVWWXJ6S3FONXg5M2xuTEtYQ2hydVVGRkZ3UUdMZV9UcWg3RVU2cnhkeExlZzFJYUE?oc=5
- 2021-10-20 | media_cloud | Naissance de Hitachi Energy | Publisher: realites.com.tn | https://www.realites.com.tn/2021/10/naissance-de-hitachi-energy/
- 2021-09-01 | media_cloud | STEG : Horaires d’été maintenus jusqu’au 14 septembre | Publisher: realites.com.tn | https://www.realites.com.tn/2021/09/steg-horaires-dete-maintenus-jusquau-14-septembre/

#### CONS-2022-01: consommation, below expected

- Window: 2021-11 to 2022-01 (2 lead months + 1 anomalous month(s): 2022-01)
- **M2 severity: MODERATE** (max abs STL z = 2.6; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_OIL_PRICE;PERIOD_CONFOUNDED_GAS_PRICE**

**Climate** temperature anomaly mean -0.8 °C (range -1.2 to -0.5), CDD 19, HDD 510, hot days 0.

**Economy** Brent mean 80.6 USD (YoY 65 %); start-year GDP growth 2.8 %, inflation 8.3 %, unemployment 15.3 %.

European gas price 31.3 USD/MMBtu (YoY 436 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 0% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 291 events, 0 fatalities in the window; 97.0 events/month vs 128.0 in the prior 24 months. Main types: Protests (265), Riots (21), Battles (2). Main regions: Tunis (52), Sfax (30), Gafsa (27).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2022-02-15 | STEG : Coupure d'électricité à Gabès les 15 et 18 février (realites.com.tn) [electricity_outage, electricity_sector] score 0.52  https://www.realites.com.tn/2022/02/steg-coupure-delectricite-a-gabes-les-15-et-18-fevrier/
- 2022-02-15 | Steg : Coupure d'électricité à Gabès mardi 15 et vendredi 18 février 2022 (lapresse.tn) [electricity_outage, electricity_sector] score 0.47  https://lapresse.tn/123202/steg-coupure-delectricite-a-gabes-mardi-15-et-vendredi-18-fevrier-2022/
- 2022-02-05 | Tunisie-Steg : Coupures d’électricité, dimanche 6 février, dans 3 gouvernorats (kapitalis.com) [electricity_outage, electricity_sector] score 0.46  http://kapitalis.com/tunisie/2022/02/05/tunisie-steg-coupures-delectricite-dimanche-6-fevrier-dans-3-gouvernorats/
- 2021-09-19 | Steg: La production de près de 4 centrales électriques consacrée à la couverture des besoins croissants d'énergie (leconomistemaghrebin.com) [electricity_sector] score 0.39  https://www.leconomistemaghrebin.com/2021/09/19/steg-production-4-centrales-electriques-consacree-couverture-besoins-croissants-energie-lutilisation-climatiseurs/
- 2021-10-25 | Pourquoi la demande d'électricité devrait accélérer d'ici à 2050 - Les Echos (Les Echos) [electricity_sector] score 0.32  https://news.google.com/rss/articles/CBMizwFBVV95cUxNSzNRZERUeUV0dTE4M0t4bFBkZWZRbmRodUc3b3pXMlJkYjlmd3ZmNVpZQnNIdUdWZnFkaUIwM1NENlpwZkIzRnNWWTB4aUVyQ3R3T2Npd0lRam9zdW1WcFF4Y0VPZE95MGVXNzdsOUgwQUxwcDFyRm8wWDIzV0ZMU2U5NmJEX29VOVBYTG9KbXcwT2R2NWxlSXE2WmtCd1Bnb1gzdW44Z2liMHQ3a3VoYkxLT3VoaVl4cm9RbTJyLUNPV0JjekNhcTY0M2t4RGs?oc=5
- 2021-11-24 | Décentraliser la production d’électricité, est-ce plus démocratique ? - Socialter (Socialter) [electricity_sector] score 0.31  https://news.google.com/rss/articles/CBMiigFBVV95cUxNVmplbWY5Vm9OZHplQ1RVNC1QbGJldmFzMDBxd2NCd3RwNGV0bzdHSThPQk03QzMwMlcyV3VqNEJUREQ2aGtYaEVnc0stSkdjVjhTTmtfODBJemVWWXJ6S3FONXg5M2xuTEtYQ2hydVVGRkZ3UUdMZV9UcWg3RVU2cnhkeExlZzFJYUE?oc=5
- 2021-10-20 | Naissance de Hitachi Energy (realites.com.tn) [untagged] score 0.30  https://www.realites.com.tn/2021/10/naissance-de-hitachi-energy/
- 2021-09-01 | STEG : Horaires d’été maintenus jusqu’au 14 septembre (realites.com.tn) [electricity_sector] score 0.29  https://www.realites.com.tn/2021/09/steg-horaires-dete-maintenus-jusquau-14-septembre/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2021-11-17 | "Pas besoin de parlement pour avoir une loi de finances (leconomistemaghrebin.com) [law_money, regime_politics] score 0.57  https://www.leconomistemaghrebin.com/2021/11/17/anis-wahabi-besoin-parlement-loi-finances/
- headline 2022-01-14 | Le Gouvernement veut limiter la hausse du tarif de l'électricité à 4% - info.gouv.fr (info.gouv.fr) [law_energy, regime_politics] score 0.43  https://news.google.com/rss/articles/CBMipgFBVV95cUxNNHNaTmE2Y0VlNjFzSDliZ3owNnhkMzZLZjNiYURBY2YxMlM4OVMwWGNtUm1KTnJiT2w4aGxLam9iZjVyTVMtWER4Mnl6a1JZanIyLWwyekhPQ1d5eFFaQ1gyV0x5cGpSX2F0WjR2eGI2NFlONFhuTTFUZHRxTno2dlRxRXlVTlNKVkc4ZUc3YW9mQ1RYTmpHTHdoZEo1V3lpX2RnelhB?oc=5
- headline 2021-10-02 | Tunisie : la flambée des prix de l’énergie, 1er test pour le gouvernement Bouden (kapitalis.com) [regime_politics] score 0.41  http://kapitalis.com/tunisie/2021/10/02/tunisie-la-flambee-des-prix-de-lenergie-1er-test-pour-le-gouvernement-bouden/
- headline 2021-11-13 | FMI-Tunisie : Les réformes de la dernière chance (realites.com.tn) [law_money] score 0.38  https://www.realites.com.tn/2021/11/fmi-tunisie-les-reformes-de-la-derniere-chance/
- headline 2022-02-14 | La justice sous haute surveillance: Regards sur le décret-loi 2022 – 11 du 12 février 2022 portant création du Conseil supérieur provisoire de la Magistrature (leaders.com.tn) [law_energy] score 0.38  https://www.leaders.com.tn/article/32963-la-justice-sous-haute-surveillance-regards-sur-le-decret-loi-2022-11-du-12-fevrier-2022-portant-creation-du-conseil-superieur-provisoire-de-la-magistrature

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2022-02-15 | media_cloud | STEG : Coupure d'électricité à Gabès les 15 et 18 février | Publisher: realites.com.tn | https://www.realites.com.tn/2022/02/steg-coupure-delectricite-a-gabes-les-15-et-18-fevrier/
- 2022-02-15 | media_cloud | Steg : Coupure d'électricité à Gabès mardi 15 et vendredi 18 février 2022 | Publisher: lapresse.tn | https://lapresse.tn/123202/steg-coupure-delectricite-a-gabes-mardi-15-et-vendredi-18-fevrier-2022/
- 2022-02-05 | media_cloud | Tunisie-Steg : Coupures d’électricité, dimanche 6 février, dans 3 gouvernorats | Publisher: kapitalis.com | http://kapitalis.com/tunisie/2022/02/05/tunisie-steg-coupures-delectricite-dimanche-6-fevrier-dans-3-gouvernorats/
- 2021-09-19 | media_cloud | Steg: La production de près de 4 centrales électriques consacrée à la couverture des besoins croissants d'énergie | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2021/09/19/steg-production-4-centrales-electriques-consacree-couverture-besoins-croissants-energie-lutilisation-climatiseurs/
- 2021-10-25 | google_news_rss | Pourquoi la demande d'électricité devrait accélérer d'ici à 2050 - Les Echos | Publisher: Les Echos | https://news.google.com/rss/articles/CBMizwFBVV95cUxNSzNRZERUeUV0dTE4M0t4bFBkZWZRbmRodUc3b3pXMlJkYjlmd3ZmNVpZQnNIdUdWZnFkaUIwM1NENlpwZkIzRnNWWTB4aUVyQ3R3T2Npd0lRam9zdW1WcFF4Y0VPZE95MGVXNzdsOUgwQUxwcDFyRm8wWDIzV0ZMU2U5NmJEX29VOVBYTG9KbXcwT2R2NWxlSXE2WmtCd1Bnb1gzdW44Z2liMHQ3a3VoYkxLT3VoaVl4cm9RbTJyLUNPV0JjekNhcTY0M2t4RGs?oc=5
- 2021-11-24 | google_news_rss | Décentraliser la production d’électricité, est-ce plus démocratique ? - Socialter | Publisher: Socialter | https://news.google.com/rss/articles/CBMiigFBVV95cUxNVmplbWY5Vm9OZHplQ1RVNC1QbGJldmFzMDBxd2NCd3RwNGV0bzdHSThPQk03QzMwMlcyV3VqNEJUREQ2aGtYaEVnc0stSkdjVjhTTmtfODBJemVWWXJ6S3FONXg5M2xuTEtYQ2hydVVGRkZ3UUdMZV9UcWg3RVU2cnhkeExlZzFJYUE?oc=5
- 2021-10-20 | media_cloud | Naissance de Hitachi Energy | Publisher: realites.com.tn | https://www.realites.com.tn/2021/10/naissance-de-hitachi-energy/
- 2021-09-01 | media_cloud | STEG : Horaires d’été maintenus jusqu’au 14 septembre | Publisher: realites.com.tn | https://www.realites.com.tn/2021/09/steg-horaires-dete-maintenus-jusquau-14-septembre/

#### CONS-2022-08: consommation, above expected

- Window: 2022-06 to 2022-08 (2 lead months + 1 anomalous month(s): 2022-08)
- **M2 severity: MODERATE** (max abs STL z = 2.8; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **UNEXPLAINED_BY_AVAILABLE_DRIVERS;PERIOD_CONFOUNDED_GAS_PRICE**

**Climate** temperature anomaly mean 2.1 °C (range 1.3 to 3.4), CDD 1043, HDD 0, hot days 25.

**Economy** Brent mean 111.7 USD (YoY 53 %); start-year GDP growth 2.8 %, inflation 8.3 %, unemployment 15.3 %.

European gas price 51.6 USD/MMBtu (YoY 297 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 4% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 152 events, 0 fatalities in the window; 50.7 events/month vs 123.9 in the prior 24 months. Main types: Protests (131), Riots (20), Battles (1). Main regions: Tunis (30), Gafsa (20), Nabeul (15).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2022-06-11 | Tunisie : la Steg annonce une coupure d'électricité dimanche à Monastir (kapitalis.com) [electricity_outage, electricity_sector] score 0.59  https://kapitalis.com/tunisie/2022/06/11/tunisie-la-steg-annonce-une-coupure-delectricite-dimanche-a-monastir/
- 2022-06-04 | Tunisie : Coupures d’électricité, dimanche 5 juin 2022, dans 3 gouvernorats (Steg) (kapitalis.com) [electricity_outage, electricity_sector] score 0.45  https://kapitalis.com/tunisie/2022/06/04/tunisie-coupures-delectricite-dimanche-5-juin-2022-dans-3-gouvernorats-steg/
- 2022-04-09 | STEG : Coupures d’électricité prévues ce dimanche à Sfax (realites.com.tn) [electricity_outage, electricity_sector] score 0.42  https://www.realites.com.tn/2022/04/steg-coupures-delectricite-prevues-ce-dimanche-a-sfax/
- 2022-04-16 | Steg-Tunisie : Les zones concernées par les coupures d’électricité prévues dimanche 17 avril 2022 (kapitalis.com) [electricity_outage, electricity_sector] score 0.40  http://kapitalis.com/tunisie/2022/04/16/steg-tunisie-les-zones-concernees-par-les-coupures-delectricite-prevues-dimanche-17-avril-2022/
- 2022-07-02 | Pourquoi | Consommation d’électricité sous-évaluée (lapresse.tn) [electricity_sector] score 0.38  https://lapresse.tn/134348/pourquoi-consommation-delectricite-sous-evaluee/
- 2022-05-12 | Tunisie : Les nouveaux tarifs de la Steg (kapitalis.com) [electricity_sector, law_energy] score 0.37  https://kapitalis.com/tunisie/2022/05/12/tunisie-les-nouveaux-tarifs-de-la-steg/
- 2022-05-15 | La STEG annonce une nouvelle augmentation des factures de gaz et d’électricité (realites.com.tn) [electricity_sector, fuel_gas_supply] score 0.36  https://www.realites.com.tn/2022/05/la-steg-annonce-une-nouvelle-augmentation-des-factures-de-gaz-et-delectricite/
- 2022-05-16 | Tunisie : La STEG décide une augmentation des tarifs de l’électricité et du gaz (gnet.tn) [electricity_sector, fuel_gas_supply, law_energy] score 0.36  https://news.gnet.tn/tunisie-la-steg-decide-une-augmentation-des-tarifs-de-lelectricite-et-du-gaz/

**Policy, law and regime**
- 2022-07-25 [regime] Constitutional referendum (reference list, UNVERIFIED)
- headline 2022-09-21 | Le PDL conteste le décret-loi électoral devant le Tribunal administratif (lapresse.tn) [law_energy] score 0.44  https://lapresse.tn/140055/le-pdl-conteste-le-decret-loi-electoral-devant-le-tribunal-administratif/
- headline 2022-08-19 | Tunisie : La séance de dialogue entre le gouvernement et l'UGTT reportée (gnet.tn) [regime_politics] score 0.34  https://news.gnet.tn/tunisie-la-seance-de-dialogue-entre-le-gouvernement-et-lugtt-reportee/
- headline 2022-06-11 | Tunisie : Taboubi continue de torpiller le projet d'accord avec le FMI (kapitalis.com) [law_money] score 0.31  https://kapitalis.com/tunisie/2022/06/11/tunisie-taboubi-continue-de-torpiller-le-projet-daccord-avec-le-fmi/
- headline 2022-06-01 | Tunisie : L’UTIPEF rejette la décision du gouvernement de généraliser la classe préparatoire à partir de l’année prochaine (gnet.tn) [regime_politics] score 0.30  https://news.gnet.tn/tunisie-lutipef-rejette-la-decision-du-gouvernement-de-generaliser-la-classe-preparatoire-a-partir-de-lannee-prochaine/
- headline 2022-08-31 | Tunisie : Des divergences persistent entre le gouvernement et l’UGTT, en prévision de la réunion de ce mercredi (gnet.tn) [regime_politics] score 0.29  https://news.gnet.tn/tunisie-des-divergences-persistent-entre-le-gouvernement-et-lugtt-en-prevision-de-la-reunion-de-ce-mercredi/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2022-06-11 | media_cloud | Tunisie : la Steg annonce une coupure d'électricité dimanche à Monastir | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/06/11/tunisie-la-steg-annonce-une-coupure-delectricite-dimanche-a-monastir/
- 2022-06-04 | media_cloud | Tunisie : Coupures d’électricité, dimanche 5 juin 2022, dans 3 gouvernorats (Steg) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/06/04/tunisie-coupures-delectricite-dimanche-5-juin-2022-dans-3-gouvernorats-steg/
- 2022-04-09 | media_cloud | STEG : Coupures d’électricité prévues ce dimanche à Sfax | Publisher: realites.com.tn | https://www.realites.com.tn/2022/04/steg-coupures-delectricite-prevues-ce-dimanche-a-sfax/
- 2022-04-16 | media_cloud | Steg-Tunisie : Les zones concernées par les coupures d’électricité prévues dimanche 17 avril 2022 | Publisher: kapitalis.com | http://kapitalis.com/tunisie/2022/04/16/steg-tunisie-les-zones-concernees-par-les-coupures-delectricite-prevues-dimanche-17-avril-2022/
- 2022-07-02 | media_cloud | Pourquoi | Consommation d’électricité sous-évaluée | Publisher: lapresse.tn | https://lapresse.tn/134348/pourquoi-consommation-delectricite-sous-evaluee/
- 2022-05-12 | media_cloud | Tunisie : Les nouveaux tarifs de la Steg | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/05/12/tunisie-les-nouveaux-tarifs-de-la-steg/
- 2022-05-15 | media_cloud | La STEG annonce une nouvelle augmentation des factures de gaz et d’électricité | Publisher: realites.com.tn | https://www.realites.com.tn/2022/05/la-steg-annonce-une-nouvelle-augmentation-des-factures-de-gaz-et-delectricite/
- 2022-05-16 | media_cloud | Tunisie : La STEG décide une augmentation des tarifs de l’électricité et du gaz | Publisher: gnet.tn | https://news.gnet.tn/tunisie-la-steg-decide-une-augmentation-des-tarifs-de-lelectricite-et-du-gaz/

#### CONS-2022-10: consommation, below expected

- Window: 2022-08 to 2022-11 (2 lead months + 2 anomalous month(s): 2022-10;2022-11)
- **M2 severity: MODERATE** (max abs STL z = 2.1; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **UNEXPLAINED_BY_AVAILABLE_DRIVERS**

**Climate** temperature anomaly mean 1.4 °C (range 1.0 to 2.4), CDD 833, HDD 35, hot days 14.

**Economy** Brent mean 93.7 USD (YoY 22 %); start-year GDP growth 2.8 %, inflation 8.3 %, unemployment 15.3 %.

European gas price 51.0 USD/MMBtu (YoY 142 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 0% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 301 events, 1 fatalities in the window; 75.2 events/month vs 114.6 in the prior 24 months. Main types: Protests (261), Riots (38), Battles (1). Main regions: Tunis (54), Gafsa (26), Nabeul (26).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2022-06-11 | Tunisie : la Steg annonce une coupure d'électricité dimanche à Monastir (kapitalis.com) [electricity_outage, electricity_sector] score 0.59  https://kapitalis.com/tunisie/2022/06/11/tunisie-la-steg-annonce-une-coupure-delectricite-dimanche-a-monastir/
- 2022-06-04 | Tunisie : Coupures d’électricité, dimanche 5 juin 2022, dans 3 gouvernorats (Steg) (kapitalis.com) [electricity_outage, electricity_sector] score 0.45  https://kapitalis.com/tunisie/2022/06/04/tunisie-coupures-delectricite-dimanche-5-juin-2022-dans-3-gouvernorats-steg/
- 2022-07-02 | Pourquoi | Consommation d’électricité sous-évaluée (lapresse.tn) [electricity_sector] score 0.38  https://lapresse.tn/134348/pourquoi-consommation-delectricite-sous-evaluee/
- 2022-12-01 | Baisse de la production totale d'électricité (gnet.tn) [electricity_sector] score 0.35  https://news.gnet.tn/baisse-de-la-production-totale-delectricite/
- 2022-06-11 | Monastir: Coupure d'électricité à prévoir le dimanche 12 juin (gnet.tn) [electricity_outage, electricity_sector] score 0.33  https://news.gnet.tn/monastir-coupure-delectricite-a-prevoir-le-dimanche-12-juin/
- 2022-09-13 | Tunisie : Mise au point de la STEG autour de ses difficultés financières et l'approvisionnement en électricité (gnet.tn) [electricity_sector] score 0.33  https://news.gnet.tn/tunisie-mise-au-point-de-la-steg-autour-de-ses-difficultes-financieres-et-lapprovisionnement-en-electricite/
- 2022-11-24 | Tunisie : La fédération de l’électricité et de gaz annonce une grève de deux jours à la STEG (gnet.tn) [electricity_sector, unrest_strike, fuel_gas_supply] score 0.30  https://news.gnet.tn/tunisie-la-federation-de-lelectricite-et-de-gaz-annonce-une-greve-de-deux-jours-a-la-steg/
- 2022-06-10 | Tunisie : La peur d'une inflation à deux chiffres inquiète, analyse d'un économiste (gnet.tn) [prices_economy] score 0.29  https://news.gnet.tn/91895-2/

**Policy, law and regime**
- 2022-10-15 [law_money] IMF staff-level agreement (about 1.9 bn USD) (reference list, UNVERIFIED)
- headline 2022-10-26 | Tunisie : Le gouvernement présente les termes de son accord avec le FMI (gnet.tn) [law_money, regime_politics] score 0.45  https://news.gnet.tn/tunisie-le-gouvernement-presente-les-termes-de-son-accord-avec-le-fmi/
- headline 2022-09-21 | Le PDL conteste le décret-loi électoral devant le Tribunal administratif (lapresse.tn) [law_energy] score 0.44  https://lapresse.tn/140055/le-pdl-conteste-le-decret-loi-electoral-devant-le-tribunal-administratif/
- headline 2022-11-05 | Tunisie : Le Front de salut veut former «un gouvernement de sauvetage» (kapitalis.com) [regime_politics] score 0.37  https://kapitalis.com/tunisie/2022/11/05/tunisie-le-front-de-salut-veut-former-un-gouvernement-de-sauvetage/
- headline 2022-11-01 | Tunisie : Samir Saïed explique les axes de la réforme de la subvention, et des entreprises publiques (gnet.tn) [law_money] score 0.34  https://news.gnet.tn/tunisie-samir-saied-explique-la-reforme-de-la-subvention-fondee-sur-les-transferts-financiers-et-la-hausse-des-prix/
- headline 2022-08-19 | Tunisie : La séance de dialogue entre le gouvernement et l'UGTT reportée (gnet.tn) [regime_politics] score 0.34  https://news.gnet.tn/tunisie-la-seance-de-dialogue-entre-le-gouvernement-et-lugtt-reportee/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2022-06-11 | media_cloud | Tunisie : la Steg annonce une coupure d'électricité dimanche à Monastir | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/06/11/tunisie-la-steg-annonce-une-coupure-delectricite-dimanche-a-monastir/
- 2022-06-04 | media_cloud | Tunisie : Coupures d’électricité, dimanche 5 juin 2022, dans 3 gouvernorats (Steg) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/06/04/tunisie-coupures-delectricite-dimanche-5-juin-2022-dans-3-gouvernorats-steg/
- 2022-07-02 | media_cloud | Pourquoi | Consommation d’électricité sous-évaluée | Publisher: lapresse.tn | https://lapresse.tn/134348/pourquoi-consommation-delectricite-sous-evaluee/
- 2022-12-01 | media_cloud | Baisse de la production totale d'électricité | Publisher: gnet.tn | https://news.gnet.tn/baisse-de-la-production-totale-delectricite/
- 2022-06-11 | media_cloud | Monastir: Coupure d'électricité à prévoir le dimanche 12 juin | Publisher: gnet.tn | https://news.gnet.tn/monastir-coupure-delectricite-a-prevoir-le-dimanche-12-juin/
- 2022-09-13 | media_cloud | Tunisie : Mise au point de la STEG autour de ses difficultés financières et l'approvisionnement en électricité | Publisher: gnet.tn | https://news.gnet.tn/tunisie-mise-au-point-de-la-steg-autour-de-ses-difficultes-financieres-et-lapprovisionnement-en-electricite/
- 2022-11-24 | media_cloud | Tunisie : La fédération de l’électricité et de gaz annonce une grève de deux jours à la STEG | Publisher: gnet.tn | https://news.gnet.tn/tunisie-la-federation-de-lelectricite-et-de-gaz-annonce-une-greve-de-deux-jours-a-la-steg/
- 2022-06-10 | media_cloud | Tunisie : La peur d'une inflation à deux chiffres inquiète, analyse d'un économiste | Publisher: gnet.tn | https://news.gnet.tn/91895-2/

#### CONS-2023-10: consommation, above expected

- Window: 2023-08 to 2023-10 (2 lead months + 1 anomalous month(s): 2023-10)
- **M2 severity: MODERATE** (max abs STL z = 2.1; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_WEATHER+UNREST;PERIOD_CONFOUNDED_GAS_PRICE**

**Climate** temperature anomaly mean 1.2 °C (range 0.1 to 2.2), CDD 776, HDD 0, hot days 8.

**Economy** Brent mean 90.2 USD (YoY -4 %); start-year GDP growth 0.2 %, inflation 9.3 %, unemployment 15.1 %.

European gas price 12.4 USD/MMBtu (YoY -76 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 0% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 272 events, 0 fatalities in the window; 90.7 events/month vs 71.2 in the prior 24 months. Main types: Protests (261), Riots (7), Explosions/Remote violence (3). Main regions: Tunis (55), Gafsa (28), Sfax (25).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2023-07-10 | STEG : premier pic de demande d'électricité de la saison enregistré (realites.com.tn) [electricity_sector] score 0.63  https://realites.com.tn/fr/steg-premier-pic-de-demande-delectricite-de-la-saison-enregistre/
- 2023-07-20 | Coupure d'électricité et sur-consommation: la solution de la STEG (realites.com.tn) [electricity_outage, electricity_sector] score 0.62  https://realites.com.tn/fr/coupure-delectricite-et-sur-consommation-la-solution-de-la-steg/
- 2023-07-09 | STEG: La Tunisie a connu samedi son 1er pic de consommation électrique de l'été (lapresse.tn) [electricity_sector] score 0.47  https://lapresse.tn/162884/la-tunisie-a-connu-samedi-son-1er-pic-de-consommation-electrique-de-lete-steg/
- 2023-07-11 | Consommation d'électricité: la Tunisie bat un nouveau record (realites.com.tn) [electricity_sector] score 0.41  https://realites.com.tn/fr/consommation-delectricite-la-tunisie-bat-un-nouveau-record/
- 2023-09-20 | Tunisie : une coupure générale d’électricité et des interrogations ? (kapitalis.com) [electricity_outage, electricity_sector] score 0.40  https://kapitalis.com/tunisie/2023/09/20/tunisie-une-coupure-generale-delectricite-et-des-interrogations/
- 2023-07-15 | Tunisie: la production d’électricité a baissé de 5% (leconomistemaghrebin.com) [electricity_sector] score 0.40  https://www.leconomistemaghrebin.com/2023/07/15/tunisie-la-production-delectricite-a-baisse-de-5/
- 2023-08-15 | Tunisie : baisse de la production globale d’électricité (-8%) (kapitalis.com) [electricity_sector] score 0.40  https://kapitalis.com/tunisie/2023/08/15/tunisie-baisse-de-la-production-globale-delectricite-8/
- 2023-07-13 | STEG: coupure de courant à Monastir ce dimanche (realites.com.tn) [electricity_outage, electricity_sector] score 0.39  https://realites.com.tn/fr/steg-coupure-de-courant-a-monastir-ce-dimanche/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2023-06-22 | Tunisie: 9,8 milliards de dinars évités grâce à la maîtrise de l'énergie en 12 ans (leconomistemaghrebin.com) [law_money] score 0.33  https://www.leconomistemaghrebin.com/2023/06/22/tunisie-98-milliards-de-dinars-evites-grace-a-la-maitrise-de-lenergie-en-12-ans/
- headline 2023-06-23 | Accord entre la Tunisie et le FMI sur un programme de réformes "juste" (leconomistemaghrebin.com) [law_money] score 0.32  https://www.leconomistemaghrebin.com/2023/06/23/accord-entre-la-tunisie-et-le-fmi-sur-un-programme-de-reformes-juste/
- headline 2023-09-19 | Le Liban est à court de cash : l'aide du FMI a disparu ! (realites.com.tn) [law_money] score 0.27  https://realites.com.tn/fr/le-liban-est-a-court-de-cash-laide-du-fmi-a-disparu/
- headline 2023-07-04 | UGTT - FMI (leconomistemaghrebin.com) [law_money] score 0.27  https://www.leconomistemaghrebin.com/2023/07/04/tunisie-fmi-volte-face-ugtt/
- headline 2023-08-20 | Gouvernement: du courage et de l'audace pour forger le succès (leconomistemaghrebin.com) [regime_politics] score 0.21  https://www.leconomistemaghrebin.com/2023/08/20/gouvernement-du-courage-et-de-laudace-pour-forger-le-succes/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2023-07-10 | media_cloud | STEG : premier pic de demande d'électricité de la saison enregistré | Publisher: realites.com.tn | https://realites.com.tn/fr/steg-premier-pic-de-demande-delectricite-de-la-saison-enregistre/
- 2023-07-20 | media_cloud | Coupure d'électricité et sur-consommation: la solution de la STEG | Publisher: realites.com.tn | https://realites.com.tn/fr/coupure-delectricite-et-sur-consommation-la-solution-de-la-steg/
- 2023-07-09 | media_cloud | STEG: La Tunisie a connu samedi son 1er pic de consommation électrique de l'été | Publisher: lapresse.tn | https://lapresse.tn/162884/la-tunisie-a-connu-samedi-son-1er-pic-de-consommation-electrique-de-lete-steg/
- 2023-07-11 | media_cloud | Consommation d'électricité: la Tunisie bat un nouveau record | Publisher: realites.com.tn | https://realites.com.tn/fr/consommation-delectricite-la-tunisie-bat-un-nouveau-record/
- 2023-09-20 | media_cloud | Tunisie : une coupure générale d’électricité et des interrogations ? | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2023/09/20/tunisie-une-coupure-generale-delectricite-et-des-interrogations/
- 2023-07-15 | media_cloud | Tunisie: la production d’électricité a baissé de 5% | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2023/07/15/tunisie-la-production-delectricite-a-baisse-de-5/
- 2023-08-15 | media_cloud | Tunisie : baisse de la production globale d’électricité (-8%) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2023/08/15/tunisie-baisse-de-la-production-globale-delectricite-8/
- 2023-07-13 | media_cloud | STEG: coupure de courant à Monastir ce dimanche | Publisher: realites.com.tn | https://realites.com.tn/fr/steg-coupure-de-courant-a-monastir-ce-dimanche/

#### CONS-2024-08: consommation, above expected

- Window: 2024-06 to 2024-08 (2 lead months + 1 anomalous month(s): 2024-08)
- **M2 severity: MODERATE** (max abs STL z = 2.2; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **UNEXPLAINED_BY_AVAILABLE_DRIVERS**

**Climate** temperature anomaly mean 1.4 °C (range 1.0 to 1.7), CDD 985, HDD 0, hot days 20.

**Economy** Brent mean 82.6 USD (YoY 3 %); start-year GDP growth 1.6 %, inflation 7.2 %, unemployment 15.3 %.

European gas price 11.2 USD/MMBtu (YoY 8 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 4% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 133 events, 3 fatalities in the window; 44.3 events/month vs 64.2 in the prior 24 months. Main types: Protests (123), Riots (5), Explosions/Remote violence (2). Main regions: Tunis (35), Kairouan (11), Gafsa (7).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2024-09-28 | Coupures d'électricité, ce dimanche, à Monastir : Les zones concernées (Steg) (kapitalis.com) [electricity_outage, electricity_sector] score 0.39  https://kapitalis.com/tunisie/2024/09/28/coupures-delectricite-ce-dimanche-a-monastir-les-zones-concernees-steg/
- 2024-06-25 | STEG : Préparation à d'éventuelles coupures de courant en été en raison de la forte demande (gnet.tn) [electricity_outage, electricity_sector] score 0.36  https://news.gnet.tn/steg-preparation-a-deventuelles-coupures-de-courant-en-ete-en-raison-de-la-forte-demande/
- 2024-07-06 | Steg : Pas de coupures d'électricité à l'Ariana suite au report des travaux (kapitalis.com) [electricity_outage, electricity_sector] score 0.35  https://kapitalis.com/tunisie/2024/07/06/steg-pas-de-coupures-delectricite-a-lariana-suite-au-report-des-travaux/
- 2024-07-11 | Tunisie : la production totale d’électricité baisse de 0,5% en mai 2024 (kapitalis.com) [electricity_sector] score 0.35  https://kapitalis.com/tunisie/2024/07/11/tunisie-la-production-totale-delectricite-baisse-de-05-en-mai-2024/
- 2024-06-12 | ANME et STEG, la main dans la main pour une consommation d'énergie maîtrisée (leconomistemaghrebin.com) [electricity_sector] score 0.35  https://www.leconomistemaghrebin.com/2024/06/12/anme-et-steg-la-main-dans-la-main-pour-une-consommation-denergie-maitrisee/
- 2024-08-03 | Coupures d'eau et d'électricité à Kasserine : Deux employés de la Steg et de la Sonede arrêtés (kapitalis.com) [electricity_outage, electricity_sector] score 0.33  https://kapitalis.com/tunisie/2024/08/03/coupures-deau-et-delectricite-a-kasserine-deux-employes-de-la-steg-et-de-la-sonede-arretes/
- 2024-07-10 | Stockage d’électricité : qu’appelle-t-on le « Power to Gas » ? - Connaissance des Énergies (Connaissance des Énergies) [electricity_sector, fuel_gas_supply] score 0.32  https://news.google.com/rss/articles/CBMiuAFBVV95cUxOVHpTQzdZZklEZXd4TnhJSVdlUTA0Zk90Yi1RMWlyNS1jNkhXODdXbXg4WjN6N1M4cDg2Y2NKcjlUWUZYbmwwZjlxUGlaNHlqRW1iaFRuTGdhbmRtVDBKeXBLYm5lVUtwTnpzbDJMOTd2NE1PMnNreUpTYTB6WUg0b2RMLXJOVmE5TDJZaVBQSV9RY1owM0RSTHZoN0s5N1NQaEJsOWwxUTBvMm5pd09mdUJCX2NxMU0w?oc=5
- 2024-07-01 | Tunisie-Séance unique : Les horaires de la Steg (kapitalis.com) [electricity_sector] score 0.31  https://kapitalis.com/tunisie/2024/07/01/tunisie-seance-unique-les-horaires-de-la-steg/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2024-09-20 | Le tarif d’acheminement de l’électricité (TURPE) augmente le 1er novembre - énergie-info (énergie-info) [law_energy] score 0.45  https://news.google.com/rss/articles/CBMifEFVX3lxTFBWTVdXXzN0WlNWLUF3YXN2eTRVTWFjcDEyZDVvbERlN1ZpeGZCTDNJekgxVEJtWGZkR0JZcE9keV9vSWs1UUZiODdmbTFnUGpDZmYyMG1IVmh1QTdWSTh0ZDlWcEYxX05FcDdKZFY1SXZudm1rZWtFaHJ4WWU?oc=5
- headline 2024-07-02 | L’autorisation de fourniture d’électricité - Le décret tant attendu est paru - Bird & Bird (Bird & Bird) [law_energy] score 0.32  https://news.google.com/rss/articles/CBMixAFBVV95cUxOTW1OcGdXS0dQX3F2THE2Z0h0RUF1V01md2R5aW9ONkk3cnJUbzBQSnNKTnhGak02MjRWemxzWGN1ZGRianU1ZXhVMGxBWWxLT1BrdGlsUDVVRFhQQ0lrZk1pQncxRGdFeENIeldVRlhvdC1kc0JHYy1aMHp6VDZOb0xsbGxvTjFQUE9TRWVPYkpIc0hVeHZUZEEyS0pRZHBPeHpOclhjRkVBU2g0WnJJYlZkd2hReVpFb29wYTJjOF9kYlU0?oc=5
- headline 2024-06-27 | PPA - Vente directe d’électricité par les producteurs : publication du décret du 27 juin 2024 relatif à l'autorisation de fourniture d'électricité - Cabinet Gossement AVOCATS (Cabinet Gossement AVOCATS) [law_energy] score 0.28  https://news.google.com/rss/articles/CBMiigJBVV95cUxNdjFjVkctc3NhOGJTNDlXRHk4OTJzTW9BR0dVNXk3cF9NcXF5TGkzQVhmc3liSjdVZnd1NVFpMkNKZ2FReU1HS3J6QWdBMHJLNTV6d2tDNFk1eE1wQWdVTWJjd2JxbVJ4T2liOEZZTHVreU1TOGs1Vkt1aW1aaFlQb0pzNmpzUm5iMU5sem1aMkQtaXBtdVUxTXMxS3h1MXdZWnRJUTZUVGd0b3JIM1hKOFpqejBHdHdfMVJFT0pRSFZEVDg1ejExaUJmQXlpTUhtNGNNckV3a1lWTXBRc0VyYVJNRkpEZGtxc3VUU09mb1hoNTlhbmQyeS0xWjBZM0stbEh6aXZ1eHhDUQ?oc=5
- headline 2024-07-15 | Prix de l’électricité : le gouvernement renonce à appliquer l’augmentation prévue au premier août - Ouest-France (Ouest-France) [regime_politics] score 0.26  https://news.google.com/rss/articles/CBMimAJBVV95cUxOLV9FMWVKVmstNXQ5TWl3eG9HVkJhU0o0YnNXTkpjdWE1b09FbURyRm9IdGQwd2VDbmw4b3ZzbjRRV0hNUm93aHhBRFJXbG1OdXpVRjRvN2hIcWlTWmhjbVBwTHR1aWRyZEpaUm1Oc3EtTFlZY1BoQTJzTmx5aElTYUFkN1NITkFva2w1UWpKSlZoaWZlelVscVQ0T1gwdXUyTVZDWGphOUJqRUp5RmZITDB3UFM1U0JhSmxpcUFzR2lSMXpTT0NnZnAyZlNhZ1F1Uk9QdDZyQ183Mkl6dnVFclNsZEllZnNyeVQyMWQ3RVpTT2c4YzU2VFFfSWtEREtIckxfVFhCaGVWQXBNV3NJeHBIbm5TN2wy?oc=5
- headline 2024-07-11 | Projet Elmed: Le gouvernement autorise la construction d'une ligne électrique haute tension Tunisie-Italie (gnet.tn) [regime_politics] score 0.21  https://news.gnet.tn/projet-elmed-le-gouvernement-autorise-la-construction-dune-ligne-electrique-haute-tension-tunisie-italie/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2024-09-28 | media_cloud | Coupures d'électricité, ce dimanche, à Monastir : Les zones concernées (Steg) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/09/28/coupures-delectricite-ce-dimanche-a-monastir-les-zones-concernees-steg/
- 2024-06-25 | media_cloud | STEG : Préparation à d'éventuelles coupures de courant en été en raison de la forte demande | Publisher: gnet.tn | https://news.gnet.tn/steg-preparation-a-deventuelles-coupures-de-courant-en-ete-en-raison-de-la-forte-demande/
- 2024-07-06 | media_cloud | Steg : Pas de coupures d'électricité à l'Ariana suite au report des travaux | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/07/06/steg-pas-de-coupures-delectricite-a-lariana-suite-au-report-des-travaux/
- 2024-07-11 | media_cloud | Tunisie : la production totale d’électricité baisse de 0,5% en mai 2024 | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/07/11/tunisie-la-production-totale-delectricite-baisse-de-05-en-mai-2024/
- 2024-06-12 | media_cloud | ANME et STEG, la main dans la main pour une consommation d'énergie maîtrisée | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2024/06/12/anme-et-steg-la-main-dans-la-main-pour-une-consommation-denergie-maitrisee/
- 2024-08-03 | media_cloud | Coupures d'eau et d'électricité à Kasserine : Deux employés de la Steg et de la Sonede arrêtés | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/08/03/coupures-deau-et-delectricite-a-kasserine-deux-employes-de-la-steg-et-de-la-sonede-arretes/
- 2024-07-10 | google_news_rss | Stockage d’électricité : qu’appelle-t-on le « Power to Gas » ? - Connaissance des Énergies | Publisher: Connaissance des Énergies | https://news.google.com/rss/articles/CBMiuAFBVV95cUxOVHpTQzdZZklEZXd4TnhJSVdlUTA0Zk90Yi1RMWlyNS1jNkhXODdXbXg4WjN6N1M4cDg2Y2NKcjlUWUZYbmwwZjlxUGlaNHlqRW1iaFRuTGdhbmRtVDBKeXBLYm5lVUtwTnpzbDJMOTd2NE1PMnNreUpTYTB6WUg0b2RMLXJOVmE5TDJZaVBQSV9RY1owM0RSTHZoN0s5N1NQaEJsOWwxUTBvMm5pd09mdUJCX2NxMU0w?oc=5
- 2024-07-01 | media_cloud | Tunisie-Séance unique : Les horaires de la Steg | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/07/01/tunisie-seance-unique-les-horaires-de-la-steg/

#### CONS-2025-06: consommation, above expected

- Window: 2025-04 to 2025-06 (2 lead months + 1 anomalous month(s): 2025-06)
- **M2 severity: MODERATE** (max abs STL z = 2.2; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_WEATHER**

**Climate** temperature anomaly mean 1.4 °C (range 0.6 to 2.4), CDD 448, HDD 28, hot days 4.

**Economy** Brent mean 68.0 USD (YoY -20 %); start-year GDP growth 2.5 %, inflation 5.2 %, unemployment 15.1 %.

European gas price 11.9 USD/MMBtu (YoY 19 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 7% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 167 events, 0 fatalities in the window; 55.7 events/month vs 53.6 in the prior 24 months. Main types: Protests (152), Riots (10), Strategic developments (4). Main regions: Tunis (40), Sidi Bouzid (15), Sfax (11).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2025-06-14 | Coupures d’électricité le 15 juin : Les zones concernées (Steg) (kapitalis.com) [electricity_outage, electricity_sector] score 0.40  https://kapitalis.com/tunisie/2025/06/14/coupures-delectricite-le-15-juin-les-zones-concernees-steg/
- 2025-05-17 | Coupure d’électricité prévue à Sousse et Gabès (lapresse.tn) [electricity_outage, electricity_sector] score 0.35  https://lapresse.tn/2025/05/17/tunisie-coupure-delectricite-prevue-a-sousse-et-gabes/
- 2025-04-20 | la production d’électricité en Tunisie augmente de 2 % à fin février 2025 (lapresse.tn) [electricity_sector] score 0.35  https://lapresse.tn/2025/04/20/energie-la-production-delectricite-en-tunisie-augmente-de-2-a-fin-fevrier-2025/
- 2025-04-30 | La STEG prévient d’interruptions de courant dans cette ville (realites.com.tn) [electricity_sector] score 0.32  https://realites.com.tn/fr/la-steg-previent-dinterruptions-de-courant-dans-cette-ville/
- 2025-06-14 | Coupure d’électricité dans plusieurs zones de Sousse, Monastir et Jemmal (lapresse.tn) [electricity_outage, electricity_sector] score 0.32  https://lapresse.tn/2025/06/14/demain-coupure-delectricite-dans-plusieurs-zones-de-sousse-monastir-et-jemmal/
- 2025-05-30 | Coupure d’électricité au Mans : plus de 900 foyers concernés - Ouest-France (Ouest-France) [electricity_outage, electricity_sector] score 0.31  https://news.google.com/rss/articles/CBMi2gFBVV95cUxQcGlPZTVTQTAzNXdTVDdpX3V2S2pKdnBTRUhmWmpyamZhSXBQMnBPNTRqRTM1UDJiNTRqbkZmTi14ZTZDOGNrRENBTEcxejVkUEkxMHlDZWNpSFF6OFdwQ0RYc1RBVHpNZ0MweWZiLXo5aHNwcFpELW5WbkgzbktfalB1T0E4bUNQSHNGSi11ZUpfNjlTVWstV0FyOFgyd040QWw2S1ppSGV0S25adV9GeTlhR3F5VEVLaE1oRDBCV2FWaEJGb3VraVh3NTgyWDFUV0lPUjBYUktFZw?oc=5
- 2025-05-23 | La STEG lance un plan d’allègement des dettes (leconomistemaghrebin.com) [electricity_sector, law_money] score 0.29  https://www.leconomistemaghrebin.com/2025/05/23/soulagement-agriculteurs-steg-dettes/
- 2025-04-28 | RTE confirme que la coupure d'électricité massive a touché (temporairement) la France - BFM (BFM) [electricity_outage, electricity_sector] score 0.28  https://news.google.com/rss/articles/CBMi6wFBVV95cUxPTTFEQXJXLXIyYUhNQ1hkVk5hNWlLMldtUTNOc1NtbWdvcnNiSEo4bUFRZ1lyLVBCU1FkQkVjdzQ2eGM0ajNEdS1abFRrT18xdFQ1UnlkLXM0T2MtWXJIbEYzYnVSbVJwWWw5WUhoNWhVeXRvaEJTVGlVOTZwREYtOUhLRERZeGNkU3JzXzRFZmVaaFFYNlVWc3dNbTNHY0h2NkRNQ0llblUtc0NqNElsVlpaeU1EemhXaGpKeFBpVlJ4eHJYWDF0NFJZd19HTmhYdTdOVElNYkhHR3lKZGlkX052d3gxT2lsajY4?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2025-04-22 | FMI: Perspectives économiques contrastées pour la Tunisie et ses voisins en 2025 (realites.com.tn) [law_money] score 0.27  https://realites.com.tn/fr/fmi-perspectives-economiques-contrastees-pour-la-tunisie-et-ses-voisins-en-2025/
- headline 2025-05-31 | Déficit énergétique: 10,8 milliards de dinars en 2024 en Tunisie (lapresse.tn) [law_money] score 0.16  https://lapresse.tn/2025/05/31/deficit-energetique-108-milliards-de-dinars-en-2024-en-tunisie/
- headline 2025-04-15 | des créances clients de plus de 4 milliards de dinars (lapresse.tn) [law_money] score 0.14  https://lapresse.tn/2025/04/15/steg-des-creances-clients-de-plus-de-4-milliards-de-dinars/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2025-06-14 | media_cloud | Coupures d’électricité le 15 juin : Les zones concernées (Steg) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2025/06/14/coupures-delectricite-le-15-juin-les-zones-concernees-steg/
- 2025-05-17 | media_cloud | Coupure d’électricité prévue à Sousse et Gabès | Publisher: lapresse.tn | https://lapresse.tn/2025/05/17/tunisie-coupure-delectricite-prevue-a-sousse-et-gabes/
- 2025-04-20 | media_cloud | la production d’électricité en Tunisie augmente de 2 % à fin février 2025 | Publisher: lapresse.tn | https://lapresse.tn/2025/04/20/energie-la-production-delectricite-en-tunisie-augmente-de-2-a-fin-fevrier-2025/
- 2025-04-30 | media_cloud | La STEG prévient d’interruptions de courant dans cette ville | Publisher: realites.com.tn | https://realites.com.tn/fr/la-steg-previent-dinterruptions-de-courant-dans-cette-ville/
- 2025-06-14 | media_cloud | Coupure d’électricité dans plusieurs zones de Sousse, Monastir et Jemmal | Publisher: lapresse.tn | https://lapresse.tn/2025/06/14/demain-coupure-delectricite-dans-plusieurs-zones-de-sousse-monastir-et-jemmal/
- 2025-05-30 | google_news_rss | Coupure d’électricité au Mans : plus de 900 foyers concernés - Ouest-France | Publisher: Ouest-France | https://news.google.com/rss/articles/CBMi2gFBVV95cUxQcGlPZTVTQTAzNXdTVDdpX3V2S2pKdnBTRUhmWmpyamZhSXBQMnBPNTRqRTM1UDJiNTRqbkZmTi14ZTZDOGNrRENBTEcxejVkUEkxMHlDZWNpSFF6OFdwQ0RYc1RBVHpNZ0MweWZiLXo5aHNwcFpELW5WbkgzbktfalB1T0E4bUNQSHNGSi11ZUpfNjlTVWstV0FyOFgyd040QWw2S1ppSGV0S25adV9GeTlhR3F5VEVLaE1oRDBCV2FWaEJGb3VraVh3NTgyWDFUV0lPUjBYUktFZw?oc=5
- 2025-05-23 | media_cloud | La STEG lance un plan d’allègement des dettes | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2025/05/23/soulagement-agriculteurs-steg-dettes/
- 2025-04-28 | google_news_rss | RTE confirme que la coupure d'électricité massive a touché (temporairement) la France - BFM | Publisher: BFM | https://news.google.com/rss/articles/CBMi6wFBVV95cUxPTTFEQXJXLXIyYUhNQ1hkVk5hNWlLMldtUTNOc1NtbWdvcnNiSEo4bUFRZ1lyLVBCU1FkQkVjdzQ2eGM0ajNEdS1abFRrT18xdFQ1UnlkLXM0T2MtWXJIbEYzYnVSbVJwWWw5WUhoNWhVeXRvaEJTVGlVOTZwREYtOUhLRERZeGNkU3JzXzRFZmVaaFFYNlVWc3dNbTNHY0h2NkRNQ0llblUtc0NqNElsVlpaeU1EemhXaGpKeFBpVlJ4eHJYWDF0NFJZd19HTmhYdTdOVElNYkhHR3lKZGlkX052d3gxT2lsajY4?oc=5

### WEAK anomalies (5)

#### CONS-2011-03: consommation, above expected

- Window: 2011-01 to 2011-03 (2 lead months + 1 anomalous month(s): 2011-03)
- **M2 severity: WEAK** (max abs STL z = 0.6; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **UNEXPLAINED_BY_AVAILABLE_DRIVERS**

**Climate** temperature anomaly mean -0.4 °C (range -0.9 to 0.4), CDD 2, HDD 515, hot days 0.

**Economy** Brent mean 105.0 USD (YoY 38 %); start-year GDP growth -2.0 %, inflation 3.2 %, unemployment 18.3 %.

European gas price 9.4 USD/MMBtu (YoY 7 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 0% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** not available (ACLED starts 2013-01).

**News** none retrieved for this window (not scraped yet, or no match).

**Policy, law and regime**
- 2011-01-14 [regime] Ben Ali leaves power (revolution) (reference list, UNVERIFIED)

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality. Caveats: news coverage too thin to verify.

#### CONS-2013-03: consommation, below expected

- Window: 2013-01 to 2013-03 (2 lead months + 1 anomalous month(s): 2013-03)
- **M2 severity: WEAK** (max abs STL z = 1.0; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_WEATHER**

**Climate** temperature anomaly mean 0.5 °C (range -0.8 to 1.5), CDD 14, HDD 442, hot days 0.

**Economy** Brent mean 112.5 USD (YoY -5 %); start-year GDP growth 2.4 %, inflation 5.3 %, unemployment 15.9 %.

European gas price 11.8 USD/MMBtu (YoY 3 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 0% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 90 events, 5 fatalities in the window; 30.0 events/month vs n/a in the prior 24 months. Main types: Protests (42), Riots (32), Battles (8). Main regions: Tunis (38), Sidi Bouzid (11), Medenine (9).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2013-01-22 | Energie. La consommation d'électricité en France a augmenté en 2012 - L'Alsace (L'Alsace) [electricity_sector] score 0.34  https://news.google.com/rss/articles/CBMipAFBVV95cUxQejRYcmRiQVZoek5vV0pidy1YNEdxNmNvOFhMY1JYeVVHYWRBUXBzMGFzbDVtZDI4VXgzc3RNUThKbzZZcU4wUUxvTEg3b1gzS3Y4X3oyUnFrbEhzX0djRFk1STA4NVg3UVI5MndtemdGaFZ4Nk03eTZlekZPdF9HM1dOclk5SXdpOEJiVHhZZnJGNDJiWkJoNjN6ZGFGRGVXSmhFNQ?oc=5
- 2013-01-15 | Grosse coupure d'électricité ce matin sur le littoral - franceguyane.fr (franceguyane.fr) [electricity_outage, electricity_sector] score 0.32  https://news.google.com/rss/articles/CBMiwAFBVV95cUxOWVBWOG41ZmFXVVFmMTR1R1NUN05BMVNUSDYyMEdrdlZyQXRsajkzaGlJUXNrVkxWUHRiZTdsZGdJeUU2Z1NJUThDZWM0UzVuY1dpTXJtWEstTEx6UGd3dG5aMkZLM1ctcnpZRUN4MVhDSEJyNFFFVU1WWDRGN3V0TnMzeERjZkhzbWYxcjY2S1U1S0VtT2dNSEdlN3JKYXgzTHJ1dTNxZ0k4dng5bXRLYW9jc2NoR0k5SFljSkthaGI?oc=5
- 2013-01-03 | EDF: "Le pic a été de 125.000 foyers privés d’électricité" - Zinfos974 (Zinfos974) [electricity_sector] score 0.30  https://news.google.com/rss/articles/CBMihwFBVV95cUxOVTBnbGUtQlh1ZUE0dHB2VDR2NThTT3ZTWlJLQTJtQWhHUmVvWmxjZmc0NTRzUERTRFU2MW11Rm95ZWFnMWpyeHpad0RTaHJ6WGxaT2RCVVQwX0N3WW55bHh6SlpFZk5TVzFnblBFV1p2a3RDeE9YYm5vbkVUY1ZSQjNVUWFWM2s?oc=5
- 2013-01-14 | Panne géante d'électricité : la situation reste précaire - Le Parisien (Le Parisien) [electricity_outage, electricity_sector] score 0.26  https://news.google.com/rss/articles/CBMimAFBVV95cUxNYzlfNjBhVUU0YkN0MU9MRUE4b05SOUFKRS14b3N1Zk55dU51a0JRR3RCSFpmS0I3VW9sMDNEb0hrSUZWUHBYbGFOd29ncmIwVXoyUjVXdy1UZ0VqSFdEYmVWbUJoMmtUVXpiUTdnUGFHVHdrT1R0b2ZOMF84TTFfbFhZdGo2QlNjemZtY09ESFlkQWdLZmxVcw?oc=5
- 2013-03-20 | Santé : Naissance d’environ 200 bébés trisomiques chaque année en Tunisie - Webmanagercenter (Webmanagercenter) [untagged] score 0.24  https://news.google.com/rss/articles/CBMivwFBVV95cUxPOWh4YzhXd0F5d0phR0Z1czZZQXRuWnhxdXNLWHJfWVFKTGJxRngyNXU4TnF6UmVvSVdSOUozd0hOQ3M2LUJZZGhtVm9VclhhclVXTEtsVTlTZ2d6MmdlTmFPMVN4cVZSM2puOGFXNDZlUUp1VmliLXV4YWVMeHVQMHNfLVFEOE9Wd1FRcmRnZXBEYzliN0c5bjNuMHEtWDVhNk9MbUtUT2Vjek9saDlmZ0NhbU9PWlZMdXVDV1pNRQ?oc=5
- 2013-02-03 | Une panne d'électricité interrompt le Super Bowl - La Presse (La Presse) [electricity_outage, electricity_sector] score 0.23  https://news.google.com/rss/articles/CBMisgFBVV95cUxPY3N5ZHVBMXp3bksyZXVMdkRXVTFSeHRfMVA5YWxGZHBuMGw5OFVwZ0ZncDVUSktjNDljREg2ZjNsS3hrWVdGaW9SQWZhNkhUN1VWQVBXQ2Z3cHA3RF9kNzJkcC1XTGw1RGdrVHdWdW0wZ0tCcm1tU1NFQWpzWlRTaG9icmFaVEJvcXE5TEFjZVA4OGNNWlNtZkIxdndWUTBqSE1BUjBIY2FhV0d6UFZmZ1JR?oc=5
- 2013-03-13 | Panne d'électricité : un hélicoptère de RTE mobilisé - lamanchelibre.fr (lamanchelibre.fr) [electricity_outage, electricity_sector] score 0.23  https://news.google.com/rss/articles/CBMimwFBVV95cUxOSTVaLXZQaHNoa0ZDR0c5R01OVGJhbGRTalpLTUUtNFJtUmMwZmN0QjZpQnI4VFZoWHJCMkZLa29DUUtKdkhwY0xBXzZrYmZYdG10OFQ5S0thNC1SbmlFb3o0TXhpU1h2NHBWbEZvVVFNYjlCSDE5d2k2aHdKeVpNdDhoZndabHZyYk13aGZHQmFUVFB2YWFJNGRCcw?oc=5
- 2013-02-01 | 800 foyers privés d'électricité - Imaz Press (Imaz Press) [electricity_sector] score 0.22  https://news.google.com/rss/articles/CBMibEFVX3lxTE5RU041QWNad0lVdkNidEl1UXdhYWFuT29JNVhSdE5ndDdMNFRwU184OC1fYzZXLUhmempDQ1ljVzJRQ09yUkQ4VEVWb0FfNmxPOWtMemxLR1ZfM0d2X21NQm0ybW4yUng1TXh0Qw?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2013-01-03 | Allocataires de l'AAH : droit au tarif social de l'énergie ! - Handicap.fr (Handicap.fr) [law_energy] score 0.40  https://news.google.com/rss/articles/CBMickFVX3lxTE5qeUw2dlhFOERJMDd3Vlp2S1VXdHRTVms1Ukp5eXNJUG53OGNmUVl0ZzhEUmFvOGY1Z3JOT29SM0g4cThQc0NsTUtYNkY5c1pEMGVXXzRYRVVlTVBxTWQzQlZtc1NzbUxKdm55ZGZLQ1UzZw?oc=5
- headline 2013-02-07 | Tunisie: vers un nouveau gouvernement après l’assassinat d’un opposant - Mali Actu (Mali Actu) [regime_politics] score 0.26  https://news.google.com/rss/articles/CBMikwFBVV95cUxPWDZZM0lIQWprOEw3WTRTcE5PQ3dCNGszMTYwdW1DandlY0RCMGVma3d6dWR6cHQ5cnNGVlcwMHBtVVAtalFWOGpmbkNlOVNObGFCR0JlZDlzRFVIX1NjblNYXzZZb3drOUNoUDZHQ2dqZ2RXQlRrMlA3eHY5SkJXNndZU0gzQnRxaDJIanhQS2hYaEHSAZsBQVVfeXFMT05ES3hTa3hkZGc4OVVyOEMySUFCMG5oQ09IXzVDLUx5NnFMWG1UVzBMaDNKWWFBbWpYclRjTXdvS29XSTRpQ051cHJHYmtaQzBkZ3RreERPS1MyaXBoLXRpeW5LNXpSLVNQczhDR3N1NFlBUkFtbUNNN29VNWRYNUtzeGpEc0xJblZpbXUzNE1qc3RHQl9CQzZSbTA?oc=5
- headline 2013-02-15 | Tunisie: ultimes consultations sur un gouvernement apolitique - Mali Actu (Mali Actu) [regime_politics] score 0.26  https://news.google.com/rss/articles/CBMiigFBVV95cUxNc3lkVzF3NkFiZHNLenlVazdDUmlOTndLaWRISFd2ckRUeW5CM1FYeXMwcFl4dV92Y3Z3MGxKRDJvNnZORkFLZmx0QVozUzY4dklyQnN3dUw3Q1c1SmNvOEJVYWctSmQtT0UxQ2JmcDhZcmlpZ0FZSmYwMm1wY1ZpZVBkRWRIbGJNbWfSAZIBQVVfeXFMTVhWTW9jSzJnMEdySFNEQWxIQ3lFNWRMazdsNGpZNDZyRkRqemttaGQzZU55c0NIbG01RlJqTThSSk5BYm56by0zUkdJeTM2b0RGd0NOXzJGVlFmckJpcmJ2eXI0V0o2ZkM1UVMwLUZ4TzFRbm1DY050UWRtQnE4cnFmZ05XX3AySzZ6Tnd0bFhvTXc?oc=5
- headline 2013-02-14 | Tunisie: Jebali présentera samedi son nouveau gouvernement - Mali Actu (Mali Actu) [regime_politics] score 0.26  https://news.google.com/rss/articles/CBMihgFBVV95cUxOOUgwYjV4ajN3WDV6WDRTMktlZ0RfNF95M3A1NW12aGVnN2ZnVlZ5eThxMVZQMENMdzh1TUR0ZVdCY0IyVnFzUDQ3M3JwZWhHWjVidzBINGFwcExHU1Ixd0dxei1jRXJIa1JYMjB6SXFuQllMNWdXcFpiR3ZVN2EwT1lPWFJHZ9IBjgFBVV95cUxOaDRRQ0x4aTNLRGtpMGxnai0zRnJCNEdUZFhOSTVVV1NKYWh6cHdDSFMxVjhKRnN6bHN6R1k3aHRUc09Cc2otV0drUGN4a3hwVmNPOUU5SWxibDFaeXFjc2twa2hkN3BNOFNLc211bm55TjdwbVB0VmQ4b19kTXhkUnJJNV9IdlRsM0YxNUd3?oc=5
- headline 2013-02-08 | Grève en Tunisie, incertitudes sur un gouvernement apolitique - Mali Actu (Mali Actu) [regime_politics] score 0.25  https://news.google.com/rss/articles/CBMiigFBVV95cUxPTGoyV0hOTmdPSkh5N2xDYmZqOWpuQVhyQTF3REN4dXYyRlYwMWZDREtUTG9UWnhQdVVkVlpDR0dueUlyZFFPMEV0UlNsZ3dQM0N5akxVZEJwQXZnVTF6clVGcG1jTmdQd0x4eVRqNWEwNlJOX0RRMTEyS1R1NmdZM3dtMlYxaHhqU1HSAZIBQVVfeXFMUDZpbzhNWjI4ejc3c05hZlItZ2VIb2tvQm90U3lWTmtEWl9Ya2dxeXhUTTRBUTRreV84cWN2cmhYa3RrRXNLZk1kZXRqTU1USlBvM3I5Q0t4eVdUd1NfaG84am5JOXVmQ0pqR2NreWhxaDRCTFh0bVRkQUcwRjdpbUQtNTdXUGFPS0piVnZYeS1RNWc?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2013-01-22 | google_news_rss | Energie. La consommation d'électricité en France a augmenté en 2012 - L'Alsace | Publisher: L'Alsace | https://news.google.com/rss/articles/CBMipAFBVV95cUxQejRYcmRiQVZoek5vV0pidy1YNEdxNmNvOFhMY1JYeVVHYWRBUXBzMGFzbDVtZDI4VXgzc3RNUThKbzZZcU4wUUxvTEg3b1gzS3Y4X3oyUnFrbEhzX0djRFk1STA4NVg3UVI5MndtemdGaFZ4Nk03eTZlekZPdF9HM1dOclk5SXdpOEJiVHhZZnJGNDJiWkJoNjN6ZGFGRGVXSmhFNQ?oc=5
- 2013-01-15 | google_news_rss | Grosse coupure d'électricité ce matin sur le littoral - franceguyane.fr | Publisher: franceguyane.fr | https://news.google.com/rss/articles/CBMiwAFBVV95cUxOWVBWOG41ZmFXVVFmMTR1R1NUN05BMVNUSDYyMEdrdlZyQXRsajkzaGlJUXNrVkxWUHRiZTdsZGdJeUU2Z1NJUThDZWM0UzVuY1dpTXJtWEstTEx6UGd3dG5aMkZLM1ctcnpZRUN4MVhDSEJyNFFFVU1WWDRGN3V0TnMzeERjZkhzbWYxcjY2S1U1S0VtT2dNSEdlN3JKYXgzTHJ1dTNxZ0k4dng5bXRLYW9jc2NoR0k5SFljSkthaGI?oc=5
- 2013-01-03 | google_news_rss | EDF: "Le pic a été de 125.000 foyers privés d’électricité" - Zinfos974 | Publisher: Zinfos974 | https://news.google.com/rss/articles/CBMihwFBVV95cUxOVTBnbGUtQlh1ZUE0dHB2VDR2NThTT3ZTWlJLQTJtQWhHUmVvWmxjZmc0NTRzUERTRFU2MW11Rm95ZWFnMWpyeHpad0RTaHJ6WGxaT2RCVVQwX0N3WW55bHh6SlpFZk5TVzFnblBFV1p2a3RDeE9YYm5vbkVUY1ZSQjNVUWFWM2s?oc=5
- 2013-01-14 | google_news_rss | Panne géante d'électricité : la situation reste précaire - Le Parisien | Publisher: Le Parisien | https://news.google.com/rss/articles/CBMimAFBVV95cUxNYzlfNjBhVUU0YkN0MU9MRUE4b05SOUFKRS14b3N1Zk55dU51a0JRR3RCSFpmS0I3VW9sMDNEb0hrSUZWUHBYbGFOd29ncmIwVXoyUjVXdy1UZ0VqSFdEYmVWbUJoMmtUVXpiUTdnUGFHVHdrT1R0b2ZOMF84TTFfbFhZdGo2QlNjemZtY09ESFlkQWdLZmxVcw?oc=5
- 2013-03-20 | google_news_rss | Santé : Naissance d’environ 200 bébés trisomiques chaque année en Tunisie - Webmanagercenter | Publisher: Webmanagercenter | https://news.google.com/rss/articles/CBMivwFBVV95cUxPOWh4YzhXd0F5d0phR0Z1czZZQXRuWnhxdXNLWHJfWVFKTGJxRngyNXU4TnF6UmVvSVdSOUozd0hOQ3M2LUJZZGhtVm9VclhhclVXTEtsVTlTZ2d6MmdlTmFPMVN4cVZSM2puOGFXNDZlUUp1VmliLXV4YWVMeHVQMHNfLVFEOE9Wd1FRcmRnZXBEYzliN0c5bjNuMHEtWDVhNk9MbUtUT2Vjek9saDlmZ0NhbU9PWlZMdXVDV1pNRQ?oc=5
- 2013-02-03 | google_news_rss | Une panne d'électricité interrompt le Super Bowl - La Presse | Publisher: La Presse | https://news.google.com/rss/articles/CBMisgFBVV95cUxPY3N5ZHVBMXp3bksyZXVMdkRXVTFSeHRfMVA5YWxGZHBuMGw5OFVwZ0ZncDVUSktjNDljREg2ZjNsS3hrWVdGaW9SQWZhNkhUN1VWQVBXQ2Z3cHA3RF9kNzJkcC1XTGw1RGdrVHdWdW0wZ0tCcm1tU1NFQWpzWlRTaG9icmFaVEJvcXE5TEFjZVA4OGNNWlNtZkIxdndWUTBqSE1BUjBIY2FhV0d6UFZmZ1JR?oc=5
- 2013-03-13 | google_news_rss | Panne d'électricité : un hélicoptère de RTE mobilisé - lamanchelibre.fr | Publisher: lamanchelibre.fr | https://news.google.com/rss/articles/CBMimwFBVV95cUxOSTVaLXZQaHNoa0ZDR0c5R01OVGJhbGRTalpLTUUtNFJtUmMwZmN0QjZpQnI4VFZoWHJCMkZLa29DUUtKdkhwY0xBXzZrYmZYdG10OFQ5S0thNC1SbmlFb3o0TXhpU1h2NHBWbEZvVVFNYjlCSDE5d2k2aHdKeVpNdDhoZndabHZyYk13aGZHQmFUVFB2YWFJNGRCcw?oc=5
- 2013-02-01 | google_news_rss | 800 foyers privés d'électricité - Imaz Press | Publisher: Imaz Press | https://news.google.com/rss/articles/CBMibEFVX3lxTE5RU041QWNad0lVdkNidEl1UXdhYWFuT29JNVhSdE5ndDdMNFRwU184OC1fYzZXLUhmempDQ1ljVzJRQ09yUkQ4VEVWb0FfNmxPOWtMemxLR1ZfM0d2X21NQm0ybW4yUng1TXh0Qw?oc=5

#### CONS-2014-03: consommation, below expected

- Window: 2014-01 to 2014-03 (2 lead months + 1 anomalous month(s): 2014-03)
- **M2 severity: WEAK** (max abs STL z = 1.0; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **UNEXPLAINED_BY_AVAILABLE_DRIVERS**

**Climate** temperature anomaly mean 0.5 °C (range -0.9 to 1.6), CDD 2, HDD 435, hot days 0.

**Economy** Brent mean 108.2 USD (YoY -4 %); start-year GDP growth 3.1 %, inflation 4.6 %, unemployment 14.3 %.

European gas price 11.3 USD/MMBtu (YoY -5 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 0% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 98 events, 24 fatalities in the window; 32.7 events/month vs 25.0 in the prior 24 months. Main types: Riots (38), Protests (37), Battles (14). Main regions: Tunis (21), Kasserine (18), Medenine (12).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2014-02-25 | Grosse coupure d'électricité - franceguyane.fr (franceguyane.fr) [electricity_outage, electricity_sector] score 0.38  https://news.google.com/rss/articles/CBMinwFBVV95cUxQR25VRFpVRG1aN2szeUl2SEl1UmhGTjl5bFlIUldCdW53dWo1X1pndlJWdzhscDR3dG5jR3d0aEJHdy1SZHdMbU83MGNSMFB5VnJWWjlraVQwekY2VVh3YWYyd3UyRDNiWmFZZENDb2NQZ3Bib3BpS1BHOTlodk9vN1JBOG12NkxoQVFXbUxLdV9Fd0VYSkVSSEt4SzdNNWM?oc=5
- 2013-11-13 | Des ajustements prévus au niveau des factures de consommation de la STEG (leconomistemaghrebin.com) [electricity_sector] score 0.30  http://www.leconomistemaghrebin.com/2013/11/13/des-ajustements-prevus-au-niveau-des-factures-de-consommation-de-la-steg/
- 2014-01-29 | Panne d'électricité. « Pas de panique » - Le Télégramme (Le Télégramme) [electricity_outage, electricity_sector] score 0.25  https://news.google.com/rss/articles/CBMirAFBVV95cUxQV0tmTldUYTdOWHEyUnJLRUtPSkhkWkY5ZVByNmh1Z1R6RHpvTUxMeWVRZF9iM3ZUN29UR0hQS0NVeFBaQ0F4WVAwWDRkZjdhb0xHQ2dMTkYzM3ViYmR1WlFBOVZsc1pXRkJvX01wekxSc0JMWUFRelRQbmliN1pNbzNtVGtPd2t0WEhILVRfaDRrUjRJVGItdVBRV2NCNHZiaTRfR3NrX2s1Mmhl?oc=5
- 2014-03-16 | Coupures d'électricité - franceguyane.fr (franceguyane.fr) [electricity_outage, electricity_sector] score 0.25  https://news.google.com/rss/articles/CBMihwFBVV95cUxPWTBCdExFckd0SnFqVHFoVmVLY243UnZCemVaNFYwMUFzUm5uLWhUb2NVMFdWZVlwczVKdDJKT0h3R1U0dHJGbEc1NEh0WGdXTWVPa1VsRHAyV0Jwc2FXYXVtWGh4MFVLYzNNN1JWY1lmUDBmQVJOSWJJWjdCN1ZibkJiVVdnZzA?oc=5
- 2014-02-19 | Les adieux d'Arnaud Lepercq au syndicat d'électricité - lanouvellerepublique.fr (lanouvellerepublique.fr) [electricity_sector] score 0.21  https://news.google.com/rss/articles/CBMixAFBVV95cUxOaUFyOEY3T093NUh2Q1FDYVlmNXdobHlRMTNHQUFuRDFQVTBzV0otVWx6T3MwdFRBQXhGSzZHRWpBTFJTdVVEX1cyOFU5SUlENXozN3Qtck00UWJneElDa3hFSEJ5V3U4bFU1NDVpOHNsd1hzLUxLNFIzRlplOTcwZ3FSU0ZGbjRUMkNFVzB6Z1BpbnUycGFDN0ZRSXMwby1nMnZIaGNwOXZVUVpFZTdWb0hJSmVPeHFKTzlIcGtUejNWZmZi?oc=5
- 2014-02-05 | Tempête : près de 25.000 foyers privés d'électricité en Bretagne - Challenges (Challenges) [electricity_sector] score 0.21  https://news.google.com/rss/articles/CBMipwFBVV95cUxQc1lEeVZaNGdXUDJaRk93dnhwSUtHR0llVzNfT1VMMXRjdVdGUl9fdThpUFBTV3pqWi1rRmtBNHFMRzNJZDJVSFhyME9lNTF4M0h5YWg3NTdZVXc1Vy1ZZzE3blc2TjFUdEw0b1VZY2RXb2xEWFhka2NfRW8xd2tIV3ktOHZ2VkU1bzdFMXRFdnp4UjJXN0VqekRSRU9MdFdzMDg2Rm54bw?oc=5
- 2014-01-24 | Tunisie : Lancement du Programme d’Appui à la Société Civile (PASC-Tunisie) (leconomistemaghrebin.com) [untagged] score 0.21  http://www.leconomistemaghrebin.com/2014/01/24/lancement-pasc-tunisie/
- 2014-01-07 | En vidéo : une toile d'araignée chargée d'électricité - Futura, le média qui explore le monde (Futura, le média qui explore le monde) [electricity_sector] score 0.21  https://news.google.com/rss/articles/CBMiqwFBVV95cUxPenNCWWk5OW1ydVo5OG1UbTJnbTl0ZEJvRnpIWTV0RHI4emYwb2tIT0F1MkVXVjhIejBUa0cxMEZCS0dkMlp5THVrdHJqVFBLMkZObDZnOVo2cV92T0cwdjdwY2pCR1ZHV3B0VjY2b1VWTXhUdnZrd3RTckk1aXJWSURXbjFCZmJFd0pmamJqVWxvR0NFYzVHSWhTd041MEl2c0FDTkk1Y1d5S3c?oc=5

**Policy, law and regime**
- 2014-01-26 [regime] New constitution adopted (reference list, UNVERIFIED)
- headline 2013-11-14 | UTICA : création d’un comité de suivi de la Loi de finances et du budget 2014 (leconomistemaghrebin.com) [law_money] score 0.50  http://www.leconomistemaghrebin.com/2013/11/14/utica-creation-dun-comite-de-suivi-de-la-loi-de-finances-et-du-budget-2014/
- headline 2013-11-21 | Nidhal Ouerfelli : le montant de la subvention de l’énergie sera revu à la baisse (leconomistemaghrebin.com) [law_money] score 0.39  http://www.leconomistemaghrebin.com/2013/11/21/nidhal-ouerfelli-la-subvention-de-lenergie-sera-revu-a-la-baisse/
- headline 2013-11-14 | France/Tunisie : subvention de 1,3 million de DT pour les régions déshéritées (leconomistemaghrebin.com) [law_money] score 0.38  http://www.leconomistemaghrebin.com/2013/11/14/francetunisie-subvention-de-13-million-de-dt-pour-les-regions-desheritees/
- headline 2014-03-08 | Tunis - Des cadres de la STEG dénoncent le projet de loi des énergies renouvelables (leconomistemaghrebin.com) [law_energy] score 0.35  http://www.leconomistemaghrebin.com/2014/03/08/tunis-cadres-steg-denoncent-loi-energies/
- headline 2013-11-02 | Candidats au poste de Chef du gouvernement (leconomistemaghrebin.com) [regime_politics] score 0.24  http://www.leconomistemaghrebin.com/2013/11/02/qui-est-ahmed-mestiri/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2014-02-25 | google_news_rss | Grosse coupure d'électricité - franceguyane.fr | Publisher: franceguyane.fr | https://news.google.com/rss/articles/CBMinwFBVV95cUxQR25VRFpVRG1aN2szeUl2SEl1UmhGTjl5bFlIUldCdW53dWo1X1pndlJWdzhscDR3dG5jR3d0aEJHdy1SZHdMbU83MGNSMFB5VnJWWjlraVQwekY2VVh3YWYyd3UyRDNiWmFZZENDb2NQZ3Bib3BpS1BHOTlodk9vN1JBOG12NkxoQVFXbUxLdV9Fd0VYSkVSSEt4SzdNNWM?oc=5
- 2013-11-13 | media_cloud | Des ajustements prévus au niveau des factures de consommation de la STEG | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2013/11/13/des-ajustements-prevus-au-niveau-des-factures-de-consommation-de-la-steg/
- 2014-01-29 | google_news_rss | Panne d'électricité. « Pas de panique » - Le Télégramme | Publisher: Le Télégramme | https://news.google.com/rss/articles/CBMirAFBVV95cUxQV0tmTldUYTdOWHEyUnJLRUtPSkhkWkY5ZVByNmh1Z1R6RHpvTUxMeWVRZF9iM3ZUN29UR0hQS0NVeFBaQ0F4WVAwWDRkZjdhb0xHQ2dMTkYzM3ViYmR1WlFBOVZsc1pXRkJvX01wekxSc0JMWUFRelRQbmliN1pNbzNtVGtPd2t0WEhILVRfaDRrUjRJVGItdVBRV2NCNHZiaTRfR3NrX2s1Mmhl?oc=5
- 2014-03-16 | google_news_rss | Coupures d'électricité - franceguyane.fr | Publisher: franceguyane.fr | https://news.google.com/rss/articles/CBMihwFBVV95cUxPWTBCdExFckd0SnFqVHFoVmVLY243UnZCemVaNFYwMUFzUm5uLWhUb2NVMFdWZVlwczVKdDJKT0h3R1U0dHJGbEc1NEh0WGdXTWVPa1VsRHAyV0Jwc2FXYXVtWGh4MFVLYzNNN1JWY1lmUDBmQVJOSWJJWjdCN1ZibkJiVVdnZzA?oc=5
- 2014-02-19 | google_news_rss | Les adieux d'Arnaud Lepercq au syndicat d'électricité - lanouvellerepublique.fr | Publisher: lanouvellerepublique.fr | https://news.google.com/rss/articles/CBMixAFBVV95cUxOaUFyOEY3T093NUh2Q1FDYVlmNXdobHlRMTNHQUFuRDFQVTBzV0otVWx6T3MwdFRBQXhGSzZHRWpBTFJTdVVEX1cyOFU5SUlENXozN3Qtck00UWJneElDa3hFSEJ5V3U4bFU1NDVpOHNsd1hzLUxLNFIzRlplOTcwZ3FSU0ZGbjRUMkNFVzB6Z1BpbnUycGFDN0ZRSXMwby1nMnZIaGNwOXZVUVpFZTdWb0hJSmVPeHFKTzlIcGtUejNWZmZi?oc=5
- 2014-02-05 | google_news_rss | Tempête : près de 25.000 foyers privés d'électricité en Bretagne - Challenges | Publisher: Challenges | https://news.google.com/rss/articles/CBMipwFBVV95cUxQc1lEeVZaNGdXUDJaRk93dnhwSUtHR0llVzNfT1VMMXRjdVdGUl9fdThpUFBTV3pqWi1rRmtBNHFMRzNJZDJVSFhyME9lNTF4M0h5YWg3NTdZVXc1Vy1ZZzE3blc2TjFUdEw0b1VZY2RXb2xEWFhka2NfRW8xd2tIV3ktOHZ2VkU1bzdFMXRFdnp4UjJXN0VqekRSRU9MdFdzMDg2Rm54bw?oc=5
- 2014-01-24 | media_cloud | Tunisie : Lancement du Programme d’Appui à la Société Civile (PASC-Tunisie) | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/01/24/lancement-pasc-tunisie/
- 2014-01-07 | google_news_rss | En vidéo : une toile d'araignée chargée d'électricité - Futura, le média qui explore le monde | Publisher: Futura, le média qui explore le monde | https://news.google.com/rss/articles/CBMiqwFBVV95cUxPenNCWWk5OW1ydVo5OG1UbTJnbTl0ZEJvRnpIWTV0RHI4emYwb2tIT0F1MkVXVjhIejBUa0cxMEZCS0dkMlp5THVrdHJqVFBLMkZObDZnOVo2cV92T0cwdjdwY2pCR1ZHV3B0VjY2b1VWTXhUdnZrd3RTckk1aXJWSURXbjFCZmJFd0pmamJqVWxvR0NFYzVHSWhTd041MEl2c0FDTkk1Y1d5S3c?oc=5

#### CONS-2018-05: consommation, above expected

- Window: 2018-03 to 2018-05 (2 lead months + 1 anomalous month(s): 2018-05)
- **M2 severity: WEAK** (max abs STL z = 0.9; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_OIL_PRICE+RAMADAN_EID**

**Climate** temperature anomaly mean 0.5 °C (range -0.6 to 1.3), CDD 136, HDD 113, hot days 0.

**Economy** Brent mean 71.7 USD (YoY 40 %); start-year GDP growth 2.6 %, inflation 7.3 %, unemployment 15.5 %.

European gas price 7.0 USD/MMBtu (YoY 40 %).

**Calendar** Ramadan covers 17% of the window's days and Eid holidays 0% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 65 events, 6 fatalities in the window; 21.7 events/month vs 61.4 in the prior 24 months. Main types: Protests (35), Riots (13), Battles (9). Main regions: Tunis (19), Kasserine (17), Gafsa (7).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2018-03-15 | Coupure d'électricité à Monastir ce dimanche (realites.com.tn) [electricity_outage, electricity_sector] score 0.37  https://www.realites.com.tn/2018/03/coupure-delectricite-a-monastir-ce-dimanche/
- 2018-06-29 | STEG: augmentation en vue des prix de l'électricité (realites.com.tn) [electricity_sector, prices_economy] score 0.34  https://www.realites.com.tn/2018/06/steg-augmentation-en-vue-des-prix-de-lelectricite/
- 2018-05-05 | Gabès et Sfax: coupure d'électricité ce week-end (realites.com.tn) [electricity_outage, electricity_sector] score 0.34  https://www.realites.com.tn/2018/05/gabes-et-sfax-coupure-delectricite-ce-week-end/
- 2018-05-28 | Comment la climatisation va faire exploser la demande mondiale d'électricité - BFM (BFM) [electricity_sector] score 0.29  https://news.google.com/rss/articles/CBMi4gFBVV95cUxNdEJETl9DTGQwQi1xdjh6NTFtTHo1aFE3WVZua2pMTWg1NllPWm9mZUN1aGVRQTFSVURlaGFsR3J0dHFFNC0zMlg1b1lHM3BzYzBNZ1VYWnMwWEhHR19ueTE0ZDB5RmZjQV9xYzVrY2RjaTRYbkduMFhteFhJVU1HVHdRNWN5SXhQS056cE1oNG5YdFZfZjhsbFFpV0xfWGI0MDFiaWczSTVHMzRvLUNxNTBxVVhqM250NkNiUUQ1QUwxOG8wOE85ZEVneWVIWlYzZUpQRUxneEtwNGhhNXI4UGV3?oc=5
- 2018-05-25 | STEG: bientôt installation de compteurs intelligents (realites.com.tn) [electricity_sector] score 0.25  https://www.realites.com.tn/2018/05/steg-bientot-installation-de-compteurs-intelligents/
- 2018-03-17 | Coupure d'eau à Ben Arous ce samedi (realites.com.tn) [electricity_outage] score 0.24  https://www.realites.com.tn/2018/03/coupure-deau-a-ben-arous-ce-samedi/
- 2018-06-30 | Inflation, taux d'intérêt et croissance (leconomistemaghrebin.com) [prices_economy] score 0.24  https://www.leconomistemaghrebin.com/2018/06/30/inflation-taux-directeur-inflation-choisir/
- 2018-05-04 | Mission d’exploration du Tunisia Africa Business Council du Sénégal (realites.com.tn) [untagged] score 0.23  https://www.realites.com.tn/2018/05/mission-dexploration-du-tunisia-africa-business-council-du-senegal/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2018-06-30 | Bénin: la Cour constitutionnelle valide une loi limitant le droit de grève - RFI (RFI) [regime_politics] score 0.37  https://news.google.com/rss/articles/CBMimAFBVV95cUxNbEhBYzc4eERkVlYtTlpLcnJuQTZsaWdBQy1LUi1nZEp0N0JVOHFGdmE2S0d1SW8tZDZYU3BqS29oYkpHYjFCeENSYjQ0ZDhObVFVSVBwZjF2WTN6MmFsMFRiWENpcWYwUktoaFNOQW81T0lGc0pVYWNEaTJXdE1nS1VyZmVSSUZqVUVXcU5sU0tCNUNoZkNvbg?oc=5
- headline 2018-03-26 | Approbation de l'augmentation du tarif des taxis individuels (realites.com.tn) [law_energy] score 0.27  https://www.realites.com.tn/2018/03/approbation-de-laugmentation-du-tarif-des-taxis-individuels/
- headline 2018-03-21 | Banque Centrale de Tunisie: Dernier délai d’échange des billets de 50 dinars (leaders.com.tn) [law_money] score 0.20  http://www.leaders.com.tn/article/24303-dernier-delai-d-echange-des-billets-de-50-dinars-type-2008-30-dinars-type-1997-et-20-dinars-type-1992
- headline 2018-04-14 | Montpellier : des heurts éclatent dans une manifestation contre le gouvernement - RTL (RTL) [regime_politics] score 0.18  https://news.google.com/rss/articles/CBMizgFBVV95cUxNOVAwMTkwQmhjMEw3czgtWkxwbDVDTXdRTGQyVUh6OEoyTjhxa0ZPbHF0UGN1LUJ3NlN4cGoxenJsekIxbGc5TmV0VkJsaXBrdFVKQkF4T3BBSWdtWk1aSmo0a255WmNqbTNYZ21TOFo1MmY1RkNtMkdJby12N2ZidG5nSGhxd3hqOFA5SzdxUW13UkNWbUlaWUZMbUFjT19hMzE1TVV6NGF6NGU3ZkplZ2dNRmM1eF9RUzNJUTNDODdDbkl1M1ptUzBJU0RXUQ?oc=5
- headline 2018-04-17 | Grève SNCF : Laurent Brun, l artisan de la grève perlée qui tient tête au gouvernement - RTL (RTL) [regime_politics] score 0.17  https://news.google.com/rss/articles/CBMixwFBVV95cUxOWS1EWXZmNkQ4Vm45RlJKWnNCdU5qblRhZUNvZUFCamI2elJSdUVab185VzZvdS0za0NCU05ObG5pMkd6Uk5TR1p4UHdvdDQtcWUzTThnZ3BJelZZNVVjS3pqYzZoZG1QWjMwek5reS1oZkJpc2FJNV81WmVUTWhKZXAtaWp1ZHNDWHU3OGlQZjd5QnhoV0Q5Tm1QSGs5OC1BTHN1WUwyQVhRRE1YaGR3QTBpVlVkNWdjQ19sUjVBY1F5eWROX3BB?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2018-03-15 | media_cloud | Coupure d'électricité à Monastir ce dimanche | Publisher: realites.com.tn | https://www.realites.com.tn/2018/03/coupure-delectricite-a-monastir-ce-dimanche/
- 2018-06-29 | media_cloud | STEG: augmentation en vue des prix de l'électricité | Publisher: realites.com.tn | https://www.realites.com.tn/2018/06/steg-augmentation-en-vue-des-prix-de-lelectricite/
- 2018-05-05 | media_cloud | Gabès et Sfax: coupure d'électricité ce week-end | Publisher: realites.com.tn | https://www.realites.com.tn/2018/05/gabes-et-sfax-coupure-delectricite-ce-week-end/
- 2018-05-28 | google_news_rss | Comment la climatisation va faire exploser la demande mondiale d'électricité - BFM | Publisher: BFM | https://news.google.com/rss/articles/CBMi4gFBVV95cUxNdEJETl9DTGQwQi1xdjh6NTFtTHo1aFE3WVZua2pMTWg1NllPWm9mZUN1aGVRQTFSVURlaGFsR3J0dHFFNC0zMlg1b1lHM3BzYzBNZ1VYWnMwWEhHR19ueTE0ZDB5RmZjQV9xYzVrY2RjaTRYbkduMFhteFhJVU1HVHdRNWN5SXhQS056cE1oNG5YdFZfZjhsbFFpV0xfWGI0MDFiaWczSTVHMzRvLUNxNTBxVVhqM250NkNiUUQ1QUwxOG8wOE85ZEVneWVIWlYzZUpQRUxneEtwNGhhNXI4UGV3?oc=5
- 2018-05-25 | media_cloud | STEG: bientôt installation de compteurs intelligents | Publisher: realites.com.tn | https://www.realites.com.tn/2018/05/steg-bientot-installation-de-compteurs-intelligents/
- 2018-03-17 | media_cloud | Coupure d'eau à Ben Arous ce samedi | Publisher: realites.com.tn | https://www.realites.com.tn/2018/03/coupure-deau-a-ben-arous-ce-samedi/
- 2018-06-30 | media_cloud | Inflation, taux d'intérêt et croissance | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2018/06/30/inflation-taux-directeur-inflation-choisir/
- 2018-05-04 | media_cloud | Mission d’exploration du Tunisia Africa Business Council du Sénégal | Publisher: realites.com.tn | https://www.realites.com.tn/2018/05/mission-dexploration-du-tunisia-africa-business-council-du-senegal/

#### CONS-2020-12: consommation, above expected

- Window: 2020-10 to 2020-12 (2 lead months + 1 anomalous month(s): 2020-12)
- **M2 severity: WEAK** (max abs STL z = 0.5; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **UNEXPLAINED_BY_AVAILABLE_DRIVERS**

**Climate** temperature anomaly mean -0.3 °C (range -1.3 to 0.7), CDD 94, HDD 217, hot days 0.

**Economy** Brent mean 44.3 USD (YoY -30 %); start-year GDP growth -9.0 %, inflation 5.6 %, unemployment 17.7 %.

European gas price 5.2 USD/MMBtu (YoY 6 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 0% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 608 events, 3 fatalities in the window; 202.7 events/month vs 124.5 in the prior 24 months. Main types: Protests (526), Riots (77), Battles (2). Main regions: Tunis (76), Kasserine (57), Gafsa (52).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2020-09-30 | Gabès : Panne technique à la station d’électricité (STEG) de Ghannouch (realites.com.tn) [electricity_outage, electricity_sector] score 0.42  https://www.realites.com.tn/2020/09/gabes-panne-technique-a-la-station-delectricite-steg-de-ghannouch/
- 2021-01-02 | STEG: Coupure de courant dimanche à Sousse (realites.com.tn) [electricity_outage, electricity_sector] score 0.41  https://www.realites.com.tn/2021/01/steg-coupure-de-courant-dimanche-a-sousse/
- 2020-09-21 | Perspectives de production d'électricité (lapresse.tn) [electricity_sector] score 0.39  https://lapresse.tn/73967/perspectives-de-production-delectricite-integration-des-technologies-des-energies-renouvelables/
- 2020-12-13 | Bien plus qu’une source d’électricité - International Atomic Energy Agency (International Atomic Energy Agency) [electricity_sector] score 0.32  https://news.google.com/rss/articles/CBMixAFBVV95cUxOdkJiWk5CaHd0T1BZUzRFNnhoLTdSMHdBc256bFhlVEdycllndkp0c3VCeWcwbXhfVkNOZmRxbFBfNWppcUlJeEdielN3c0tIanl0djFCUU4wOVBidTJoZC1sZGZ1OGpudTBVWFpSdk0xdVhQaXplUmJncDZ0bGhGNFVGSm1qYU5xb0lwU3VocFhuR1JIVjBxV3hubUM3WGpPQTJ5MTFIWnVXVkFQcmhucnlMdVBzSDRTZFdUbXFoZjJlbER4?oc=5
- 2020-08-23 | Autoproduction d'électricité (lapresse.tn) [electricity_sector] score 0.30  https://lapresse.tn/71347/autoproduction-delectricite-la-part-des-particuliers-est-reservee/
- 2020-08-14 | La STEG présente le projet d’une nouvelle facture (leconomistemaghrebin.com) [electricity_sector] score 0.29  https://www.leconomistemaghrebin.com/2020/08/14/la-steg-presente-le-projet-dune-nouvelle-facture/
- 2020-08-14 | La STEG présente le projet d’une nouvelle facture (leconomistemaghrebin.com) [electricity_sector] score 0.29  https://www.leconomistemaghrebin.com/2020/08/14/steg-presente-projet-nouvelle-facture/
- 2020-10-02 | Cinq choses à faire (ou pas) en cas de coupure d’électricité - Ouest-France (Ouest-France) [electricity_outage, electricity_sector] score 0.29  https://news.google.com/rss/articles/CBMi4gFBVV95cUxNNlV2RVFYOWpFNnFvRmpkUDhMMDZ3TG01NU5MV29nRU1YMENLbm9KRGt3Y21PblFkWU94OERTQzF4NGxkVnVOVTFzQkxEckVneWhXdFVGMjlvSDFrWnVLR2lnNGQyaW14N1JVYzRmcUNPQWxYbUxkcFVjRTltRFBLdWx2YWMtS1ExSWo0Y2gyWmpHWnFQUG1PazZFby1mRDl0LVM5cHdIQXNTYlFJSEJ1R1I2SjAxdTNzenZZelJUWWREMXJFeXUzM09PNkNLVmREdE04SnhhYWxyZlhVM0dfYnhR?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2020-10-19 | Projet d'amendement du décret-loi 116 : Le coup de pouce de Mechichi à «l'alliance du mal» (kapitalis.com) [law_energy] score 0.54  http://kapitalis.com/tunisie/2020/10/19/projet-damendement-du-decret-loi-116-le-coup-de-pouce-de-mechichi-a-lalliance-du-mal/
- headline 2020-10-19 | Projet d'amendement du décret-loi 116 : Le coup de pouce de Mechihci à «l'alliance du mal» (kapitalis.com) [law_energy] score 0.50  http://kapitalis.com/tunisie/2020/10/19/projet-damendement-du-decret-loi-116-le-coup-de-pouce-de-mechihci-a-lalliance-du-mal/
- headline 2020-10-20 | Tunisie : Le SNJT rejette l’amendement du décret-loi 116 et n’exclut pas une grève générale (gnet.tn) [law_energy] score 0.49  https://news.gnet.tn/tunisie-le-snjt-rejette-lamendement-du-decret-loi-116-et-nexclut-pas-une-greve-generale/
- headline 2020-08-20 | Le nouveau Casting du gouvernement serait-il la clé de voûte pour sortir de la crise politique en Tunisie? Voix libre ou libre voie? (leaders.com.tn) [regime_politics] score 0.47  http://www.leaders.com.tn/article/30449-le-nouveau-casting-du-gouvernement-serait-il-la-cle-de-voute-pour-sortir-de-la-crise-politique-en-tunisie-voix-libre-ou-libre-voie
- headline 2020-09-23 | Le décret royal sur l'autoconsommation d'électricité relance l'énergie solaire en Espagne - Idealista (Idealista) [law_energy] score 0.38  https://news.google.com/rss/articles/CBMi5AFBVV95cUxOTWRuSTJLekhucWRBTlF3WkNNMXQzMGRhTHc3X19BdkxLVUpFdnhmalN6Q2xoN0lTQUpoc1lpRExCMzJ6MDRVZnVBYjkxei10N0VWWktWWlZJUW1QcWxiNm8wV1FoQzNnRURuRkd2RmRveW1hNFVCNGNNdUM2OUlJRjBMeTRyd242dFV2R1p4QlBwbDBYR01aTWpWLVRoMFZtYW5JODl1S0xGR29zdlFqVGtkc2RIaW54Q1pieWczVklFOWVuMnpPMU91djZxWWdWUmw3WVo0WFgzZm1sOFBSNGFjRmzSAeoBQVVfeXFMUG1idUNQMGN2dm40OW9rVWVLQlV2UGhsSG9iSWwxODZCSFFMRE1Vb1JkYmJPM1J6WmJTazB1dEFJNWZxeWRPcElUVDFzbk14a0tJV0FJWWJBTnBhY3FrTE5na2x1ZkNkd3N5WXA2VFBNMWt2d3dSV0tJSFZKNVRwZXFKVnhlc0hGSlNfZ2tQX2cxenVIdVJDdlJWUWxnTGoxTUZuNUpER05ySzFFaXFzbWo5ajFIdFg4SjBGU2J4T0p4bFV4aXZfd2RZNUlSeE9UQU83S2FPWWxLX1pCNGxqYU42SmpsRXRpU0tB?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2020-09-30 | media_cloud | Gabès : Panne technique à la station d’électricité (STEG) de Ghannouch | Publisher: realites.com.tn | https://www.realites.com.tn/2020/09/gabes-panne-technique-a-la-station-delectricite-steg-de-ghannouch/
- 2021-01-02 | media_cloud | STEG: Coupure de courant dimanche à Sousse | Publisher: realites.com.tn | https://www.realites.com.tn/2021/01/steg-coupure-de-courant-dimanche-a-sousse/
- 2020-09-21 | media_cloud | Perspectives de production d'électricité | Publisher: lapresse.tn | https://lapresse.tn/73967/perspectives-de-production-delectricite-integration-des-technologies-des-energies-renouvelables/
- 2020-12-13 | google_news_rss | Bien plus qu’une source d’électricité - International Atomic Energy Agency | Publisher: International Atomic Energy Agency | https://news.google.com/rss/articles/CBMixAFBVV95cUxOdkJiWk5CaHd0T1BZUzRFNnhoLTdSMHdBc256bFhlVEdycllndkp0c3VCeWcwbXhfVkNOZmRxbFBfNWppcUlJeEdielN3c0tIanl0djFCUU4wOVBidTJoZC1sZGZ1OGpudTBVWFpSdk0xdVhQaXplUmJncDZ0bGhGNFVGSm1qYU5xb0lwU3VocFhuR1JIVjBxV3hubUM3WGpPQTJ5MTFIWnVXVkFQcmhucnlMdVBzSDRTZFdUbXFoZjJlbER4?oc=5
- 2020-08-23 | media_cloud | Autoproduction d'électricité | Publisher: lapresse.tn | https://lapresse.tn/71347/autoproduction-delectricite-la-part-des-particuliers-est-reservee/
- 2020-08-14 | media_cloud | La STEG présente le projet d’une nouvelle facture | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/08/14/la-steg-presente-le-projet-dune-nouvelle-facture/
- 2020-08-14 | media_cloud | La STEG présente le projet d’une nouvelle facture | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/08/14/steg-presente-projet-nouvelle-facture/
- 2020-10-02 | google_news_rss | Cinq choses à faire (ou pas) en cas de coupure d’électricité - Ouest-France | Publisher: Ouest-France | https://news.google.com/rss/articles/CBMi4gFBVV95cUxNNlV2RVFYOWpFNnFvRmpkUDhMMDZ3TG01NU5MV29nRU1YMENLbm9KRGt3Y21PblFkWU94OERTQzF4NGxkVnVOVTFzQkxEckVneWhXdFVGMjlvSDFrWnVLR2lnNGQyaW14N1JVYzRmcUNPQWxYbUxkcFVjRTltRFBLdWx2YWMtS1ExSWo0Y2gyWmpHWnFQUG1PazZFby1mRDl0LVM5cHdIQXNTYlFJSEJ1R1I2SjAxdTNzenZZelJUWWREMXJFeXUzM09PNkNLVmREdE04SnhhYWxyZlhVM0dfYnhR?oc=5

## Production

Episodes by M2 severity: confirmed 9, strong 0, moderate 10, weak 4.

Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.

Across confirmed and strong production anomalies, weather_stress_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.

### CONFIRMED anomalies (9)

#### PROD-2014-09: production, above expected

- Window: 2014-07 to 2014-09 (2 lead months + 1 anomalous month(s): 2014-09)
- **M2 severity: CONFIRMED** (max abs STL z = 4.9; months confirmed by M2: 1; M2 priority 1; up to 3 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_WEATHER**

**Climate** temperature anomaly mean 0.4 °C (range -0.5 to 2.0), CDD 902, HDD 0, hot days 11.

**Economy** Brent mean 101.8 USD (YoY -8 %); start-year GDP growth 3.1 %, inflation 4.6 %, unemployment 14.3 %.

European gas price 9.2 USD/MMBtu (YoY -20 %).

**Calendar** Ramadan covers 30% of the window's days and Eid holidays 3% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 83 events, 29 fatalities in the window; 27.7 events/month vs 25.9 in the prior 24 months. Main types: Protests (46), Battles (16), Riots (9). Main regions: Kasserine (17), Tunis (17), Medenine (6).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2014-08-22 | Tunisie- STEG : coupure d’électricité aux mauvais clients (leconomistemaghrebin.com) [electricity_outage, electricity_sector] score 0.57  http://www.leconomistemaghrebin.com/2014/08/22/tunisie-steg-coupure-delectricite-aux-mauvais-clients/
- 2014-06-14 | Petrofac contrainte d’arrêter sa production en Tunisie (leconomistemaghrebin.com) [untagged] score 0.49  http://www.leconomistemaghrebin.com/2014/06/14/petrofac-contrainte-darreter-sa-production-en-tunisie/
- 2014-06-18 | « La production d’électricité en outre-mer provient principalement des EnR » - Connaissance des Énergies (Connaissance des Énergies) [electricity_sector] score 0.40  https://news.google.com/rss/articles/CBMizgFBVV95cUxNOVlQWGwxM3FuVFgzVDU1Mlg0QkUzN1FFR3ZYMW1SLVgxeTc3UnlHbGc5T0ttUXVaZTVPZnFvV19lT3NjWTFBTFRzNzZWZlQyNWc5VFFPc0d1X3VNRzRRa0Z0SzhEYkZGMjdZenBtZlJ5dTBPTEdacDgzN2xEcVJLRW1PZVg0WGNaSk5YRVh5aUdxSWgzOE00MXBBVWpQMGdCSHBnWE53ZDNCdE9yTmtPc0E0b1BDNkl0THVwVl9oTE02VFZISnBxVEg2NE9hQQ?oc=5
- 2014-05-03 | Tunisie- STEG : recouvrement de 573,6 MD d'impayés des clients (leconomistemaghrebin.com) [electricity_sector] score 0.39  http://www.leconomistemaghrebin.com/2014/05/03/tunisie-steg-recuperation-de-5736-md-des-impayes-des-clients/
- 2014-05-25 | Tunisie – Energies : Le PDG de la STEG détaille les augmentations du prix de l’électricité - Webmanagercenter (Webmanagercenter) [electricity_sector, prices_economy] score 0.34  https://news.google.com/rss/articles/CBMi1AFBVV95cUxQdHpMNU1sWEhuT3ZtZ1l4aWRTUXVEX0hTaTNTLTZ3MVlUZ3pZYS1wUWJvSlREczBncjhoT0U0YnRLblQ5TW5LQkxHRjRLTFVkV2tqQ01xVDc3S3ZISEJfckEyZmw4MFZvVG9NdVJWOWxfSURoTVFHM3ozaFJfNUU0SC1jbDlqbzcwYTZaRWpjNlM0MVdwdFJnV2tzRmw4bk5WMG9NaERoOVRYcnVoZC00MksxNjVqZXFtcGZNamlOY2JzZzBPb3Nhd0pheURpZEJTU2l1Nw?oc=5
- 2014-05-13 | Tunisie - STEG : recouvrement des factures impayées au sud tunisien (leconomistemaghrebin.com) [electricity_sector] score 0.33  http://www.leconomistemaghrebin.com/2014/05/13/tunisie-steg-recouvrement-impayes-sud/
- 2014-09-17 | Tunisie - STEG : grève confirmée pour les 17 et 18 septembre (leconomistemaghrebin.com) [electricity_sector, unrest_strike] score 0.32  http://www.leconomistemaghrebin.com/2014/09/17/tunisie-steg-greve-confirmee-17-18-septembre/
- 2014-05-05 | JU: Une panne d'électricité sans précédent a touché la région de Delémont - rts.ch (rts.ch) [electricity_outage, electricity_sector] score 0.32  https://news.google.com/rss/articles/CBMi4AFBVV95cUxOT2JKX0tETXk2ZHN2cHh4SzVCZUxNMHlnX1I3d1hOS2NVdVNRYm9EMm1BRFpnM2E5LUFaRnphc3U2dWl1T004M2xSWW1OVktQOXhEV1daYUh5VXJvZ0pveVZvaEJmZVB2SHctbUNyLV9xMzZJbFQyMEVMV2pJV2dpTmpKOW1aQ1hQd2JpY0RsMzk0VFFYWWZPeklCd3NaRUFtR1lsdUVvUUxOMHdPSWstQVYwSC1mV01oaHNXNU9GRkhkQWVRWmt2dWdhUko5eU9PT2NITlV1TXdkZEdiYVdzWA?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2014-05-07 | Tarif bonifié de l'éolien : le rapporteur public demande au Conseil d'Etat son annulation - Batiactu (Batiactu) [law_energy] score 0.30  https://news.google.com/rss/articles/CBMilgFBVV95cUxNamk5cXItVlVIYTF1RDM3M1NPNzV0SDZQT2U3bHRMVktBZTJaWm1ZV3MxMVRvaDFkazhMZDhvNE5Rd08ySGE2ZV8tOEVERjAyUnFWcWxHSjVKRF94TDBSbTQ1UU11bnNEU1J2NDhvVEg3YnQ5VktNZE5Oa0hNcGlCRGdqektDN3BaV3ItbDF0WXBmY0lVcGc?oc=5
- headline 2014-08-20 | Politique : Les enjeux des élections parlementaires (leconomistemaghrebin.com) [regime_politics] score 0.18  http://www.leconomistemaghrebin.com/2014/08/20/politique-tunisie-enjeux-elections-parlementaires/
- headline 2014-06-30 | Le Japon accorde à la Tunisie deux prêts d’un montant global de 730 millions de dinar (leconomistemaghrebin.com) [law_money] score 0.18  http://www.leconomistemaghrebin.com/2014/06/30/le-japon-accorde-la-tunisie-deux-prets-dun-montant-global-de-730-millions-de-dinar/
- headline 2014-08-15 | Péréquation tarifaire de l’électricité: les CESC du Pacifique souhaitent bénéficier du régime de la CSPE - TAHITI INFOS (TAHITI INFOS) [law_energy] score 0.17  https://news.google.com/rss/articles/CBMi3gFBVV95cUxQNHY1WGFzLUhrMFQ3X2VCejZrT0FIeWwzOFBtdFNPaHFZdjBrSENjd1h5ZEdMbkZ1WkxOQnlhQ1U3blRORVZrNmJMN3drcTAxYkpxWXR3dllWVzZEaUVVQnpWNy02dGVpZ2JUcEhoZk1VdG5zS2Y5T0VZMktBZ0txUmw4STFSaWhUN0d4d0pUUzdjNGhqblR5ZjZHdFkwTFVPa1YtVWJuSUZDRXVCYTNlbERRYlpfbmpBQzdqejYwN3RsRFMzaDNxRmx3MW9KUEhKM016bTNvMzVtNE1pZ0E?oc=5
- headline 2014-08-15 | Les CESC du Pacifique demandent à bénéficier du régime de la péréquation tarifaire de l’électricité - Radio1 Tahiti (Radio1 Tahiti) [law_energy] score 0.17  https://news.google.com/rss/articles/CBMivgFBVV95cUxPTXpyTDJGNzdXZjNfRGh4T2xSR0xSLXEtd1J3Z0d0VERVMTQxLURnZjFxdVF6UTlfcXZydjNMUF82TDE2bV9KMjFXTTVtN3ZSV05EZjNMeGVBOWV6Smxsai10c1Y5UDUyVHJad28yR18tTTFvZTdMX1h0b0ZmX3pKV3k4WXBTb2NFUlZsY201UnB5ZEo1Tk53TmZRUVZxWXV4Tllid2xTNy1TdVM1dndwTTZfU01GR3VsQ1k4MWx30gHDAUFVX3lxTE4wNndGaEVmR1F0TlBBWGNUVmNBNEtydDFlWjVrOWNid3c0ckEzUkxBLXpveDZfSWZkX3NySGNrcHFGY055OXpJa0g2UkN6ODF1NWVzeG0tMEl6Vnh6M0hiQndQcEIxY3hhSjcxLTYzTUh3Q3Y2RnBxcmZGZ3hZZklKbDZQN0hWcW9GNWZoV2ptdXcwc1FHTHltTzBpcklNQTFDV0JkZ1BUUWJDZUFyYURKeVV2cS14UmhZeWR0ci0xQ0g5cw?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2014-08-22 | media_cloud | Tunisie- STEG : coupure d’électricité aux mauvais clients | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/08/22/tunisie-steg-coupure-delectricite-aux-mauvais-clients/
- 2014-06-14 | media_cloud | Petrofac contrainte d’arrêter sa production en Tunisie | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/06/14/petrofac-contrainte-darreter-sa-production-en-tunisie/
- 2014-06-18 | google_news_rss | « La production d’électricité en outre-mer provient principalement des EnR » - Connaissance des Énergies | Publisher: Connaissance des Énergies | https://news.google.com/rss/articles/CBMizgFBVV95cUxNOVlQWGwxM3FuVFgzVDU1Mlg0QkUzN1FFR3ZYMW1SLVgxeTc3UnlHbGc5T0ttUXVaZTVPZnFvV19lT3NjWTFBTFRzNzZWZlQyNWc5VFFPc0d1X3VNRzRRa0Z0SzhEYkZGMjdZenBtZlJ5dTBPTEdacDgzN2xEcVJLRW1PZVg0WGNaSk5YRVh5aUdxSWgzOE00MXBBVWpQMGdCSHBnWE53ZDNCdE9yTmtPc0E0b1BDNkl0THVwVl9oTE02VFZISnBxVEg2NE9hQQ?oc=5
- 2014-05-03 | media_cloud | Tunisie- STEG : recouvrement de 573,6 MD d'impayés des clients | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/05/03/tunisie-steg-recuperation-de-5736-md-des-impayes-des-clients/
- 2014-05-25 | google_news_rss | Tunisie – Energies : Le PDG de la STEG détaille les augmentations du prix de l’électricité - Webmanagercenter | Publisher: Webmanagercenter | https://news.google.com/rss/articles/CBMi1AFBVV95cUxQdHpMNU1sWEhuT3ZtZ1l4aWRTUXVEX0hTaTNTLTZ3MVlUZ3pZYS1wUWJvSlREczBncjhoT0U0YnRLblQ5TW5LQkxHRjRLTFVkV2tqQ01xVDc3S3ZISEJfckEyZmw4MFZvVG9NdVJWOWxfSURoTVFHM3ozaFJfNUU0SC1jbDlqbzcwYTZaRWpjNlM0MVdwdFJnV2tzRmw4bk5WMG9NaERoOVRYcnVoZC00MksxNjVqZXFtcGZNamlOY2JzZzBPb3Nhd0pheURpZEJTU2l1Nw?oc=5
- 2014-05-13 | media_cloud | Tunisie - STEG : recouvrement des factures impayées au sud tunisien | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/05/13/tunisie-steg-recouvrement-impayes-sud/
- 2014-09-17 | media_cloud | Tunisie - STEG : grève confirmée pour les 17 et 18 septembre | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/09/17/tunisie-steg-greve-confirmee-17-18-septembre/
- 2014-05-05 | google_news_rss | JU: Une panne d'électricité sans précédent a touché la région de Delémont - rts.ch | Publisher: rts.ch | https://news.google.com/rss/articles/CBMi4AFBVV95cUxOT2JKX0tETXk2ZHN2cHh4SzVCZUxNMHlnX1I3d1hOS2NVdVNRYm9EMm1BRFpnM2E5LUFaRnphc3U2dWl1T004M2xSWW1OVktQOXhEV1daYUh5VXJvZ0pveVZvaEJmZVB2SHctbUNyLV9xMzZJbFQyMEVMV2pJV2dpTmpKOW1aQ1hQd2JpY0RsMzk0VFFYWWZPeklCd3NaRUFtR1lsdUVvUUxOMHdPSWstQVYwSC1mV01oaHNXNU9GRkhkQWVRWmt2dWdhUko5eU9PT2NITlV1TXdkZEdiYVdzWA?oc=5

#### PROD-2018-06: production, mixed

- Window: 2018-04 to 2018-08 (2 lead months + 3 anomalous month(s): 2018-06;2018-07;2018-08)
- **M2 severity: CONFIRMED** (max abs STL z = 6.7; months confirmed by M2: 2; M2 priority 1; up to 3 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_OIL_PRICE**

**Climate** temperature anomaly mean 0.1 °C (range -1.3 to 1.5), CDD 975, HDD 30, hot days 11.

**Economy** Brent mean 74.1 USD (YoY 49 %); start-year GDP growth 2.6 %, inflation 7.3 %, unemployment 15.5 %.

European gas price 7.5 USD/MMBtu (YoY 48 %).

**Calendar** Ramadan covers 20% of the window's days and Eid holidays 5% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 93 events, 14 fatalities in the window; 18.6 events/month vs 60.5 in the prior 24 months. Main types: Protests (47), Riots (15), Strategic developments (12). Main regions: Kasserine (27), Tunis (17), Medenine (10).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2018-09-30 | Production d’électricité: Photovoltaïque et valorisation des déchets comme solutions (letemps.com.tn) [electricity_sector] score 0.46  http://www.letemps.com.tn/article/110408/production-d%E2%80%99%C3%A9lectricit%C3%A9-photovolta%C3%AFque-et-valorisation-des-d%C3%A9chets-comme-solutions
- 2018-07-14 | STEG: coupures d’électricité dans plusieurs régions dimanche (realites.com.tn) [electricity_outage, electricity_sector] score 0.43  https://www.realites.com.tn/2018/07/steg-coupures-delectricite-dans-plusieurs-regions-dimanche/
- 2018-07-19 | Mornaguia: La société italienne Ansaldo construit une 4ème station de production d'électricité (realites.com.tn) [electricity_sector] score 0.42  https://www.realites.com.tn/2018/07/mornaguia-la-societe-italienne-ansaldo-construit-une-4eme-station-de-production-delectricite/
- 2018-07-23 | Mort électrocuté suite à une panne de courant : les précisions de la STEG (realites.com.tn) [electricity_outage, electricity_sector] score 0.39  https://www.realites.com.tn/2018/07/mort-electrocute-suite-a-une-panne-de-courant-les-precisions-de-la-steg/
- 2018-07-16 | STEG: Une nouvelle centrale électrique entre en fonction (realites.com.tn) [electricity_sector] score 0.39  https://www.realites.com.tn/2018/07/steg-une-nouvelle-centrale-electrique-entre-en-fonction/
- 2018-06-29 | STEG: augmentation en vue des prix de l'électricité (realites.com.tn) [electricity_sector, prices_economy] score 0.33  https://www.realites.com.tn/2018/06/steg-augmentation-en-vue-des-prix-de-lelectricite/
- 2018-07-13 | STEG : l'électricité de nos voisins pour faire face à la surconsommation (realites.com.tn) [electricity_sector] score 0.30  https://www.realites.com.tn/2018/07/steg-lelectricite-de-nos-voisins-pour-faire-face-a-la-surconsommation/
- 2018-06-26 | Hausse en vue des tarifs d’électricité et du Gaz (realites.com.tn) [electricity_sector, fuel_gas_supply, law_energy] score 0.29  https://www.realites.com.tn/2018/06/hausse-en-vue-des-tarifs-delectricite-et-du-gaz/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2018-07-25 | De nouvelles mesures pour une Loi de Finances 2019 pro-croissance (leconomistemaghrebin.com) [law_money] score 0.55  https://www.leconomistemaghrebin.com/2018/07/25/loi-finances-2019-mesures/
- headline 2018-06-30 | Bénin: la Cour constitutionnelle valide une loi limitant le droit de grève - RFI (RFI) [regime_politics] score 0.37  https://news.google.com/rss/articles/CBMimAFBVV95cUxNbEhBYzc4eERkVlYtTlpLcnJuQTZsaWdBQy1LUi1nZEp0N0JVOHFGdmE2S0d1SW8tZDZYU3BqS29oYkpHYjFCeENSYjQ0ZDhObVFVSVBwZjF2WTN6MmFsMFRiWENpcWYwUktoaFNOQW81T0lGc0pVYWNEaTJXdE1nS1VyZmVSSUZqVUVXcU5sU0tCNUNoZkNvbg?oc=5
- headline 2018-03-26 | Approbation de l'augmentation du tarif des taxis individuels (realites.com.tn) [law_energy] score 0.27  https://www.realites.com.tn/2018/03/approbation-de-laugmentation-du-tarif-des-taxis-individuels/
- headline 2018-09-02 | La liquidation du ministère de l’énergie, des mines et des énergies renouvelables : un coup fatal pour la transition énergétique en Tunisie ? (realites.com.tn) [law_energy] score 0.22  https://www.realites.com.tn/2018/09/la-liquidation-du-ministere-de-lenergie-des-mines-et-des-energies-renouvelables-un-coup-fatal-pour-la-transition-energetique-en-tunisie/
- headline 2018-08-11 | Grève des cadres et agents de la présidence du gouvernement ! (realites.com.tn) [regime_politics] score 0.21  https://www.realites.com.tn/2018/08/greve-des-cadres-et-agents-de-la-presidence-du-gouvernement/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2018-09-30 | media_cloud | Production d’électricité: Photovoltaïque et valorisation des déchets comme solutions | Publisher: letemps.com.tn | http://www.letemps.com.tn/article/110408/production-d%E2%80%99%C3%A9lectricit%C3%A9-photovolta%C3%AFque-et-valorisation-des-d%C3%A9chets-comme-solutions
- 2018-07-14 | media_cloud | STEG: coupures d’électricité dans plusieurs régions dimanche | Publisher: realites.com.tn | https://www.realites.com.tn/2018/07/steg-coupures-delectricite-dans-plusieurs-regions-dimanche/
- 2018-07-19 | media_cloud | Mornaguia: La société italienne Ansaldo construit une 4ème station de production d'électricité | Publisher: realites.com.tn | https://www.realites.com.tn/2018/07/mornaguia-la-societe-italienne-ansaldo-construit-une-4eme-station-de-production-delectricite/
- 2018-07-23 | media_cloud | Mort électrocuté suite à une panne de courant : les précisions de la STEG | Publisher: realites.com.tn | https://www.realites.com.tn/2018/07/mort-electrocute-suite-a-une-panne-de-courant-les-precisions-de-la-steg/
- 2018-07-16 | media_cloud | STEG: Une nouvelle centrale électrique entre en fonction | Publisher: realites.com.tn | https://www.realites.com.tn/2018/07/steg-une-nouvelle-centrale-electrique-entre-en-fonction/
- 2018-06-29 | media_cloud | STEG: augmentation en vue des prix de l'électricité | Publisher: realites.com.tn | https://www.realites.com.tn/2018/06/steg-augmentation-en-vue-des-prix-de-lelectricite/
- 2018-07-13 | media_cloud | STEG : l'électricité de nos voisins pour faire face à la surconsommation | Publisher: realites.com.tn | https://www.realites.com.tn/2018/07/steg-lelectricite-de-nos-voisins-pour-faire-face-a-la-surconsommation/
- 2018-06-26 | media_cloud | Hausse en vue des tarifs d’électricité et du Gaz | Publisher: realites.com.tn | https://www.realites.com.tn/2018/06/hausse-en-vue-des-tarifs-delectricite-et-du-gaz/

#### PROD-2019-06: production, above expected

- Window: 2019-04 to 2019-08 (2 lead months + 3 anomalous month(s): 2019-06;2019-07;2019-08)
- **M2 severity: CONFIRMED** (max abs STL z = 4.0; months confirmed by M2: 2; M2 priority 1; up to 2 of 3 detectors agree)
- Evidence level: **UNEXPLAINED_BY_AVAILABLE_DRIVERS**

**Climate** temperature anomaly mean 0.5 °C (range -1.4 to 1.9), CDD 1072, HDD 63, hot days 22.

**Economy** Brent mean 65.9 USD (YoY -11 %); start-year GDP growth 1.6 %, inflation 6.7 %, unemployment 17.2 %.

European gas price 4.0 USD/MMBtu (YoY -46 %).

**Calendar** Ramadan covers 19% of the window's days and Eid holidays 5% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 512 events, 19 fatalities in the window; 102.4 events/month vs 79.7 in the prior 24 months. Main types: Protests (425), Riots (51), Battles (13). Main regions: Tunis (62), Gafsa (61), Kasserine (52).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2019-06-25 | Gaz et électricité : la STEG aurait augmenté ses tarifs (realites.com.tn) [electricity_sector, fuel_gas_supply, law_energy] score 0.51  https://www.realites.com.tn/2019/06/gaz-et-electricite-la-steg-aurait-augmente-ses-tarifs/
- 2019-05-10 | Une première depuis 1882 pour la production britannique d’électricité… - Connaissance des Énergies (Connaissance des Énergies) [electricity_sector] score 0.42  https://news.google.com/rss/articles/CBMitgFBVV95cUxNQ3RWXy1vU0J1UWc2U09EN2U3THVqTi1rVzFJd1MtT2lMdkhVMDRiRFNFa1lHTE10ZVJRRUFfNzV1UE5aOXM1TUR6QjhiT0xRQ1hBaDN0Z2NFVHRxcVFMVFJQMWxMa3ZMcEdmaFdvc01fVDYyenpBc2xzcFJ1eWstanFhcnFoMEl6RUZiZ3ZhMkVQc194ZE9QN3B1NkM4V3JzR094Mi1HR3pHWU84VkdfZDVWTmtvZw?oc=5
- 2019-05-14 | Bretagne : une production d’électricité d’origine renouvelable (EnR) en hausse de 12 % - Bretagne Économique (Bretagne Économique) [electricity_sector] score 0.42  https://news.google.com/rss/articles/CBMixAFBVV95cUxOVkZzUDhtUmhRUkZTZ2hrd3lRanpJOXRsd1Z2djR5eWZjSUoxTjVnOGkwQ0xGNG9PVVpiWUNvNzZmQUhnVGpad2J5TE5jZWpyU21OcVoyWmhZMngzektHem50ZFl6ZGxheU1Ramtwd3BtZGNDZFNjWnhLNDE3T3hMY2FwWVdPdzZuUmpWc0s5YV94SmZpU2xKeldSZWlRS05vNWdES2NPbjRsM3FMZWtuZUJqbW9vdnptM1NoVnFEeHdPUGpJ?oc=5
- 2019-05-09 | Universités : lancement d'une prime à la "production scientifique" (realites.com.tn) [untagged] score 0.39  https://www.realites.com.tn/2019/05/universites-lancement-dune-prime-a-la-production-scientifique/
- 2019-06-25 | La STEG revoit à la hausse les tarifs de l’électricité et du gaz de 12 à 15 % (gnet.tn) [electricity_sector, fuel_gas_supply, law_energy] score 0.35  https://news.gnet.tn/la-steg-revoit-a-la-hausse-les-tarifs-de-lelectricite-et-du-gaz-de-12-a-15/
- 2019-04-17 | Production, collecte et industrialisation du lait (lexpertjournal.net) [untagged] score 0.35  http://lexpertjournal.net/fr/2019/04/17/production-collecte-et-industrialisation-du-lait-les-professionnels-du-secteur-temperent-leur-colere-et-attendent-les-bonnes-decisions/
- 2019-05-02 | Gafsa-Phosphate Amélioration relative de la production (lexpertjournal.net) [untagged] score 0.33  http://lexpertjournal.net/fr/2019/05/02/gafsa-phosphate-amelioration-relative-de-la-production/
- 2019-07-14 | New York : panne d'électricité géante, Times Square plongé dans le noir - Actu.fr (Actu.fr) [electricity_outage, electricity_sector] score 0.33  https://news.google.com/rss/articles/CBMiogFBVV95cUxQVS1ORUdWR0MxZ2pIdWJodU9MNWVFejlpdC1ERW85OTdxc2F6NkJ0bzJuZDRndDhzUU5UUFlaTWlSZUhDVzRIbmc0cFllYUY1LV9ackF1TWRnOTFQUWNzcTBMZXBNSU5EYUduRzlxYzZXcERzcWs5ZmZMSE5vZU95SGVKZE9KWXdDc3RSeWhhX0VEN0NXN3p6VndUWWxhNnFGcVE?oc=5

**Policy, law and regime**
- 2019-07-25 [regime] President Essebsi dies (reference list, UNVERIFIED)
- headline 2019-05-31 | ​Hausse du tarif réglementé : comment est calculé le prix de l’électricité ? - lanouvellerepublique.fr (lanouvellerepublique.fr) [law_energy] score 0.33  https://news.google.com/rss/articles/CBMikwFBVV95cUxPR3NkdmRHUHl6MU9FMW9HMEYwTlRZZ1FxeTNpSVhfbDhQYXpaQnBTM09sVTA2Yjd4RHhOcHNUdG9BWi12MlMyUE96MGFDaFBSRkhFazdIWV9OczUzenhnTjhvRk1XSXd5X2d6UnBhTzJzZnBJTjlXRnFYZGNYN20wZ1JyWjJ3UjBYNU03UldVNU8tdmc?oc=5
- headline 2019-07-31 | Évolution des tarifs réglementés de vente d’électricité et de gaz naturel au 1er août 2019 - énergie-info (énergie-info) [law_energy] score 0.29  https://news.google.com/rss/articles/CBMiugFBVV95cUxPSVRBRnpfYURub1l6Ty15Tl9VcW12WXV4RHRZWlVNZll3cjlrTzVzVlRORHVQYlNiUGFCLVozS0dQdXVQYUNHWEgzNDdrV1NOUVhPOE41dzZJMTI4MjJOTDhjZVNJbHd2ZGJRbGhIUHhRVlJETEpocHp4WjU1elJOc0JCQ2cwNGxkVjltYzdDaDBZT3Z5ZXFHVTV2ODY0NFF5cVMwdnV1Q2YtNGJ4QVJ3a1UtTXNnajFST1E?oc=5
- headline 2019-05-31 | Prix de l’électricité : non, le tarif en France n’est pas parmi les plus bas d’Europe - Ouest-France (Ouest-France) [law_energy] score 0.28  https://news.google.com/rss/articles/CBMi2wFBVV95cUxNbk9IR2pEaUxLenl6ZkJBNjVWWFJhUXUzOHpfQ0dOYTlFclF3YzRhLWVGakVIdVk5UkFYR1FDMTRHZFc1OXJNUkh0NU5CNGZVT3FTZFE1aFVscF9xeVRYTFlKVnpuNm11NWxPMFYzTXE5MmpMcjNkMTFlUktSakROX2NPTExSNExIaXhwT3NLbURvQXE5TjBldzh6R2FFelo3R2JzOW5MSE9hVlBqSGVWNEFmNG9iWF9TZHBiclI3dnc4Z05kcmJ4eVY3RmVSWlBNUDNkVkcyWW1hZnM?oc=5
- headline 2019-04-10 | Douaniers : plus d’un mois de grève et sans réponse du gouvernement - Force Ouvrière (Force Ouvrière) [regime_politics] score 0.19  https://news.google.com/rss/articles/CBMiigFBVV95cUxNQ1VraTRoOEdNMFF5Q05YOFlfQ2QyTzR3WmlfdEwyQnFKMFIwZkpjcGlLQ0FQTlZCNEZ4bWJWUy1MTGZKMlZVbjRHdE02cElJakRtbzdtQmptOUNpd0FzX0c3ZVRKV2xnaGRFLWhnVmMxVW9Qa1BVMktBZ2d4OWJ5ZWNmZEtzWEpoYVE?oc=5
- headline 2019-05-31 | Tarifs de l’électricité : de quels avantages bénéficient vraiment les salariés d’EDF ? - Le Parisien (Le Parisien) [law_energy] score 0.19  https://news.google.com/rss/articles/CBMiswFBVV95cUxNSDlSYnRCdGV1YVR4S0hhem1YdFdra19FSkxiT2hKNVdnaG8td1NOVHZYSExReU5fdVUxd2N1eldBa3NOTDA0NlBaSVZnT0l0TS1HUWlTMHlfM1A3Y3BqZVo0QlJZMGN5U21oNlY4Z0VEUnNaU3pJMXhHQVhpSzFEamtPQlZoakVjd2FFRzBFcG1Fd0JsR0I5QVRabENOWmpEcXdBXy1uTWdSVzZPUER0WEp1VQ?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2019-06-25 | media_cloud | Gaz et électricité : la STEG aurait augmenté ses tarifs | Publisher: realites.com.tn | https://www.realites.com.tn/2019/06/gaz-et-electricite-la-steg-aurait-augmente-ses-tarifs/
- 2019-05-10 | google_news_rss | Une première depuis 1882 pour la production britannique d’électricité… - Connaissance des Énergies | Publisher: Connaissance des Énergies | https://news.google.com/rss/articles/CBMitgFBVV95cUxNQ3RWXy1vU0J1UWc2U09EN2U3THVqTi1rVzFJd1MtT2lMdkhVMDRiRFNFa1lHTE10ZVJRRUFfNzV1UE5aOXM1TUR6QjhiT0xRQ1hBaDN0Z2NFVHRxcVFMVFJQMWxMa3ZMcEdmaFdvc01fVDYyenpBc2xzcFJ1eWstanFhcnFoMEl6RUZiZ3ZhMkVQc194ZE9QN3B1NkM4V3JzR094Mi1HR3pHWU84VkdfZDVWTmtvZw?oc=5
- 2019-05-14 | google_news_rss | Bretagne : une production d’électricité d’origine renouvelable (EnR) en hausse de 12 % - Bretagne Économique | Publisher: Bretagne Économique | https://news.google.com/rss/articles/CBMixAFBVV95cUxOVkZzUDhtUmhRUkZTZ2hrd3lRanpJOXRsd1Z2djR5eWZjSUoxTjVnOGkwQ0xGNG9PVVpiWUNvNzZmQUhnVGpad2J5TE5jZWpyU21OcVoyWmhZMngzektHem50ZFl6ZGxheU1Ramtwd3BtZGNDZFNjWnhLNDE3T3hMY2FwWVdPdzZuUmpWc0s5YV94SmZpU2xKeldSZWlRS05vNWdES2NPbjRsM3FMZWtuZUJqbW9vdnptM1NoVnFEeHdPUGpJ?oc=5
- 2019-05-09 | media_cloud | Universités : lancement d'une prime à la "production scientifique" | Publisher: realites.com.tn | https://www.realites.com.tn/2019/05/universites-lancement-dune-prime-a-la-production-scientifique/
- 2019-06-25 | media_cloud | La STEG revoit à la hausse les tarifs de l’électricité et du gaz de 12 à 15 % | Publisher: gnet.tn | https://news.gnet.tn/la-steg-revoit-a-la-hausse-les-tarifs-de-lelectricite-et-du-gaz-de-12-a-15/
- 2019-04-17 | media_cloud | Production, collecte et industrialisation du lait | Publisher: lexpertjournal.net | http://lexpertjournal.net/fr/2019/04/17/production-collecte-et-industrialisation-du-lait-les-professionnels-du-secteur-temperent-leur-colere-et-attendent-les-bonnes-decisions/
- 2019-05-02 | media_cloud | Gafsa-Phosphate Amélioration relative de la production | Publisher: lexpertjournal.net | http://lexpertjournal.net/fr/2019/05/02/gafsa-phosphate-amelioration-relative-de-la-production/
- 2019-07-14 | google_news_rss | New York : panne d'électricité géante, Times Square plongé dans le noir - Actu.fr | Publisher: Actu.fr | https://news.google.com/rss/articles/CBMiogFBVV95cUxQVS1ORUdWR0MxZ2pIdWJodU9MNWVFejlpdC1ERW85OTdxc2F6NkJ0bzJuZDRndDhzUU5UUFlaTWlSZUhDVzRIbmc0cFllYUY1LV9ackF1TWRnOTFQUWNzcTBMZXBNSU5EYUduRzlxYzZXcERzcWs5ZmZMSE5vZU95SGVKZE9KWXdDc3RSeWhhX0VEN0NXN3p6VndUWWxhNnFGcVE?oc=5

#### PROD-2020-04: production, below expected

- Window: 2020-02 to 2020-04 (2 lead months + 1 anomalous month(s): 2020-04)
- **M2 severity: CONFIRMED** (max abs STL z = 6.1; months confirmed by M2: 1; M2 priority 1; up to 3 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_OIL_PRICE;PERIOD_CONFOUNDED_GAS_PRICE**

**Climate** temperature anomaly mean 0.9 °C (range 0.1 to 2.0), CDD 40, HDD 261, hot days 0.

**Economy** Brent mean 35.3 USD (YoY -46 %); start-year GDP growth -9.0 %, inflation 5.6 %, unemployment 17.7 %.

European gas price 2.6 USD/MMBtu (YoY -52 %).

**Calendar** Ramadan covers 8% of the window's days and Eid holidays 0% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 248 events, 7 fatalities in the window; 82.7 events/month vs 87.5 in the prior 24 months. Main types: Protests (197), Riots (32), Explosions/Remote violence (7). Main regions: Tunis (28), Gafsa (26), Kasserine (23).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2020-02-28 | Le point sur la production américaine d'électricité en 2019 - Connaissance des Énergies (Connaissance des Énergies) [electricity_sector] score 0.42  https://news.google.com/rss/articles/CBMiqAFBVV95cUxQNTJCNHhCdTNzREJrVFpyNjhpV0phY3VnUUYtNno3cmRiLTBXQTVZb19qRHNHSmVGc1JqN3BxLURFaWlHZWxvVjlDYk54TnZ2Z25iUE91Y1VTT0JVNGlmVnpzQ29rTVZHTjlhdnY1RmRab25icGZJbkx4bmEwUjFaOWJGRHZGMEExbmRBTzlUUG12ak5MRlBMM1kzRk5CN3d4YXdsV2xUeTI?oc=5
- 2020-03-09 | CO2 : la production d'électricité a réduit ses émissions de 2 % l'an dernier - Les Echos (Les Echos) [electricity_sector] score 0.39  https://news.google.com/rss/articles/CBMi2wFBVV95cUxQQ1VHWTFFclFMRXRUdXltNWNOZ01kdnlQVTIyVTYzVGZ1RHQ1dS1NYmxPaU9abmtudnZva1hlZUxTaXRVbHltQ25STUt4ZXBfWFhGS05WM0IzR3FfdUYyTVU4RVI1WHY0NjR6YlkydTNTazlOcmJ3RnEzek5WWUo4N1RPWHM4LVNxaUhGNko2bUVjZUc2SktlZkVUZTFZQXBaLUZ0d25Cc3A0REZiWjBxbE9zbUZJRTY4UWo1amdZbHRwaTRkMU5RZ3VQNFU4amVQWTFkaTE0R20xOWs?oc=5
- 2020-02-10 | Le champ Nawara entre production ou test d'installation ! (leconomistemaghrebin.com) [untagged] score 0.39  https://www.leconomistemaghrebin.com/2020/02/10/champ-nawara-entre-production-ou-test-installation/
- 2020-03-17 | Le paiement des factures d'électricité est disponible en ligne (STEG) (leconomistemaghrebin.com) [electricity_sector] score 0.38  https://www.leconomistemaghrebin.com/2020/03/17/paiement-factures-electricite-disponible-ligne-steg/
- 2020-03-30 | démarrage du pompage du gaz vers la STEG (leconomistemaghrebin.com) [electricity_sector, fuel_gas_supply] score 0.37  https://www.leconomistemaghrebin.com/2020/03/30/champ-nawara-demararge-pompage-gaz-vers-steg/
- 2020-04-03 | Optimiser la combustion de la biomasse pour la production de chaleur et d’électricité - CORDIS (CORDIS) [electricity_sector, heat_cold] score 0.37  https://news.google.com/rss/articles/CBMiqAFBVV95cUxOVFM2TXVZSlN1NkV6RDNzRE1KNFZwMFJQLXFrdTUwcGl6WUtjWjRmd0UyREV6UmZ5Z3lUaldpbE9xR1p6ZElSeGNWbkY1b0M2X3J0NG9iWmhtYUxTem1kUE1GVmoyckRnZGlTZkU5YVM4VTlyMWdXR2VyeHo4UnppRnFHQ3JnZkdnM1pRNC14N3VlSFNwclFnY2JhVmFqSnlkYkZNSzI3dUg?oc=5
- 2020-03-16 | Coronavirus-STEG: Le paiement des factures d'électricité est disponible en ligne (lapresse.tn) [electricity_sector] score 0.37  https://lapresse.tn/53203/covid-19-le-paiement-des-factures-delectricite-est-disponible-en-ligne-steg/
- 2020-04-23 | En pleine crise, l'exécutif entérine sa volonté de réduire le nucléaire dans la production d'électricité - BFM (BFM) [electricity_sector, prices_economy] score 0.36  https://news.google.com/rss/articles/CBMihgJBVV95cUxNbTRndzZUd1lVcWtuamQ1aXE3MGNVT3lCVWJuOHJBWndRUnRlYk9fbm9ZREVFOGpFd0pMTWdpYU9iWHNkal9aLXRCY1RNZlNnbkJyWDJGaUsyZlBVR3QzS003dVlFeHhQRzdKY1B5X29UTkhwcnlTSG5NM1RzbTdlb2JCUjNHa294dHFMMk1WRnhDaS1vblAzM3JpQldoUmZZQnlqN1VHZ3dOdjdfRjkwc182NzViWXFsbWpNLWUyd2JzZGRlOTlyWTNYbFpxTTlEak1rbXdSdGNKWWxoTDlNOEdkYkt2NkVMWENaa1QtTkVQRkJOZWEwYXhNb215YUQ3Y05HM0Jn?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2020-05-28 | Tarif Bleu EDF : le Tarif Réglementé de l’électricité en France - Choisir.com (Choisir.com) [law_energy] score 0.40  https://news.google.com/rss/articles/CBMirAFBVV95cUxOTnhnUGNGdFVpZzllWGVIYWNTa0d4dGN5ejhYLU9lV0U4SzlJZGF4MkhDMTRzazdRWGpESlZtdzVQZnR4Y09ndXc0RHlVdkN3TmJNSW91YWZIbHhUM1M4VWg3ZTFiNHNtZVowaFY5bFZ3VkM2RV90M1laR1ZDc0VQbWNHRlNMTVQ4VDlQN1ZoTUN5dlFuaFVEOVAwVnlRakNlVFdiRVp3M2JSdUI2?oc=5
- headline 2020-05-11 | TPN : tout savoir sur le Tarif de première nécessité de l’électricité - Choisir.com (Choisir.com) [law_energy] score 0.36  https://news.google.com/rss/articles/CBMinwFBVV95cUxNb29YRnk1MEpRMEU0VU1NUUoyYkRVN0s4bzdFWlN4RnJUSUpaUWRWYUdTTGNPaVBuQXlwMmphV0FaU19mdy0tSUVYYzgtQzNiYlBJeGVVTkwyMGtQVXFTVDc1MTlsaXhwT2tnV0ExMmI2ZWFmUHpTODJrbVd0cjY1dmx1V2ZtaDlxOFd2Mlp4elRQSEZ2Vm5zU0hLMFRRZkU?oc=5
- headline 2019-12-23 | Vers la fin du tarif réglementé de l’électricité pour particuliers ? - Choisir.com (Choisir.com) [law_energy] score 0.34  https://news.google.com/rss/articles/CBMiswFBVV95cUxNa0ZDSXJnSkF0eFlQQWxWLXVXOUtuMDFVb2hzcXppZE1ONTRCcTBYUVktTkZlenBjc1B6QWtCTmk5alg1ZVM3VG9heFRRWndLZWdzR1Ryb0lqT2lsTWtRUWpUcmJ3UzRSXzdHcnBwWV9CRFo3eUlhS3gzeUE0c2xjWmhYY3k5RUFZZ0R2YVlBYmU2Z1h5bzNTcHdPU3BRSXV4bkhfUWp2VnI2NF9URTlFLXR6UQ?oc=5
- headline 2020-05-07 | Une négociation entre EDF et Total sur l'électricité nucléaire au tarif Arenh est-elle encore possible ? - L'Usine Nouvelle (L'Usine Nouvelle) [law_energy] score 0.23  https://news.google.com/rss/articles/CBMi4gFBVV95cUxNc2JkYV82MFZYX2pEWFFBSjJQdHdIaWxuYldXOURGdXdrcUo4U016UVQ3N0VfMlpIZnFidzBlYXlXMXJtZEpULUQ2Y3ZGeVRrbkVYc1lSeE9IbHdBSU1EOFdsWGlfWUhaYXEwMEVxWmlNMmMzX3FwbDlsamVkS09HZUFoZjVSUFB4eDdJTUxZY19BckNPWFd1SWI5b3I3aW5MUTdLYlpvbGxOVlI1ZXU5ZHRNV2NyYjZNSzZjVTZvX01OYUQ3RE5BaTZTMVl3TjVLT0ZvSGJ2WUt3Y1JBRGtodWpn?oc=5
- headline 2020-05-20 | Les tarifs de l’électricité vont augmenter, mais le pire est évité - Le Journal de Saint-Barth (Le Journal de Saint-Barth) [law_energy] score 0.20  https://news.google.com/rss/articles/CBMi2gFBVV95cUxPTmx6U1BTYUxOZmVmVU9MR2RWWW1uWFRYZERFOFltemFvNnp3ZkVRSXN2amgtTEgwZG55di1feEZXTWVDQWlUWmF6MWNiU1MxMDM5VEVHWTVzTWJodTBrMFBSb2lSeWVnZUN3Sktra2JtdUZadnY2T3ZyVjExRm5qS010czgxaTRrYW9qcnpxR2F6YXV1d2swUGJNRkxQS1BsYUZwRDFiblNCQUFVUGQtS3hOM01lNi1JZWtLVlg1ZWF4QUwwdjlBYW5vbDh3ZVpjcU1IeXFwSTN0QQ?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality. Caveats: COVID restrictions overlap this window.


**Retrieved source records**

- 2020-02-28 | google_news_rss | Le point sur la production américaine d'électricité en 2019 - Connaissance des Énergies | Publisher: Connaissance des Énergies | https://news.google.com/rss/articles/CBMiqAFBVV95cUxQNTJCNHhCdTNzREJrVFpyNjhpV0phY3VnUUYtNno3cmRiLTBXQTVZb19qRHNHSmVGc1JqN3BxLURFaWlHZWxvVjlDYk54TnZ2Z25iUE91Y1VTT0JVNGlmVnpzQ29rTVZHTjlhdnY1RmRab25icGZJbkx4bmEwUjFaOWJGRHZGMEExbmRBTzlUUG12ak5MRlBMM1kzRk5CN3d4YXdsV2xUeTI?oc=5
- 2020-03-09 | google_news_rss | CO2 : la production d'électricité a réduit ses émissions de 2 % l'an dernier - Les Echos | Publisher: Les Echos | https://news.google.com/rss/articles/CBMi2wFBVV95cUxQQ1VHWTFFclFMRXRUdXltNWNOZ01kdnlQVTIyVTYzVGZ1RHQ1dS1NYmxPaU9abmtudnZva1hlZUxTaXRVbHltQ25STUt4ZXBfWFhGS05WM0IzR3FfdUYyTVU4RVI1WHY0NjR6YlkydTNTazlOcmJ3RnEzek5WWUo4N1RPWHM4LVNxaUhGNko2bUVjZUc2SktlZkVUZTFZQXBaLUZ0d25Cc3A0REZiWjBxbE9zbUZJRTY4UWo1amdZbHRwaTRkMU5RZ3VQNFU4amVQWTFkaTE0R20xOWs?oc=5
- 2020-02-10 | media_cloud | Le champ Nawara entre production ou test d'installation ! | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/02/10/champ-nawara-entre-production-ou-test-installation/
- 2020-03-17 | media_cloud | Le paiement des factures d'électricité est disponible en ligne (STEG) | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/03/17/paiement-factures-electricite-disponible-ligne-steg/
- 2020-03-30 | media_cloud | démarrage du pompage du gaz vers la STEG | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/03/30/champ-nawara-demararge-pompage-gaz-vers-steg/
- 2020-04-03 | google_news_rss | Optimiser la combustion de la biomasse pour la production de chaleur et d’électricité - CORDIS | Publisher: CORDIS | https://news.google.com/rss/articles/CBMiqAFBVV95cUxOVFM2TXVZSlN1NkV6RDNzRE1KNFZwMFJQLXFrdTUwcGl6WUtjWjRmd0UyREV6UmZ5Z3lUaldpbE9xR1p6ZElSeGNWbkY1b0M2X3J0NG9iWmhtYUxTem1kUE1GVmoyckRnZGlTZkU5YVM4VTlyMWdXR2VyeHo4UnppRnFHQ3JnZkdnM1pRNC14N3VlSFNwclFnY2JhVmFqSnlkYkZNSzI3dUg?oc=5
- 2020-03-16 | media_cloud | Coronavirus-STEG: Le paiement des factures d'électricité est disponible en ligne | Publisher: lapresse.tn | https://lapresse.tn/53203/covid-19-le-paiement-des-factures-delectricite-est-disponible-en-ligne-steg/
- 2020-04-23 | google_news_rss | En pleine crise, l'exécutif entérine sa volonté de réduire le nucléaire dans la production d'électricité - BFM | Publisher: BFM | https://news.google.com/rss/articles/CBMihgJBVV95cUxNbTRndzZUd1lVcWtuamQ1aXE3MGNVT3lCVWJuOHJBWndRUnRlYk9fbm9ZREVFOGpFd0pMTWdpYU9iWHNkal9aLXRCY1RNZlNnbkJyWDJGaUsyZlBVR3QzS003dVlFeHhQRzdKY1B5X29UTkhwcnlTSG5NM1RzbTdlb2JCUjNHa294dHFMMk1WRnhDaS1vblAzM3JpQldoUmZZQnlqN1VHZ3dOdjdfRjkwc182NzViWXFsbWpNLWUyd2JzZGRlOTlyWTNYbFpxTTlEak1rbXdSdGNKWWxoTDlNOEdkYkt2NkVMWENaa1QtTkVQRkJOZWEwYXhNb215YUQ3Y05HM0Jn?oc=5

#### PROD-2020-08: production, mixed

- Window: 2020-06 to 2020-09 (2 lead months + 2 anomalous month(s): 2020-08;2020-09)
- **M2 severity: CONFIRMED** (max abs STL z = 3.1; months confirmed by M2: 1; M2 priority 1; up to 2 of 3 detectors agree)
- Evidence level: **CONFOUNDED_COVID**

**Climate** temperature anomaly mean 0.2 °C (range -0.5 to 1.1), CDD 1109, HDD 0, hot days 15.

**Economy** Brent mean 42.3 USD (YoY -32 %); start-year GDP growth -9.0 %, inflation 5.6 %, unemployment 17.7 %.

European gas price 2.6 USD/MMBtu (YoY -32 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 3% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 608 events, 4 fatalities in the window; 152.0 events/month vs 103.1 in the prior 24 months. Main types: Protests (538), Riots (66), Violence against civilians (3). Main regions: Tunis (75), Gafsa (65), Kairouan (53).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2020-09-30 | Gabès : Panne technique à la station d’électricité (STEG) de Ghannouch (realites.com.tn) [electricity_outage, electricity_sector] score 0.59  https://www.realites.com.tn/2020/09/gabes-panne-technique-a-la-station-delectricite-steg-de-ghannouch/
- 2020-09-21 | Perspectives de production d'électricité (lapresse.tn) [electricity_sector] score 0.57  https://lapresse.tn/73967/perspectives-de-production-delectricite-integration-des-technologies-des-energies-renouvelables/
- 2020-09-01 | Polémique autour de l’approvisionnement de la STEG en gaz naturel (lapresse.tn) [electricity_sector, fuel_gas_supply] score 0.49  https://lapresse.tn/72257/polemique-autour-de-lapprovisionnement-de-la-steg-en-gaz-naturel-plus-de-bruit-que-de-mal/
- 2020-09-22 | La STEG annonce la reprise en fin d’après-midi, de l'approvisionnement en gaz à Oued Ellil (realites.com.tn) [electricity_sector, fuel_gas_supply] score 0.47  https://www.realites.com.tn/2020/09/la-steg-annonce-la-reprise-en-fin-dapres-midi-de-lapprovisionnement-en-gaz-a-oued-ellil/
- 2020-06-15 | Gaz algérien/Tunisie: réduction de 10% sur l'ancien prix d'achat (leconomistemaghrebin.com) [fuel_gas_supply, prices_economy] score 0.42  https://www.leconomistemaghrebin.com/2020/06/15/gaz-algerien-tunisie-reduction-10-ancien-prix-achat/
- 2020-09-29 | ARCHIVÉ – La production d’électricité au charbon - Un aperçu - Dossier énergie - Régie de l'énergie du Canada (Régie de l'énergie du Canada) [electricity_sector] score 0.40  https://news.google.com/rss/articles/CBMingJBVV95cUxPMHBITVl6aFZpTFpaR3BsNzk1bld6LTBoUU1oQ1U4VTM3N09GUVdYSEZ6UE1SZ05aaW42aGltRmpwU3dXWVZKMkwzOGwxZkxsd0x6V3RJS3hqa0JLX1JNWjhNTGtLWkpEOHJTU2hGUmdKUmtuZ3ZVVDhQRDZYTXl0ZUlpZ1lHNEs5WVZCTk5DN2xKcWdNWUJ3V2phOHNJTUFwX3puM3JoZ1FOSHZ4MGx2d1hVYXV3VWQ0MUthTG5UMEN0ZTBWSzRTeS1kUHRva2hYWlRsWm9xbS0tNGZNSnNySjJkNnpqT0ZQUy0xZTRONTZLVnQ3eEp0Z3hQczFqTnlJLTN6ZG5SaWc0MzNkZTM4a21RMjNWRk5SM3k0VUZn?oc=5
- 2020-07-10 | STEG : La réalisation, bientôt, d'une centrale photovoltaïque flottante, aux Berges du Lac de Tunis (lapresse.tn) [electricity_sector] score 0.39  https://lapresse.tn/67710/steg-la-realisation-bientot-dune-centrale-photovoltaique-flottante-aux-berges-du-lac-de-tunis/
- 2020-10-12 | Panne d'électricité à Villeneuve d'Ascq : le campus universitaire Pont-de-Bois évacué - ici.fr (ici.fr) [electricity_outage, electricity_sector] score 0.39  https://news.google.com/rss/articles/CBMixgFBVV95cUxOOVh5N2MtNlU5Z1dwOGJ4SDB2M3RUb1J2dy1MeV9UckFpemJBcTZnY1hReGVfb1J6Zk10cVk4ajlNaklxeTB3d3dyMUFCY2pNdjFLa0FOSEdzWkRjTlhRSUt3bEpkTVctWWFiS0lJeF9JNjl2S3g5TDBlNm1QUU5sbDMwM1BCN0wwQ3VzT0VPem52clY5OFFiZXVBZzFJU2pwTmpFXzNYTnpfTGdoaFl0aF9BR2o1RV9mekxCbzhmaDVXOTFTVWc?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2020-10-19 | Projet d'amendement du décret-loi 116 : Le coup de pouce de Mechichi à «l'alliance du mal» (kapitalis.com) [law_energy] score 0.54  http://kapitalis.com/tunisie/2020/10/19/projet-damendement-du-decret-loi-116-le-coup-de-pouce-de-mechichi-a-lalliance-du-mal/
- headline 2020-10-19 | Projet d'amendement du décret-loi 116 : Le coup de pouce de Mechihci à «l'alliance du mal» (kapitalis.com) [law_energy] score 0.50  http://kapitalis.com/tunisie/2020/10/19/projet-damendement-du-decret-loi-116-le-coup-de-pouce-de-mechihci-a-lalliance-du-mal/
- headline 2020-10-20 | Tunisie : Le SNJT rejette l’amendement du décret-loi 116 et n’exclut pas une grève générale (gnet.tn) [law_energy] score 0.49  https://news.gnet.tn/tunisie-le-snjt-rejette-lamendement-du-decret-loi-116-et-nexclut-pas-une-greve-generale/
- headline 2020-08-20 | Le nouveau Casting du gouvernement serait-il la clé de voûte pour sortir de la crise politique en Tunisie? Voix libre ou libre voie? (leaders.com.tn) [regime_politics] score 0.47  http://www.leaders.com.tn/article/30449-le-nouveau-casting-du-gouvernement-serait-il-la-cle-de-voute-pour-sortir-de-la-crise-politique-en-tunisie-voix-libre-ou-libre-voie
- headline 2020-05-28 | Tarif Bleu EDF : le Tarif Réglementé de l’électricité en France - Choisir.com (Choisir.com) [law_energy] score 0.40  https://news.google.com/rss/articles/CBMirAFBVV95cUxOTnhnUGNGdFVpZzllWGVIYWNTa0d4dGN5ejhYLU9lV0U4SzlJZGF4MkhDMTRzazdRWGpESlZtdzVQZnR4Y09ndXc0RHlVdkN3TmJNSW91YWZIbHhUM1M4VWg3ZTFiNHNtZVowaFY5bFZ3VkM2RV90M1laR1ZDc0VQbWNHRlNMTVQ4VDlQN1ZoTUN5dlFuaFVEOVAwVnlRakNlVFdiRVp3M2JSdUI2?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality. Caveats: COVID restrictions overlap this window.


**Retrieved source records**

- 2020-09-30 | media_cloud | Gabès : Panne technique à la station d’électricité (STEG) de Ghannouch | Publisher: realites.com.tn | https://www.realites.com.tn/2020/09/gabes-panne-technique-a-la-station-delectricite-steg-de-ghannouch/
- 2020-09-21 | media_cloud | Perspectives de production d'électricité | Publisher: lapresse.tn | https://lapresse.tn/73967/perspectives-de-production-delectricite-integration-des-technologies-des-energies-renouvelables/
- 2020-09-01 | media_cloud | Polémique autour de l’approvisionnement de la STEG en gaz naturel | Publisher: lapresse.tn | https://lapresse.tn/72257/polemique-autour-de-lapprovisionnement-de-la-steg-en-gaz-naturel-plus-de-bruit-que-de-mal/
- 2020-09-22 | media_cloud | La STEG annonce la reprise en fin d’après-midi, de l'approvisionnement en gaz à Oued Ellil | Publisher: realites.com.tn | https://www.realites.com.tn/2020/09/la-steg-annonce-la-reprise-en-fin-dapres-midi-de-lapprovisionnement-en-gaz-a-oued-ellil/
- 2020-06-15 | media_cloud | Gaz algérien/Tunisie: réduction de 10% sur l'ancien prix d'achat | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/06/15/gaz-algerien-tunisie-reduction-10-ancien-prix-achat/
- 2020-09-29 | google_news_rss | ARCHIVÉ – La production d’électricité au charbon - Un aperçu - Dossier énergie - Régie de l'énergie du Canada | Publisher: Régie de l'énergie du Canada | https://news.google.com/rss/articles/CBMingJBVV95cUxPMHBITVl6aFZpTFpaR3BsNzk1bld6LTBoUU1oQ1U4VTM3N09GUVdYSEZ6UE1SZ05aaW42aGltRmpwU3dXWVZKMkwzOGwxZkxsd0x6V3RJS3hqa0JLX1JNWjhNTGtLWkpEOHJTU2hGUmdKUmtuZ3ZVVDhQRDZYTXl0ZUlpZ1lHNEs5WVZCTk5DN2xKcWdNWUJ3V2phOHNJTUFwX3puM3JoZ1FOSHZ4MGx2d1hVYXV3VWQ0MUthTG5UMEN0ZTBWSzRTeS1kUHRva2hYWlRsWm9xbS0tNGZNSnNySjJkNnpqT0ZQUy0xZTRONTZLVnQ3eEp0Z3hQczFqTnlJLTN6ZG5SaWc0MzNkZTM4a21RMjNWRk5SM3k0VUZn?oc=5
- 2020-07-10 | media_cloud | STEG : La réalisation, bientôt, d'une centrale photovoltaïque flottante, aux Berges du Lac de Tunis | Publisher: lapresse.tn | https://lapresse.tn/67710/steg-la-realisation-bientot-dune-centrale-photovoltaique-flottante-aux-berges-du-lac-de-tunis/
- 2020-10-12 | google_news_rss | Panne d'électricité à Villeneuve d'Ascq : le campus universitaire Pont-de-Bois évacué - ici.fr | Publisher: ici.fr | https://news.google.com/rss/articles/CBMixgFBVV95cUxOOVh5N2MtNlU5Z1dwOGJ4SDB2M3RUb1J2dy1MeV9UckFpemJBcTZnY1hReGVfb1J6Zk10cVk4ajlNaklxeTB3d3dyMUFCY2pNdjFLa0FOSEdzWkRjTlhRSUt3bEpkTVctWWFiS0lJeF9JNjl2S3g5TDBlNm1QUU5sbDMwM1BCN0wwQ3VzT0VPem52clY5OFFiZXVBZzFJU2pwTmpFXzNYTnpfTGdoaFl0aF9BR2o1RV9mekxCbzhmaDVXOTFTVWc?oc=5

#### PROD-2021-07: production, below expected

- Window: 2021-05 to 2021-07 (2 lead months + 1 anomalous month(s): 2021-07)
- **M2 severity: CONFIRMED** (max abs STL z = 4.2; months confirmed by M2: 1; M2 priority 1; up to 2 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_OIL_PRICE;PERIOD_CONFOUNDED_GAS_PRICE**

**Climate** temperature anomaly mean 1.5 °C (range 0.9 to 2.0), CDD 764, HDD 2, hot days 17.

**Economy** Brent mean 72.3 USD (YoY 96 %); start-year GDP growth 4.7 %, inflation 5.7 %, unemployment 16.6 %.

European gas price 10.6 USD/MMBtu (YoY 516 %).

**Calendar** Ramadan covers 13% of the window's days and Eid holidays 8% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 362 events, 7 fatalities in the window; 120.7 events/month vs 123.8 in the prior 24 months. Main types: Protests (275), Riots (81), Explosions/Remote violence (3). Main regions: Tunis (61), Gafsa (32), Kairouan (23).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2021-03-15 | Production électricité : mix énergétique, modes production, tout savoir - Choisir.com (Choisir.com) [electricity_sector] score 0.51  https://news.google.com/rss/articles/CBMitwFBVV95cUxNYThOZndRT1hPOWdTMVA3M3g2a01SWTE2alNRMzd1LTUweTlmMHpKT095RkJmSTg0S2ZxMkNYZHA0SUYtS3RhbjVtVUhmMnVUUmdKbDktV0dFVUU1OVE5TjFid0Fic0p6NGFWNVJkdUp3T0U2M0ZFd3V0dXgwNFJ6TU1NekNSSkFvVXdiUFpMTEdnWUpTV2pBUWNremJsSU5SalZwcWFzd2FCcFp0N0NjYndMSkNaX1k?oc=5
- 2021-04-08 | La sortie du charbon pour la production d’électricité en Allemagne - Connaissance des Énergies (Connaissance des Énergies) [electricity_sector] score 0.43  https://news.google.com/rss/articles/CBMisgFBVV95cUxNSFJVc0lFSWptdFU0LTdON2UtYV9mM3dqT1d6cnlFYTlWT19Ec3RHemJPYVhEZFBtRXZ0MjAtUzZjVTRJVEtNR0s2UExicm5MUlhxXzhUb2t5clpaRnZmVU53bi1TQWV4SVFLMGFTY2hNZEJudWpJS1dReFVycHdlMnBERkx4RHc1M1V3blpnTFgxV2w2d1Y1c0dxT2Ytd2JyeHpSZWxUZ3BoWUxpYl9wbXFn?oc=5
- 2021-03-02 | L’ONU plaide pour l’élimination progressive de la production d’électricité à partir du charbon - UN News (UN News) [electricity_sector] score 0.39  https://news.google.com/rss/articles/CBMiV0FVX3lxTFBzbGVzN29ZbmV5QkhCMDNTMUNHa2xUbmRXbUg0N0FhN2hoNTUxdTB1WkcwdmQ2cFdGd3pIS1RlZzJJUHJjNy1UbHdReWxVdC1sdWdicmpvTQ?oc=5
- 2021-08-11 | Tunisie : La Consommation d’électricité atteint son pic, la STEG recommande la rationalisation et une climatisation à 26° (gnet.tn) [electricity_sector] score 0.38  https://news.gnet.tn/tunisie-la-consommation-delectricite-atteint-son-pic-la-steg-recommande-la-rationalisation-et-une-climatisation-a-26/
- 2021-04-11 | Disparition d'Ady Steg - | Fondation Shoah (| Fondation Shoah) [electricity_sector] score 0.36  https://news.google.com/rss/articles/CBMibkFVX3lxTE1wOVVxaDhKbW9nQkRMTmw4RHg1Y2lQS0FIMFh4cFo2V1BDVld2QUtrVFN5MTNKNmQxcU9rVDA5VERSV1dQaWpLSmdWOThZQ0FpbG9odFRoUGJXc0cwMXpBTVRrc1VCVW1Td2JCVnBB?oc=5
- 2021-06-03 | Rapport d'information déposé par la commission des affaires européennes sur l’évolution du cadre juridique européen applicable à la production d’électricité (Mme Sabine Thillaye), n° 4218 - 15e législature - Assemblée nationale (Assemblée nationale) [electricity_sector] score 0.36  https://news.google.com/rss/articles/CBMie0FVX3lxTE1YRnJKTGdySUFQazBLeDR1aGVjd3E4dWNSNE9qb1oyZVNkVUtpNHo4Zi11UVVLMVhjM1RsbzlydWpZd2pydjU2U1piWVBTWXdSV3ZqSGJNUU5EM3Y1eG1VS1RfZEhNdG8xNm9wSGQ2c2ZHTDI2X2xLM3NSaw?oc=5
- 2021-06-08 | STEG - ITFC (leconomistemaghrebin.com) [electricity_sector] score 0.36  https://www.leconomistemaghrebin.com/2021/06/08/steg-itfc-adoption-projet-loi-relatif-convention-mourabaha/
- 2021-08-28 | Pour la première fois, la production mondiale d'électricité par le solaire ou l'éolien dépasse celle du nucléaire - NeozOne (NeozOne) [electricity_sector] score 0.35  https://news.google.com/rss/articles/CBMivgFBVV95cUxQUnk0bkJZUHctekVQcVBISUw2M3BjMGJoWVNod1VWY0dmQmozTWFrbzFBdnFuUzRTeW5BRjZVLTBPMW93R1Bndk5zSmFMaUZsdWxYdGYzTDBfU2xveFJ0Zy1pU2dNV29QUzViNkRWeGRRV1FUamxFWnRKb2o1TXdZT21kYXpCNWhnTm5pYjd2ZEYyMjZWQnAxUWxRNnk5eGFyc0laUURTOGRoR1MtNG80Y0syT3FiZjNydDVqRVd3?oc=5

**Policy, law and regime**
- 2021-07-25 [regime] President suspends parliament and dismisses government (reference list, UNVERIFIED)
- headline 2021-06-13 | Violence de Sidi Hassine : Jilani Hammami dénonce les agissements du gouvernement Mechichi (realites.com.tn) [regime_politics] score 0.29  https://www.realites.com.tn/2021/06/violence-de-sidi-hassine-jilani-hammami-denonce-les-agissements-du-gouvernement-mechichi/
- headline 2021-03-01 | Le gouvernement grec laisse mourir un prisonnier en grève de la faim - Rapports de Force (Rapports de Force) [regime_politics] score 0.26  https://news.google.com/rss/articles/CBMisAFBVV95cUxNU1M4WkV0ZG55Q2h2QUNlR0hkcThmRGFyTlpBWGU0WUl2VThjSGR4dG5SQmFnUEVQRzJWclo2Z3dEQUpmQ0pmOUJLUUM3TU1CODhZdDVKNEd6Wll5a0N0SHFvc2hOaWdVWkQ0UUNrWnZGQ3plcERLVS1mM213Z29kWlo0OXZOb1JqR3VrSmt2ZS1vWDBxUVJtX1hpQi1SNnFkcTNuR19kZnJic1Ftdnh4NQ?oc=5
- headline 2021-04-14 | Tunisie : Après "l’incursion de la police dans les locaux de la TAP, poursuite du sit-in et boycott des activités du gouvernement" (Syndicats) (gnet.tn) [regime_politics] score 0.25  https://news.gnet.tn/tunisie-apres-lincursion-de-la-police-dans-les-locaux-de-la-tap-poursuite-du-sit-in-et-boycott-des-activites-du-gouvernement-syndicats/
- headline 2021-07-10 | Photovoltaïque : Des acteurs de la filière "inquiets" après la baisse de la subvention accordée aux équipements PV (lapresse.tn) [law_money] score 0.25  https://lapresse.tn/102859/photovoltaique-des-acteurs-de-la-filiere-inquiets-apres-la-baisse-de-la-subvention-accordee-aux-equipements-pv/
- headline 2021-05-04 | Mechichi, aux abois, se tourne vers le FMI (tunisiefocus.com) [law_money] score 0.24  https://www.tunisiefocus.com/politique/mechichi-aux-abois-se-tourne-vers-le-fmi-252167/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2021-03-15 | google_news_rss | Production électricité : mix énergétique, modes production, tout savoir - Choisir.com | Publisher: Choisir.com | https://news.google.com/rss/articles/CBMitwFBVV95cUxNYThOZndRT1hPOWdTMVA3M3g2a01SWTE2alNRMzd1LTUweTlmMHpKT095RkJmSTg0S2ZxMkNYZHA0SUYtS3RhbjVtVUhmMnVUUmdKbDktV0dFVUU1OVE5TjFid0Fic0p6NGFWNVJkdUp3T0U2M0ZFd3V0dXgwNFJ6TU1NekNSSkFvVXdiUFpMTEdnWUpTV2pBUWNremJsSU5SalZwcWFzd2FCcFp0N0NjYndMSkNaX1k?oc=5
- 2021-04-08 | google_news_rss | La sortie du charbon pour la production d’électricité en Allemagne - Connaissance des Énergies | Publisher: Connaissance des Énergies | https://news.google.com/rss/articles/CBMisgFBVV95cUxNSFJVc0lFSWptdFU0LTdON2UtYV9mM3dqT1d6cnlFYTlWT19Ec3RHemJPYVhEZFBtRXZ0MjAtUzZjVTRJVEtNR0s2UExicm5MUlhxXzhUb2t5clpaRnZmVU53bi1TQWV4SVFLMGFTY2hNZEJudWpJS1dReFVycHdlMnBERkx4RHc1M1V3blpnTFgxV2w2d1Y1c0dxT2Ytd2JyeHpSZWxUZ3BoWUxpYl9wbXFn?oc=5
- 2021-03-02 | google_news_rss | L’ONU plaide pour l’élimination progressive de la production d’électricité à partir du charbon - UN News | Publisher: UN News | https://news.google.com/rss/articles/CBMiV0FVX3lxTFBzbGVzN29ZbmV5QkhCMDNTMUNHa2xUbmRXbUg0N0FhN2hoNTUxdTB1WkcwdmQ2cFdGd3pIS1RlZzJJUHJjNy1UbHdReWxVdC1sdWdicmpvTQ?oc=5
- 2021-08-11 | media_cloud | Tunisie : La Consommation d’électricité atteint son pic, la STEG recommande la rationalisation et une climatisation à 26° | Publisher: gnet.tn | https://news.gnet.tn/tunisie-la-consommation-delectricite-atteint-son-pic-la-steg-recommande-la-rationalisation-et-une-climatisation-a-26/
- 2021-04-11 | google_news_rss | Disparition d'Ady Steg - | Fondation Shoah | Publisher: | Fondation Shoah | https://news.google.com/rss/articles/CBMibkFVX3lxTE1wOVVxaDhKbW9nQkRMTmw4RHg1Y2lQS0FIMFh4cFo2V1BDVld2QUtrVFN5MTNKNmQxcU9rVDA5VERSV1dQaWpLSmdWOThZQ0FpbG9odFRoUGJXc0cwMXpBTVRrc1VCVW1Td2JCVnBB?oc=5
- 2021-06-03 | google_news_rss | Rapport d'information déposé par la commission des affaires européennes sur l’évolution du cadre juridique européen applicable à la production d’électricité (Mme Sabine Thillaye), n° 4218 - 15e législature - Assemblée nationale | Publisher: Assemblée nationale | https://news.google.com/rss/articles/CBMie0FVX3lxTE1YRnJKTGdySUFQazBLeDR1aGVjd3E4dWNSNE9qb1oyZVNkVUtpNHo4Zi11UVVLMVhjM1RsbzlydWpZd2pydjU2U1piWVBTWXdSV3ZqSGJNUU5EM3Y1eG1VS1RfZEhNdG8xNm9wSGQ2c2ZHTDI2X2xLM3NSaw?oc=5
- 2021-06-08 | media_cloud | STEG - ITFC | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2021/06/08/steg-itfc-adoption-projet-loi-relatif-convention-mourabaha/
- 2021-08-28 | google_news_rss | Pour la première fois, la production mondiale d'électricité par le solaire ou l'éolien dépasse celle du nucléaire - NeozOne | Publisher: NeozOne | https://news.google.com/rss/articles/CBMivgFBVV95cUxQUnk0bkJZUHctekVQcVBISUw2M3BjMGJoWVNod1VWY0dmQmozTWFrbzFBdnFuUzRTeW5BRjZVLTBPMW93R1Bndk5zSmFMaUZsdWxYdGYzTDBfU2xveFJ0Zy1pU2dNV29QUzViNkRWeGRRV1FUamxFWnRKb2o1TXdZT21kYXpCNWhnTm5pYjd2ZEYyMjZWQnAxUWxRNnk5eGFyc0laUURTOGRoR1MtNG80Y0syT3FiZjNydDVqRVd3?oc=5

#### PROD-2022-06: production, mixed

- Window: 2022-04 to 2022-07 (2 lead months + 2 anomalous month(s): 2022-06;2022-07)
- **M2 severity: CONFIRMED** (max abs STL z = 3.6; months confirmed by M2: 1; M2 priority 1; up to 3 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_OIL_PRICE;PERIOD_CONFOUNDED_GAS_PRICE**

**Climate** temperature anomaly mean 1.5 °C (range -0.3 to 3.4), CDD 839, HDD 47, hot days 18.

**Economy** Brent mean 113.1 USD (YoY 61 %); start-year GDP growth 2.8 %, inflation 8.3 %, unemployment 15.3 %.

European gas price 36.6 USD/MMBtu (YoY 278 %).

**Calendar** Ramadan covers 25% of the window's days and Eid holidays 6% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 246 events, 0 fatalities in the window; 61.5 events/month vs 130.0 in the prior 24 months. Main types: Protests (227), Riots (19). Main regions: Tunis (61), Gafsa (28), Kairouan (21).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2022-05-19 | La Tunisie menacée de rupture d'approvisionnement en gaz algérien (Précisions de la ministre) (gnet.tn) [fuel_gas_supply] score 0.53  https://news.gnet.tn/la-tunisie-menacee-de-rupture-dapprovisionnement-par-le-gaz-algerien-precisions-de-la-ministre/
- 2022-06-11 | Tunisie : la Steg annonce une coupure d'électricité dimanche à Monastir (kapitalis.com) [electricity_outage, electricity_sector] score 0.49  https://kapitalis.com/tunisie/2022/06/11/tunisie-la-steg-annonce-une-coupure-delectricite-dimanche-a-monastir/
- 2022-05-15 | La STEG annonce une nouvelle augmentation des factures de gaz et d’électricité (realites.com.tn) [electricity_sector, fuel_gas_supply] score 0.48  https://www.realites.com.tn/2022/05/la-steg-annonce-une-nouvelle-augmentation-des-factures-de-gaz-et-delectricite/
- 2022-05-16 | Tunisie : La STEG décide une augmentation des tarifs de l’électricité et du gaz (gnet.tn) [electricity_sector, fuel_gas_supply, law_energy] score 0.48  https://news.gnet.tn/tunisie-la-steg-decide-une-augmentation-des-tarifs-de-lelectricite-et-du-gaz/
- 2022-05-16 | Tunisie : Oui à la production de l'électricité à partir des énergies renouvelables, non à la privatisation de certaines activités de la STEG (gnet.tn) [electricity_sector, law_energy] score 0.47  https://news.gnet.tn/tunisie-oui-a-la-production-de-lelectricite-a-partir-des-energies-renouvelables-non-a-la-privatisation-de-certaines-activites-de-la-steg/
- 2022-02-05 | Tunisie-Steg : Coupures d’électricité, dimanche 6 février, dans 3 gouvernorats (kapitalis.com) [electricity_outage, electricity_sector] score 0.47  http://kapitalis.com/tunisie/2022/02/05/tunisie-steg-coupures-delectricite-dimanche-6-fevrier-dans-3-gouvernorats/
- 2022-06-04 | Tunisie : Coupures d’électricité, dimanche 5 juin 2022, dans 3 gouvernorats (Steg) (kapitalis.com) [electricity_outage, electricity_sector] score 0.46  https://kapitalis.com/tunisie/2022/06/04/tunisie-coupures-delectricite-dimanche-5-juin-2022-dans-3-gouvernorats-steg/
- 2022-05-16 | Tunisie : La Steg explique la nouvelle hausse des prix du gaz et de l'électricité (kapitalis.com) [electricity_sector, fuel_gas_supply, prices_economy] score 0.45  https://kapitalis.com/tunisie/2022/05/16/tunisie-la-steg-explique-la-nouvelle-hausse-des-prix-du-gaz-et-de-lelectricite/

**Policy, law and regime**
- 2022-07-25 [regime] Constitutional referendum (reference list, UNVERIFIED)
- headline 2022-02-14 | La justice sous haute surveillance: Regards sur le décret-loi 2022 – 11 du 12 février 2022 portant création du Conseil supérieur provisoire de la Magistrature (leaders.com.tn) [law_energy] score 0.38  https://www.leaders.com.tn/article/32963-la-justice-sous-haute-surveillance-regards-sur-le-decret-loi-2022-11-du-12-fevrier-2022-portant-creation-du-conseil-superieur-provisoire-de-la-magistrature
- headline 2022-02-13 | Tunisie : Kaïs Saïed ne recule pas et signe de décret portant création du CSPM (kapitalis.com) [law_energy] score 0.37  http://kapitalis.com/tunisie/2022/02/13/tunisie-kais-saied-ne-recule-pas-et-signe-de-decret-portant-creation-du-cspm/
- headline 2022-08-19 | Tunisie : La séance de dialogue entre le gouvernement et l'UGTT reportée (gnet.tn) [regime_politics] score 0.34  https://news.gnet.tn/tunisie-la-seance-de-dialogue-entre-le-gouvernement-et-lugtt-reportee/
- headline 2022-06-11 | Tunisie : Taboubi continue de torpiller le projet d'accord avec le FMI (kapitalis.com) [law_money] score 0.31  https://kapitalis.com/tunisie/2022/06/11/tunisie-taboubi-continue-de-torpiller-le-projet-daccord-avec-le-fmi/
- headline 2022-06-01 | Tunisie : L’UTIPEF rejette la décision du gouvernement de généraliser la classe préparatoire à partir de l’année prochaine (gnet.tn) [regime_politics] score 0.30  https://news.gnet.tn/tunisie-lutipef-rejette-la-decision-du-gouvernement-de-generaliser-la-classe-preparatoire-a-partir-de-lannee-prochaine/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2022-05-19 | media_cloud | La Tunisie menacée de rupture d'approvisionnement en gaz algérien (Précisions de la ministre) | Publisher: gnet.tn | https://news.gnet.tn/la-tunisie-menacee-de-rupture-dapprovisionnement-par-le-gaz-algerien-precisions-de-la-ministre/
- 2022-06-11 | media_cloud | Tunisie : la Steg annonce une coupure d'électricité dimanche à Monastir | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/06/11/tunisie-la-steg-annonce-une-coupure-delectricite-dimanche-a-monastir/
- 2022-05-15 | media_cloud | La STEG annonce une nouvelle augmentation des factures de gaz et d’électricité | Publisher: realites.com.tn | https://www.realites.com.tn/2022/05/la-steg-annonce-une-nouvelle-augmentation-des-factures-de-gaz-et-delectricite/
- 2022-05-16 | media_cloud | Tunisie : La STEG décide une augmentation des tarifs de l’électricité et du gaz | Publisher: gnet.tn | https://news.gnet.tn/tunisie-la-steg-decide-une-augmentation-des-tarifs-de-lelectricite-et-du-gaz/
- 2022-05-16 | media_cloud | Tunisie : Oui à la production de l'électricité à partir des énergies renouvelables, non à la privatisation de certaines activités de la STEG | Publisher: gnet.tn | https://news.gnet.tn/tunisie-oui-a-la-production-de-lelectricite-a-partir-des-energies-renouvelables-non-a-la-privatisation-de-certaines-activites-de-la-steg/
- 2022-02-05 | media_cloud | Tunisie-Steg : Coupures d’électricité, dimanche 6 février, dans 3 gouvernorats | Publisher: kapitalis.com | http://kapitalis.com/tunisie/2022/02/05/tunisie-steg-coupures-delectricite-dimanche-6-fevrier-dans-3-gouvernorats/
- 2022-06-04 | media_cloud | Tunisie : Coupures d’électricité, dimanche 5 juin 2022, dans 3 gouvernorats (Steg) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/06/04/tunisie-coupures-delectricite-dimanche-5-juin-2022-dans-3-gouvernorats-steg/
- 2022-05-16 | media_cloud | Tunisie : La Steg explique la nouvelle hausse des prix du gaz et de l'électricité | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/05/16/tunisie-la-steg-explique-la-nouvelle-hausse-des-prix-du-gaz-et-de-lelectricite/

#### PROD-2023-05: production, mixed

- Window: 2023-03 to 2023-07 (2 lead months + 3 anomalous month(s): 2023-05;2023-06;2023-07)
- **M2 severity: CONFIRMED** (max abs STL z = 5.7; months confirmed by M2: 2; M2 priority 1; up to 3 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_WEATHER+OIL_PRICE;PERIOD_CONFOUNDED_GAS_PRICE**

**Climate** temperature anomaly mean 1.2 °C (range -0.9 to 4.1), CDD 800, HDD 119, hot days 21.

**Economy** Brent mean 78.7 USD (YoY -31 %); start-year GDP growth 0.2 %, inflation 9.3 %, unemployment 15.1 %.

European gas price 11.5 USD/MMBtu (YoY -68 %).

**Calendar** Ramadan covers 20% of the window's days and Eid holidays 5% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 270 events, 6 fatalities in the window; 54.0 events/month vs 83.2 in the prior 24 months. Main types: Protests (224), Riots (31), Strategic developments (6). Main regions: Tunis (55), Kairouan (30), Sfax (27).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2023-07-15 | Tunisie: la production d’électricité a baissé de 5% (leconomistemaghrebin.com) [electricity_sector] score 0.57  https://www.leconomistemaghrebin.com/2023/07/15/tunisie-la-production-delectricite-a-baisse-de-5/
- 2023-08-15 | Tunisie : baisse de la production globale d’électricité (-8%) (kapitalis.com) [electricity_sector] score 0.57  https://kapitalis.com/tunisie/2023/08/15/tunisie-baisse-de-la-production-globale-delectricite-8/
- 2023-05-12 | Israël lance un projet pilote de production d’électricité casher - Le Point (Le Point) [electricity_sector] score 0.43  https://news.google.com/rss/articles/CBMiuwFBVV95cUxOamxnTnhqVk1VZzV3cC1tUmdWWXZlbGs3R1BzNkJJQVFqQm9xS0Q2RGFvMkFiaTNVaGhpckJhRWM0TUNzNkVJYXhnRkcyS3UxSWg1Zlc1Qkwzc0tVdEpBMEtWT21xLWlTR01CbWljTUpSLWhYTEJXbjVnZDBDWGtSMl9FQzVBaElURnhNaEJOb0U2aFFGN1RWU2V3VE1SSFFoZDJweTVHNFBiX2t3TmExbzlhQU0zeWxkeFZn?oc=5
- 2023-04-09 | Tunisie : la Steg affirme payer toutes ses importations de gaz algériens (kapitalis.com) [electricity_sector, fuel_gas_supply] score 0.42  https://kapitalis.com/tunisie/2023/04/09/tunisie-la-steg-affirme-payer-toutes-ses-importations-de-gaz-algeriens/
- 2023-08-14 | La production du pétrole et du gaz a baissé (leconomistemaghrebin.com) [fuel_gas_supply] score 0.42  https://www.leconomistemaghrebin.com/2023/08/14/baisse-production-nationale-petrole-gaz/
- 2023-08-14 | Diminution de 8% de la production totale d’électricité à fin juin 2023 (leconomistemaghrebin.com) [electricity_sector] score 0.41  https://www.leconomistemaghrebin.com/2023/08/14/diminution-de-8-de-la-production-totale-delectricite-a-fin-juin-2023/
- 2023-08-14 | Diminution de 8 % de la production totale d’électricité à fin juin 2023 (leconomistemaghrebin.com) [electricity_sector] score 0.41  https://www.leconomistemaghrebin.com/2023/08/14/diminution-production-totale-electricite-fin-juin-2023/
- 2023-08-14 | La production tunisienne de pétrole et de gaz en baisse (leconomistemaghrebin.com) [fuel_gas_supply] score 0.41  https://www.leconomistemaghrebin.com/2023/08/14/tunisie-seulement-784-kt-de-production-de-petrole-brut/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2023-04-26 | La Tunisie a de bonnes raisons de rejeter l’accord avec le FMI (kapitalis.com) [law_money] score 0.36  https://kapitalis.com/tunisie/2023/04/26/la-tunisie-a-de-bonnes-raisons-de-rejeter-laccord-avec-le-fmi/
- headline 2023-06-22 | Tunisie: 9,8 milliards de dinars évités grâce à la maîtrise de l'énergie en 12 ans (leconomistemaghrebin.com) [law_money] score 0.33  https://www.leconomistemaghrebin.com/2023/06/22/tunisie-98-milliards-de-dinars-evites-grace-a-la-maitrise-de-lenergie-en-12-ans/
- headline 2023-06-23 | Accord entre la Tunisie et le FMI sur un programme de réformes "juste" (leconomistemaghrebin.com) [law_money] score 0.32  https://www.leconomistemaghrebin.com/2023/06/23/accord-entre-la-tunisie-et-le-fmi-sur-un-programme-de-reformes-juste/
- headline 2023-04-26 | Prix de l'électricité en France : tarif officiel du kWh | Février 2026 - Effy | Rénovation énergétique (Effy | Rénovation énergétique) [law_energy] score 0.32  https://news.google.com/rss/articles/CBMiY0FVX3lxTE1pS21Eenk5LXhEZVBtNm9kb2Q0bVRkZFlBWGhTY3BZNE5mREVuMml0LWtVQ0VsWHJvMG40aEhEOGlXQldKZVBrOUtGTHJHeVlkbmFQX05BeUV3YkRLRkZvbTZDbw?oc=5
- headline 2023-04-11 | Le FMI ne ferme pas la porte devant la Tunisie (kapitalis.com) [law_money] score 0.31  https://kapitalis.com/tunisie/2023/04/11/le-fmi-ne-ferme-pas-la-porte-devant-la-tunisie/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2023-07-15 | media_cloud | Tunisie: la production d’électricité a baissé de 5% | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2023/07/15/tunisie-la-production-delectricite-a-baisse-de-5/
- 2023-08-15 | media_cloud | Tunisie : baisse de la production globale d’électricité (-8%) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2023/08/15/tunisie-baisse-de-la-production-globale-delectricite-8/
- 2023-05-12 | google_news_rss | Israël lance un projet pilote de production d’électricité casher - Le Point | Publisher: Le Point | https://news.google.com/rss/articles/CBMiuwFBVV95cUxOamxnTnhqVk1VZzV3cC1tUmdWWXZlbGs3R1BzNkJJQVFqQm9xS0Q2RGFvMkFiaTNVaGhpckJhRWM0TUNzNkVJYXhnRkcyS3UxSWg1Zlc1Qkwzc0tVdEpBMEtWT21xLWlTR01CbWljTUpSLWhYTEJXbjVnZDBDWGtSMl9FQzVBaElURnhNaEJOb0U2aFFGN1RWU2V3VE1SSFFoZDJweTVHNFBiX2t3TmExbzlhQU0zeWxkeFZn?oc=5
- 2023-04-09 | media_cloud | Tunisie : la Steg affirme payer toutes ses importations de gaz algériens | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2023/04/09/tunisie-la-steg-affirme-payer-toutes-ses-importations-de-gaz-algeriens/
- 2023-08-14 | media_cloud | La production du pétrole et du gaz a baissé | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2023/08/14/baisse-production-nationale-petrole-gaz/
- 2023-08-14 | media_cloud | Diminution de 8% de la production totale d’électricité à fin juin 2023 | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2023/08/14/diminution-de-8-de-la-production-totale-delectricite-a-fin-juin-2023/
- 2023-08-14 | media_cloud | Diminution de 8 % de la production totale d’électricité à fin juin 2023 | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2023/08/14/diminution-production-totale-electricite-fin-juin-2023/
- 2023-08-14 | media_cloud | La production tunisienne de pétrole et de gaz en baisse | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2023/08/14/tunisie-seulement-784-kt-de-production-de-petrole-brut/

#### PROD-2023-09: production, above expected

- Window: 2023-07 to 2023-10 (2 lead months + 2 anomalous month(s): 2023-09;2023-10)
- **M2 severity: CONFIRMED** (max abs STL z = 4.6; months confirmed by M2: 2; M2 priority 1; up to 2 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_WEATHER+UNREST;PERIOD_CONFOUNDED_GAS_PRICE**

**Climate** temperature anomaly mean 1.9 °C (range 0.1 to 4.1), CDD 1215, HDD 0, hot days 27.

**Economy** Brent mean 87.6 USD (YoY -10 %); start-year GDP growth 0.2 %, inflation 9.3 %, unemployment 15.1 %.

European gas price 11.7 USD/MMBtu (YoY -77 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 2% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 351 events, 0 fatalities in the window; 87.8 events/month vs 72.6 in the prior 24 months. Main types: Protests (326), Riots (20), Explosions/Remote violence (3). Main regions: Tunis (61), Gafsa (38), Sfax (32).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2023-07-15 | Tunisie: la production d’électricité a baissé de 5% (leconomistemaghrebin.com) [electricity_sector] score 0.57  https://www.leconomistemaghrebin.com/2023/07/15/tunisie-la-production-delectricite-a-baisse-de-5/
- 2023-08-15 | Tunisie : baisse de la production globale d’électricité (-8%) (kapitalis.com) [electricity_sector] score 0.57  https://kapitalis.com/tunisie/2023/08/15/tunisie-baisse-de-la-production-globale-delectricite-8/
- 2023-05-12 | Israël lance un projet pilote de production d’électricité casher - Le Point (Le Point) [electricity_sector] score 0.43  https://news.google.com/rss/articles/CBMiuwFBVV95cUxOamxnTnhqVk1VZzV3cC1tUmdWWXZlbGs3R1BzNkJJQVFqQm9xS0Q2RGFvMkFiaTNVaGhpckJhRWM0TUNzNkVJYXhnRkcyS3UxSWg1Zlc1Qkwzc0tVdEpBMEtWT21xLWlTR01CbWljTUpSLWhYTEJXbjVnZDBDWGtSMl9FQzVBaElURnhNaEJOb0U2aFFGN1RWU2V3VE1SSFFoZDJweTVHNFBiX2t3TmExbzlhQU0zeWxkeFZn?oc=5
- 2023-08-14 | La production du pétrole et du gaz a baissé (leconomistemaghrebin.com) [fuel_gas_supply] score 0.42  https://www.leconomistemaghrebin.com/2023/08/14/baisse-production-nationale-petrole-gaz/
- 2023-09-22 | Tunisie : Le PDG de la STEG explique les vraies raisons de la panne électrique du mercredi 20 septembre (gnet.tn) [electricity_outage, electricity_sector] score 0.41  https://news.gnet.tn/tunisie-le-pdg-de-la-steg-explique-les-vraies-raisons-de-la-panne-electrique-du-mercredi-20-septembre/
- 2023-08-14 | Diminution de 8% de la production totale d’électricité à fin juin 2023 (leconomistemaghrebin.com) [electricity_sector] score 0.41  https://www.leconomistemaghrebin.com/2023/08/14/diminution-de-8-de-la-production-totale-delectricite-a-fin-juin-2023/
- 2023-08-14 | Diminution de 8 % de la production totale d’électricité à fin juin 2023 (leconomistemaghrebin.com) [electricity_sector] score 0.41  https://www.leconomistemaghrebin.com/2023/08/14/diminution-production-totale-electricite-fin-juin-2023/
- 2023-08-14 | La production tunisienne de pétrole et de gaz en baisse (leconomistemaghrebin.com) [fuel_gas_supply] score 0.41  https://www.leconomistemaghrebin.com/2023/08/14/tunisie-seulement-784-kt-de-production-de-petrole-brut/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2023-06-22 | Tunisie: 9,8 milliards de dinars évités grâce à la maîtrise de l'énergie en 12 ans (leconomistemaghrebin.com) [law_money] score 0.33  https://www.leconomistemaghrebin.com/2023/06/22/tunisie-98-milliards-de-dinars-evites-grace-a-la-maitrise-de-lenergie-en-12-ans/
- headline 2023-06-23 | Accord entre la Tunisie et le FMI sur un programme de réformes "juste" (leconomistemaghrebin.com) [law_money] score 0.32  https://www.leconomistemaghrebin.com/2023/06/23/accord-entre-la-tunisie-et-le-fmi-sur-un-programme-de-reformes-juste/
- headline 2023-09-19 | Le Liban est à court de cash : l'aide du FMI a disparu ! (realites.com.tn) [law_money] score 0.27  https://realites.com.tn/fr/le-liban-est-a-court-de-cash-laide-du-fmi-a-disparu/
- headline 2023-07-04 | UGTT - FMI (leconomistemaghrebin.com) [law_money] score 0.27  https://www.leconomistemaghrebin.com/2023/07/04/tunisie-fmi-volte-face-ugtt/
- headline 2023-05-22 | Restructuration imposée par le FMI (lapresse.tn) [law_money] score 0.22  https://lapresse.tn/159013/restructuration-imposee-par-le-fmi-la-steg-sous-lemprise-des-reformes/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2023-07-15 | media_cloud | Tunisie: la production d’électricité a baissé de 5% | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2023/07/15/tunisie-la-production-delectricite-a-baisse-de-5/
- 2023-08-15 | media_cloud | Tunisie : baisse de la production globale d’électricité (-8%) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2023/08/15/tunisie-baisse-de-la-production-globale-delectricite-8/
- 2023-05-12 | google_news_rss | Israël lance un projet pilote de production d’électricité casher - Le Point | Publisher: Le Point | https://news.google.com/rss/articles/CBMiuwFBVV95cUxOamxnTnhqVk1VZzV3cC1tUmdWWXZlbGs3R1BzNkJJQVFqQm9xS0Q2RGFvMkFiaTNVaGhpckJhRWM0TUNzNkVJYXhnRkcyS3UxSWg1Zlc1Qkwzc0tVdEpBMEtWT21xLWlTR01CbWljTUpSLWhYTEJXbjVnZDBDWGtSMl9FQzVBaElURnhNaEJOb0U2aFFGN1RWU2V3VE1SSFFoZDJweTVHNFBiX2t3TmExbzlhQU0zeWxkeFZn?oc=5
- 2023-08-14 | media_cloud | La production du pétrole et du gaz a baissé | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2023/08/14/baisse-production-nationale-petrole-gaz/
- 2023-09-22 | media_cloud | Tunisie : Le PDG de la STEG explique les vraies raisons de la panne électrique du mercredi 20 septembre | Publisher: gnet.tn | https://news.gnet.tn/tunisie-le-pdg-de-la-steg-explique-les-vraies-raisons-de-la-panne-electrique-du-mercredi-20-septembre/
- 2023-08-14 | media_cloud | Diminution de 8% de la production totale d’électricité à fin juin 2023 | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2023/08/14/diminution-de-8-de-la-production-totale-delectricite-a-fin-juin-2023/
- 2023-08-14 | media_cloud | Diminution de 8 % de la production totale d’électricité à fin juin 2023 | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2023/08/14/diminution-production-totale-electricite-fin-juin-2023/
- 2023-08-14 | media_cloud | La production tunisienne de pétrole et de gaz en baisse | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2023/08/14/tunisie-seulement-784-kt-de-production-de-petrole-brut/

### MODERATE anomalies (10)

#### PROD-2012-06: production, above expected

- Window: 2012-04 to 2012-06 (2 lead months + 1 anomalous month(s): 2012-06)
- **M2 severity: MODERATE** (max abs STL z = 2.0; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **UNEXPLAINED_BY_AVAILABLE_DRIVERS**

**Climate** temperature anomaly mean 0.6 °C (range -0.1 to 1.6), CDD 386, HDD 37, hot days 3.

**Economy** Brent mean 108.3 USD (YoY -8 %); start-year GDP growth 4.2 %, inflation 4.6 %, unemployment 17.6 %.

European gas price 11.5 USD/MMBtu (YoY 12 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 0% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** not available (ACLED starts 2013-01).

**News** none retrieved for this window (not scraped yet, or no match).

**Policy, law and regime**
- no dated event from the reference list falls in this window.

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality. Caveats: news coverage too thin to verify.

#### PROD-2012-08: production, above expected

- Window: 2012-06 to 2012-08 (2 lead months + 1 anomalous month(s): 2012-08)
- **M2 severity: MODERATE** (max abs STL z = 2.7; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_RAMADAN_EID**

**Climate** temperature anomaly mean 1.4 °C (range 1.2 to 1.6), CDD 982, HDD 0, hot days 18.

**Economy** Brent mean 103.7 USD (YoY -9 %); start-year GDP growth 4.2 %, inflation 4.6 %, unemployment 17.6 %.

European gas price 11.3 USD/MMBtu (YoY 6 %).

**Calendar** Ramadan covers 32% of the window's days and Eid holidays 3% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** not available (ACLED starts 2013-01).

**News** none retrieved for this window (not scraped yet, or no match).

**Policy, law and regime**
- no dated event from the reference list falls in this window.

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality. Caveats: news coverage too thin to verify.

#### PROD-2014-07: production, below expected

- Window: 2014-05 to 2014-07 (2 lead months + 1 anomalous month(s): 2014-07)
- **M2 severity: MODERATE** (max abs STL z = 2.1; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_RAMADAN_EID**

**Climate** temperature anomaly mean -0.2 °C (range -0.5 to 0.3), CDD 613, HDD 4, hot days 7.

**Economy** Brent mean 109.4 USD (YoY 5 %); start-year GDP growth 3.1 %, inflation 4.6 %, unemployment 14.3 %.

European gas price 9.7 USD/MMBtu (YoY -18 %).

**Calendar** Ramadan covers 32% of the window's days and Eid holidays 3% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 64 events, 38 fatalities in the window; 21.3 events/month vs 27.0 in the prior 24 months. Main types: Protests (32), Battles (11), Explosions/Remote violence (10). Main regions: Tunis (17), Kasserine (10), Kef (9).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2014-08-22 | Tunisie- STEG : coupure d’électricité aux mauvais clients (leconomistemaghrebin.com) [electricity_outage, electricity_sector] score 0.57  http://www.leconomistemaghrebin.com/2014/08/22/tunisie-steg-coupure-delectricite-aux-mauvais-clients/
- 2014-06-14 | Petrofac contrainte d’arrêter sa production en Tunisie (leconomistemaghrebin.com) [untagged] score 0.49  http://www.leconomistemaghrebin.com/2014/06/14/petrofac-contrainte-darreter-sa-production-en-tunisie/
- 2014-06-18 | « La production d’électricité en outre-mer provient principalement des EnR » - Connaissance des Énergies (Connaissance des Énergies) [electricity_sector] score 0.40  https://news.google.com/rss/articles/CBMizgFBVV95cUxNOVlQWGwxM3FuVFgzVDU1Mlg0QkUzN1FFR3ZYMW1SLVgxeTc3UnlHbGc5T0ttUXVaZTVPZnFvV19lT3NjWTFBTFRzNzZWZlQyNWc5VFFPc0d1X3VNRzRRa0Z0SzhEYkZGMjdZenBtZlJ5dTBPTEdacDgzN2xEcVJLRW1PZVg0WGNaSk5YRVh5aUdxSWgzOE00MXBBVWpQMGdCSHBnWE53ZDNCdE9yTmtPc0E0b1BDNkl0THVwVl9oTE02VFZISnBxVEg2NE9hQQ?oc=5
- 2014-05-03 | Tunisie- STEG : recouvrement de 573,6 MD d'impayés des clients (leconomistemaghrebin.com) [electricity_sector] score 0.39  http://www.leconomistemaghrebin.com/2014/05/03/tunisie-steg-recuperation-de-5736-md-des-impayes-des-clients/
- 2014-05-25 | Tunisie – Energies : Le PDG de la STEG détaille les augmentations du prix de l’électricité - Webmanagercenter (Webmanagercenter) [electricity_sector, prices_economy] score 0.34  https://news.google.com/rss/articles/CBMi1AFBVV95cUxQdHpMNU1sWEhuT3ZtZ1l4aWRTUXVEX0hTaTNTLTZ3MVlUZ3pZYS1wUWJvSlREczBncjhoT0U0YnRLblQ5TW5LQkxHRjRLTFVkV2tqQ01xVDc3S3ZISEJfckEyZmw4MFZvVG9NdVJWOWxfSURoTVFHM3ozaFJfNUU0SC1jbDlqbzcwYTZaRWpjNlM0MVdwdFJnV2tzRmw4bk5WMG9NaERoOVRYcnVoZC00MksxNjVqZXFtcGZNamlOY2JzZzBPb3Nhd0pheURpZEJTU2l1Nw?oc=5
- 2014-05-13 | Tunisie - STEG : recouvrement des factures impayées au sud tunisien (leconomistemaghrebin.com) [electricity_sector] score 0.33  http://www.leconomistemaghrebin.com/2014/05/13/tunisie-steg-recouvrement-impayes-sud/
- 2014-05-05 | JU: Une panne d'électricité sans précédent a touché la région de Delémont - rts.ch (rts.ch) [electricity_outage, electricity_sector] score 0.32  https://news.google.com/rss/articles/CBMi4AFBVV95cUxOT2JKX0tETXk2ZHN2cHh4SzVCZUxNMHlnX1I3d1hOS2NVdVNRYm9EMm1BRFpnM2E5LUFaRnphc3U2dWl1T004M2xSWW1OVktQOXhEV1daYUh5VXJvZ0pveVZvaEJmZVB2SHctbUNyLV9xMzZJbFQyMEVMV2pJV2dpTmpKOW1aQ1hQd2JpY0RsMzk0VFFYWWZPeklCd3NaRUFtR1lsdUVvUUxOMHdPSWstQVYwSC1mV01oaHNXNU9GRkhkQWVRWmt2dWdhUko5eU9PT2NITlV1TXdkZEdiYVdzWA?oc=5
- 2014-08-29 | Tunisie - STEG : le PDG contre la privatisation et pour une bonne gouverance (leconomistemaghrebin.com) [electricity_sector] score 0.30  http://www.leconomistemaghrebin.com/2014/08/29/tunisie-steg-pdg-contre-privatisation/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2014-03-08 | Tunis - Des cadres de la STEG dénoncent le projet de loi des énergies renouvelables (leconomistemaghrebin.com) [law_energy] score 0.35  http://www.leconomistemaghrebin.com/2014/03/08/tunis-cadres-steg-denoncent-loi-energies/
- headline 2014-05-07 | Tarif bonifié de l'éolien : le rapporteur public demande au Conseil d'Etat son annulation - Batiactu (Batiactu) [law_energy] score 0.30  https://news.google.com/rss/articles/CBMilgFBVV95cUxNamk5cXItVlVIYTF1RDM3M1NPNzV0SDZQT2U3bHRMVktBZTJaWm1ZV3MxMVRvaDFkazhMZDhvNE5Rd08ySGE2ZV8tOEVERjAyUnFWcWxHSjVKRF94TDBSbTQ1UU11bnNEU1J2NDhvVEg3YnQ5VktNZE5Oa0hNcGlCRGdqektDN3BaV3ItbDF0WXBmY0lVcGc?oc=5
- headline 2014-03-03 | Le gouvernement Jomaa (leconomistemaghrebin.com) [regime_politics] score 0.20  http://www.leconomistemaghrebin.com/2014/03/03/gouvernement-jomaa/
- headline 2014-08-20 | Politique : Les enjeux des élections parlementaires (leconomistemaghrebin.com) [regime_politics] score 0.18  http://www.leconomistemaghrebin.com/2014/08/20/politique-tunisie-enjeux-elections-parlementaires/
- headline 2014-06-30 | Le Japon accorde à la Tunisie deux prêts d’un montant global de 730 millions de dinar (leconomistemaghrebin.com) [law_money] score 0.18  http://www.leconomistemaghrebin.com/2014/06/30/le-japon-accorde-la-tunisie-deux-prets-dun-montant-global-de-730-millions-de-dinar/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2014-08-22 | media_cloud | Tunisie- STEG : coupure d’électricité aux mauvais clients | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/08/22/tunisie-steg-coupure-delectricite-aux-mauvais-clients/
- 2014-06-14 | media_cloud | Petrofac contrainte d’arrêter sa production en Tunisie | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/06/14/petrofac-contrainte-darreter-sa-production-en-tunisie/
- 2014-06-18 | google_news_rss | « La production d’électricité en outre-mer provient principalement des EnR » - Connaissance des Énergies | Publisher: Connaissance des Énergies | https://news.google.com/rss/articles/CBMizgFBVV95cUxNOVlQWGwxM3FuVFgzVDU1Mlg0QkUzN1FFR3ZYMW1SLVgxeTc3UnlHbGc5T0ttUXVaZTVPZnFvV19lT3NjWTFBTFRzNzZWZlQyNWc5VFFPc0d1X3VNRzRRa0Z0SzhEYkZGMjdZenBtZlJ5dTBPTEdacDgzN2xEcVJLRW1PZVg0WGNaSk5YRVh5aUdxSWgzOE00MXBBVWpQMGdCSHBnWE53ZDNCdE9yTmtPc0E0b1BDNkl0THVwVl9oTE02VFZISnBxVEg2NE9hQQ?oc=5
- 2014-05-03 | media_cloud | Tunisie- STEG : recouvrement de 573,6 MD d'impayés des clients | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/05/03/tunisie-steg-recuperation-de-5736-md-des-impayes-des-clients/
- 2014-05-25 | google_news_rss | Tunisie – Energies : Le PDG de la STEG détaille les augmentations du prix de l’électricité - Webmanagercenter | Publisher: Webmanagercenter | https://news.google.com/rss/articles/CBMi1AFBVV95cUxQdHpMNU1sWEhuT3ZtZ1l4aWRTUXVEX0hTaTNTLTZ3MVlUZ3pZYS1wUWJvSlREczBncjhoT0U0YnRLblQ5TW5LQkxHRjRLTFVkV2tqQ01xVDc3S3ZISEJfckEyZmw4MFZvVG9NdVJWOWxfSURoTVFHM3ozaFJfNUU0SC1jbDlqbzcwYTZaRWpjNlM0MVdwdFJnV2tzRmw4bk5WMG9NaERoOVRYcnVoZC00MksxNjVqZXFtcGZNamlOY2JzZzBPb3Nhd0pheURpZEJTU2l1Nw?oc=5
- 2014-05-13 | media_cloud | Tunisie - STEG : recouvrement des factures impayées au sud tunisien | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/05/13/tunisie-steg-recouvrement-impayes-sud/
- 2014-05-05 | google_news_rss | JU: Une panne d'électricité sans précédent a touché la région de Delémont - rts.ch | Publisher: rts.ch | https://news.google.com/rss/articles/CBMi4AFBVV95cUxOT2JKX0tETXk2ZHN2cHh4SzVCZUxNMHlnX1I3d1hOS2NVdVNRYm9EMm1BRFpnM2E5LUFaRnphc3U2dWl1T004M2xSWW1OVktQOXhEV1daYUh5VXJvZ0pveVZvaEJmZVB2SHctbUNyLV9xMzZJbFQyMEVMV2pJV2dpTmpKOW1aQ1hQd2JpY0RsMzk0VFFYWWZPeklCd3NaRUFtR1lsdUVvUUxOMHdPSWstQVYwSC1mV01oaHNXNU9GRkhkQWVRWmt2dWdhUko5eU9PT2NITlV1TXdkZEdiYVdzWA?oc=5
- 2014-08-29 | media_cloud | Tunisie - STEG : le PDG contre la privatisation et pour une bonne gouverance | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/08/29/tunisie-steg-pdg-contre-privatisation/

#### PROD-2016-07: production, below expected

- Window: 2016-05 to 2016-08 (2 lead months + 2 anomalous month(s): 2016-07;2016-08)
- **M2 severity: MODERATE** (max abs STL z = 2.6; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **UNEXPLAINED_BY_AVAILABLE_DRIVERS**

**Climate** temperature anomaly mean 0.0 °C (range -0.7 to 0.5), CDD 959, HDD 5, hot days 10.

**Economy** Brent mean 46.4 USD (YoY -18 %); start-year GDP growth 1.1 %, inflation 3.6 %, unemployment 15.6 %.

European gas price 4.5 USD/MMBtu (YoY -33 %).

**Calendar** Ramadan covers 25% of the window's days and Eid holidays 2% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 175 events, 23 fatalities in the window; 43.8 events/month vs 41.6 in the prior 24 months. Main types: Protests (122), Riots (16), Explosions/Remote violence (15). Main regions: Kasserine (26), Tunis (26), Sidi Bouzid (15).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2016-06-03 | La grève des raffineries perturbe la production d'Inovyn à Tavaux - L'Usine Nouvelle (L'Usine Nouvelle) [unrest_strike] score 0.32  https://news.google.com/rss/articles/CBMisAFBVV95cUxOOXdHWmhaRTBhZmJDdTA4SXhRQjV4blp5b3Nwak5CczQwT3Q4TVJJaDN0MGgwZmhwSWo4TndEWHVnTVBhOWRXRWw4S1hXcWgxd09MbHg0LVpXNzNseFJIY1ItR3VFSTZuTF9hRHFEVl9lMUNkMnBqNm4ybk5ONzRpbkpJczZFMXNJLXF3bE1OUzBCdGdrTWlKZS1ZTHdJZWw1LXZIQ3ZmemF2enMwUllrMw?oc=5
- 2016-05-18 | Ce pays d'Afrique utilise des "gaz mortels" pour produire son électricité - BFM (BFM) [electricity_sector, fuel_gas_supply] score 0.26  https://news.google.com/rss/articles/CBMi2wFBVV95cUxQa2x0dzJIZjFZc3BoMXdub3VjbDFydENiUDF5eDZVM0lzZHRtMTRQMXVpR3ZNYVJSWUlmNmFnM1lGOXlPUFNyYlBNdjJPX0dwdmYxdUVZelBXa0NOUkowZmRXazdISU1DamlYb014NVM3cndyU24xSjB2WkloNUJtellWdlE3NVFxZ05FZm10MmhnUDVVdFJCRXpyODg5bTVvZ3ZNVV9XNk5hQ2Jid1FBa1lhNHc3NFRiOEJTLUhHZk9rZmpVcDl3U2dwZzV1SVV0ZVk4MlFiakZXODA?oc=5
- 2016-06-21 | CHOISIRENSEMBLE.FR - Faisons baisser la facture d'électricité et de gaz - Que Choisir (Que Choisir) [electricity_sector, fuel_gas_supply] score 0.26  https://news.google.com/rss/articles/CBMixgFBVV95cUxNU2dsRmJkMnE3OVRzY1lNdlRUZzJzdDJlRDlRQVEzVjNrOER1LXlDajhMUnhBckZTX2tqV3BuaWRuWWJwUnNPOVk3Vklhc0xVSzhhU24ybmJRMWRTcHBjemlRZEFtdF9QVGo0eDYxbzd6RTRUVktwV3NMa2tLZEFRdkVQUDZpMnY2c2phUEFtSmpXaGQ2Q1AydVRnUDN3ZlF0QzdxSVhsWkVHekRuQzFTYmM4YlB1V1QtYm5LU1JOSzVoYklxS2c?oc=5
- 2016-07-20 | quand la STEG fait le contraire de ce qu’elle recommande (realites.com.tn) [electricity_sector] score 0.26  http://www.realites.com.tn/2016/07/photo-du-jour-quand-la-steg-fait-le-contraire-de-ce-quelle-recommande/
- 2016-06-19 | Eau, électricité et gaz : que se passe-t-il en cas d’impayés - Force Ouvrière (Force Ouvrière) [electricity_sector, fuel_gas_supply] score 0.25  https://news.google.com/rss/articles/CBMikAFBVV95cUxQZTkxXzhFUENIcm0xY01jRUtRT0I1Tk96dm93V2hfS25FMzgxYmlOc19VLVppU3JmUUtNV1NwMUJBZ0dCdjd6VVpNZUI2c1BIZ0hCUHlpSVROSUd4ZXh5d0sySU9WRkhaNW4zRjhwVGVaWnpseVJ1enRWaXJFbmpJRWZMWXR6WjZTRnRKNVhPdlQ?oc=5
- 2016-06-24 | STEG: Des crédits de 940 millions de dinars (realites.com.tn) [electricity_sector, law_money] score 0.24  http://www.realites.com.tn/2016/06/steg-des-credits-de-940-millions-de-dinars/
- 2016-06-29 | La dette des clients de la STEG explose (realites.com.tn) [electricity_sector, law_money] score 0.24  http://www.realites.com.tn/2016/06/la-dette-des-clients-de-la-steg-explose/
- 2016-09-06 | STEG-SONEDE: comment alléger les charges sur le citoyen ? (realites.com.tn) [electricity_sector] score 0.24  http://www.realites.com.tn/2016/09/steg-sonede-comment-alleger-les-charges-sur-le-citoyen/

**Policy, law and regime**
- 2016-05-20 [law_money] IMF Extended Fund Facility approved (reference list, UNVERIFIED)
- headline 2016-07-02 | Dette publique de la Tunisie (leconomistemaghrebin.com) [law_money] score 0.23  http://www.leconomistemaghrebin.com/2016/07/02/dette-publique-tunisie-taux-perspectives/
- headline 2016-06-14 | Les manifestations contre le gouvernement continuent en France lors de l'Euro 2016 - VOA Afrique (VOA Afrique) [regime_politics] score 0.18  https://news.google.com/rss/articles/CBMitAFBVV95cUxOS2N2V1I3XzYtQlpMbmxFV3lSS3NVU3RLLUlYVjhoSHRhbWRVRjNiQ084TUdMaGFlUlR3bnB6aUpWamVxaVY2SUtSUHRhcFo1YUlDNnkyZkU0OFZkT2pVdWhtbDVCeXJOaDJmc1kxZ3NCV0N3c0FYTEl1U3I2aVNKNWNiT3hKb2JrWnppYXQwc05Fak9lY0ZpeW80U25RaS1pUjlMaThpMWRsdUlyd2V2dEREaTjSAbcBQVVfeXFMTTZyYnM1T2IzSWg2a3FZTmtIam5iZUJVV1VaNWxsTUlFd3FITGNra082QW5XekItVFJBRGZqZmZ2WGhqY1FPS0NXNHlESmtOaklVQWRCdXViUkp3S2tZcVRudkwzeVBPUjFxbWprcEplN3htMnlpZ0ZwYWpNb055WGJCU3RMQW0xTFhDdXpKRHdOVXNlRUtiOE9EYzY5UnVJeTg1UnlzUHBLNkhTWVZxWjhxTEFiNHFR?oc=5
- headline 2016-08-17 | Journal de l'Afrique - Violences en RDC : un mort à Beni au cours d'une manifestation anti-gouvernement - France 24 (France 24) [regime_politics] score 0.16  https://news.google.com/rss/articles/CBMisgFBVV95cUxNa1J2TnJaNDdLSHd2X3ZTUkFJX2dyLWl3QWNBeHB6SzZTdUNwMHNSb2w0eThxODY4R001MlFHSXFlTkFYVWtIRDR0WGpsanhHWU5Pb2RFQXZhcHVaNEkxOUNsMmRnVl9yRGlwd1Z6WGVvc2NmMUxCX2pNQzVtcEptMmY2dW5pTDRBalNwWGhpb1ZnM1Z2ZTJMQ2FzMzBWSW1WSG95WktDVG1weE8tQnB0MF9B?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2016-06-03 | google_news_rss | La grève des raffineries perturbe la production d'Inovyn à Tavaux - L'Usine Nouvelle | Publisher: L'Usine Nouvelle | https://news.google.com/rss/articles/CBMisAFBVV95cUxOOXdHWmhaRTBhZmJDdTA4SXhRQjV4blp5b3Nwak5CczQwT3Q4TVJJaDN0MGgwZmhwSWo4TndEWHVnTVBhOWRXRWw4S1hXcWgxd09MbHg0LVpXNzNseFJIY1ItR3VFSTZuTF9hRHFEVl9lMUNkMnBqNm4ybk5ONzRpbkpJczZFMXNJLXF3bE1OUzBCdGdrTWlKZS1ZTHdJZWw1LXZIQ3ZmemF2enMwUllrMw?oc=5
- 2016-05-18 | google_news_rss | Ce pays d'Afrique utilise des "gaz mortels" pour produire son électricité - BFM | Publisher: BFM | https://news.google.com/rss/articles/CBMi2wFBVV95cUxQa2x0dzJIZjFZc3BoMXdub3VjbDFydENiUDF5eDZVM0lzZHRtMTRQMXVpR3ZNYVJSWUlmNmFnM1lGOXlPUFNyYlBNdjJPX0dwdmYxdUVZelBXa0NOUkowZmRXazdISU1DamlYb014NVM3cndyU24xSjB2WkloNUJtellWdlE3NVFxZ05FZm10MmhnUDVVdFJCRXpyODg5bTVvZ3ZNVV9XNk5hQ2Jid1FBa1lhNHc3NFRiOEJTLUhHZk9rZmpVcDl3U2dwZzV1SVV0ZVk4MlFiakZXODA?oc=5
- 2016-06-21 | google_news_rss | CHOISIRENSEMBLE.FR - Faisons baisser la facture d'électricité et de gaz - Que Choisir | Publisher: Que Choisir | https://news.google.com/rss/articles/CBMixgFBVV95cUxNU2dsRmJkMnE3OVRzY1lNdlRUZzJzdDJlRDlRQVEzVjNrOER1LXlDajhMUnhBckZTX2tqV3BuaWRuWWJwUnNPOVk3Vklhc0xVSzhhU24ybmJRMWRTcHBjemlRZEFtdF9QVGo0eDYxbzd6RTRUVktwV3NMa2tLZEFRdkVQUDZpMnY2c2phUEFtSmpXaGQ2Q1AydVRnUDN3ZlF0QzdxSVhsWkVHekRuQzFTYmM4YlB1V1QtYm5LU1JOSzVoYklxS2c?oc=5
- 2016-07-20 | media_cloud | quand la STEG fait le contraire de ce qu’elle recommande | Publisher: realites.com.tn | http://www.realites.com.tn/2016/07/photo-du-jour-quand-la-steg-fait-le-contraire-de-ce-quelle-recommande/
- 2016-06-19 | google_news_rss | Eau, électricité et gaz : que se passe-t-il en cas d’impayés - Force Ouvrière | Publisher: Force Ouvrière | https://news.google.com/rss/articles/CBMikAFBVV95cUxQZTkxXzhFUENIcm0xY01jRUtRT0I1Tk96dm93V2hfS25FMzgxYmlOc19VLVppU3JmUUtNV1NwMUJBZ0dCdjd6VVpNZUI2c1BIZ0hCUHlpSVROSUd4ZXh5d0sySU9WRkhaNW4zRjhwVGVaWnpseVJ1enRWaXJFbmpJRWZMWXR6WjZTRnRKNVhPdlQ?oc=5
- 2016-06-24 | media_cloud | STEG: Des crédits de 940 millions de dinars | Publisher: realites.com.tn | http://www.realites.com.tn/2016/06/steg-des-credits-de-940-millions-de-dinars/
- 2016-06-29 | media_cloud | La dette des clients de la STEG explose | Publisher: realites.com.tn | http://www.realites.com.tn/2016/06/la-dette-des-clients-de-la-steg-explose/
- 2016-09-06 | media_cloud | STEG-SONEDE: comment alléger les charges sur le citoyen ? | Publisher: realites.com.tn | http://www.realites.com.tn/2016/09/steg-sonede-comment-alleger-les-charges-sur-le-citoyen/

#### PROD-2020-02: production, above expected

- Window: 2019-12 to 2020-02 (2 lead months + 1 anomalous month(s): 2020-02)
- **M2 severity: MODERATE** (max abs STL z = 2.3; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **UNEXPLAINED_BY_AVAILABLE_DRIVERS**

**Climate** temperature anomaly mean 1.3 °C (range 0.4 to 2.0), CDD 1, HDD 428, hot days 0.

**Economy** Brent mean 62.2 USD (YoY 4 %); start-year GDP growth -9.0 %, inflation 5.6 %, unemployment 17.7 %.

European gas price 3.7 USD/MMBtu (YoY -48 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 0% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 293 events, 6 fatalities in the window; 97.7 events/month vs 90.7 in the prior 24 months. Main types: Protests (250), Riots (21), Strategic developments (9). Main regions: Tunis (36), Gafsa (30), Kairouan (29).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2020-02-28 | Le point sur la production américaine d'électricité en 2019 - Connaissance des Énergies (Connaissance des Énergies) [electricity_sector] score 0.42  https://news.google.com/rss/articles/CBMiqAFBVV95cUxQNTJCNHhCdTNzREJrVFpyNjhpV0phY3VnUUYtNno3cmRiLTBXQTVZb19qRHNHSmVGc1JqN3BxLURFaWlHZWxvVjlDYk54TnZ2Z25iUE91Y1VTT0JVNGlmVnpzQ29rTVZHTjlhdnY1RmRab25icGZJbkx4bmEwUjFaOWJGRHZGMEExbmRBTzlUUG12ak5MRlBMM1kzRk5CN3d4YXdsV2xUeTI?oc=5
- 2020-03-09 | CO2 : la production d'électricité a réduit ses émissions de 2 % l'an dernier - Les Echos (Les Echos) [electricity_sector] score 0.39  https://news.google.com/rss/articles/CBMi2wFBVV95cUxQQ1VHWTFFclFMRXRUdXltNWNOZ01kdnlQVTIyVTYzVGZ1RHQ1dS1NYmxPaU9abmtudnZva1hlZUxTaXRVbHltQ25STUt4ZXBfWFhGS05WM0IzR3FfdUYyTVU4RVI1WHY0NjR6YlkydTNTazlOcmJ3RnEzek5WWUo4N1RPWHM4LVNxaUhGNko2bUVjZUc2SktlZkVUZTFZQXBaLUZ0d25Cc3A0REZiWjBxbE9zbUZJRTY4UWo1amdZbHRwaTRkMU5RZ3VQNFU4amVQWTFkaTE0R20xOWs?oc=5
- 2020-02-10 | Le champ Nawara entre production ou test d'installation ! (leconomistemaghrebin.com) [untagged] score 0.39  https://www.leconomistemaghrebin.com/2020/02/10/champ-nawara-entre-production-ou-test-installation/
- 2020-03-17 | Le paiement des factures d'électricité est disponible en ligne (STEG) (leconomistemaghrebin.com) [electricity_sector] score 0.38  https://www.leconomistemaghrebin.com/2020/03/17/paiement-factures-electricite-disponible-ligne-steg/
- 2020-03-30 | démarrage du pompage du gaz vers la STEG (leconomistemaghrebin.com) [electricity_sector, fuel_gas_supply] score 0.37  https://www.leconomistemaghrebin.com/2020/03/30/champ-nawara-demararge-pompage-gaz-vers-steg/
- 2020-03-16 | Coronavirus-STEG: Le paiement des factures d'électricité est disponible en ligne (lapresse.tn) [electricity_sector] score 0.37  https://lapresse.tn/53203/covid-19-le-paiement-des-factures-delectricite-est-disponible-en-ligne-steg/
- 2020-02-22 | STEG : Des coupures d’électricité prévues pour ce dimanche 23 février 2020 à Sousse (gnet.tn) [electricity_outage, electricity_sector] score 0.35  https://news.gnet.tn/steg-des-coupures-delectricite-prevues-pour-ce-dimanche-23-fevrier-2020-a-sousse/
- 2020-03-09 | Un pas de géant vers la commercialisation de piles à combustible résidentielles assurant une production combinée de chaleur et d’électricité - CORDIS (CORDIS) [electricity_sector, heat_cold] score 0.33  https://news.google.com/rss/articles/CBMiyAFBVV95cUxPcnRiYnV0anNtbGRZX3NkX1hLR2JHSmlBMThoYjdySk1FTkNXNXdxeHJGekEyNTlZUklCVEhRWjNxZEZQTzFmS2FPdGRFOHRWQWhxMjFSVkVZRzNoVzRuTUZvTHpjQUFxWkZtVjlRaHBYZFR1ZTVlbEJjWDgzeUdLQjN4eE9EV1hQLVpIaEZjWDREYmVRSlF1dUpZM01NeGdxZldXb1pLenMtUHNtTWx0OTNGVy1JQWJ0Vlo4ZEIxS3ktODFJYzA0WQ?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2019-12-23 | Vers la fin du tarif réglementé de l’électricité pour particuliers ? - Choisir.com (Choisir.com) [law_energy] score 0.34  https://news.google.com/rss/articles/CBMiswFBVV95cUxNa0ZDSXJnSkF0eFlQQWxWLXVXOUtuMDFVb2hzcXppZE1ONTRCcTBYUVktTkZlenBjc1B6QWtCTmk5alg1ZVM3VG9heFRRWndLZWdzR1Ryb0lqT2lsTWtRUWpUcmJ3UzRSXzdHcnBwWV9CRFo3eUlhS3gzeUE0c2xjWmhYY3k5RUFZZ0R2YVlBYmU2Z1h5bzNTcHdPU3BRSXV4bkhfUWp2VnI2NF9URTlFLXR6UQ?oc=5
- headline 2019-10-25 | Une grève des camionneurs amplifie la crise contre le gouvernement au Chili - L’actualité (L’actualité) [regime_politics] score 0.31  https://news.google.com/rss/articles/CBMirwFBVV95cUxOOWlDX3VNU1NLdmJGb0ZoY2NjSHUyU3ljV2h0VFZyNjZYMVRROEZGVlVZRkd2T2lrUU1DSUZKMVE3Y3o0LWpMNXNCRjA2dloxajBra0k3eU5VMWg1WkVONWhtLXo0RnFYTF8xV2pPSjE0c0dvYXdaZThJSnMxWm5DZmxUOEI3T1ZxQ3ZYZElseTdJenp6LUhkMnJadU41Y2JUd2lxeDlSTXkyTlVpZVRz?oc=5
- headline 2019-10-20 | Gouvernement, mais lequel ? (leconomistemaghrebin.com) [regime_politics] score 0.29  https://www.leconomistemaghrebin.com/2019/10/20/gouvernement-mais-lequel/
- headline 2019-12-17 | Taboubi appelle Ennahdha à laisser les coudées franches à Jemli afin qu’il forme son gouvernement (gnet.tn) [regime_politics] score 0.19  https://news.gnet.tn/taboubi-appelle-ennahdha-a-laisser-les-coudees-franches-a-jemli-afin-quil-forme-son-gouvernement/
- headline 2020-03-02 | Habib Ayadi: De l’option à la nécessité d’un gouvernement des compétences (leaders.com.tn) [regime_politics] score 0.19  http://www.leaders.com.tn/article/29265-habib-ayadi-de-l-option-a-la-necessite-d-un-gouvernement-des-competences

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2020-02-28 | google_news_rss | Le point sur la production américaine d'électricité en 2019 - Connaissance des Énergies | Publisher: Connaissance des Énergies | https://news.google.com/rss/articles/CBMiqAFBVV95cUxQNTJCNHhCdTNzREJrVFpyNjhpV0phY3VnUUYtNno3cmRiLTBXQTVZb19qRHNHSmVGc1JqN3BxLURFaWlHZWxvVjlDYk54TnZ2Z25iUE91Y1VTT0JVNGlmVnpzQ29rTVZHTjlhdnY1RmRab25icGZJbkx4bmEwUjFaOWJGRHZGMEExbmRBTzlUUG12ak5MRlBMM1kzRk5CN3d4YXdsV2xUeTI?oc=5
- 2020-03-09 | google_news_rss | CO2 : la production d'électricité a réduit ses émissions de 2 % l'an dernier - Les Echos | Publisher: Les Echos | https://news.google.com/rss/articles/CBMi2wFBVV95cUxQQ1VHWTFFclFMRXRUdXltNWNOZ01kdnlQVTIyVTYzVGZ1RHQ1dS1NYmxPaU9abmtudnZva1hlZUxTaXRVbHltQ25STUt4ZXBfWFhGS05WM0IzR3FfdUYyTVU4RVI1WHY0NjR6YlkydTNTazlOcmJ3RnEzek5WWUo4N1RPWHM4LVNxaUhGNko2bUVjZUc2SktlZkVUZTFZQXBaLUZ0d25Cc3A0REZiWjBxbE9zbUZJRTY4UWo1amdZbHRwaTRkMU5RZ3VQNFU4amVQWTFkaTE0R20xOWs?oc=5
- 2020-02-10 | media_cloud | Le champ Nawara entre production ou test d'installation ! | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/02/10/champ-nawara-entre-production-ou-test-installation/
- 2020-03-17 | media_cloud | Le paiement des factures d'électricité est disponible en ligne (STEG) | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/03/17/paiement-factures-electricite-disponible-ligne-steg/
- 2020-03-30 | media_cloud | démarrage du pompage du gaz vers la STEG | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/03/30/champ-nawara-demararge-pompage-gaz-vers-steg/
- 2020-03-16 | media_cloud | Coronavirus-STEG: Le paiement des factures d'électricité est disponible en ligne | Publisher: lapresse.tn | https://lapresse.tn/53203/covid-19-le-paiement-des-factures-delectricite-est-disponible-en-ligne-steg/
- 2020-02-22 | media_cloud | STEG : Des coupures d’électricité prévues pour ce dimanche 23 février 2020 à Sousse | Publisher: gnet.tn | https://news.gnet.tn/steg-des-coupures-delectricite-prevues-pour-ce-dimanche-23-fevrier-2020-a-sousse/
- 2020-03-09 | google_news_rss | Un pas de géant vers la commercialisation de piles à combustible résidentielles assurant une production combinée de chaleur et d’électricité - CORDIS | Publisher: CORDIS | https://news.google.com/rss/articles/CBMiyAFBVV95cUxPcnRiYnV0anNtbGRZX3NkX1hLR2JHSmlBMThoYjdySk1FTkNXNXdxeHJGekEyNTlZUklCVEhRWjNxZEZQTzFmS2FPdGRFOHRWQWhxMjFSVkVZRzNoVzRuTUZvTHpjQUFxWkZtVjlRaHBYZFR1ZTVlbEJjWDgzeUdLQjN4eE9EV1hQLVpIaEZjWDREYmVRSlF1dUpZM01NeGdxZldXb1pLenMtUHNtTWx0OTNGVy1JQWJ0Vlo4ZEIxS3ktODFJYzA0WQ?oc=5

#### PROD-2021-03: production, above expected

- Window: 2021-01 to 2021-03 (2 lead months + 1 anomalous month(s): 2021-03)
- **M2 severity: MODERATE** (max abs STL z = 2.2; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_OIL_PRICE;PERIOD_CONFOUNDED_GAS_PRICE**

**Climate** temperature anomaly mean 0.9 °C (range -0.5 to 2.1), CDD 9, HDD 410, hot days 0.

**Economy** Brent mean 60.8 USD (YoY 34 %); start-year GDP growth 4.7 %, inflation 5.7 %, unemployment 16.6 %.

European gas price 6.5 USD/MMBtu (YoY 112 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 0% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 451 events, 11 fatalities in the window; 150.3 events/month vs 133.8 in the prior 24 months. Main types: Protests (280), Riots (162), Explosions/Remote violence (5). Main regions: Tunis (63), Kasserine (42), Sidi Bouzid (32).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2021-03-15 | Production électricité : mix énergétique, modes production, tout savoir - Choisir.com (Choisir.com) [electricity_sector] score 0.51  https://news.google.com/rss/articles/CBMitwFBVV95cUxNYThOZndRT1hPOWdTMVA3M3g2a01SWTE2alNRMzd1LTUweTlmMHpKT095RkJmSTg0S2ZxMkNYZHA0SUYtS3RhbjVtVUhmMnVUUmdKbDktV0dFVUU1OVE5TjFid0Fic0p6NGFWNVJkdUp3T0U2M0ZFd3V0dXgwNFJ6TU1NekNSSkFvVXdiUFpMTEdnWUpTV2pBUWNremJsSU5SalZwcWFzd2FCcFp0N0NjYndMSkNaX1k?oc=5
- 2021-02-23 | Record historique pour la production d’électricité renouvelable en 2020 ! - Enedis (Enedis) [electricity_sector] score 0.45  https://news.google.com/rss/articles/CBMitwFBVV95cUxQRkhCUFUzYS1nS2xpb0kzTnpoV1gxUFdFZk1zQlRnVExLWWtvQkdqUGlmdnRqbWhEZkVSWmIyRmVjcElQVS1RVlpvYjRGVlVWZjJEdUN2TXhEMmJjMUJNbFJXMjRENHlKV3RvR3UwOUNXWWRWZm1NQzd0RGxrTjRlUGF3WGlxRTJNaUV1bHFzalRxSGVuVDFvdDAwU2U5ODQ1WUtxREMyMmo1czlhX0EwOW1ZbkhUdkU?oc=5
- 2021-02-24 | Nouveau record pour la production d'électricité renouvelable en 2020 - Batiactu (Batiactu) [electricity_sector] score 0.45  https://news.google.com/rss/articles/CBMilgFBVV95cUxPb0FvVHc3eTJ5UE14RWs3TFNUV0V1TTVCeUZMR3BZeDR5WFFMMmc5OGRxdTFDdkRYLU1fbUZNWnA5R3hyQzNNbTBPUy1MQlc2MmhZd0lDR2o5dVktbk9QeHhlWWY2UFllaW1FSHpOR0Exd1pVWWJHRGp0V1R3cEtWM1hicy0tcGdnY1hrWUtVZ25RZkNsaHc?oc=5
- 2021-04-08 | La sortie du charbon pour la production d’électricité en Allemagne - Connaissance des Énergies (Connaissance des Énergies) [electricity_sector] score 0.43  https://news.google.com/rss/articles/CBMisgFBVV95cUxNSFJVc0lFSWptdFU0LTdON2UtYV9mM3dqT1d6cnlFYTlWT19Ec3RHemJPYVhEZFBtRXZ0MjAtUzZjVTRJVEtNR0s2UExicm5MUlhxXzhUb2t5clpaRnZmVU53bi1TQWV4SVFLMGFTY2hNZEJudWpJS1dReFVycHdlMnBERkx4RHc1M1V3blpnTFgxV2w2d1Y1c0dxT2Ytd2JyeHpSZWxUZ3BoWUxpYl9wbXFn?oc=5
- 2021-01-08 | bientôt, une formation sur la production de l’électricité (leconomistemaghrebin.com) [electricity_sector] score 0.40  https://www.leconomistemaghrebin.com/2021/01/08/energies-renouvelables-bientot-formation-production-lelectricite/
- 2021-03-02 | L’ONU plaide pour l’élimination progressive de la production d’électricité à partir du charbon - UN News (UN News) [electricity_sector] score 0.39  https://news.google.com/rss/articles/CBMiV0FVX3lxTFBzbGVzN29ZbmV5QkhCMDNTMUNHa2xUbmRXbUg0N0FhN2hoNTUxdTB1WkcwdmQ2cFdGd3pIS1RlZzJJUHJjNy1UbHdReWxVdC1sdWdicmpvTQ?oc=5
- 2021-04-11 | Disparition d'Ady Steg - | Fondation Shoah (| Fondation Shoah) [electricity_sector] score 0.36  https://news.google.com/rss/articles/CBMibkFVX3lxTE1wOVVxaDhKbW9nQkRMTmw4RHg1Y2lQS0FIMFh4cFo2V1BDVld2QUtrVFN5MTNKNmQxcU9rVDA5VERSV1dQaWpLSmdWOThZQ0FpbG9odFRoUGJXc0cwMXpBTVRrc1VCVW1Td2JCVnBB?oc=5
- 2021-02-01 | Tunisie : La STEG va exploiter le gazoduc "Tunis-Mabtouh-Bizerte" (realites.com.tn) [electricity_sector, fuel_gas_supply] score 0.35  https://www.realites.com.tn/2021/02/tunisie-la-steg-exploiter-le-gazoduc-tunis-mabtouh-bizerte/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2021-02-03 | Tunisie-FMI | Réaliser des performances, équilibrer les finances publiques (lapresse.tn) [law_money] score 0.47  https://lapresse.tn/86492/tunisie-fmi-realiser-des-performances-equilibrer-les-finances-publiques/
- headline 2021-03-01 | Le gouvernement grec laisse mourir un prisonnier en grève de la faim - Rapports de Force (Rapports de Force) [regime_politics] score 0.26  https://news.google.com/rss/articles/CBMisAFBVV95cUxNU1M4WkV0ZG55Q2h2QUNlR0hkcThmRGFyTlpBWGU0WUl2VThjSGR4dG5SQmFnUEVQRzJWclo2Z3dEQUpmQ0pmOUJLUUM3TU1CODhZdDVKNEd6Wll5a0N0SHFvc2hOaWdVWkQ0UUNrWnZGQ3plcERLVS1mM213Z29kWlo0OXZOb1JqR3VrSmt2ZS1vWDBxUVJtX1hpQi1SNnFkcTNuR19kZnJic1Ftdnh4NQ?oc=5
- headline 2021-04-14 | Tunisie : Après "l’incursion de la police dans les locaux de la TAP, poursuite du sit-in et boycott des activités du gouvernement" (Syndicats) (gnet.tn) [regime_politics] score 0.25  https://news.gnet.tn/tunisie-apres-lincursion-de-la-police-dans-les-locaux-de-la-tap-poursuite-du-sit-in-et-boycott-des-activites-du-gouvernement-syndicats/
- headline 2021-02-01 | Tunisie : Le gouvernement autorise l'installation d'un gazoduc reliant Tunis et Bizerte (kapitalis.com) [regime_politics] score 0.23  http://kapitalis.com/tunisie/2021/02/01/tunisie-le-gouvernement-autorise-linstallation-dun-gazoduc-reliant-tunis-et-bizerte/
- headline 2021-03-03 | Le personnel de la présidence du gouvernement en grève (lapresse.tn) [regime_politics] score 0.22  https://lapresse.tn/89608/le-personnel-de-la-presidence-du-gouvernement-en-greve/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2021-03-15 | google_news_rss | Production électricité : mix énergétique, modes production, tout savoir - Choisir.com | Publisher: Choisir.com | https://news.google.com/rss/articles/CBMitwFBVV95cUxNYThOZndRT1hPOWdTMVA3M3g2a01SWTE2alNRMzd1LTUweTlmMHpKT095RkJmSTg0S2ZxMkNYZHA0SUYtS3RhbjVtVUhmMnVUUmdKbDktV0dFVUU1OVE5TjFid0Fic0p6NGFWNVJkdUp3T0U2M0ZFd3V0dXgwNFJ6TU1NekNSSkFvVXdiUFpMTEdnWUpTV2pBUWNremJsSU5SalZwcWFzd2FCcFp0N0NjYndMSkNaX1k?oc=5
- 2021-02-23 | google_news_rss | Record historique pour la production d’électricité renouvelable en 2020 ! - Enedis | Publisher: Enedis | https://news.google.com/rss/articles/CBMitwFBVV95cUxQRkhCUFUzYS1nS2xpb0kzTnpoV1gxUFdFZk1zQlRnVExLWWtvQkdqUGlmdnRqbWhEZkVSWmIyRmVjcElQVS1RVlpvYjRGVlVWZjJEdUN2TXhEMmJjMUJNbFJXMjRENHlKV3RvR3UwOUNXWWRWZm1NQzd0RGxrTjRlUGF3WGlxRTJNaUV1bHFzalRxSGVuVDFvdDAwU2U5ODQ1WUtxREMyMmo1czlhX0EwOW1ZbkhUdkU?oc=5
- 2021-02-24 | google_news_rss | Nouveau record pour la production d'électricité renouvelable en 2020 - Batiactu | Publisher: Batiactu | https://news.google.com/rss/articles/CBMilgFBVV95cUxPb0FvVHc3eTJ5UE14RWs3TFNUV0V1TTVCeUZMR3BZeDR5WFFMMmc5OGRxdTFDdkRYLU1fbUZNWnA5R3hyQzNNbTBPUy1MQlc2MmhZd0lDR2o5dVktbk9QeHhlWWY2UFllaW1FSHpOR0Exd1pVWWJHRGp0V1R3cEtWM1hicy0tcGdnY1hrWUtVZ25RZkNsaHc?oc=5
- 2021-04-08 | google_news_rss | La sortie du charbon pour la production d’électricité en Allemagne - Connaissance des Énergies | Publisher: Connaissance des Énergies | https://news.google.com/rss/articles/CBMisgFBVV95cUxNSFJVc0lFSWptdFU0LTdON2UtYV9mM3dqT1d6cnlFYTlWT19Ec3RHemJPYVhEZFBtRXZ0MjAtUzZjVTRJVEtNR0s2UExicm5MUlhxXzhUb2t5clpaRnZmVU53bi1TQWV4SVFLMGFTY2hNZEJudWpJS1dReFVycHdlMnBERkx4RHc1M1V3blpnTFgxV2w2d1Y1c0dxT2Ytd2JyeHpSZWxUZ3BoWUxpYl9wbXFn?oc=5
- 2021-01-08 | media_cloud | bientôt, une formation sur la production de l’électricité | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2021/01/08/energies-renouvelables-bientot-formation-production-lelectricite/
- 2021-03-02 | google_news_rss | L’ONU plaide pour l’élimination progressive de la production d’électricité à partir du charbon - UN News | Publisher: UN News | https://news.google.com/rss/articles/CBMiV0FVX3lxTFBzbGVzN29ZbmV5QkhCMDNTMUNHa2xUbmRXbUg0N0FhN2hoNTUxdTB1WkcwdmQ2cFdGd3pIS1RlZzJJUHJjNy1UbHdReWxVdC1sdWdicmpvTQ?oc=5
- 2021-04-11 | google_news_rss | Disparition d'Ady Steg - | Fondation Shoah | Publisher: | Fondation Shoah | https://news.google.com/rss/articles/CBMibkFVX3lxTE1wOVVxaDhKbW9nQkRMTmw4RHg1Y2lQS0FIMFh4cFo2V1BDVld2QUtrVFN5MTNKNmQxcU9rVDA5VERSV1dQaWpLSmdWOThZQ0FpbG9odFRoUGJXc0cwMXpBTVRrc1VCVW1Td2JCVnBB?oc=5
- 2021-02-01 | media_cloud | Tunisie : La STEG va exploiter le gazoduc "Tunis-Mabtouh-Bizerte" | Publisher: realites.com.tn | https://www.realites.com.tn/2021/02/tunisie-la-steg-exploiter-le-gazoduc-tunis-mabtouh-bizerte/

#### PROD-2021-11: production, above expected

- Window: 2021-09 to 2021-11 (2 lead months + 1 anomalous month(s): 2021-11)
- **M2 severity: MODERATE** (max abs STL z = 2.1; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_OIL_PRICE;PERIOD_CONFOUNDED_GAS_PRICE**

**Climate** temperature anomaly mean 0.3 °C (range -1.0 to 2.3), CDD 402, HDD 82, hot days 3.

**Economy** Brent mean 79.7 USD (YoY 93 %); start-year GDP growth 4.7 %, inflation 5.7 %, unemployment 16.6 %.

European gas price 27.2 USD/MMBtu (YoY 495 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 0% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 271 events, 0 fatalities in the window; 90.3 events/month vs 128.3 in the prior 24 months. Main types: Protests (251), Riots (13), Strategic developments (4). Main regions: Tunis (54), Sfax (25), Sidi Bouzid (20).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2021-09-19 | Steg: La production de près de 4 centrales électriques consacrée à la couverture des besoins croissants d'énergie (leconomistemaghrebin.com) [electricity_sector] score 0.52  https://www.leconomistemaghrebin.com/2021/09/19/steg-production-4-centrales-electriques-consacree-couverture-besoins-croissants-energie-lutilisation-climatiseurs/
- 2021-11-24 | Décentraliser la production d’électricité, est-ce plus démocratique ? - Socialter (Socialter) [electricity_sector] score 0.46  https://news.google.com/rss/articles/CBMiigFBVV95cUxNVmplbWY5Vm9OZHplQ1RVNC1QbGJldmFzMDBxd2NCd3RwNGV0bzdHSThPQk03QzMwMlcyV3VqNEJUREQ2aGtYaEVnc0stSkdjVjhTTmtfODBJemVWWXJ6S3FONXg5M2xuTEtYQ2hydVVGRkZ3UUdMZV9UcWg3RVU2cnhkeExlZzFJYUE?oc=5
- 2021-11-13 | La BERD va financer en Tunisie, des projets de production d’énergies renouvelables (realites.com.tn) [law_energy] score 0.45  https://www.realites.com.tn/2021/11/la-berd-va-financer-en-tunisie-des-projets-de-production-denergies-renouvelables/
- 2021-12-21 | Allemagne : production d’électricité renouvelable en baisse en 2021 - Révolution Énergétique (Révolution Énergétique) [electricity_sector] score 0.43  https://news.google.com/rss/articles/CBMirwFBVV95cUxNNHRUY2V5aUFRNmxTa0pULVdhYkZjRWRGdXI4QXBFSXZjS0thUWNtWENiVG5SZEN5MXBYN0tEbkQ1MU5QWnZwd0JsZ3kyTW1HR2Z0YWxUaDBvUWVfRzkyME5mUVdXYXlxMlBOZ2JtSk0yWjFMdUV1WnN3NkZPV0xNelcyZWlERkZmWkh3RzhSbFczd3dzQkNET2FXV01Qd3pVRFY4Y3FiT0hsX3pQSWdr?oc=5
- 2021-12-20 | Allemagne : la production d'électricité d'origine renouvelable en baisse en 2021 - Connaissance des Énergies (Connaissance des Énergies) [electricity_sector] score 0.42  https://news.google.com/rss/articles/CBMiwAFBVV95cUxPYmw0bThWZExjSXNOemxMbXJvd3h5cTJfNXVEWG5PWlhZSFIzc0N2R2wtRnhDaVlDN1p4bEJjREI5UnVwcjVRTEdwRnh0Z2JnbjRuNHNRVkx4MVpLSUxqdjNpbE5zblhDeUVkVUF5NTRWZ3U2dFBkcE9kak1Pc2xFeGlFQWFMal8zanRUQUc3OUFUdkxxRENHekhtek9lbF9xSlJ3a1M2R2p2WkNUc2hKZHViT2FtZk42YlY4US1VWlM?oc=5
- 2021-08-11 | Tunisie : La Consommation d’électricité atteint son pic, la STEG recommande la rationalisation et une climatisation à 26° (gnet.tn) [electricity_sector] score 0.38  https://news.gnet.tn/tunisie-la-consommation-delectricite-atteint-son-pic-la-steg-recommande-la-rationalisation-et-une-climatisation-a-26/
- 2021-11-16 | STEG | La ville de Tajerouine raccordée au gaz naturel (lapresse.tn) [electricity_sector, fuel_gas_supply] score 0.37  https://lapresse.tn/115030/steg-la-ville-de-tajerouine-raccordee-au-gaz-naturel/
- 2021-08-28 | Pour la première fois, la production mondiale d'électricité par le solaire ou l'éolien dépasse celle du nucléaire - NeozOne (NeozOne) [electricity_sector] score 0.35  https://news.google.com/rss/articles/CBMivgFBVV95cUxQUnk0bkJZUHctekVQcVBISUw2M3BjMGJoWVNod1VWY0dmQmozTWFrbzFBdnFuUzRTeW5BRjZVLTBPMW93R1Bndk5zSmFMaUZsdWxYdGYzTDBfU2xveFJ0Zy1pU2dNV29QUzViNkRWeGRRV1FUamxFWnRKb2o1TXdZT21kYXpCNWhnTm5pYjd2ZEYyMjZWQnAxUWxRNnk5eGFyc0laUURTOGRoR1MtNG80Y0syT3FiZjNydDVqRVd3?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2021-11-17 | "Pas besoin de parlement pour avoir une loi de finances (leconomistemaghrebin.com) [law_money, regime_politics] score 0.57  https://www.leconomistemaghrebin.com/2021/11/17/anis-wahabi-besoin-parlement-loi-finances/
- headline 2021-10-02 | Tunisie : la flambée des prix de l’énergie, 1er test pour le gouvernement Bouden (kapitalis.com) [regime_politics] score 0.41  http://kapitalis.com/tunisie/2021/10/02/tunisie-la-flambee-des-prix-de-lenergie-1er-test-pour-le-gouvernement-bouden/
- headline 2021-11-13 | FMI-Tunisie : Les réformes de la dernière chance (realites.com.tn) [law_money] score 0.38  https://www.realites.com.tn/2021/11/fmi-tunisie-les-reformes-de-la-derniere-chance/
- headline 2021-12-03 | Yadh Elloumi : «Kais Saied pourrait bien changer le nom de la Tunisie par décret présidentiel ?» (kapitalis.com) [law_energy] score 0.32  http://kapitalis.com/tunisie/2021/12/03/yadh-elloumi-kais-saied-pourrait-bien-changer-le-nom-de-la-tunisie-par-decret-presidentiel/
- headline 2021-12-16 | Tunisie : Les agents de la Fédération générale de la santé en colère contre le gouvernement Bouden (kapitalis.com) [regime_politics] score 0.29  http://kapitalis.com/tunisie/2021/12/16/tunisie-les-agents-de-la-federation-generale-de-la-sante-en-colere-contre-le-gouvernement-bouden/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2021-09-19 | media_cloud | Steg: La production de près de 4 centrales électriques consacrée à la couverture des besoins croissants d'énergie | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2021/09/19/steg-production-4-centrales-electriques-consacree-couverture-besoins-croissants-energie-lutilisation-climatiseurs/
- 2021-11-24 | google_news_rss | Décentraliser la production d’électricité, est-ce plus démocratique ? - Socialter | Publisher: Socialter | https://news.google.com/rss/articles/CBMiigFBVV95cUxNVmplbWY5Vm9OZHplQ1RVNC1QbGJldmFzMDBxd2NCd3RwNGV0bzdHSThPQk03QzMwMlcyV3VqNEJUREQ2aGtYaEVnc0stSkdjVjhTTmtfODBJemVWWXJ6S3FONXg5M2xuTEtYQ2hydVVGRkZ3UUdMZV9UcWg3RVU2cnhkeExlZzFJYUE?oc=5
- 2021-11-13 | media_cloud | La BERD va financer en Tunisie, des projets de production d’énergies renouvelables | Publisher: realites.com.tn | https://www.realites.com.tn/2021/11/la-berd-va-financer-en-tunisie-des-projets-de-production-denergies-renouvelables/
- 2021-12-21 | google_news_rss | Allemagne : production d’électricité renouvelable en baisse en 2021 - Révolution Énergétique | Publisher: Révolution Énergétique | https://news.google.com/rss/articles/CBMirwFBVV95cUxNNHRUY2V5aUFRNmxTa0pULVdhYkZjRWRGdXI4QXBFSXZjS0thUWNtWENiVG5SZEN5MXBYN0tEbkQ1MU5QWnZwd0JsZ3kyTW1HR2Z0YWxUaDBvUWVfRzkyME5mUVdXYXlxMlBOZ2JtSk0yWjFMdUV1WnN3NkZPV0xNelcyZWlERkZmWkh3RzhSbFczd3dzQkNET2FXV01Qd3pVRFY4Y3FiT0hsX3pQSWdr?oc=5
- 2021-12-20 | google_news_rss | Allemagne : la production d'électricité d'origine renouvelable en baisse en 2021 - Connaissance des Énergies | Publisher: Connaissance des Énergies | https://news.google.com/rss/articles/CBMiwAFBVV95cUxPYmw0bThWZExjSXNOemxMbXJvd3h5cTJfNXVEWG5PWlhZSFIzc0N2R2wtRnhDaVlDN1p4bEJjREI5UnVwcjVRTEdwRnh0Z2JnbjRuNHNRVkx4MVpLSUxqdjNpbE5zblhDeUVkVUF5NTRWZ3U2dFBkcE9kak1Pc2xFeGlFQWFMal8zanRUQUc3OUFUdkxxRENHekhtek9lbF9xSlJ3a1M2R2p2WkNUc2hKZHViT2FtZk42YlY4US1VWlM?oc=5
- 2021-08-11 | media_cloud | Tunisie : La Consommation d’électricité atteint son pic, la STEG recommande la rationalisation et une climatisation à 26° | Publisher: gnet.tn | https://news.gnet.tn/tunisie-la-consommation-delectricite-atteint-son-pic-la-steg-recommande-la-rationalisation-et-une-climatisation-a-26/
- 2021-11-16 | media_cloud | STEG | La ville de Tajerouine raccordée au gaz naturel | Publisher: lapresse.tn | https://lapresse.tn/115030/steg-la-ville-de-tajerouine-raccordee-au-gaz-naturel/
- 2021-08-28 | google_news_rss | Pour la première fois, la production mondiale d'électricité par le solaire ou l'éolien dépasse celle du nucléaire - NeozOne | Publisher: NeozOne | https://news.google.com/rss/articles/CBMivgFBVV95cUxQUnk0bkJZUHctekVQcVBISUw2M3BjMGJoWVNod1VWY0dmQmozTWFrbzFBdnFuUzRTeW5BRjZVLTBPMW93R1Bndk5zSmFMaUZsdWxYdGYzTDBfU2xveFJ0Zy1pU2dNV29QUzViNkRWeGRRV1FUamxFWnRKb2o1TXdZT21kYXpCNWhnTm5pYjd2ZEYyMjZWQnAxUWxRNnk5eGFyc0laUURTOGRoR1MtNG80Y0syT3FiZjNydDVqRVd3?oc=5

#### PROD-2024-08: production, above expected

- Window: 2024-06 to 2024-08 (2 lead months + 1 anomalous month(s): 2024-08)
- **M2 severity: MODERATE** (max abs STL z = 2.1; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **UNEXPLAINED_BY_AVAILABLE_DRIVERS**

**Climate** temperature anomaly mean 1.4 °C (range 1.0 to 1.7), CDD 985, HDD 0, hot days 20.

**Economy** Brent mean 82.6 USD (YoY 3 %); start-year GDP growth 1.6 %, inflation 7.2 %, unemployment 15.3 %.

European gas price 11.2 USD/MMBtu (YoY 8 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 4% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 133 events, 3 fatalities in the window; 44.3 events/month vs 64.2 in the prior 24 months. Main types: Protests (123), Riots (5), Explosions/Remote violence (2). Main regions: Tunis (35), Kairouan (11), Gafsa (7).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2024-07-11 | Tunisie : la production totale d’électricité baisse de 0,5% en mai 2024 (kapitalis.com) [electricity_sector] score 0.50  https://kapitalis.com/tunisie/2024/07/11/tunisie-la-production-totale-delectricite-baisse-de-05-en-mai-2024/
- 2024-06-21 | La production d’électricité - Ministère de la Transition écologique (Ministère de la Transition écologique) [electricity_sector] score 0.46  https://news.google.com/rss/articles/CBMifkFVX3lxTE9tUEFvZjVxUmY1T0xMQXFUTExHNGVZcHN0b2libHlwZUEyb25QelkzSGVNZmFIemxyNXZLTEc0OGl0Z3d2Z2o0NDhhMTRQYlFpZGtycHlIMXVlLXNmYTNQWEh3cmpKTXhqV1RvbFdGVlVkTkh0RVBtNWlhUC14UQ?oc=5
- 2024-09-14 | Baisse de 1 % de la production totale d'électricité à fin juillet 2024 (leconomistemaghrebin.com) [electricity_sector] score 0.41  https://www.leconomistemaghrebin.com/2024/09/14/baisse-de-1-de-la-production-totale-delectricite-a-fin-juillet-2024/
- 2024-07-10 | Baisse de la production tunisienne de pétrole et de gaz (kapitalis.com) [fuel_gas_supply] score 0.39  https://kapitalis.com/tunisie/2024/07/10/baisse-de-la-production-tunisienne-de-petrole-et-de-gaz/
- 2024-09-28 | Coupures d'électricité, ce dimanche, à Monastir : Les zones concernées (Steg) (kapitalis.com) [electricity_outage, electricity_sector] score 0.39  https://kapitalis.com/tunisie/2024/09/28/coupures-delectricite-ce-dimanche-a-monastir-les-zones-concernees-steg/
- 2024-06-14 | Tunisie : la production de pétrole brut chute de 13% (4 mois 2024) (kapitalis.com) [untagged] score 0.38  https://kapitalis.com/tunisie/2024/06/14/tunisie-la-production-de-petrole-brut-chute-de-13-4-mois-2024/
- 2024-07-06 | Steg : Pas de coupures d'électricité à l'Ariana suite au report des travaux (kapitalis.com) [electricity_outage, electricity_sector] score 0.36  https://kapitalis.com/tunisie/2024/07/06/steg-pas-de-coupures-delectricite-a-lariana-suite-au-report-des-travaux/
- 2024-07-01 | Tunisie-Séance unique : Les horaires de la Steg (kapitalis.com) [electricity_sector] score 0.35  https://kapitalis.com/tunisie/2024/07/01/tunisie-seance-unique-les-horaires-de-la-steg/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2024-09-20 | Le tarif d’acheminement de l’électricité (TURPE) augmente le 1er novembre - énergie-info (énergie-info) [law_energy] score 0.45  https://news.google.com/rss/articles/CBMifEFVX3lxTFBWTVdXXzN0WlNWLUF3YXN2eTRVTWFjcDEyZDVvbERlN1ZpeGZCTDNJekgxVEJtWGZkR0JZcE9keV9vSWs1UUZiODdmbTFnUGpDZmYyMG1IVmh1QTdWSTh0ZDlWcEYxX05FcDdKZFY1SXZudm1rZWtFaHJ4WWU?oc=5
- headline 2024-07-02 | L’autorisation de fourniture d’électricité - Le décret tant attendu est paru - Bird & Bird (Bird & Bird) [law_energy] score 0.32  https://news.google.com/rss/articles/CBMixAFBVV95cUxOTW1OcGdXS0dQX3F2THE2Z0h0RUF1V01md2R5aW9ONkk3cnJUbzBQSnNKTnhGak02MjRWemxzWGN1ZGRianU1ZXhVMGxBWWxLT1BrdGlsUDVVRFhQQ0lrZk1pQncxRGdFeENIeldVRlhvdC1kc0JHYy1aMHp6VDZOb0xsbGxvTjFQUE9TRWVPYkpIc0hVeHZUZEEyS0pRZHBPeHpOclhjRkVBU2g0WnJJYlZkd2hReVpFb29wYTJjOF9kYlU0?oc=5
- headline 2024-06-27 | PPA - Vente directe d’électricité par les producteurs : publication du décret du 27 juin 2024 relatif à l'autorisation de fourniture d'électricité - Cabinet Gossement AVOCATS (Cabinet Gossement AVOCATS) [law_energy] score 0.28  https://news.google.com/rss/articles/CBMiigJBVV95cUxNdjFjVkctc3NhOGJTNDlXRHk4OTJzTW9BR0dVNXk3cF9NcXF5TGkzQVhmc3liSjdVZnd1NVFpMkNKZ2FReU1HS3J6QWdBMHJLNTV6d2tDNFk1eE1wQWdVTWJjd2JxbVJ4T2liOEZZTHVreU1TOGs1Vkt1aW1aaFlQb0pzNmpzUm5iMU5sem1aMkQtaXBtdVUxTXMxS3h1MXdZWnRJUTZUVGd0b3JIM1hKOFpqejBHdHdfMVJFT0pRSFZEVDg1ejExaUJmQXlpTUhtNGNNckV3a1lWTXBRc0VyYVJNRkpEZGtxc3VUU09mb1hoNTlhbmQyeS0xWjBZM0stbEh6aXZ1eHhDUQ?oc=5
- headline 2024-07-15 | Prix de l’électricité : le gouvernement renonce à appliquer l’augmentation prévue au premier août - Ouest-France (Ouest-France) [regime_politics] score 0.26  https://news.google.com/rss/articles/CBMimAJBVV95cUxOLV9FMWVKVmstNXQ5TWl3eG9HVkJhU0o0YnNXTkpjdWE1b09FbURyRm9IdGQwd2VDbmw4b3ZzbjRRV0hNUm93aHhBRFJXbG1OdXpVRjRvN2hIcWlTWmhjbVBwTHR1aWRyZEpaUm1Oc3EtTFlZY1BoQTJzTmx5aElTYUFkN1NITkFva2w1UWpKSlZoaWZlelVscVQ0T1gwdXUyTVZDWGphOUJqRUp5RmZITDB3UFM1U0JhSmxpcUFzR2lSMXpTT0NnZnAyZlNhZ1F1Uk9QdDZyQ183Mkl6dnVFclNsZEllZnNyeVQyMWQ3RVpTT2c4YzU2VFFfSWtEREtIckxfVFhCaGVWQXBNV3NJeHBIbm5TN2wy?oc=5
- headline 2024-07-11 | Projet Elmed: Le gouvernement autorise la construction d'une ligne électrique haute tension Tunisie-Italie (gnet.tn) [regime_politics] score 0.21  https://news.gnet.tn/projet-elmed-le-gouvernement-autorise-la-construction-dune-ligne-electrique-haute-tension-tunisie-italie/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2024-07-11 | media_cloud | Tunisie : la production totale d’électricité baisse de 0,5% en mai 2024 | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/07/11/tunisie-la-production-totale-delectricite-baisse-de-05-en-mai-2024/
- 2024-06-21 | google_news_rss | La production d’électricité - Ministère de la Transition écologique | Publisher: Ministère de la Transition écologique | https://news.google.com/rss/articles/CBMifkFVX3lxTE9tUEFvZjVxUmY1T0xMQXFUTExHNGVZcHN0b2libHlwZUEyb25QelkzSGVNZmFIemxyNXZLTEc0OGl0Z3d2Z2o0NDhhMTRQYlFpZGtycHlIMXVlLXNmYTNQWEh3cmpKTXhqV1RvbFdGVlVkTkh0RVBtNWlhUC14UQ?oc=5
- 2024-09-14 | media_cloud | Baisse de 1 % de la production totale d'électricité à fin juillet 2024 | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2024/09/14/baisse-de-1-de-la-production-totale-delectricite-a-fin-juillet-2024/
- 2024-07-10 | media_cloud | Baisse de la production tunisienne de pétrole et de gaz | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/07/10/baisse-de-la-production-tunisienne-de-petrole-et-de-gaz/
- 2024-09-28 | media_cloud | Coupures d'électricité, ce dimanche, à Monastir : Les zones concernées (Steg) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/09/28/coupures-delectricite-ce-dimanche-a-monastir-les-zones-concernees-steg/
- 2024-06-14 | media_cloud | Tunisie : la production de pétrole brut chute de 13% (4 mois 2024) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/06/14/tunisie-la-production-de-petrole-brut-chute-de-13-4-mois-2024/
- 2024-07-06 | media_cloud | Steg : Pas de coupures d'électricité à l'Ariana suite au report des travaux | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/07/06/steg-pas-de-coupures-delectricite-a-lariana-suite-au-report-des-travaux/
- 2024-07-01 | media_cloud | Tunisie-Séance unique : Les horaires de la Steg | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/07/01/tunisie-seance-unique-les-horaires-de-la-steg/

#### PROD-2024-11: production, below expected

- Window: 2024-09 to 2024-11 (2 lead months + 1 anomalous month(s): 2024-11)
- **M2 severity: MODERATE** (max abs STL z = 2.2; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_WEATHER**

**Climate** temperature anomaly mean 1.2 °C (range 0.8 to 1.6), CDD 441, HDD 32, hot days 5.

**Economy** Brent mean 74.7 USD (YoY -16 %); start-year GDP growth 1.6 %, inflation 7.2 %, unemployment 15.3 %.

European gas price 12.9 USD/MMBtu (YoY -4 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 0% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 120 events, 0 fatalities in the window; 40.0 events/month vs 63.4 in the prior 24 months. Main types: Protests (104), Riots (11), Strategic developments (4). Main regions: Tunis (31), Nabeul (13), Kairouan (12).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2024-07-11 | Tunisie : la production totale d’électricité baisse de 0,5% en mai 2024 (kapitalis.com) [electricity_sector] score 0.50  https://kapitalis.com/tunisie/2024/07/11/tunisie-la-production-totale-delectricite-baisse-de-05-en-mai-2024/
- 2024-09-14 | Baisse de 1 % de la production totale d'électricité à fin juillet 2024 (leconomistemaghrebin.com) [electricity_sector] score 0.41  https://www.leconomistemaghrebin.com/2024/09/14/baisse-de-1-de-la-production-totale-delectricite-a-fin-juillet-2024/
- 2024-07-10 | Baisse de la production tunisienne de pétrole et de gaz (kapitalis.com) [fuel_gas_supply] score 0.39  https://kapitalis.com/tunisie/2024/07/10/baisse-de-la-production-tunisienne-de-petrole-et-de-gaz/
- 2024-09-28 | Coupures d'électricité, ce dimanche, à Monastir : Les zones concernées (Steg) (kapitalis.com) [electricity_outage, electricity_sector] score 0.39  https://kapitalis.com/tunisie/2024/09/28/coupures-delectricite-ce-dimanche-a-monastir-les-zones-concernees-steg/
- 2024-11-19 | Une baisse lÃ©gÃ¨re de la production dâ€™Ã©lectricitÃ© en Tunisie Ã fin septembre 2024 (gnet.tn) [untagged] score 0.37  https://news.gnet.tn/une-baisse-legere-de-la-production-delectricite-en-tunisie-a-fin-septembre-2024/
- 2024-07-06 | Steg : Pas de coupures d'électricité à l'Ariana suite au report des travaux (kapitalis.com) [electricity_outage, electricity_sector] score 0.36  https://kapitalis.com/tunisie/2024/07/06/steg-pas-de-coupures-delectricite-a-lariana-suite-au-report-des-travaux/
- 2024-07-01 | Tunisie-Séance unique : Les horaires de la Steg (kapitalis.com) [electricity_sector] score 0.35  https://kapitalis.com/tunisie/2024/07/01/tunisie-seance-unique-les-horaires-de-la-steg/
- 2024-11-22 | Tunisie: Le gouvernement adopte des mesures urgentes pour moderniser la STEG (lapresse.tn) [electricity_sector, regime_politics] score 0.35  https://lapresse.tn/2024/11/22/tunisie-le-gouvernement-adopte-des-mesures-urgentes-pour-moderniser-la-steg/

**Policy, law and regime**
- 2024-10-06 [regime] Presidential election (reference list, UNVERIFIED)
- headline 2024-11-15 | Loi de finances 2025 (realites.com.tn) [law_money] score 0.70  https://realites.com.tn/fr/loi-de-finances-2025-un-budget-ambitieux-pour-relancer-lindustrie-nationale/
- headline 2024-09-20 | Le tarif d’acheminement de l’électricité (TURPE) augmente le 1er novembre - énergie-info (énergie-info) [law_energy] score 0.45  https://news.google.com/rss/articles/CBMifEFVX3lxTFBWTVdXXzN0WlNWLUF3YXN2eTRVTWFjcDEyZDVvbERlN1ZpeGZCTDNJekgxVEJtWGZkR0JZcE9keV9vSWs1UUZiODdmbTFnUGpDZmYyMG1IVmh1QTdWSTh0ZDlWcEYxX05FcDdKZFY1SXZudm1rZWtFaHJ4WWU?oc=5
- headline 2024-10-17 | La CRE consulte sur le futur tarif d’utilisation des réseaux publics d’électricité (TURPE 7) – transport et distribution – pour la période 2025-2028 - Commission de régulation de l'énergie | CRE (Commission de régulation de l'énergie | CRE) [law_energy] score 0.34  https://news.google.com/rss/articles/CBMinAJBVV95cUxQZWtYdGVvM3dRWEpXMGRzWDVaWDdOMVdVZ3FlbTZZX1phaDN2REZ0djQwbUVVZVNUYXJORHkyVkhwd3BGcklscmRFMW13VlZoRlUwUFdLUm82bXNDajl0ODdyd19qRHVfWjJZZldsbWxIWHZuc2s2Nnhla2oxMjVIckdEUTZHbTZTRHlTbWF2YXRhTXlLb01IWHZjQVNsUU5ITWlGak9PR1ZTcVB0MUptUWcyOGJuVjdZUEk4TkRoZ2pmamFJSFpMSHFBWF9HdkoyeUo5QUxCUkl6azNVT3UzeDJpWmlibXVNTXdybGtpVmU4amY4QUdEN1V5enlCNTR5TG9sN1o1elJudzdja2ZMdEM2T2l4VmNab1JOWg?oc=5
- headline 2024-07-02 | L’autorisation de fourniture d’électricité - Le décret tant attendu est paru - Bird & Bird (Bird & Bird) [law_energy] score 0.32  https://news.google.com/rss/articles/CBMixAFBVV95cUxOTW1OcGdXS0dQX3F2THE2Z0h0RUF1V01md2R5aW9ONkk3cnJUbzBQSnNKTnhGak02MjRWemxzWGN1ZGRianU1ZXhVMGxBWWxLT1BrdGlsUDVVRFhQQ0lrZk1pQncxRGdFeENIeldVRlhvdC1kc0JHYy1aMHp6VDZOb0xsbGxvTjFQUE9TRWVPYkpIc0hVeHZUZEEyS0pRZHBPeHpOclhjRkVBU2g0WnJJYlZkd2hReVpFb29wYTJjOF9kYlU0?oc=5
- headline 2024-11-22 | Tunisie: Le gouvernement adopte des mesures urgentes pour moderniser la STEG (lapresse.tn) [regime_politics] score 0.29  https://lapresse.tn/2024/11/22/tunisie-le-gouvernement-adopte-des-mesures-urgentes-pour-moderniser-la-steg/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2024-07-11 | media_cloud | Tunisie : la production totale d’électricité baisse de 0,5% en mai 2024 | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/07/11/tunisie-la-production-totale-delectricite-baisse-de-05-en-mai-2024/
- 2024-09-14 | media_cloud | Baisse de 1 % de la production totale d'électricité à fin juillet 2024 | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2024/09/14/baisse-de-1-de-la-production-totale-delectricite-a-fin-juillet-2024/
- 2024-07-10 | media_cloud | Baisse de la production tunisienne de pétrole et de gaz | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/07/10/baisse-de-la-production-tunisienne-de-petrole-et-de-gaz/
- 2024-09-28 | media_cloud | Coupures d'électricité, ce dimanche, à Monastir : Les zones concernées (Steg) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/09/28/coupures-delectricite-ce-dimanche-a-monastir-les-zones-concernees-steg/
- 2024-11-19 | media_cloud | Une baisse lÃ©gÃ¨re de la production dâ€™Ã©lectricitÃ© en Tunisie Ã fin septembre 2024 | Publisher: gnet.tn | https://news.gnet.tn/une-baisse-legere-de-la-production-delectricite-en-tunisie-a-fin-septembre-2024/
- 2024-07-06 | media_cloud | Steg : Pas de coupures d'électricité à l'Ariana suite au report des travaux | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/07/06/steg-pas-de-coupures-delectricite-a-lariana-suite-au-report-des-travaux/
- 2024-07-01 | media_cloud | Tunisie-Séance unique : Les horaires de la Steg | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/07/01/tunisie-seance-unique-les-horaires-de-la-steg/
- 2024-11-22 | media_cloud | Tunisie: Le gouvernement adopte des mesures urgentes pour moderniser la STEG | Publisher: lapresse.tn | https://lapresse.tn/2024/11/22/tunisie-le-gouvernement-adopte-des-mesures-urgentes-pour-moderniser-la-steg/

#### PROD-2025-06: production, above expected

- Window: 2025-04 to 2025-06 (2 lead months + 1 anomalous month(s): 2025-06)
- **M2 severity: MODERATE** (max abs STL z = 2.8; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_WEATHER**

**Climate** temperature anomaly mean 1.4 °C (range 0.6 to 2.4), CDD 448, HDD 28, hot days 4.

**Economy** Brent mean 68.0 USD (YoY -20 %); start-year GDP growth 2.5 %, inflation 5.2 %, unemployment 15.1 %.

European gas price 11.9 USD/MMBtu (YoY 19 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 7% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 167 events, 0 fatalities in the window; 55.7 events/month vs 53.6 in the prior 24 months. Main types: Protests (152), Riots (10), Strategic developments (4). Main regions: Tunis (40), Sidi Bouzid (15), Sfax (11).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2025-04-20 | la production d’électricité en Tunisie augmente de 2 % à fin février 2025 (lapresse.tn) [electricity_sector] score 0.50  https://lapresse.tn/2025/04/20/energie-la-production-delectricite-en-tunisie-augmente-de-2-a-fin-fevrier-2025/
- 2025-06-14 | Coupures d’électricité le 15 juin : Les zones concernées (Steg) (kapitalis.com) [electricity_outage, electricity_sector] score 0.40  https://kapitalis.com/tunisie/2025/06/14/coupures-delectricite-le-15-juin-les-zones-concernees-steg/
- 2025-04-28 | l’état d’urgence déclaré après une vaste panne d’électricité (lapresse.tn) [electricity_outage, electricity_sector] score 0.38  https://lapresse.tn/2025/04/28/espagne-letat-durgence-declare-apres-une-vaste-panne-delectricite/
- 2025-04-29 | Panne d'électricité géante: l'électricité presque entièrement rétablie en Espagne et au Portugal - BFM (BFM) [electricity_outage, electricity_sector] score 0.35  https://news.google.com/rss/articles/CBMi9wFBVV95cUxNUUQzUmowcEZqSF9CUDVjUHdKRGFYRkstd2RlbW9fZjBxRFh1VUlVRHJrSVNUb2JrMUtXV3NqYnNqQS0tMmZGT1FvcUc2QVJIeGFSRFAtRFNnRDA3ZE5DWkEyX2hma3ZWNTBmYjluOE5CbUYzaTdtdUxaajZKMVdIM29vM0hWdDFPek5ya19sRTV2X09UQmZNdUtRWjVCeHhMRi0wdVlxRHhUbW44TDJYa1JiZ1JLZ1g0Q2FXeThrb0hSTGZTN1A4VlVKcmxCLUtIWS16UWlyZU82djJ4M2oxVTBCWVF2Wk9Hcl9PWUFqWllOOTJEWjdz?oc=5
- 2025-04-30 | Une panne d'électricité majeure est-elle possible en France ? - Euronews.com (Euronews.com) [electricity_outage, electricity_sector] score 0.35  https://news.google.com/rss/articles/CBMiwwFBVV95cUxNb18za20yNEJqX3BLcVZFZlpxT1hGR0JwbC1NQXZKREdtMXpBZGgzWWJLWmRfb25XaUxpWHBIMkJaY3BORGJKNTdJenFRZi1oZkpjOFp5cHBVbVphTUgzTXZ0TlRyRVRDSURZVUcwZWdMay1XcUNhel9TcnVMTzBOR2QyYW5kWGdjYkkxSWQ3bTNOT1pibFVvaTJVX1FHQ1hNWmwtaWdHNXZ4NkszNjQtVEJseml5eDEwSE5MOXRvQU1nTmM?oc=5
- 2025-04-30 | La STEG prévient d’interruptions de courant dans cette ville (realites.com.tn) [electricity_sector] score 0.35  https://realites.com.tn/fr/la-steg-previent-dinterruptions-de-courant-dans-cette-ville/
- 2025-05-23 | La STEG lance un plan d’allègement des dettes (leconomistemaghrebin.com) [electricity_sector, law_money] score 0.32  https://www.leconomistemaghrebin.com/2025/05/23/soulagement-agriculteurs-steg-dettes/
- 2025-04-16 | Porto Rico plongé dans le noir après une nouvelle panne massive d’électricité - Ouest-France (Ouest-France) [electricity_outage, electricity_sector] score 0.32  https://news.google.com/rss/articles/CBMi7wFBVV95cUxPZ2I2aGpTYVN5MndFNHhxT1V4WTNLQTJMUnQxS0VrSEZsdE1wU2NweTh3N2dRNm51Z3l4YXdRQVQ3bXVZV0NMS2Q0dF9mLXcxZ2RIUTk1RUZjbUE4QmltdEI0SFMwelVISEdyZzYtWV94b0NzNW03OERqVE85NWJIUER1Unk0bDVsMkppVGY5QjVHY0VoMXZuSkJ3TWxMc1hRNWw5U2J5NmRhTGFnTk5IZXN2M3h3TU9kTDNTQWwyNDJDZGx5WTJsNW1QNGVSdldQWGs2YlJFLXo0NXlBelhLb0xXR0xWdEdDcmRoQ1M5Yw?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2025-04-22 | FMI: Perspectives économiques contrastées pour la Tunisie et ses voisins en 2025 (realites.com.tn) [law_money] score 0.27  https://realites.com.tn/fr/fmi-perspectives-economiques-contrastees-pour-la-tunisie-et-ses-voisins-en-2025/
- headline 2025-05-31 | Déficit énergétique: 10,8 milliards de dinars en 2024 en Tunisie (lapresse.tn) [law_money] score 0.16  https://lapresse.tn/2025/05/31/deficit-energetique-108-milliards-de-dinars-en-2024-en-tunisie/
- headline 2025-04-15 | des créances clients de plus de 4 milliards de dinars (lapresse.tn) [law_money] score 0.14  https://lapresse.tn/2025/04/15/steg-des-creances-clients-de-plus-de-4-milliards-de-dinars/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2025-04-20 | media_cloud | la production d’électricité en Tunisie augmente de 2 % à fin février 2025 | Publisher: lapresse.tn | https://lapresse.tn/2025/04/20/energie-la-production-delectricite-en-tunisie-augmente-de-2-a-fin-fevrier-2025/
- 2025-06-14 | media_cloud | Coupures d’électricité le 15 juin : Les zones concernées (Steg) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2025/06/14/coupures-delectricite-le-15-juin-les-zones-concernees-steg/
- 2025-04-28 | media_cloud | l’état d’urgence déclaré après une vaste panne d’électricité | Publisher: lapresse.tn | https://lapresse.tn/2025/04/28/espagne-letat-durgence-declare-apres-une-vaste-panne-delectricite/
- 2025-04-29 | google_news_rss | Panne d'électricité géante: l'électricité presque entièrement rétablie en Espagne et au Portugal - BFM | Publisher: BFM | https://news.google.com/rss/articles/CBMi9wFBVV95cUxNUUQzUmowcEZqSF9CUDVjUHdKRGFYRkstd2RlbW9fZjBxRFh1VUlVRHJrSVNUb2JrMUtXV3NqYnNqQS0tMmZGT1FvcUc2QVJIeGFSRFAtRFNnRDA3ZE5DWkEyX2hma3ZWNTBmYjluOE5CbUYzaTdtdUxaajZKMVdIM29vM0hWdDFPek5ya19sRTV2X09UQmZNdUtRWjVCeHhMRi0wdVlxRHhUbW44TDJYa1JiZ1JLZ1g0Q2FXeThrb0hSTGZTN1A4VlVKcmxCLUtIWS16UWlyZU82djJ4M2oxVTBCWVF2Wk9Hcl9PWUFqWllOOTJEWjdz?oc=5
- 2025-04-30 | google_news_rss | Une panne d'électricité majeure est-elle possible en France ? - Euronews.com | Publisher: Euronews.com | https://news.google.com/rss/articles/CBMiwwFBVV95cUxNb18za20yNEJqX3BLcVZFZlpxT1hGR0JwbC1NQXZKREdtMXpBZGgzWWJLWmRfb25XaUxpWHBIMkJaY3BORGJKNTdJenFRZi1oZkpjOFp5cHBVbVphTUgzTXZ0TlRyRVRDSURZVUcwZWdMay1XcUNhel9TcnVMTzBOR2QyYW5kWGdjYkkxSWQ3bTNOT1pibFVvaTJVX1FHQ1hNWmwtaWdHNXZ4NkszNjQtVEJseml5eDEwSE5MOXRvQU1nTmM?oc=5
- 2025-04-30 | media_cloud | La STEG prévient d’interruptions de courant dans cette ville | Publisher: realites.com.tn | https://realites.com.tn/fr/la-steg-previent-dinterruptions-de-courant-dans-cette-ville/
- 2025-05-23 | media_cloud | La STEG lance un plan d’allègement des dettes | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2025/05/23/soulagement-agriculteurs-steg-dettes/
- 2025-04-16 | google_news_rss | Porto Rico plongé dans le noir après une nouvelle panne massive d’électricité - Ouest-France | Publisher: Ouest-France | https://news.google.com/rss/articles/CBMi7wFBVV95cUxPZ2I2aGpTYVN5MndFNHhxT1V4WTNLQTJMUnQxS0VrSEZsdE1wU2NweTh3N2dRNm51Z3l4YXdRQVQ3bXVZV0NMS2Q0dF9mLXcxZ2RIUTk1RUZjbUE4QmltdEI0SFMwelVISEdyZzYtWV94b0NzNW03OERqVE85NWJIUER1Unk0bDVsMkppVGY5QjVHY0VoMXZuSkJ3TWxMc1hRNWw5U2J5NmRhTGFnTk5IZXN2M3h3TU9kTDNTQWwyNDJDZGx5WTJsNW1QNGVSdldQWGs2YlJFLXo0NXlBelhLb0xXR0xWdEdDcmRoQ1M5Yw?oc=5

### WEAK anomalies (4)

#### PROD-2016-12: production, below expected

- Window: 2016-10 to 2016-12 (2 lead months + 1 anomalous month(s): 2016-12)
- **M2 severity: WEAK** (max abs STL z = 1.5; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_WEATHER**

**Climate** temperature anomaly mean 1.2 °C (range 1.0 to 1.5), CDD 187, HDD 173, hot days 0.

**Economy** Brent mean 49.2 USD (YoY 15 %); start-year GDP growth 1.1 %, inflation 3.6 %, unemployment 15.6 %.

European gas price 5.5 USD/MMBtu (YoY -1 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 0% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 164 events, 4 fatalities in the window; 54.7 events/month vs 46.1 in the prior 24 months. Main types: Protests (124), Riots (20), Explosions/Remote violence (10). Main regions: Tunis (37), Medenine (25), Kasserine (20).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2016-12-03 | STEG: Kasserine privée d’électricité, demain (realites.com.tn) [electricity_sector] score 0.47  http://www.realites.com.tn/2016/12/steg-kasserine-privee-delectricite-demain/?pk_campaign=feed&pk_kwd=steg-kasserine-privee-delectricite-demain
- 2016-12-20 | Exercice national de sûreté nucléaire au Centre nucléaire de production d’électricité (CNPE) de Cruas-Meysse - www.ardeche.gouv.fr (www.ardeche.gouv.fr) [electricity_sector] score 0.36  https://news.google.com/rss/articles/CBMiwAJBVV95cUxNd1pWLWVMUHFpUnVhdnh4alVyZlBoNlJobWRoZkg4Mnl4aE9Zam5XTVlOSENMc1kxaWhUd1g5eHBITWxIdW9NUm1HX3hkbW5zSFpnVk9YUmpOSmhQMkZueW5DU0tiX0RORGFLUERMWjB3WUNlcTZ5VzIxTnRmQ183ZVlTYXpVX3pBSklXM0VQVkEwcHNBU1JHTlNBU3NCd3pnTm9pWkpFRnl1RF82alhiX1RNMGM0VGFaSXI4OXJFdzJZSkdKYVFGMHN5VGtuVzMyYWVXRklLbk9tbU9uRmQwVllkZE9iUEJIR0ZYcGVpN2wzZURqN0g3WUxQclJBcjdoYS1NYnpaNnR5QlNsc0ZrVEhIMDRXN3Z0cFB3SUNENUI0X3lqRjFjN3RNYUpPTEg0RFdUdjZiN0VqX1pLcHhTZA?oc=5
- 2016-11-03 | La STEG sous le poids d’une dette astronomique (realites.com.tn) [electricity_sector, law_money] score 0.32  http://www.realites.com.tn/2016/11/la-steg-sous-le-poids-dune-dette-astronomique/?pk_campaign=feed&pk_kwd=la-steg-sous-le-poids-dune-dette-astronomique
- 2016-12-25 | Nouveau PDG pour la STEG (realites.com.tn) [electricity_sector] score 0.29  http://www.realites.com.tn/2016/12/la-steg-a-son-nouveau-pdg/?pk_campaign=feed&pk_kwd=la-steg-a-son-nouveau-pdg
- 2016-09-06 | STEG-SONEDE: comment alléger les charges sur le citoyen ? (realites.com.tn) [electricity_sector] score 0.24  http://www.realites.com.tn/2016/09/steg-sonede-comment-alleger-les-charges-sur-le-citoyen/
- 2016-08-06 | installation d’une centrale photovoltaïque début 2017 (realites.com.tn) [untagged] score 0.24  http://www.realites.com.tn/2016/11/tozeur-vers-linstallation-dune-centrale-photovoltaique-debut-2017/?pk_campaign=feed&pk_kwd=tozeur-vers-linstallation-dune-centrale-photovoltaique-debut-2017
- 2016-08-13 | Ce lampadaire intelligent peut réduire de 40% notre facture d’électricité collective - Mr Mondialisation (Mr Mondialisation) [electricity_sector] score 0.23  https://news.google.com/rss/articles/CBMiYkFVX3lxTE1PY1huRlhQal9GTjVZVVJXSWtUVnpFek9vbkNxUnQ2U2xiOU9PaU5GZzlLcEJvcXZOMTRHSVF4cERVal9HRW9HUFV0VTByN2RtSWVNYjctaVJFb0xBcFJYWlZn?oc=5
- 2016-11-07 | AHA 2016 : les études attendues par le Pr Gabriel Steg - Medscape (Medscape) [electricity_sector] score 0.22  https://news.google.com/rss/articles/CBMiXkFVX3lxTE1YNkJ6VlV0Y2doUjZSR0N0b1M2RGRoczJraDl5QW1ka0hibjhSUHo5SlpJT1BqdkpSdVhfcHdWVjJXNy15eFVKdWxDekViZVRwbVI1RGRLSENZTTQ1dXc?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2016-12-03 | Loi de finances 2017 (realites.com.tn) [law_money] score 0.70  http://www.realites.com.tn/2016/12/loi-de-finances-2017-les-avocats-encore-en-rogne/?pk_campaign=feed&pk_kwd=loi-de-finances-2017-les-avocats-encore-en-rogne
- headline 2016-12-13 | Adoption de la loi de Finances 2017 … Et après ! (realites.com.tn) [law_money] score 0.58  http://www.realites.com.tn/2016/12/adoption-de-la-loi-de-finances-2017-et-apres/?pk_campaign=feed&pk_kwd=adoption-de-la-loi-de-finances-2017-et-apres
- headline 2016-12-03 | Accord gouvernement-UGTT: le FMI serait-il contre? (realites.com.tn) [law_money, regime_politics] score 0.34  http://www.realites.com.tn/2016/12/accord-gouvernement-ugtt-le-fmi-serait-il-contre/?pk_campaign=feed&pk_kwd=accord-gouvernement-ugtt-le-fmi-serait-il-contre
- headline 2016-11-04 | des factures « électrisantes » faute de subvention de l’Etat (realites.com.tn) [law_money] score 0.32  http://www.realites.com.tn/2017/07/steg-des-factures-electrisantes-faute-de-subvention-de-letat/
- headline 2016-12-21 | Le spectre de la grève hante le gouvernement (realites.com.tn) [regime_politics] score 0.22  http://www.realites.com.tn/2016/12/un-spectre-hante-le-gouvernement-le-spectre-de-la-greve/?pk_campaign=feed&pk_kwd=un-spectre-hante-le-gouvernement-le-spectre-de-la-greve

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2016-12-03 | media_cloud | STEG: Kasserine privée d’électricité, demain | Publisher: realites.com.tn | http://www.realites.com.tn/2016/12/steg-kasserine-privee-delectricite-demain/?pk_campaign=feed&pk_kwd=steg-kasserine-privee-delectricite-demain
- 2016-12-20 | google_news_rss | Exercice national de sûreté nucléaire au Centre nucléaire de production d’électricité (CNPE) de Cruas-Meysse - www.ardeche.gouv.fr | Publisher: www.ardeche.gouv.fr | https://news.google.com/rss/articles/CBMiwAJBVV95cUxNd1pWLWVMUHFpUnVhdnh4alVyZlBoNlJobWRoZkg4Mnl4aE9Zam5XTVlOSENMc1kxaWhUd1g5eHBITWxIdW9NUm1HX3hkbW5zSFpnVk9YUmpOSmhQMkZueW5DU0tiX0RORGFLUERMWjB3WUNlcTZ5VzIxTnRmQ183ZVlTYXpVX3pBSklXM0VQVkEwcHNBU1JHTlNBU3NCd3pnTm9pWkpFRnl1RF82alhiX1RNMGM0VGFaSXI4OXJFdzJZSkdKYVFGMHN5VGtuVzMyYWVXRklLbk9tbU9uRmQwVllkZE9iUEJIR0ZYcGVpN2wzZURqN0g3WUxQclJBcjdoYS1NYnpaNnR5QlNsc0ZrVEhIMDRXN3Z0cFB3SUNENUI0X3lqRjFjN3RNYUpPTEg0RFdUdjZiN0VqX1pLcHhTZA?oc=5
- 2016-11-03 | media_cloud | La STEG sous le poids d’une dette astronomique | Publisher: realites.com.tn | http://www.realites.com.tn/2016/11/la-steg-sous-le-poids-dune-dette-astronomique/?pk_campaign=feed&pk_kwd=la-steg-sous-le-poids-dune-dette-astronomique
- 2016-12-25 | media_cloud | Nouveau PDG pour la STEG | Publisher: realites.com.tn | http://www.realites.com.tn/2016/12/la-steg-a-son-nouveau-pdg/?pk_campaign=feed&pk_kwd=la-steg-a-son-nouveau-pdg
- 2016-09-06 | media_cloud | STEG-SONEDE: comment alléger les charges sur le citoyen ? | Publisher: realites.com.tn | http://www.realites.com.tn/2016/09/steg-sonede-comment-alleger-les-charges-sur-le-citoyen/
- 2016-08-06 | media_cloud | installation d’une centrale photovoltaïque début 2017 | Publisher: realites.com.tn | http://www.realites.com.tn/2016/11/tozeur-vers-linstallation-dune-centrale-photovoltaique-debut-2017/?pk_campaign=feed&pk_kwd=tozeur-vers-linstallation-dune-centrale-photovoltaique-debut-2017
- 2016-08-13 | google_news_rss | Ce lampadaire intelligent peut réduire de 40% notre facture d’électricité collective - Mr Mondialisation | Publisher: Mr Mondialisation | https://news.google.com/rss/articles/CBMiYkFVX3lxTE1PY1huRlhQal9GTjVZVVJXSWtUVnpFek9vbkNxUnQ2U2xiOU9PaU5GZzlLcEJvcXZOMTRHSVF4cERVal9HRW9HUFV0VTByN2RtSWVNYjctaVJFb0xBcFJYWlZn?oc=5
- 2016-11-07 | google_news_rss | AHA 2016 : les études attendues par le Pr Gabriel Steg - Medscape | Publisher: Medscape | https://news.google.com/rss/articles/CBMiXkFVX3lxTE1YNkJ6VlV0Y2doUjZSR0N0b1M2RGRoczJraDl5QW1ka0hibjhSUHo5SlpJT1BqdkpSdVhfcHdWVjJXNy15eFVKdWxDekViZVRwbVI1RGRLSENZTTQ1dXc?oc=5

#### PROD-2019-10: production, above expected

- Window: 2019-08 to 2019-10 (2 lead months + 1 anomalous month(s): 2019-10)
- **M2 severity: WEAK** (max abs STL z = 1.3; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **UNEXPLAINED_BY_AVAILABLE_DRIVERS**

**Climate** temperature anomaly mean 0.6 °C (range 0.3 to 1.0), CDD 722, HDD 1, hot days 8.

**Economy** Brent mean 60.5 USD (YoY -22 %); start-year GDP growth 1.6 %, inflation 6.7 %, unemployment 17.2 %.

European gas price 4.3 USD/MMBtu (YoY -51 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 4% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 299 events, 9 fatalities in the window; 99.7 events/month vs 82.3 in the prior 24 months. Main types: Protests (263), Riots (25), Battles (6). Main regions: Kairouan (39), Gafsa (35), Tunis (33).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2019-06-25 | Gaz et électricité : la STEG aurait augmenté ses tarifs (realites.com.tn) [electricity_sector, fuel_gas_supply, law_energy] score 0.51  https://www.realites.com.tn/2019/06/gaz-et-electricite-la-steg-aurait-augmente-ses-tarifs/
- 2019-06-25 | La STEG revoit à la hausse les tarifs de l’électricité et du gaz de 12 à 15 % (gnet.tn) [electricity_sector, fuel_gas_supply, law_energy] score 0.35  https://news.gnet.tn/la-steg-revoit-a-la-hausse-les-tarifs-de-lelectricite-et-du-gaz-de-12-a-15/
- 2019-07-14 | New York : panne d'électricité géante, Times Square plongé dans le noir - Actu.fr (Actu.fr) [electricity_outage, electricity_sector] score 0.33  https://news.google.com/rss/articles/CBMiogFBVV95cUxQVS1ORUdWR0MxZ2pIdWJodU9MNWVFejlpdC1ERW85OTdxc2F6NkJ0bzJuZDRndDhzUU5UUFlaTWlSZUhDVzRIbmc0cFllYUY1LV9ackF1TWRnOTFQUWNzcTBMZXBNSU5EYUduRzlxYzZXcERzcWs5ZmZMSE5vZU95SGVKZE9KWXdDc3RSeWhhX0VEN0NXN3p6VndUWWxhNnFGcVE?oc=5
- 2019-08-12 | Coupures d'électricité au jour de l'Aïd Al Idha : tout sera rétabli ce lundi selon la STEG (realites.com.tn) [electricity_outage, electricity_sector] score 0.32  https://www.realites.com.tn/2019/08/coupures-delectricite-au-jour-de-laid-al-idha-tout-sera-retabli-ce-lundi-selon-la-steg/
- 2019-07-10 | Pic de chaleur : après la SONEDE, la STEG appelle à éviter la sur-consommation d'électricité (realites.com.tn) [electricity_sector, heat_cold] score 0.32  https://www.realites.com.tn/2019/07/pic-de-chaleur-apres-la-sonede-la-steg-appelle-a-eviter-la-sur-consommation-delectricite/
- 2019-09-18 | Gestion des déchets et production d’électricité en Afrique : l’incinération au service de la ville durable - l'Institut français des relations internationales (IFRI) (l'Institut français des relations internationales (IFRI)) [electricity_sector] score 0.32  https://news.google.com/rss/articles/CBMiuwFBVV95cUxPT1dNWG9vdHdycVVlUm8yelBHVUdxUEk2cHF2d0ZhVnpSMmJjVnhXZWhoLThuOU44TzlCdzA1ZnRoWW1YczhNMTE4MnhQdGN3T3lGaHhjRzVSU0hxdUx2RTlaVzd3S0ZSMHcxcEtrWG1USTBkU3pQYUpOTXN2Z1IxRUhLSDF2U2RJZ1hvcDRyeUtBQkVxRUhmazFmWGlxU2g0RjYwaUl6ZVgwT1NySG85TFdmNEFRRWttbHZn?oc=5
- 2019-07-14 | VIDÉO - New York : une panne d électricité géante plonge Times Square dans le noir - RTL (RTL) [electricity_outage, electricity_sector] score 0.32  https://news.google.com/rss/articles/CBMixgFBVV95cUxQQTRzSWJldUk2akllbXphdmtkN0xWWFR2MWpQMEdXeWw4UWJqRGp3cFJqbWdRYWxYM0N2ME5YeVRoclB0TG5BVXltSjR6QmYtUXdhdVZVLVRJOTFtTnlwRmJ2UlFXdnRodFpZY0tTbVFNS1AtaTB0S1JLMEs1bWZsX1JoZE1FR2R6UmlqUEVjNTRVRnBaTWVQTklibEM5ZnkzQ3RaUUJtME1HcU5zekxRSVE2VkgxdGRYY2NpMzNVdVIzYmVzbnc?oc=5
- 2019-07-14 | New York : panne d'électricité géante, Times Square plongé dans le noir - Le Point (Le Point) [electricity_outage, electricity_sector] score 0.32  https://news.google.com/rss/articles/CBMiwAFBVV95cUxQMkFKNlNVT1huV09aWUZYOUsxWGNQREtEbERrYVpiekgwanpFbWd3YnBlQTBXRTUyZkk1OFIzeDctTmNPQ1VJUm80UmlrcnlYa2s0NkoycWlvOTFiX2syMDEyaG5wby1FNmNOaXE4emdMbVVwMkZzV3FtdVVHZ2tOdDBHWUhkOTZBaGZmRTYyTlJYUTVfV3B5SW13NkVCeTFTeWpUbElIS0M0dlhVa2J4bWZRa1B2WTN3R3FRc3lYZUU?oc=5

**Policy, law and regime**
- 2019-10-13 [regime] Presidential runoff (Saied elected) (reference list, UNVERIFIED)
- headline 2019-10-25 | Une grève des camionneurs amplifie la crise contre le gouvernement au Chili - L’actualité (L’actualité) [regime_politics] score 0.31  https://news.google.com/rss/articles/CBMirwFBVV95cUxOOWlDX3VNU1NLdmJGb0ZoY2NjSHUyU3ljV2h0VFZyNjZYMVRROEZGVlVZRkd2T2lrUU1DSUZKMVE3Y3o0LWpMNXNCRjA2dloxajBra0k3eU5VMWg1WkVONWhtLXo0RnFYTF8xV2pPSjE0c0dvYXdaZThJSnMxWm5DZmxUOEI3T1ZxQ3ZYZElseTdJenp6LUhkMnJadU41Y2JUd2lxeDlSTXkyTlVpZVRz?oc=5
- headline 2019-07-31 | Évolution des tarifs réglementés de vente d’électricité et de gaz naturel au 1er août 2019 - énergie-info (énergie-info) [law_energy] score 0.29  https://news.google.com/rss/articles/CBMiugFBVV95cUxPSVRBRnpfYURub1l6Ty15Tl9VcW12WXV4RHRZWlVNZll3cjlrTzVzVlRORHVQYlNiUGFCLVozS0dQdXVQYUNHWEgzNDdrV1NOUVhPOE41dzZJMTI4MjJOTDhjZVNJbHd2ZGJRbGhIUHhRVlJETEpocHp4WjU1elJOc0JCQ2cwNGxkVjltYzdDaDBZT3Z5ZXFHVTV2ODY0NFF5cVMwdnV1Q2YtNGJ4QVJ3a1UtTXNnajFST1E?oc=5
- headline 2019-10-20 | Gouvernement, mais lequel ? (leconomistemaghrebin.com) [regime_politics] score 0.29  https://www.leconomistemaghrebin.com/2019/10/20/gouvernement-mais-lequel/
- headline 2019-06-26 | Seule la consommation excessive est concernée par l'augmentation de la tarification de l’électricité (gnet.tn) [law_energy] score 0.18  https://news.gnet.tn/seule-la-consommation-excessive-est-concernee-par-laugmentation-de-la-tarification-de-lelectricite/
- headline 2019-06-08 | les nouvelles mesures du gouvernement (leconomistemaghrebin.com) [regime_politics] score 0.18  https://www.leconomistemaghrebin.com/2019/06/08/energie-et-mines-les-nouvelles-mesures-du-gouvernement/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2019-06-25 | media_cloud | Gaz et électricité : la STEG aurait augmenté ses tarifs | Publisher: realites.com.tn | https://www.realites.com.tn/2019/06/gaz-et-electricite-la-steg-aurait-augmente-ses-tarifs/
- 2019-06-25 | media_cloud | La STEG revoit à la hausse les tarifs de l’électricité et du gaz de 12 à 15 % | Publisher: gnet.tn | https://news.gnet.tn/la-steg-revoit-a-la-hausse-les-tarifs-de-lelectricite-et-du-gaz-de-12-a-15/
- 2019-07-14 | google_news_rss | New York : panne d'électricité géante, Times Square plongé dans le noir - Actu.fr | Publisher: Actu.fr | https://news.google.com/rss/articles/CBMiogFBVV95cUxQVS1ORUdWR0MxZ2pIdWJodU9MNWVFejlpdC1ERW85OTdxc2F6NkJ0bzJuZDRndDhzUU5UUFlaTWlSZUhDVzRIbmc0cFllYUY1LV9ackF1TWRnOTFQUWNzcTBMZXBNSU5EYUduRzlxYzZXcERzcWs5ZmZMSE5vZU95SGVKZE9KWXdDc3RSeWhhX0VEN0NXN3p6VndUWWxhNnFGcVE?oc=5
- 2019-08-12 | media_cloud | Coupures d'électricité au jour de l'Aïd Al Idha : tout sera rétabli ce lundi selon la STEG | Publisher: realites.com.tn | https://www.realites.com.tn/2019/08/coupures-delectricite-au-jour-de-laid-al-idha-tout-sera-retabli-ce-lundi-selon-la-steg/
- 2019-07-10 | media_cloud | Pic de chaleur : après la SONEDE, la STEG appelle à éviter la sur-consommation d'électricité | Publisher: realites.com.tn | https://www.realites.com.tn/2019/07/pic-de-chaleur-apres-la-sonede-la-steg-appelle-a-eviter-la-sur-consommation-delectricite/
- 2019-09-18 | google_news_rss | Gestion des déchets et production d’électricité en Afrique : l’incinération au service de la ville durable - l'Institut français des relations internationales (IFRI) | Publisher: l'Institut français des relations internationales (IFRI) | https://news.google.com/rss/articles/CBMiuwFBVV95cUxPT1dNWG9vdHdycVVlUm8yelBHVUdxUEk2cHF2d0ZhVnpSMmJjVnhXZWhoLThuOU44TzlCdzA1ZnRoWW1YczhNMTE4MnhQdGN3T3lGaHhjRzVSU0hxdUx2RTlaVzd3S0ZSMHcxcEtrWG1USTBkU3pQYUpOTXN2Z1IxRUhLSDF2U2RJZ1hvcDRyeUtBQkVxRUhmazFmWGlxU2g0RjYwaUl6ZVgwT1NySG85TFdmNEFRRWttbHZn?oc=5
- 2019-07-14 | google_news_rss | VIDÉO - New York : une panne d électricité géante plonge Times Square dans le noir - RTL | Publisher: RTL | https://news.google.com/rss/articles/CBMixgFBVV95cUxQQTRzSWJldUk2akllbXphdmtkN0xWWFR2MWpQMEdXeWw4UWJqRGp3cFJqbWdRYWxYM0N2ME5YeVRoclB0TG5BVXltSjR6QmYtUXdhdVZVLVRJOTFtTnlwRmJ2UlFXdnRodFpZY0tTbVFNS1AtaTB0S1JLMEs1bWZsX1JoZE1FR2R6UmlqUEVjNTRVRnBaTWVQTklibEM5ZnkzQ3RaUUJtME1HcU5zekxRSVE2VkgxdGRYY2NpMzNVdVIzYmVzbnc?oc=5
- 2019-07-14 | google_news_rss | New York : panne d'électricité géante, Times Square plongé dans le noir - Le Point | Publisher: Le Point | https://news.google.com/rss/articles/CBMiwAFBVV95cUxQMkFKNlNVT1huV09aWUZYOUsxWGNQREtEbERrYVpiekgwanpFbWd3YnBlQTBXRTUyZkk1OFIzeDctTmNPQ1VJUm80UmlrcnlYa2s0NkoycWlvOTFiX2syMDEyaG5wby1FNmNOaXE4emdMbVVwMkZzV3FtdVVHZ2tOdDBHWUhkOTZBaGZmRTYyTlJYUTVfV3B5SW13NkVCeTFTeWpUbElIS0M0dlhVa2J4bWZRa1B2WTN3R3FRc3lYZUU?oc=5

#### PROD-2022-01: production, below expected

- Window: 2021-11 to 2022-02 (2 lead months + 2 anomalous month(s): 2022-01;2022-02)
- **M2 severity: WEAK** (max abs STL z = 1.9; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **CONSISTENT_WITH_OIL_PRICE;PERIOD_CONFOUNDED_GAS_PRICE**

**Climate** temperature anomaly mean -0.4 °C (range -1.2 to 0.9), CDD 19, HDD 652, hot days 0.

**Economy** Brent mean 84.7 USD (YoY 63 %); start-year GDP growth 2.8 %, inflation 8.3 %, unemployment 15.3 %.

European gas price 30.3 USD/MMBtu (YoY 413 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 0% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 377 events, 0 fatalities in the window; 94.2 events/month vs 128.0 in the prior 24 months. Main types: Protests (349), Riots (23), Battles (2). Main regions: Tunis (73), Gafsa (38), Sfax (35).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2021-09-19 | Steg: La production de près de 4 centrales électriques consacrée à la couverture des besoins croissants d'énergie (leconomistemaghrebin.com) [electricity_sector] score 0.52  https://www.leconomistemaghrebin.com/2021/09/19/steg-production-4-centrales-electriques-consacree-couverture-besoins-croissants-energie-lutilisation-climatiseurs/
- 2022-02-05 | Tunisie-Steg : Coupures d’électricité, dimanche 6 février, dans 3 gouvernorats (kapitalis.com) [electricity_outage, electricity_sector] score 0.47  http://kapitalis.com/tunisie/2022/02/05/tunisie-steg-coupures-delectricite-dimanche-6-fevrier-dans-3-gouvernorats/
- 2021-11-24 | Décentraliser la production d’électricité, est-ce plus démocratique ? - Socialter (Socialter) [electricity_sector] score 0.46  https://news.google.com/rss/articles/CBMiigFBVV95cUxNVmplbWY5Vm9OZHplQ1RVNC1QbGJldmFzMDBxd2NCd3RwNGV0bzdHSThPQk03QzMwMlcyV3VqNEJUREQ2aGtYaEVnc0stSkdjVjhTTmtfODBJemVWWXJ6S3FONXg5M2xuTEtYQ2hydVVGRkZ3UUdMZV9UcWg3RVU2cnhkeExlZzFJYUE?oc=5
- 2021-11-13 | La BERD va financer en Tunisie, des projets de production d’énergies renouvelables (realites.com.tn) [law_energy] score 0.45  https://www.realites.com.tn/2021/11/la-berd-va-financer-en-tunisie-des-projets-de-production-denergies-renouvelables/
- 2021-12-21 | Allemagne : production d’électricité renouvelable en baisse en 2021 - Révolution Énergétique (Révolution Énergétique) [electricity_sector] score 0.43  https://news.google.com/rss/articles/CBMirwFBVV95cUxNNHRUY2V5aUFRNmxTa0pULVdhYkZjRWRGdXI4QXBFSXZjS0thUWNtWENiVG5SZEN5MXBYN0tEbkQ1MU5QWnZwd0JsZ3kyTW1HR2Z0YWxUaDBvUWVfRzkyME5mUVdXYXlxMlBOZ2JtSk0yWjFMdUV1WnN3NkZPV0xNelcyZWlERkZmWkh3RzhSbFczd3dzQkNET2FXV01Qd3pVRFY4Y3FiT0hsX3pQSWdr?oc=5
- 2022-01-31 | Accord à 10 projets de production d’électricité à partir du solaire (leconomistemaghrebin.com) [electricity_sector] score 0.42  https://www.leconomistemaghrebin.com/2022/01/31/energie-renouvelable-accord-a-10-projets-de-production-delectricite-a-partir-du-solaire/
- 2021-12-20 | Allemagne : la production d'électricité d'origine renouvelable en baisse en 2021 - Connaissance des Énergies (Connaissance des Énergies) [electricity_sector] score 0.42  https://news.google.com/rss/articles/CBMiwAFBVV95cUxPYmw0bThWZExjSXNOemxMbXJvd3h5cTJfNXVEWG5PWlhZSFIzc0N2R2wtRnhDaVlDN1p4bEJjREI5UnVwcjVRTEdwRnh0Z2JnbjRuNHNRVkx4MVpLSUxqdjNpbE5zblhDeUVkVUF5NTRWZ3U2dFBkcE9kak1Pc2xFeGlFQWFMal8zanRUQUc3OUFUdkxxRENHekhtek9lbF9xSlJ3a1M2R2p2WkNUc2hKZHViT2FtZk42YlY4US1VWlM?oc=5
- 2022-02-19 | L'Éthiopie lance la production d'électricité du barrage de la Renaissance - RFI (RFI) [electricity_sector] score 0.41  https://news.google.com/rss/articles/CBMizgFBVV95cUxQNFc2X1RLY0EzLVF6dnVCbVBybkVvZmpoNWU2Y3IxdVZSSnVDWUYtbWY0OFlaaVhzOWhNVWZTTko3cGN6SFJzZW5la05UNzlXYTJhdnl1ZjNzWGhHcXA1SkYtY2Z3d0lvM0drZ0pzbktfVFlhUkNCV3dzWnAxRVdwbUhuQV80bk5oVGktenlHNUNUbFlQQVFJWDcyNDFtLTdHZ1V4N05qTUg0ZUJIQndKdC1CU1JTeS1ycmlidV9fZ3ptN3FieU1ONkxFVFlWZw?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2021-11-17 | "Pas besoin de parlement pour avoir une loi de finances (leconomistemaghrebin.com) [law_money, regime_politics] score 0.57  https://www.leconomistemaghrebin.com/2021/11/17/anis-wahabi-besoin-parlement-loi-finances/
- headline 2022-01-14 | Le Gouvernement veut limiter la hausse du tarif de l'électricité à 4% - info.gouv.fr (info.gouv.fr) [law_energy, regime_politics] score 0.43  https://news.google.com/rss/articles/CBMipgFBVV95cUxNNHNaTmE2Y0VlNjFzSDliZ3owNnhkMzZLZjNiYURBY2YxMlM4OVMwWGNtUm1KTnJiT2w4aGxLam9iZjVyTVMtWER4Mnl6a1JZanIyLWwyekhPQ1d5eFFaQ1gyV0x5cGpSX2F0WjR2eGI2NFlONFhuTTFUZHRxTno2dlRxRXlVTlNKVkc4ZUc3YW9mQ1RYTmpHTHdoZEo1V3lpX2RnelhB?oc=5
- headline 2021-10-02 | Tunisie : la flambée des prix de l’énergie, 1er test pour le gouvernement Bouden (kapitalis.com) [regime_politics] score 0.41  http://kapitalis.com/tunisie/2021/10/02/tunisie-la-flambee-des-prix-de-lenergie-1er-test-pour-le-gouvernement-bouden/
- headline 2021-11-13 | FMI-Tunisie : Les réformes de la dernière chance (realites.com.tn) [law_money] score 0.38  https://www.realites.com.tn/2021/11/fmi-tunisie-les-reformes-de-la-derniere-chance/
- headline 2022-02-14 | La justice sous haute surveillance: Regards sur le décret-loi 2022 – 11 du 12 février 2022 portant création du Conseil supérieur provisoire de la Magistrature (leaders.com.tn) [law_energy] score 0.38  https://www.leaders.com.tn/article/32963-la-justice-sous-haute-surveillance-regards-sur-le-decret-loi-2022-11-du-12-fevrier-2022-portant-creation-du-conseil-superieur-provisoire-de-la-magistrature

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2021-09-19 | media_cloud | Steg: La production de près de 4 centrales électriques consacrée à la couverture des besoins croissants d'énergie | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2021/09/19/steg-production-4-centrales-electriques-consacree-couverture-besoins-croissants-energie-lutilisation-climatiseurs/
- 2022-02-05 | media_cloud | Tunisie-Steg : Coupures d’électricité, dimanche 6 février, dans 3 gouvernorats | Publisher: kapitalis.com | http://kapitalis.com/tunisie/2022/02/05/tunisie-steg-coupures-delectricite-dimanche-6-fevrier-dans-3-gouvernorats/
- 2021-11-24 | google_news_rss | Décentraliser la production d’électricité, est-ce plus démocratique ? - Socialter | Publisher: Socialter | https://news.google.com/rss/articles/CBMiigFBVV95cUxNVmplbWY5Vm9OZHplQ1RVNC1QbGJldmFzMDBxd2NCd3RwNGV0bzdHSThPQk03QzMwMlcyV3VqNEJUREQ2aGtYaEVnc0stSkdjVjhTTmtfODBJemVWWXJ6S3FONXg5M2xuTEtYQ2hydVVGRkZ3UUdMZV9UcWg3RVU2cnhkeExlZzFJYUE?oc=5
- 2021-11-13 | media_cloud | La BERD va financer en Tunisie, des projets de production d’énergies renouvelables | Publisher: realites.com.tn | https://www.realites.com.tn/2021/11/la-berd-va-financer-en-tunisie-des-projets-de-production-denergies-renouvelables/
- 2021-12-21 | google_news_rss | Allemagne : production d’électricité renouvelable en baisse en 2021 - Révolution Énergétique | Publisher: Révolution Énergétique | https://news.google.com/rss/articles/CBMirwFBVV95cUxNNHRUY2V5aUFRNmxTa0pULVdhYkZjRWRGdXI4QXBFSXZjS0thUWNtWENiVG5SZEN5MXBYN0tEbkQ1MU5QWnZwd0JsZ3kyTW1HR2Z0YWxUaDBvUWVfRzkyME5mUVdXYXlxMlBOZ2JtSk0yWjFMdUV1WnN3NkZPV0xNelcyZWlERkZmWkh3RzhSbFczd3dzQkNET2FXV01Qd3pVRFY4Y3FiT0hsX3pQSWdr?oc=5
- 2022-01-31 | media_cloud | Accord à 10 projets de production d’électricité à partir du solaire | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2022/01/31/energie-renouvelable-accord-a-10-projets-de-production-delectricite-a-partir-du-solaire/
- 2021-12-20 | google_news_rss | Allemagne : la production d'électricité d'origine renouvelable en baisse en 2021 - Connaissance des Énergies | Publisher: Connaissance des Énergies | https://news.google.com/rss/articles/CBMiwAFBVV95cUxPYmw0bThWZExjSXNOemxMbXJvd3h5cTJfNXVEWG5PWlhZSFIzc0N2R2wtRnhDaVlDN1p4bEJjREI5UnVwcjVRTEdwRnh0Z2JnbjRuNHNRVkx4MVpLSUxqdjNpbE5zblhDeUVkVUF5NTRWZ3U2dFBkcE9kak1Pc2xFeGlFQWFMal8zanRUQUc3OUFUdkxxRENHekhtek9lbF9xSlJ3a1M2R2p2WkNUc2hKZHViT2FtZk42YlY4US1VWlM?oc=5
- 2022-02-19 | google_news_rss | L'Éthiopie lance la production d'électricité du barrage de la Renaissance - RFI | Publisher: RFI | https://news.google.com/rss/articles/CBMizgFBVV95cUxQNFc2X1RLY0EzLVF6dnVCbVBybkVvZmpoNWU2Y3IxdVZSSnVDWUYtbWY0OFlaaVhzOWhNVWZTTko3cGN6SFJzZW5la05UNzlXYTJhdnl1ZjNzWGhHcXA1SkYtY2Z3d0lvM0drZ0pzbktfVFlhUkNCV3dzWnAxRVdwbUhuQV80bk5oVGktenlHNUNUbFlQQVFJWDcyNDFtLTdHZ1V4N05qTUg0ZUJIQndKdC1CU1JTeS1ycmlidV9fZ3ptN3FieU1ONkxFVFlWZw?oc=5

#### PROD-2025-11: production, above expected

- Window: 2025-09 to 2025-12 (2 lead months + 2 anomalous month(s): 2025-11;2025-12)
- **M2 severity: WEAK** (max abs STL z = 1.6; months confirmed by M2: 0; M2 priority 3; up to 1 of 3 detectors agree)
- Evidence level: **UNEXPLAINED_BY_AVAILABLE_DRIVERS**

**Climate** temperature anomaly mean 0.5 °C (range -0.2 to 1.0), CDD 412, HDD 222, hot days 3.

**Economy** Brent mean 64.7 USD (YoY -13 %); start-year GDP growth 2.5 %, inflation 5.2 %, unemployment 15.1 %.

European gas price 10.5 USD/MMBtu (YoY -20 %).

**Calendar** Ramadan covers 0% of the window's days and Eid holidays 0% (tabular Islamic calendar, +/- 1-2 days).

**Geopolitics (ACLED)** 190 events, 1 fatalities in the window; 47.5 events/month vs 53.3 in the prior 24 months. Main types: Protests (163), Riots (14), Strategic developments (9). Main regions: Tunis (56), Sfax (18), Gabes (17).

**News candidates (UNVERIFIED headlines, ranked by retrieval score)**

- 2025-09-12 | Kairouan-production d’électricité propre (lapresse.tn) [electricity_sector] score 0.57  https://lapresse.tn/2025/09/12/kairouan-production-delectricite-propre-la-centrale-solaire-bientot-operationnelle/
- 2025-11-27 | Production d’emballage (lapresse.tn) [untagged] score 0.53  https://www.lapresse.tn/2025/11/27/production-demballage-la-tunisie-peut-devenir-un-hub-regional/
- 2025-11-16 | La STEG maintient sa domination avec 94% de la production nationale (leconomistemaghrebin.com) [electricity_sector] score 0.53  https://www.leconomistemaghrebin.com/2025/11/16/steg-production-nationale-delectricite/
- 2025-10-18 | Hausse de 4 % de la production d’électricité (lapresse.tn) [electricity_sector] score 0.47  https://lapresse.tn/2025/10/18/hausse-de-4-de-la-production-delectricite/
- 2025-09-13 | Production nationale d’électricité: hausse de 4%, fin juillet 2025 (lapresse.tn) [electricity_sector] score 0.46  https://lapresse.tn/2025/09/13/production-nationale-delectricite-hausse-de-4-fin-juillet-2025/
- 2025-12-16 | Hausse de 4 % de la production d’électricité, à 17 499 GWh (leconomistemaghrebin.com) [electricity_sector] score 0.42  https://www.leconomistemaghrebin.com/2025/12/16/tunisie-hausse-de-4-de-la-production-electricite-a-17-499-gwh/
- 2025-11-16 | Hausse de 4% de la production nationale d’électricité à fin septembre 2025 (lapresse.tn) [electricity_sector] score 0.41  https://www.lapresse.tn/2025/11/16/hausse-de-4-de-la-production-nationale-delectricite-a-fin-septembre-2025/
- 2025-09-14 | +4 % de production électrique (realites.com.tn) [untagged] score 0.39  https://realites.com.tn/fr/juillet-2025-4-de-production-electrique/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2025-11-26 | Réduire le prix de l’électricité ? Les trois pistes possibles du gouvernement analysées par cet expert - Ouest-France (Ouest-France) [regime_politics] score 0.29  https://news.google.com/rss/articles/CBMingJBVV95cUxNa01FV1dLZURkRzdWTV9QMFVPbnNOTFA4U3NlRW9VblRGY2kycXBlc1NwTS11ZElCdjBBYnBkcUNCRTBVRnNIMUhTR0gycExpSDlYTGE4Z0dGcS1yVGs3ZWo4ZUxFTUVWaTdmVkR1UFFlTFhKN0ZPMGZsanp4a0lNR1h2NGFFbERySGZIUmJ0el9XUXVfUmw5bmRkbmItdHZpSGJmT2RqSlhnYlZpZlNoVmk4SzZIcDc5Z3ZQSnVNVVhwRzdZNUpSYXY1ZGgyMWtZTXlSQWxZT01abENfbTVnYW1MbXFRcDJwQnFNbDZfeFg2VTJ0YlQ4MEpGWTJWRHBhcllLSnZfZ2QyMjRzUUtDZ3c2NGxxV1pEaFlpM2xn?oc=5
- headline 2025-12-22 | La France va profiter des prix bas de son énergie décarbonée: le gouvernement prévoit une "stabilité" des factures d'électricité pour la majorité des ménages en 2026 et 2027 - BFM (BFM) [regime_politics] score 0.28  https://news.google.com/rss/articles/CBMi3wJBVV95cUxOUWZnT1FPSU1lUU5lVXFVZ1FsbUV3Y2c4cURBejBxeFhHUUQwclhCYkl6OUFUMEJWalNXTnVrZkRwVzZ0QWpSV2FCTWw5a2JxM2VaaWt1eWU4b214U09NV21adzlZeW8teHg3MXRCSU5BQXRCS2ZvUjJKdVRMVnR1UUc1NF9XMElOU1l5T1d0MS1oOGxqaEUyWUxMZ1ZPQjRLVkFmMURUZGVuOElBY19XYzFLYkpiY1FSTjBDSmNlUmZzeGRmS2hGLUhSYzN2RnJHS2QzNHBjSnZneXRiVWRGcnB5emMxeTk0V2hNTmNMM3pFUWg0cDhTUzUxUUdSZ1psVjJmbExjTXNUSkwxVXhHR1hnbkViOUxWWUdEY2lCLUIzR2ZLRXloZW5IRnpSTEVMNUdhOE42RUhiX3Fza1p2a0dibUV5eFUzZWIzWnJUekZoZ3lBcC1jTnI2SVdodHc?oc=5
- headline 2025-11-17 | Tunisie : Les taxis individuels réclament un tarif minimum à 1,600 millime (lapresse.tn) [law_energy] score 0.28  https://www.lapresse.tn/2025/11/17/tunisie-les-taxis-individuels-reclament-un-tarif-minimum-a-1600-millime/
- headline 2025-11-26 | Prix de l’électricité : le gouvernement étudie une baisse des taxes en 2026 et un «grand plan d’investissement» - L'Usine Nouvelle (L'Usine Nouvelle) [regime_politics] score 0.23  https://news.google.com/rss/articles/CBMihgJBVV95cUxPdE1EaHh0ZmRmWi1MS29MMTdPMVpFUVVNeUJ1ejhIckxPQXRGVE1NREJCamJUcmZJYjM0MEN4RVVjZ0NCYXI2emQyMEU3WEhDNFZ5bW1uWWVXSENWcFNtTnR2dVNlcExOQlg1OXRabGZROFI0dE9PYTl2LUFONHVXZjZNTnZXS2l2RVV5eGc1OV8xSU5fNnNfZjVFZWRKWVlNcjRjeGE0Tm02bm5mYWh3cUlwQzdhbXJYMS0zQnNMSURoOENHVVc5akFsa0QyWUFlTElrdnRpZlZDem1YTWgtamRKVkFmZjI3VkdPbm5Ncnd3U1FsaDlOV1BUVDJCTDdLM3pYLW9n?oc=5
- headline 2025-12-15 | Contestation politique, parlementaire et syndicale (realites.com.tn) [regime_politics] score 0.19  https://realites.com.tn/fr/contestation-politique-parlementaire-et-syndicale-escalade-sur-tous-les-fronts/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2025-09-12 | media_cloud | Kairouan-production d’électricité propre | Publisher: lapresse.tn | https://lapresse.tn/2025/09/12/kairouan-production-delectricite-propre-la-centrale-solaire-bientot-operationnelle/
- 2025-11-27 | media_cloud | Production d’emballage | Publisher: lapresse.tn | https://www.lapresse.tn/2025/11/27/production-demballage-la-tunisie-peut-devenir-un-hub-regional/
- 2025-11-16 | media_cloud | La STEG maintient sa domination avec 94% de la production nationale | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2025/11/16/steg-production-nationale-delectricite/
- 2025-10-18 | media_cloud | Hausse de 4 % de la production d’électricité | Publisher: lapresse.tn | https://lapresse.tn/2025/10/18/hausse-de-4-de-la-production-delectricite/
- 2025-09-13 | media_cloud | Production nationale d’électricité: hausse de 4%, fin juillet 2025 | Publisher: lapresse.tn | https://lapresse.tn/2025/09/13/production-nationale-delectricite-hausse-de-4-fin-juillet-2025/
- 2025-12-16 | media_cloud | Hausse de 4 % de la production d’électricité, à 17 499 GWh | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2025/12/16/tunisie-hausse-de-4-de-la-production-electricite-a-17-499-gwh/
- 2025-11-16 | media_cloud | Hausse de 4% de la production nationale d’électricité à fin septembre 2025 | Publisher: lapresse.tn | https://www.lapresse.tn/2025/11/16/hausse-de-4-de-la-production-nationale-delectricite-a-fin-septembre-2025/
- 2025-09-14 | media_cloud | +4 % de production électrique | Publisher: realites.com.tn | https://realites.com.tn/fr/juillet-2025-4-de-production-electrique/
