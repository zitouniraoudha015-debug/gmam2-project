# Influences on electricity consumption and production anomalies — Tunisia

Each dossier covers the anomaly window and preceding lead period.
Evidence is aligned in time; it is not proof of causality.

Evidence records loaded into retrieval: 31388.
Embedding method: qwen.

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

- 2019-07-10 | Pic de chaleur : après la SONEDE, la STEG appelle à éviter la sur-consommation d'électricité (realites.com.tn) [electricity_sector, heat_cold] score 0.72  https://www.realites.com.tn/2019/07/pic-de-chaleur-apres-la-sonede-la-steg-appelle-a-eviter-la-sur-consommation-delectricite/
- 2019-06-25 | Gaz et électricité : la STEG aurait augmenté ses tarifs (realites.com.tn) [electricity_sector, fuel_gas_supply, law_energy] score 0.53  https://www.realites.com.tn/2019/06/gaz-et-electricite-la-steg-aurait-augmente-ses-tarifs/
- 2019-06-08 | Tunisie: Annulation de la grève des agents de la STEG (realites.com.tn) [electricity_sector, unrest_strike] score 0.51  https://www.realites.com.tn/2019/06/tunisie-annulation-de-la-greve-des-agents-de-la-steg/
- 2019-09-03 | Kairouan: 2 établissements scolaires privés de l’électricité pour non paiement des factures de la STEG (realites.com.tn) [electricity_sector] score 0.50  https://www.realites.com.tn/2019/09/kairouan-2-etablissements-scolaires-prives-de-lelectricite-pour-non-paiement-des-factures-de-la-steg/
- 2019-06-25 | La STEG revoit à la hausse les tarifs de l’électricité et du gaz de 12 à 15 % (gnet.tn) [electricity_sector, fuel_gas_supply, law_energy] score 0.50  https://news.gnet.tn/la-steg-revoit-a-la-hausse-les-tarifs-de-lelectricite-et-du-gaz-de-12-a-15/
- 2019-08-12 | Coupures d'électricité au jour de l'Aïd Al Idha : tout sera rétabli ce lundi selon la STEG (realites.com.tn) [electricity_outage, electricity_sector] score 0.48  https://www.realites.com.tn/2019/08/coupures-delectricite-au-jour-de-laid-al-idha-tout-sera-retabli-ce-lundi-selon-la-steg/
- 2019-06-28 | Actualités Tunisie Focus (tunisiefocus.com) [untagged] score 0.48  http://www.tunisiefocus.com/politique/rappelez-vous-211292/
- 2019-10-04 | A travers le projet «Elmed» la Tunisie assurera 16% de ses besoins énergétiques et exportera ses excédents en électricité vers le marché européen en 2025 (tunivisions.net) [electricity_sector] score 0.45  https://tunivisions.net/30286/a-travers-le-projet-elmed-la-tunisie-assurera-16-de-ses-besoins-energetiques-et-exportera-ses-excedents-en-electricite-vers-le-marche-europeen-en-2025/
- 2019-08-06 | Black-out à l'Ouest de la Libye : l'électricité rétablie grâce à la Tunisie (realites.com.tn) [electricity_sector] score 0.45  https://www.realites.com.tn/2019/08/black-out-a-louest-de-la-libye-lelectricite-retablie-grace-a-la-tunisie/
- 2019-10-28 | Mise en garde de la STEG (lexpertjournal.net) [electricity_sector] score 0.45  http://lexpertjournal.net/fr/2019/10/28/mise-en-garde-de-la-steg-les-citoyens-appeles-a-ne-pas-sapprocher-des-poteaux/

**Policy, law and regime**
- 2019-10-13 [regime] Presidential runoff (Saied elected) (reference list, UNVERIFIED)
- headline 2019-07-31 | Évolution des tarifs réglementés de vente d’électricité et de gaz naturel au 1er août 2019 - énergie-info (énergie-info) [law_energy] score 0.45  https://news.google.com/rss/articles/CBMiugFBVV95cUxPSVRBRnpfYURub1l6Ty15Tl9VcW12WXV4RHRZWlVNZll3cjlrTzVzVlRORHVQYlNiUGFCLVozS0dQdXVQYUNHWEgzNDdrV1NOUVhPOE41dzZJMTI4MjJOTDhjZVNJbHd2ZGJRbGhIUHhRVlJETEpocHp4WjU1elJOc0JCQ2cwNGxkVjltYzdDaDBZT3Z5ZXFHVTV2ODY0NFF5cVMwdnV1Q2YtNGJ4QVJ3a1UtTXNnajFST1E?oc=5
- headline 2019-10-03 | Tunisie: les communes s'allient pour la transition énergétique (realites.com.tn) [law_energy] score 0.39  https://www.realites.com.tn/2019/10/tunisie-les-communes-sallient-pour-la-transition-energetique/
- headline 2019-06-07 | Forum en juin sur les énergies renouvelables en Tunisie (gnet.tn) [law_energy] score 0.38  https://news.gnet.tn/forum-en-juin-a-tunis-sur-les-energies-renouvelables-en-tunisie/
- headline 2019-06-26 | Hausse des tarifs d'électricité : le ministère de l'Industrie s'explique (realites.com.tn) [law_energy] score 0.38  https://www.realites.com.tn/2019/06/hausse-des-tarifs-delectricite-le-ministere-de-lindustrie-sexplique/
- headline 2019-06-26 | Seule la consommation excessive est concernée par l'augmentation de la tarification de l’électricité (gnet.tn) [law_energy] score 0.38  https://news.gnet.tn/seule-la-consommation-excessive-est-concernee-par-laugmentation-de-la-tarification-de-lelectricite/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2019-07-10 | media_cloud | Pic de chaleur : après la SONEDE, la STEG appelle à éviter la sur-consommation d'électricité | Publisher: realites.com.tn | https://www.realites.com.tn/2019/07/pic-de-chaleur-apres-la-sonede-la-steg-appelle-a-eviter-la-sur-consommation-delectricite/
- 2019-06-25 | media_cloud | Gaz et électricité : la STEG aurait augmenté ses tarifs | Publisher: realites.com.tn | https://www.realites.com.tn/2019/06/gaz-et-electricite-la-steg-aurait-augmente-ses-tarifs/
- 2019-06-08 | media_cloud | Tunisie: Annulation de la grève des agents de la STEG | Publisher: realites.com.tn | https://www.realites.com.tn/2019/06/tunisie-annulation-de-la-greve-des-agents-de-la-steg/
- 2019-09-03 | media_cloud | Kairouan: 2 établissements scolaires privés de l’électricité pour non paiement des factures de la STEG | Publisher: realites.com.tn | https://www.realites.com.tn/2019/09/kairouan-2-etablissements-scolaires-prives-de-lelectricite-pour-non-paiement-des-factures-de-la-steg/
- 2019-06-25 | media_cloud | La STEG revoit à la hausse les tarifs de l’électricité et du gaz de 12 à 15 % | Publisher: gnet.tn | https://news.gnet.tn/la-steg-revoit-a-la-hausse-les-tarifs-de-lelectricite-et-du-gaz-de-12-a-15/
- 2019-08-12 | media_cloud | Coupures d'électricité au jour de l'Aïd Al Idha : tout sera rétabli ce lundi selon la STEG | Publisher: realites.com.tn | https://www.realites.com.tn/2019/08/coupures-delectricite-au-jour-de-laid-al-idha-tout-sera-retabli-ce-lundi-selon-la-steg/
- 2019-06-28 | media_cloud | Actualités Tunisie Focus | Publisher: tunisiefocus.com | http://www.tunisiefocus.com/politique/rappelez-vous-211292/
- 2019-10-04 | media_cloud | A travers le projet «Elmed» la Tunisie assurera 16% de ses besoins énergétiques et exportera ses excédents en électricité vers le marché européen en 2025 | Publisher: tunivisions.net | https://tunivisions.net/30286/a-travers-le-projet-elmed-la-tunisie-assurera-16-de-ses-besoins-energetiques-et-exportera-ses-excedents-en-electricite-vers-le-marche-europeen-en-2025/
- 2019-08-06 | media_cloud | Black-out à l'Ouest de la Libye : l'électricité rétablie grâce à la Tunisie | Publisher: realites.com.tn | https://www.realites.com.tn/2019/08/black-out-a-louest-de-la-libye-lelectricite-retablie-grace-a-la-tunisie/
- 2019-10-28 | media_cloud | Mise en garde de la STEG | Publisher: lexpertjournal.net | http://lexpertjournal.net/fr/2019/10/28/mise-en-garde-de-la-steg-les-citoyens-appeles-a-ne-pas-sapprocher-des-poteaux/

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

- 2016-05-05 | Coupure d'électricité dans toute la Guyane - franceguyane.fr (franceguyane.fr) [electricity_outage, electricity_sector] score 0.46  https://news.google.com/rss/articles/CBMimgFBVV95cUxNTE1PejRzSnpic3I3MVR2bzJyRGNUWEE2MDdheHN1aGhoMVpPdHNzOHhnekdIczNLY2MwNmZxamhzQnVWejl6R1FVaG16SUNEZURPN0RaelY5cWtGeDZ3Sk5mUExoRnVVa1VpWWhRUHFWQmttX3FwTllQcWk0emFlS2doSlphd2pKVmxPZ0ZKajVuM0V5djNkaVdR?oc=5
- 2016-08-29 | Le Grand Tunis sans électricité la nuit du 29 août (realites.com.tn) [electricity_sector] score 0.45  http://www.realites.com.tn/2016/08/le-grand-tunis-sans-electricite-la-nuit-du-29-aout/
- 2016-06-29 | La dette des clients de la STEG explose (realites.com.tn) [electricity_sector, law_money] score 0.43  http://www.realites.com.tn/2016/06/la-dette-des-clients-de-la-steg-explose/
- 2016-06-24 | STEG: Des crédits de 940 millions de dinars (realites.com.tn) [electricity_sector, law_money] score 0.43  http://www.realites.com.tn/2016/06/steg-des-credits-de-940-millions-de-dinars/
- 2016-07-20 | Débat sur l’économie numérique en Tunisie (realites.com.tn) [untagged] score 0.42  http://www.realites.com.tn/2016/07/debat-sur-leconomie-numerique-en-tunisie/
- 2016-05-21 | Reportage Afrique - RCA: des coupures d'électricité de plus en plus courantes à Bangui - RFI (RFI) [electricity_outage, electricity_sector] score 0.41  https://news.google.com/rss/articles/CBMieEFVX3lxTE4zR01icGJodUNfTFZaSWdMS1dXaVE4M3NuekJOZ1NrTWIwd3BBTWYtOW5xSXA3T1NJdzMxazlmbjZnNTRiUXdYMU9yOHB5bTJCRTkwODVNZUxpNmlUMDBxY0pBME5sV2VpTk1xSHZucmRlZFB0R0Nacw?oc=5
- 2016-06-19 | Eau, électricité et gaz : que se passe-t-il en cas d’impayés - Force Ouvrière (Force Ouvrière) [electricity_sector, fuel_gas_supply] score 0.41  https://news.google.com/rss/articles/CBMikAFBVV95cUxQZTkxXzhFUENIcm0xY01jRUtRT0I1Tk96dm93V2hfS25FMzgxYmlOc19VLVppU3JmUUtNV1NwMUJBZ0dCdjd6VVpNZUI2c1BIZ0hCUHlpSVROSUd4ZXh5d0sySU9WRkhaNW4zRjhwVGVaWnpseVJ1enRWaXJFbmpJRWZMWXR6WjZTRnRKNVhPdlQ?oc=5
- 2016-06-21 | CHOISIRENSEMBLE.FR - Faisons baisser la facture d'électricité et de gaz - Que Choisir (Que Choisir) [electricity_sector, fuel_gas_supply] score 0.40  https://news.google.com/rss/articles/CBMixgFBVV95cUxNU2dsRmJkMnE3OVRzY1lNdlRUZzJzdDJlRDlRQVEzVjNrOER1LXlDajhMUnhBckZTX2tqV3BuaWRuWWJwUnNPOVk3Vklhc0xVSzhhU24ybmJRMWRTcHBjemlRZEFtdF9QVGo0eDYxbzd6RTRUVktwV3NMa2tLZEFRdkVQUDZpMnY2c2phUEFtSmpXaGQ2Q1AydVRnUDN3ZlF0QzdxSVhsWkVHekRuQzFTYmM4YlB1V1QtYm5LU1JOSzVoYklxS2c?oc=5
- 2016-08-28 | Coupures d'électricité - franceguyane.fr (franceguyane.fr) [electricity_outage, electricity_sector] score 0.40  https://news.google.com/rss/articles/CBMilgFBVV95cUxQclYzR0pWZ3dsV3AwTnN0alRNMzlvQzZXZEVWSG1ZZnZPWFJXaEQzeW9fUEV3Nk9lT01FWGFZSUFjVElzZXltUmotZUhlMFoyYllkZlB6VDdPSEF2ekQzRG9EZUx2c0RHZElfNkc0YjNyQWlPVWcwZmtuVXJ4R05BanEwdmltOWZFblhaVXBhc2xaV3paOHc?oc=5
- 2016-07-20 | quand la STEG fait le contraire de ce qu’elle recommande (realites.com.tn) [electricity_sector] score 0.40  http://www.realites.com.tn/2016/07/photo-du-jour-quand-la-steg-fait-le-contraire-de-ce-quelle-recommande/

**Policy, law and regime**
- 2016-05-20 [law_money] IMF Extended Fund Facility approved (reference list, UNVERIFIED)
- headline 2016-07-02 | Dette publique de la Tunisie (leconomistemaghrebin.com) [law_money] score 0.38  http://www.leconomistemaghrebin.com/2016/07/02/dette-publique-tunisie-taux-perspectives/
- headline 2016-07-22 | Les Ivoiriens en colère contre la hausse des tarifs de l'électricité - RFI (RFI) [law_energy] score 0.36  https://news.google.com/rss/articles/CBMirAFBVV95cUxNaDVhSHB5Y2w3ZUxxZUR4WHFYMUtWbHVzNlV4U0RCLURzRVJuUm83dTVfMHN4YlJhUmF1Rmd6dGwtNzBHdm1XMzJ0RUlHNnhOczlhZlZ6NlhmV2dBcG5Pa3lJSTVjM1RNdmY1czlEUm1xcUg2UmlOX0Q5SkJydGNhaEFmZ09ZQVpiX240UTJ4SndFSS1kVF90WjhnbnpaMXVEbHQ4eXJ2TUtXcFdu?oc=5
- headline 2016-07-14 | L’endettement des communes en Tunisie (leconomistemaghrebin.com) [law_money] score 0.34  http://www.leconomistemaghrebin.com/2016/07/14/endettement-communes-tunisie/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2016-05-05 | google_news_rss | Coupure d'électricité dans toute la Guyane - franceguyane.fr | Publisher: franceguyane.fr | https://news.google.com/rss/articles/CBMimgFBVV95cUxNTE1PejRzSnpic3I3MVR2bzJyRGNUWEE2MDdheHN1aGhoMVpPdHNzOHhnekdIczNLY2MwNmZxamhzQnVWejl6R1FVaG16SUNEZURPN0RaelY5cWtGeDZ3Sk5mUExoRnVVa1VpWWhRUHFWQmttX3FwTllQcWk0emFlS2doSlphd2pKVmxPZ0ZKajVuM0V5djNkaVdR?oc=5
- 2016-08-29 | media_cloud | Le Grand Tunis sans électricité la nuit du 29 août | Publisher: realites.com.tn | http://www.realites.com.tn/2016/08/le-grand-tunis-sans-electricite-la-nuit-du-29-aout/
- 2016-06-29 | media_cloud | La dette des clients de la STEG explose | Publisher: realites.com.tn | http://www.realites.com.tn/2016/06/la-dette-des-clients-de-la-steg-explose/
- 2016-06-24 | media_cloud | STEG: Des crédits de 940 millions de dinars | Publisher: realites.com.tn | http://www.realites.com.tn/2016/06/steg-des-credits-de-940-millions-de-dinars/
- 2016-07-20 | media_cloud | Débat sur l’économie numérique en Tunisie | Publisher: realites.com.tn | http://www.realites.com.tn/2016/07/debat-sur-leconomie-numerique-en-tunisie/
- 2016-05-21 | google_news_rss | Reportage Afrique - RCA: des coupures d'électricité de plus en plus courantes à Bangui - RFI | Publisher: RFI | https://news.google.com/rss/articles/CBMieEFVX3lxTE4zR01icGJodUNfTFZaSWdMS1dXaVE4M3NuekJOZ1NrTWIwd3BBTWYtOW5xSXA3T1NJdzMxazlmbjZnNTRiUXdYMU9yOHB5bTJCRTkwODVNZUxpNmlUMDBxY0pBME5sV2VpTk1xSHZucmRlZFB0R0Nacw?oc=5
- 2016-06-19 | google_news_rss | Eau, électricité et gaz : que se passe-t-il en cas d’impayés - Force Ouvrière | Publisher: Force Ouvrière | https://news.google.com/rss/articles/CBMikAFBVV95cUxQZTkxXzhFUENIcm0xY01jRUtRT0I1Tk96dm93V2hfS25FMzgxYmlOc19VLVppU3JmUUtNV1NwMUJBZ0dCdjd6VVpNZUI2c1BIZ0hCUHlpSVROSUd4ZXh5d0sySU9WRkhaNW4zRjhwVGVaWnpseVJ1enRWaXJFbmpJRWZMWXR6WjZTRnRKNVhPdlQ?oc=5
- 2016-06-21 | google_news_rss | CHOISIRENSEMBLE.FR - Faisons baisser la facture d'électricité et de gaz - Que Choisir | Publisher: Que Choisir | https://news.google.com/rss/articles/CBMixgFBVV95cUxNU2dsRmJkMnE3OVRzY1lNdlRUZzJzdDJlRDlRQVEzVjNrOER1LXlDajhMUnhBckZTX2tqV3BuaWRuWWJwUnNPOVk3Vklhc0xVSzhhU24ybmJRMWRTcHBjemlRZEFtdF9QVGo0eDYxbzd6RTRUVktwV3NMa2tLZEFRdkVQUDZpMnY2c2phUEFtSmpXaGQ2Q1AydVRnUDN3ZlF0QzdxSVhsWkVHekRuQzFTYmM4YlB1V1QtYm5LU1JOSzVoYklxS2c?oc=5
- 2016-08-28 | google_news_rss | Coupures d'électricité - franceguyane.fr | Publisher: franceguyane.fr | https://news.google.com/rss/articles/CBMilgFBVV95cUxQclYzR0pWZ3dsV3AwTnN0alRNMzlvQzZXZEVWSG1ZZnZPWFJXaEQzeW9fUEV3Nk9lT01FWGFZSUFjVElzZXltUmotZUhlMFoyYllkZlB6VDdPSEF2ekQzRG9EZUx2c0RHZElfNkc0YjNyQWlPVWcwZmtuVXJ4R05BanEwdmltOWZFblhaVXBhc2xaV3paOHc?oc=5
- 2016-07-20 | media_cloud | quand la STEG fait le contraire de ce qu’elle recommande | Publisher: realites.com.tn | http://www.realites.com.tn/2016/07/photo-du-jour-quand-la-steg-fait-le-contraire-de-ce-quelle-recommande/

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

- 2018-07-14 | STEG: coupures d’électricité dans plusieurs régions dimanche (realites.com.tn) [electricity_outage, electricity_sector] score 0.60  https://www.realites.com.tn/2018/07/steg-coupures-delectricite-dans-plusieurs-regions-dimanche/
- 2018-06-29 | STEG: augmentation en vue des prix de l'électricité (realites.com.tn) [electricity_sector, prices_economy] score 0.59  https://www.realites.com.tn/2018/06/steg-augmentation-en-vue-des-prix-de-lelectricite/
- 2018-07-13 | STEG : l'électricité de nos voisins pour faire face à la surconsommation (realites.com.tn) [electricity_sector] score 0.56  https://www.realites.com.tn/2018/07/steg-lelectricite-de-nos-voisins-pour-faire-face-a-la-surconsommation/
- 2018-05-28 | Comment la climatisation va faire exploser la demande mondiale d'électricité - BFM (BFM) [electricity_sector] score 0.49  https://news.google.com/rss/articles/CBMi4gFBVV95cUxNdEJETl9DTGQwQi1xdjh6NTFtTHo1aFE3WVZua2pMTWg1NllPWm9mZUN1aGVRQTFSVURlaGFsR3J0dHFFNC0zMlg1b1lHM3BzYzBNZ1VYWnMwWEhHR19ueTE0ZDB5RmZjQV9xYzVrY2RjaTRYbkduMFhteFhJVU1HVHdRNWN5SXhQS056cE1oNG5YdFZfZjhsbFFpV0xfWGI0MDFiaWczSTVHMzRvLUNxNTBxVVhqM250NkNiUUQ1QUwxOG8wOE85ZEVneWVIWlYzZUpQRUxneEtwNGhhNXI4UGV3?oc=5
- 2018-05-05 | Gabès et Sfax: coupure d'électricité ce week-end (realites.com.tn) [electricity_outage, electricity_sector] score 0.48  https://www.realites.com.tn/2018/05/gabes-et-sfax-coupure-delectricite-ce-week-end/
- 2018-05-25 | STEG: bientôt installation de compteurs intelligents (realites.com.tn) [electricity_sector] score 0.48  https://www.realites.com.tn/2018/05/steg-bientot-installation-de-compteurs-intelligents/
- 2018-07-04 | Tunisie – Gabon: vers l'amélioration de la desserte en eau et en électricité (leconomistemaghrebin.com) [electricity_sector] score 0.48  https://www.leconomistemaghrebin.com/2018/07/04/tunisie-gabon-eau-electricite/
- 2018-08-14 | Pour introduire l'électricité chez lui, un citoyen ramène un énorme serpent au siège de la STEG (realites.com.tn) [electricity_sector] score 0.48  https://www.realites.com.tn/2018/08/pour-introduire-lelectricite-chez-lui-un-citoyen-ramene-un-enorme-serpent-au-siege-de-la-steg/
- 2018-07-16 | STEG: Une nouvelle centrale électrique entre en fonction (realites.com.tn) [electricity_sector] score 0.47  https://www.realites.com.tn/2018/07/steg-une-nouvelle-centrale-electrique-entre-en-fonction/
- 2018-06-30 | Inflation, taux d'intérêt et croissance (leconomistemaghrebin.com) [prices_economy] score 0.47  https://www.leconomistemaghrebin.com/2018/06/30/inflation-taux-directeur-inflation-choisir/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2018-07-25 | De nouvelles mesures pour une Loi de Finances 2019 pro-croissance (leconomistemaghrebin.com) [law_money] score 0.61  https://www.leconomistemaghrebin.com/2018/07/25/loi-finances-2019-mesures/
- headline 2018-12-12 | La loi de finances 2019 n'arrange pas les professions libérales (leconomistemaghrebin.com) [law_money] score 0.61  https://www.leconomistemaghrebin.com/2018/12/12/loi-finances-2019-professions-liberales/
- headline 2018-12-12 | L'UGTT ne regarde pas d'un bon œil la loi de finances 2019 (leconomistemaghrebin.com) [law_money] score 0.56  https://www.leconomistemaghrebin.com/2018/12/12/lugtt-loi-de-finances-2019/
- headline 2018-09-02 | La liquidation du ministère de l’énergie, des mines et des énergies renouvelables : un coup fatal pour la transition énergétique en Tunisie ? (realites.com.tn) [law_energy] score 0.48  https://www.realites.com.tn/2018/09/la-liquidation-du-ministere-de-lenergie-des-mines-et-des-energies-renouvelables-un-coup-fatal-pour-la-transition-energetique-en-tunisie/
- headline 2018-06-30 | Bénin: la Cour constitutionnelle valide une loi limitant le droit de grève - RFI (RFI) [regime_politics] score 0.46  https://news.google.com/rss/articles/CBMimAFBVV95cUxNbEhBYzc4eERkVlYtTlpLcnJuQTZsaWdBQy1LUi1nZEp0N0JVOHFGdmE2S0d1SW8tZDZYU3BqS29oYkpHYjFCeENSYjQ0ZDhObVFVSVBwZjF2WTN6MmFsMFRiWENpcWYwUktoaFNOQW81T0lGc0pVYWNEaTJXdE1nS1VyZmVSSUZqVUVXcU5sU0tCNUNoZkNvbg?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2018-07-14 | media_cloud | STEG: coupures d’électricité dans plusieurs régions dimanche | Publisher: realites.com.tn | https://www.realites.com.tn/2018/07/steg-coupures-delectricite-dans-plusieurs-regions-dimanche/
- 2018-06-29 | media_cloud | STEG: augmentation en vue des prix de l'électricité | Publisher: realites.com.tn | https://www.realites.com.tn/2018/06/steg-augmentation-en-vue-des-prix-de-lelectricite/
- 2018-07-13 | media_cloud | STEG : l'électricité de nos voisins pour faire face à la surconsommation | Publisher: realites.com.tn | https://www.realites.com.tn/2018/07/steg-lelectricite-de-nos-voisins-pour-faire-face-a-la-surconsommation/
- 2018-05-28 | google_news_rss | Comment la climatisation va faire exploser la demande mondiale d'électricité - BFM | Publisher: BFM | https://news.google.com/rss/articles/CBMi4gFBVV95cUxNdEJETl9DTGQwQi1xdjh6NTFtTHo1aFE3WVZua2pMTWg1NllPWm9mZUN1aGVRQTFSVURlaGFsR3J0dHFFNC0zMlg1b1lHM3BzYzBNZ1VYWnMwWEhHR19ueTE0ZDB5RmZjQV9xYzVrY2RjaTRYbkduMFhteFhJVU1HVHdRNWN5SXhQS056cE1oNG5YdFZfZjhsbFFpV0xfWGI0MDFiaWczSTVHMzRvLUNxNTBxVVhqM250NkNiUUQ1QUwxOG8wOE85ZEVneWVIWlYzZUpQRUxneEtwNGhhNXI4UGV3?oc=5
- 2018-05-05 | media_cloud | Gabès et Sfax: coupure d'électricité ce week-end | Publisher: realites.com.tn | https://www.realites.com.tn/2018/05/gabes-et-sfax-coupure-delectricite-ce-week-end/
- 2018-05-25 | media_cloud | STEG: bientôt installation de compteurs intelligents | Publisher: realites.com.tn | https://www.realites.com.tn/2018/05/steg-bientot-installation-de-compteurs-intelligents/
- 2018-07-04 | media_cloud | Tunisie – Gabon: vers l'amélioration de la desserte en eau et en électricité | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2018/07/04/tunisie-gabon-eau-electricite/
- 2018-08-14 | media_cloud | Pour introduire l'électricité chez lui, un citoyen ramène un énorme serpent au siège de la STEG | Publisher: realites.com.tn | https://www.realites.com.tn/2018/08/pour-introduire-lelectricite-chez-lui-un-citoyen-ramene-un-enorme-serpent-au-siege-de-la-steg/
- 2018-07-16 | media_cloud | STEG: Une nouvelle centrale électrique entre en fonction | Publisher: realites.com.tn | https://www.realites.com.tn/2018/07/steg-une-nouvelle-centrale-electrique-entre-en-fonction/
- 2018-06-30 | media_cloud | Inflation, taux d'intérêt et croissance | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2018/06/30/inflation-taux-directeur-inflation-choisir/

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

- 2020-03-16 | Coronavirus-STEG: Le paiement des factures d'électricité est disponible en ligne (lapresse.tn) [electricity_sector] score 0.58  https://lapresse.tn/53203/covid-19-le-paiement-des-factures-delectricite-est-disponible-en-ligne-steg/
- 2020-01-27 | Avec Tunisie Télécom: Consultation et paiement des factures de la STEG à partir de votre mobile (leaders.com.tn) [electricity_sector] score 0.58  http://www.leaders.com.tn/article/28969-avec-tunisie-telecom-consultation-et-paiement-des-factures-de-la-steg-a-partir-de-votre-mobile
- 2020-03-17 | Le paiement des factures d'électricité est disponible en ligne (STEG) (leconomistemaghrebin.com) [electricity_sector] score 0.57  https://www.leconomistemaghrebin.com/2020/03/17/paiement-factures-electricite-disponible-ligne-steg/
- 2020-01-25 | Avec TUNISIE TELECOM : consultation et paiement des factures de la STEG à partir de votre mobile (realites.com.tn) [electricity_sector] score 0.57  https://www.realites.com.tn/2020/01/avec-tunisie-telecom-consultation-et-paiement-des-factures-de-la-steg-a-partir-de-votre-mobile/
- 2020-01-27 | Avec TUNISIE TELECOM : consultation et paiement des factures de la STEG à partir de votre mobile (tunivisions.net) [electricity_sector] score 0.57  https://tunivisions.net/35915/avec-tunisie-telecom-consultation-et-paiement-des-factures-de-la-steg-a-partir-de-votre-mobile/
- 2020-02-22 | STEG : Des coupures d’électricité prévues pour ce dimanche 23 février 2020 à Sousse (gnet.tn) [electricity_outage, electricity_sector] score 0.56  https://news.gnet.tn/steg-des-coupures-delectricite-prevues-pour-ce-dimanche-23-fevrier-2020-a-sousse/
- 2020-06-11 | Hausse des tarifs de l'électricité, la STEG précise (realites.com.tn) [electricity_sector, law_energy] score 0.54  https://www.realites.com.tn/2020/06/hausse-des-tarifs-de-lelectricite-la-steg-precise/
- 2020-04-29 | Accès aux données de consommation d’électricité et de gaz naturel - economie.gouv.fr (economie.gouv.fr) [electricity_sector, fuel_gas_supply] score 0.53  https://news.google.com/rss/articles/CBMixAFBVV95cUxQaWpoY0xVT2VYSzNrLV9ZWTduYnhqYkZwUndINnNVMFQ3QS0yaDc0Mmc3dkQ4TElQMmZ1c1hWVEV6VUdJZXFfcWhjczd0OVVqTkhIRTdkUUNiSjBIUTVqUjFVcDFkSk5VXzFUVHhxcDFwN1FpdVdfM0twTVlqTTlUNXVBOThrN2V6T3BQRlo5SlNaLVJZOVZFeUFzS2RBRjBKbDVBNWtqdzlwWjVaMTBQa29weHJxWVZORDhJQ2ZuTEUtS3Jz?oc=5
- 2020-02-01 | Le PDG de la STEG: "Pas d'augmentation du prix de l'électricité dans le proche avenir" (realites.com.tn) [electricity_sector, prices_economy] score 0.51  https://www.realites.com.tn/2020/02/le-pdg-de-la-steg-pas-daugmentation-du-prix-de-lelectricite-dans-le-proche-avenir/
- 2020-06-28 | Consommation d’électricité : un boîtier pour réduire votre facture - Le Parisien (Le Parisien) [electricity_sector] score 0.50  https://news.google.com/rss/articles/CBMi0AFBVV95cUxPLW11N1EzaHhDN3dkR01WT0FVekE2cG5QT3RRTTZkOFZBUzRudl8zT1ZSTERVRkNlaHpPc1lNXy1GbS13SlJvUzM2UVpkVGJDOWxTMU54VEdDWFpWVlh6TUVHVnlhNDRGbGxhbDAxTUVwY0ZBQXp0ZWdYZGhfQ1RkaUZCcU1UbTYzOFdkMTFMTUJXcDdSNGhtdndpc01EMjJ5dDZjaVBKTWpsUXh0NV9nYkd5aVRfMExfR3ltcGZQLVd2TXhBWjlJWkFZTG9rV2JM?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2020-05-28 | Tarif Bleu EDF : le Tarif Réglementé de l’électricité en France - Choisir.com (Choisir.com) [law_energy] score 0.51  https://news.google.com/rss/articles/CBMirAFBVV95cUxOTnhnUGNGdFVpZzllWGVIYWNTa0d4dGN5ejhYLU9lV0U4SzlJZGF4MkhDMTRzazdRWGpESlZtdzVQZnR4Y09ndXc0RHlVdkN3TmJNSW91YWZIbHhUM1M4VWg3ZTFiNHNtZVowaFY5bFZ3VkM2RV90M1laR1ZDc0VQbWNHRlNMTVQ4VDlQN1ZoTUN5dlFuaFVEOVAwVnlRakNlVFdiRVp3M2JSdUI2?oc=5
- headline 2020-05-11 | TPN : tout savoir sur le Tarif de première nécessité de l’électricité - Choisir.com (Choisir.com) [law_energy] score 0.50  https://news.google.com/rss/articles/CBMinwFBVV95cUxNb29YRnk1MEpRMEU0VU1NUUoyYkRVN0s4bzdFWlN4RnJUSUpaUWRWYUdTTGNPaVBuQXlwMmphV0FaU19mdy0tSUVYYzgtQzNiYlBJeGVVTkwyMGtQVXFTVDc1MTlsaXhwT2tnV0ExMmI2ZWFmUHpTODJrbVd0cjY1dmx1V2ZtaDlxOFd2Mlp4elRQSEZ2Vm5zU0hLMFRRZkU?oc=5
- headline 2020-04-07 | PRISE EN CHARGE DES FACTURES D’EAU ET D’ÉLECTRICITÉ : Les mises au point du gouvernement - Enqueteplus (Enqueteplus) [regime_politics] score 0.44  https://news.google.com/rss/articles/CBMi4gFBVV95cUxNb3pEOGo4Y3RnUFBIbU9vUlNhdUs2eGZ4MWZLNVk5VU9uM2VOVHlMZmswaEpQRDh4R19vN2F3aU42c0tSQnhtR0FGOVI4ekdQd2Z0ZVlDYm1PNVM2VzdQSG0zZFB6Y01mSVd1NmF0bDY1eEwwU1lQM2twa2tYc1FKR21GZW5hbGEzbjN1YUJ4N0lKRGstNjJZV1ZFQ0Zfa3haeEdwbTJqN3BPQ0FYMWEtOUlCZHBQd3ZqMGVyak9VM0twRTJLQTdRWWNPekFaVkdVeGYyQkFMS043aUtBM0xKdi1B?oc=5
- headline 2020-03-10 | la Tunisie au coeur de la transition énergétique (leconomistemaghrebin.com) [law_energy] score 0.44  https://www.leconomistemaghrebin.com/2020/03/10/allemagne-tunisie-coeur-transition-energetique/
- headline 2020-05-07 | Une négociation entre EDF et Total sur l'électricité nucléaire au tarif Arenh est-elle encore possible ? - L'Usine Nouvelle (L'Usine Nouvelle) [law_energy] score 0.40  https://news.google.com/rss/articles/CBMi4gFBVV95cUxNc2JkYV82MFZYX2pEWFFBSjJQdHdIaWxuYldXOURGdXdrcUo4U016UVQ3N0VfMlpIZnFidzBlYXlXMXJtZEpULUQ2Y3ZGeVRrbkVYc1lSeE9IbHdBSU1EOFdsWGlfWUhaYXEwMEVxWmlNMmMzX3FwbDlsamVkS09HZUFoZjVSUFB4eDdJTUxZY19BckNPWFd1SWI5b3I3aW5MUTdLYlpvbGxOVlI1ZXU5ZHRNV2NyYjZNSzZjVTZvX01OYUQ3RE5BaTZTMVl3TjVLT0ZvSGJ2WUt3Y1JBRGtodWpn?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality. Caveats: COVID restrictions overlap this window.


**Retrieved source records**

- 2020-03-16 | media_cloud | Coronavirus-STEG: Le paiement des factures d'électricité est disponible en ligne | Publisher: lapresse.tn | https://lapresse.tn/53203/covid-19-le-paiement-des-factures-delectricite-est-disponible-en-ligne-steg/
- 2020-01-27 | media_cloud | Avec Tunisie Télécom: Consultation et paiement des factures de la STEG à partir de votre mobile | Publisher: leaders.com.tn | http://www.leaders.com.tn/article/28969-avec-tunisie-telecom-consultation-et-paiement-des-factures-de-la-steg-a-partir-de-votre-mobile
- 2020-03-17 | media_cloud | Le paiement des factures d'électricité est disponible en ligne (STEG) | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/03/17/paiement-factures-electricite-disponible-ligne-steg/
- 2020-01-25 | media_cloud | Avec TUNISIE TELECOM : consultation et paiement des factures de la STEG à partir de votre mobile | Publisher: realites.com.tn | https://www.realites.com.tn/2020/01/avec-tunisie-telecom-consultation-et-paiement-des-factures-de-la-steg-a-partir-de-votre-mobile/
- 2020-01-27 | media_cloud | Avec TUNISIE TELECOM : consultation et paiement des factures de la STEG à partir de votre mobile | Publisher: tunivisions.net | https://tunivisions.net/35915/avec-tunisie-telecom-consultation-et-paiement-des-factures-de-la-steg-a-partir-de-votre-mobile/
- 2020-02-22 | media_cloud | STEG : Des coupures d’électricité prévues pour ce dimanche 23 février 2020 à Sousse | Publisher: gnet.tn | https://news.gnet.tn/steg-des-coupures-delectricite-prevues-pour-ce-dimanche-23-fevrier-2020-a-sousse/
- 2020-06-11 | media_cloud | Hausse des tarifs de l'électricité, la STEG précise | Publisher: realites.com.tn | https://www.realites.com.tn/2020/06/hausse-des-tarifs-de-lelectricite-la-steg-precise/
- 2020-04-29 | google_news_rss | Accès aux données de consommation d’électricité et de gaz naturel - economie.gouv.fr | Publisher: economie.gouv.fr | https://news.google.com/rss/articles/CBMixAFBVV95cUxQaWpoY0xVT2VYSzNrLV9ZWTduYnhqYkZwUndINnNVMFQ3QS0yaDc0Mmc3dkQ4TElQMmZ1c1hWVEV6VUdJZXFfcWhjczd0OVVqTkhIRTdkUUNiSjBIUTVqUjFVcDFkSk5VXzFUVHhxcDFwN1FpdVdfM0twTVlqTTlUNXVBOThrN2V6T3BQRlo5SlNaLVJZOVZFeUFzS2RBRjBKbDVBNWtqdzlwWjVaMTBQa29weHJxWVZORDhJQ2ZuTEUtS3Jz?oc=5
- 2020-02-01 | media_cloud | Le PDG de la STEG: "Pas d'augmentation du prix de l'électricité dans le proche avenir" | Publisher: realites.com.tn | https://www.realites.com.tn/2020/02/le-pdg-de-la-steg-pas-daugmentation-du-prix-de-lelectricite-dans-le-proche-avenir/
- 2020-06-28 | google_news_rss | Consommation d’électricité : un boîtier pour réduire votre facture - Le Parisien | Publisher: Le Parisien | https://news.google.com/rss/articles/CBMi0AFBVV95cUxPLW11N1EzaHhDN3dkR01WT0FVekE2cG5QT3RRTTZkOFZBUzRudl8zT1ZSTERVRkNlaHpPc1lNXy1GbS13SlJvUzM2UVpkVGJDOWxTMU54VEdDWFpWVlh6TUVHVnlhNDRGbGxhbDAxTUVwY0ZBQXp0ZWdYZGhfQ1RkaUZCcU1UbTYzOFdkMTFMTUJXcDdSNGhtdndpc01EMjJ5dDZjaVBKTWpsUXh0NV9nYkd5aVRfMExfR3ltcGZQLVd2TXhBWjlJWkFZTG9rV2JM?oc=5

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

- 2020-03-16 | Coronavirus-STEG: Le paiement des factures d'électricité est disponible en ligne (lapresse.tn) [electricity_sector] score 0.58  https://lapresse.tn/53203/covid-19-le-paiement-des-factures-delectricite-est-disponible-en-ligne-steg/
- 2020-03-17 | Le paiement des factures d'électricité est disponible en ligne (STEG) (leconomistemaghrebin.com) [electricity_sector] score 0.57  https://www.leconomistemaghrebin.com/2020/03/17/paiement-factures-electricite-disponible-ligne-steg/
- 2020-09-21 | Perspectives de production d'électricité (lapresse.tn) [electricity_sector] score 0.56  https://lapresse.tn/73967/perspectives-de-production-delectricite-integration-des-technologies-des-energies-renouvelables/
- 2020-09-30 | Gabès : Panne technique à la station d’électricité (STEG) de Ghannouch (realites.com.tn) [electricity_outage, electricity_sector] score 0.55  https://www.realites.com.tn/2020/09/gabes-panne-technique-a-la-station-delectricite-steg-de-ghannouch/
- 2020-06-11 | Hausse des tarifs de l'électricité, la STEG précise (realites.com.tn) [electricity_sector, law_energy] score 0.54  https://www.realites.com.tn/2020/06/hausse-des-tarifs-de-lelectricite-la-steg-precise/
- 2020-04-29 | Accès aux données de consommation d’électricité et de gaz naturel - economie.gouv.fr (economie.gouv.fr) [electricity_sector, fuel_gas_supply] score 0.53  https://news.google.com/rss/articles/CBMixAFBVV95cUxQaWpoY0xVT2VYSzNrLV9ZWTduYnhqYkZwUndINnNVMFQ3QS0yaDc0Mmc3dkQ4TElQMmZ1c1hWVEV6VUdJZXFfcWhjczd0OVVqTkhIRTdkUUNiSjBIUTVqUjFVcDFkSk5VXzFUVHhxcDFwN1FpdVdfM0twTVlqTTlUNXVBOThrN2V6T3BQRlo5SlNaLVJZOVZFeUFzS2RBRjBKbDVBNWtqdzlwWjVaMTBQa29weHJxWVZORDhJQ2ZuTEUtS3Jz?oc=5
- 2020-08-31 | La Tunisie rembourse les dettes de la STEG auprès de la compagnie algérienne Sonatrach (realites.com.tn) [electricity_sector, fuel_gas_supply, law_money] score 0.52  https://www.realites.com.tn/2020/08/la-tunisie-rembourse-les-dettes-de-la-steg-aupres-de-la-compagnie-algerienne-sonatrach/
- 2020-07-10 | STEG : La réalisation, bientôt, d'une centrale photovoltaïque flottante, aux Berges du Lac de Tunis (lapresse.tn) [electricity_sector] score 0.51  https://lapresse.tn/67710/steg-la-realisation-bientot-dune-centrale-photovoltaique-flottante-aux-berges-du-lac-de-tunis/
- 2020-09-28 | Innovation : Qair et la Steg expérimentent le solaire flottant en Tunisie - Jeune Afrique (Jeune Afrique) [electricity_sector] score 0.51  https://news.google.com/rss/articles/CBMizwFBVV95cUxPWHNsT3Z6cVNXZ2VnXzJ1c1NlNzVJdks0dWF4VldCSm9jdzJObHNRRzhjeXptOGFQcERxYzVIS1B2dFdCYmMtMHpTY0hwY0cybm1jQVZxa2xhbFFTaWlBY2FsSGRYa0xTVjAxSjIwanNtMkZaZ0tmVHYtWXk2aUp0SHg2SUJoLWlCRUc2YkNwd0hxNlJnZGZzY3psS1hEYmJQNXRZa1NZeTJqY0pScWVVWndvRExnRXQxeXVyYno2TENIeXd4ZFdxTE5DbWx0RVk?oc=5
- 2020-06-28 | Consommation d’électricité : un boîtier pour réduire votre facture - Le Parisien (Le Parisien) [electricity_sector] score 0.50  https://news.google.com/rss/articles/CBMi0AFBVV95cUxPLW11N1EzaHhDN3dkR01WT0FVekE2cG5QT3RRTTZkOFZBUzRudl8zT1ZSTERVRkNlaHpPc1lNXy1GbS13SlJvUzM2UVpkVGJDOWxTMU54VEdDWFpWVlh6TUVHVnlhNDRGbGxhbDAxTUVwY0ZBQXp0ZWdYZGhfQ1RkaUZCcU1UbTYzOFdkMTFMTUJXcDdSNGhtdndpc01EMjJ5dDZjaVBKTWpsUXh0NV9nYkd5aVRfMExfR3ltcGZQLVd2TXhBWjlJWkFZTG9rV2JM?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2020-08-20 | Le nouveau Casting du gouvernement serait-il la clé de voûte pour sortir de la crise politique en Tunisie? Voix libre ou libre voie? (leaders.com.tn) [regime_politics] score 0.60  http://www.leaders.com.tn/article/30449-le-nouveau-casting-du-gouvernement-serait-il-la-cle-de-voute-pour-sortir-de-la-crise-politique-en-tunisie-voix-libre-ou-libre-voie
- headline 2020-09-23 | Le décret royal sur l'autoconsommation d'électricité relance l'énergie solaire en Espagne - Idealista (Idealista) [law_energy] score 0.58  https://news.google.com/rss/articles/CBMi5AFBVV95cUxOTWRuSTJLekhucWRBTlF3WkNNMXQzMGRhTHc3X19BdkxLVUpFdnhmalN6Q2xoN0lTQUpoc1lpRExCMzJ6MDRVZnVBYjkxei10N0VWWktWWlZJUW1QcWxiNm8wV1FoQzNnRURuRkd2RmRveW1hNFVCNGNNdUM2OUlJRjBMeTRyd242dFV2R1p4QlBwbDBYR01aTWpWLVRoMFZtYW5JODl1S0xGR29zdlFqVGtkc2RIaW54Q1pieWczVklFOWVuMnpPMU91djZxWWdWUmw3WVo0WFgzZm1sOFBSNGFjRmzSAeoBQVVfeXFMUG1idUNQMGN2dm40OW9rVWVLQlV2UGhsSG9iSWwxODZCSFFMRE1Vb1JkYmJPM1J6WmJTazB1dEFJNWZxeWRPcElUVDFzbk14a0tJV0FJWWJBTnBhY3FrTE5na2x1ZkNkd3N5WXA2VFBNMWt2d3dSV0tJSFZKNVRwZXFKVnhlc0hGSlNfZ2tQX2cxenVIdVJDdlJWUWxnTGoxTUZuNUpER05ySzFFaXFzbWo5ajFIdFg4SjBGU2J4T0p4bFV4aXZfd2RZNUlSeE9UQU83S2FPWWxLX1pCNGxqYU42SmpsRXRpU0tB?oc=5
- headline 2020-05-28 | Tarif Bleu EDF : le Tarif Réglementé de l’électricité en France - Choisir.com (Choisir.com) [law_energy] score 0.51  https://news.google.com/rss/articles/CBMirAFBVV95cUxOTnhnUGNGdFVpZzllWGVIYWNTa0d4dGN5ejhYLU9lV0U4SzlJZGF4MkhDMTRzazdRWGpESlZtdzVQZnR4Y09ndXc0RHlVdkN3TmJNSW91YWZIbHhUM1M4VWg3ZTFiNHNtZVowaFY5bFZ3VkM2RV90M1laR1ZDc0VQbWNHRlNMTVQ4VDlQN1ZoTUN5dlFuaFVEOVAwVnlRakNlVFdiRVp3M2JSdUI2?oc=5
- headline 2020-05-11 | TPN : tout savoir sur le Tarif de première nécessité de l’électricité - Choisir.com (Choisir.com) [law_energy] score 0.50  https://news.google.com/rss/articles/CBMinwFBVV95cUxNb29YRnk1MEpRMEU0VU1NUUoyYkRVN0s4bzdFWlN4RnJUSUpaUWRWYUdTTGNPaVBuQXlwMmphV0FaU19mdy0tSUVYYzgtQzNiYlBJeGVVTkwyMGtQVXFTVDc1MTlsaXhwT2tnV0ExMmI2ZWFmUHpTODJrbVd0cjY1dmx1V2ZtaDlxOFd2Mlp4elRQSEZ2Vm5zU0hLMFRRZkU?oc=5
- headline 2020-04-07 | PRISE EN CHARGE DES FACTURES D’EAU ET D’ÉLECTRICITÉ : Les mises au point du gouvernement - Enqueteplus (Enqueteplus) [regime_politics] score 0.44  https://news.google.com/rss/articles/CBMi4gFBVV95cUxNb3pEOGo4Y3RnUFBIbU9vUlNhdUs2eGZ4MWZLNVk5VU9uM2VOVHlMZmswaEpQRDh4R19vN2F3aU42c0tSQnhtR0FGOVI4ekdQd2Z0ZVlDYm1PNVM2VzdQSG0zZFB6Y01mSVd1NmF0bDY1eEwwU1lQM2twa2tYc1FKR21GZW5hbGEzbjN1YUJ4N0lKRGstNjJZV1ZFQ0Zfa3haeEdwbTJqN3BPQ0FYMWEtOUlCZHBQd3ZqMGVyak9VM0twRTJLQTdRWWNPekFaVkdVeGYyQkFMS043aUtBM0xKdi1B?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality. Caveats: COVID restrictions overlap this window.


**Retrieved source records**

- 2020-03-16 | media_cloud | Coronavirus-STEG: Le paiement des factures d'électricité est disponible en ligne | Publisher: lapresse.tn | https://lapresse.tn/53203/covid-19-le-paiement-des-factures-delectricite-est-disponible-en-ligne-steg/
- 2020-03-17 | media_cloud | Le paiement des factures d'électricité est disponible en ligne (STEG) | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/03/17/paiement-factures-electricite-disponible-ligne-steg/
- 2020-09-21 | media_cloud | Perspectives de production d'électricité | Publisher: lapresse.tn | https://lapresse.tn/73967/perspectives-de-production-delectricite-integration-des-technologies-des-energies-renouvelables/
- 2020-09-30 | media_cloud | Gabès : Panne technique à la station d’électricité (STEG) de Ghannouch | Publisher: realites.com.tn | https://www.realites.com.tn/2020/09/gabes-panne-technique-a-la-station-delectricite-steg-de-ghannouch/
- 2020-06-11 | media_cloud | Hausse des tarifs de l'électricité, la STEG précise | Publisher: realites.com.tn | https://www.realites.com.tn/2020/06/hausse-des-tarifs-de-lelectricite-la-steg-precise/
- 2020-04-29 | google_news_rss | Accès aux données de consommation d’électricité et de gaz naturel - economie.gouv.fr | Publisher: economie.gouv.fr | https://news.google.com/rss/articles/CBMixAFBVV95cUxQaWpoY0xVT2VYSzNrLV9ZWTduYnhqYkZwUndINnNVMFQ3QS0yaDc0Mmc3dkQ4TElQMmZ1c1hWVEV6VUdJZXFfcWhjczd0OVVqTkhIRTdkUUNiSjBIUTVqUjFVcDFkSk5VXzFUVHhxcDFwN1FpdVdfM0twTVlqTTlUNXVBOThrN2V6T3BQRlo5SlNaLVJZOVZFeUFzS2RBRjBKbDVBNWtqdzlwWjVaMTBQa29weHJxWVZORDhJQ2ZuTEUtS3Jz?oc=5
- 2020-08-31 | media_cloud | La Tunisie rembourse les dettes de la STEG auprès de la compagnie algérienne Sonatrach | Publisher: realites.com.tn | https://www.realites.com.tn/2020/08/la-tunisie-rembourse-les-dettes-de-la-steg-aupres-de-la-compagnie-algerienne-sonatrach/
- 2020-07-10 | media_cloud | STEG : La réalisation, bientôt, d'une centrale photovoltaïque flottante, aux Berges du Lac de Tunis | Publisher: lapresse.tn | https://lapresse.tn/67710/steg-la-realisation-bientot-dune-centrale-photovoltaique-flottante-aux-berges-du-lac-de-tunis/
- 2020-09-28 | google_news_rss | Innovation : Qair et la Steg expérimentent le solaire flottant en Tunisie - Jeune Afrique | Publisher: Jeune Afrique | https://news.google.com/rss/articles/CBMizwFBVV95cUxPWHNsT3Z6cVNXZ2VnXzJ1c1NlNzVJdks0dWF4VldCSm9jdzJObHNRRzhjeXptOGFQcERxYzVIS1B2dFdCYmMtMHpTY0hwY0cybm1jQVZxa2xhbFFTaWlBY2FsSGRYa0xTVjAxSjIwanNtMkZaZ0tmVHYtWXk2aUp0SHg2SUJoLWlCRUc2YkNwd0hxNlJnZGZzY3psS1hEYmJQNXRZa1NZeTJqY0pScWVVWndvRExnRXQxeXVyYno2TENIeXd4ZFdxTE5DbWx0RVk?oc=5
- 2020-06-28 | google_news_rss | Consommation d’électricité : un boîtier pour réduire votre facture - Le Parisien | Publisher: Le Parisien | https://news.google.com/rss/articles/CBMi0AFBVV95cUxPLW11N1EzaHhDN3dkR01WT0FVekE2cG5QT3RRTTZkOFZBUzRudl8zT1ZSTERVRkNlaHpPc1lNXy1GbS13SlJvUzM2UVpkVGJDOWxTMU54VEdDWFpWVlh6TUVHVnlhNDRGbGxhbDAxTUVwY0ZBQXp0ZWdYZGhfQ1RkaUZCcU1UbTYzOFdkMTFMTUJXcDdSNGhtdndpc01EMjJ5dDZjaVBKTWpsUXh0NV9nYkd5aVRfMExfR3ltcGZQLVd2TXhBWjlJWkFZTG9rV2JM?oc=5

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

- 2021-08-11 | Tunisie : La Consommation d’électricité atteint son pic, la STEG recommande la rationalisation et une climatisation à 26° (gnet.tn) [electricity_sector] score 0.85  https://news.gnet.tn/tunisie-la-consommation-delectricite-atteint-son-pic-la-steg-recommande-la-rationalisation-et-une-climatisation-a-26/
- 2021-08-10 | Tunisie - Canicule : Enregistrement d'un pic de consommation de l'électricité (kapitalis.com) [electricity_sector, heat_cold] score 0.82  http://kapitalis.com/tunisie/2021/08/10/tunisie-canicule-enregistrement-dun-pic-de-consommation-de-lelectricite/
- 2021-08-09 | Tunisie : Longue coupure d’électricité ce lundi au quartier des Jardins d’El-Menzah I (gnet.tn) [electricity_outage, electricity_sector] score 0.58  https://news.gnet.tn/tunisie-longue-coupure-delectricite-ce-lundi-au-quartier-des-jardins-del-menzah-i/
- 2021-01-02 | STEG: Coupure de courant dimanche à Sousse (realites.com.tn) [electricity_outage, electricity_sector] score 0.58  https://www.realites.com.tn/2021/01/steg-coupure-de-courant-dimanche-a-sousse/
- 2021-02-07 | Tunisie : La Steg obtient un prêt de 984 MDT de la Berd (kapitalis.com) [electricity_sector] score 0.54  http://kapitalis.com/tunisie/2021/02/07/tunisie-la-steg-obtient-un-pret-de-984-mdt-de-la-berd/
- 2021-01-09 | En Tunisie, les industriels sont les plus grands consommateurs d’électricité (leconomistemaghrebin.com) [electricity_sector] score 0.53  https://www.leconomistemaghrebin.com/2021/01/09/tunisie-industriels-restent-grands-consommateurs-electricite/
- 2021-02-01 | Tunisie : La STEG va exploiter le gazoduc "Tunis-Mabtouh-Bizerte" (realites.com.tn) [electricity_sector, fuel_gas_supply] score 0.53  https://www.realites.com.tn/2021/02/tunisie-la-steg-exploiter-le-gazoduc-tunis-mabtouh-bizerte/
- 2021-09-19 | Steg: La production de près de 4 centrales électriques consacrée à la couverture des besoins croissants d'énergie (leconomistemaghrebin.com) [electricity_sector] score 0.50  https://www.leconomistemaghrebin.com/2021/09/19/steg-production-4-centrales-electriques-consacree-couverture-besoins-croissants-energie-lutilisation-climatiseurs/
- 2021-01-13 | Actualités Tunisie Focus (tunisiefocus.com) [untagged] score 0.48  https://www.tunisiefocus.com/politique/sam-mo-244973/
- 2021-07-06 | Actualités Tunisie Focus (tunisiefocus.com) [untagged] score 0.48  https://www.tunisiefocus.com/%d8%b9%d8%b1%d8%a8%d9%8a/%d8%b1%d8%a8%d9%91-%d8%b6%d8%a7%d8%b1%d9%91%d8%a9-%d9%86%d8%a7%d9%81%d8%b9%d8%a9-257038/

**Policy, law and regime**
- 2021-07-25 [regime] President suspends parliament and dismisses government (reference list, UNVERIFIED)
- headline 2021-02-03 | Tunisie-FMI | Réaliser des performances, équilibrer les finances publiques (lapresse.tn) [law_money] score 0.67  https://lapresse.tn/86492/tunisie-fmi-realiser-des-performances-equilibrer-les-finances-publiques/
- headline 2021-02-01 | Tunisie : Le gouvernement autorise l'installation d'un gazoduc reliant Tunis et Bizerte (kapitalis.com) [regime_politics] score 0.45  http://kapitalis.com/tunisie/2021/02/01/tunisie-le-gouvernement-autorise-linstallation-dun-gazoduc-reliant-tunis-et-bizerte/
- headline 2021-07-10 | Photovoltaïque : Des acteurs de la filière "inquiets" après la baisse de la subvention accordée aux équipements PV (lapresse.tn) [law_money] score 0.42  https://lapresse.tn/102859/photovoltaique-des-acteurs-de-la-filiere-inquiets-apres-la-baisse-de-la-subvention-accordee-aux-equipements-pv/
- headline 2021-04-14 | Tunisie : Après "l’incursion de la police dans les locaux de la TAP, poursuite du sit-in et boycott des activités du gouvernement" (Syndicats) (gnet.tn) [regime_politics] score 0.42  https://news.gnet.tn/tunisie-apres-lincursion-de-la-police-dans-les-locaux-de-la-tap-poursuite-du-sit-in-et-boycott-des-activites-du-gouvernement-syndicats/
- headline 2021-07-03 | Photovoltaïque: «Sans subvention la filière se porterait mieux » (leconomistemaghrebin.com) [law_money] score 0.41  https://www.leconomistemaghrebin.com/2021/07/03/photovoltaique-sans-subvention-la-filiere-se-porterait-mieux-ali-kanzari-president-de-la-cspv/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2021-08-11 | media_cloud | Tunisie : La Consommation d’électricité atteint son pic, la STEG recommande la rationalisation et une climatisation à 26° | Publisher: gnet.tn | https://news.gnet.tn/tunisie-la-consommation-delectricite-atteint-son-pic-la-steg-recommande-la-rationalisation-et-une-climatisation-a-26/
- 2021-08-10 | media_cloud | Tunisie - Canicule : Enregistrement d'un pic de consommation de l'électricité | Publisher: kapitalis.com | http://kapitalis.com/tunisie/2021/08/10/tunisie-canicule-enregistrement-dun-pic-de-consommation-de-lelectricite/
- 2021-08-09 | media_cloud | Tunisie : Longue coupure d’électricité ce lundi au quartier des Jardins d’El-Menzah I | Publisher: gnet.tn | https://news.gnet.tn/tunisie-longue-coupure-delectricite-ce-lundi-au-quartier-des-jardins-del-menzah-i/
- 2021-01-02 | media_cloud | STEG: Coupure de courant dimanche à Sousse | Publisher: realites.com.tn | https://www.realites.com.tn/2021/01/steg-coupure-de-courant-dimanche-a-sousse/
- 2021-02-07 | media_cloud | Tunisie : La Steg obtient un prêt de 984 MDT de la Berd | Publisher: kapitalis.com | http://kapitalis.com/tunisie/2021/02/07/tunisie-la-steg-obtient-un-pret-de-984-mdt-de-la-berd/
- 2021-01-09 | media_cloud | En Tunisie, les industriels sont les plus grands consommateurs d’électricité | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2021/01/09/tunisie-industriels-restent-grands-consommateurs-electricite/
- 2021-02-01 | media_cloud | Tunisie : La STEG va exploiter le gazoduc "Tunis-Mabtouh-Bizerte" | Publisher: realites.com.tn | https://www.realites.com.tn/2021/02/tunisie-la-steg-exploiter-le-gazoduc-tunis-mabtouh-bizerte/
- 2021-09-19 | media_cloud | Steg: La production de près de 4 centrales électriques consacrée à la couverture des besoins croissants d'énergie | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2021/09/19/steg-production-4-centrales-electriques-consacree-couverture-besoins-croissants-energie-lutilisation-climatiseurs/
- 2021-01-13 | media_cloud | Actualités Tunisie Focus | Publisher: tunisiefocus.com | https://www.tunisiefocus.com/politique/sam-mo-244973/
- 2021-07-06 | media_cloud | Actualités Tunisie Focus | Publisher: tunisiefocus.com | https://www.tunisiefocus.com/%d8%b9%d8%b1%d8%a8%d9%8a/%d8%b1%d8%a8%d9%91-%d8%b6%d8%a7%d8%b1%d9%91%d8%a9-%d9%86%d8%a7%d9%81%d8%b9%d8%a9-257038/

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

- 2022-06-11 | Tunisie : la Steg annonce une coupure d'électricité dimanche à Monastir (kapitalis.com) [electricity_outage, electricity_sector] score 0.75  https://kapitalis.com/tunisie/2022/06/11/tunisie-la-steg-annonce-une-coupure-delectricite-dimanche-a-monastir/
- 2022-06-04 | Tunisie : Coupures d’électricité, dimanche 5 juin 2022, dans 3 gouvernorats (Steg) (kapitalis.com) [electricity_outage, electricity_sector] score 0.68  https://kapitalis.com/tunisie/2022/06/04/tunisie-coupures-delectricite-dimanche-5-juin-2022-dans-3-gouvernorats-steg/
- 2022-02-05 | Tunisie-Steg : Coupures d’électricité, dimanche 6 février, dans 3 gouvernorats (kapitalis.com) [electricity_outage, electricity_sector] score 0.68  http://kapitalis.com/tunisie/2022/02/05/tunisie-steg-coupures-delectricite-dimanche-6-fevrier-dans-3-gouvernorats/
- 2022-05-16 | Tunisie : Oui à la production de l'électricité à partir des énergies renouvelables, non à la privatisation de certaines activités de la STEG (gnet.tn) [electricity_sector, law_energy] score 0.67  https://news.gnet.tn/tunisie-oui-a-la-production-de-lelectricite-a-partir-des-energies-renouvelables-non-a-la-privatisation-de-certaines-activites-de-la-steg/
- 2022-04-16 | Steg-Tunisie : Les zones concernées par les coupures d’électricité prévues dimanche 17 avril 2022 (kapitalis.com) [electricity_outage, electricity_sector] score 0.65  http://kapitalis.com/tunisie/2022/04/16/steg-tunisie-les-zones-concernees-par-les-coupures-delectricite-prevues-dimanche-17-avril-2022/
- 2022-05-16 | Tunisie : La STEG décide une augmentation des tarifs de l’électricité et du gaz (gnet.tn) [electricity_sector, fuel_gas_supply, law_energy] score 0.65  https://news.gnet.tn/tunisie-la-steg-decide-une-augmentation-des-tarifs-de-lelectricite-et-du-gaz/
- 2022-05-16 | Tunisie : La Steg explique la nouvelle hausse des prix du gaz et de l'électricité (kapitalis.com) [electricity_sector, fuel_gas_supply, prices_economy] score 0.64  https://kapitalis.com/tunisie/2022/05/16/tunisie-la-steg-explique-la-nouvelle-hausse-des-prix-du-gaz-et-de-lelectricite/
- 2022-02-15 | STEG : Coupure d'électricité à Gabès les 15 et 18 février (realites.com.tn) [electricity_outage, electricity_sector] score 0.63  https://www.realites.com.tn/2022/02/steg-coupure-delectricite-a-gabes-les-15-et-18-fevrier/
- 2022-02-15 | Steg : Coupure d'électricité à Gabès mardi 15 et vendredi 18 février 2022 (lapresse.tn) [electricity_outage, electricity_sector] score 0.61  https://lapresse.tn/123202/steg-coupure-delectricite-a-gabes-mardi-15-et-vendredi-18-fevrier-2022/
- 2022-05-12 | Tunisie : Les nouveaux tarifs de la Steg (kapitalis.com) [electricity_sector, law_energy] score 0.57  https://kapitalis.com/tunisie/2022/05/12/tunisie-les-nouveaux-tarifs-de-la-steg/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2022-06-11 | Tunisie : Taboubi continue de torpiller le projet d'accord avec le FMI (kapitalis.com) [law_money] score 0.55  https://kapitalis.com/tunisie/2022/06/11/tunisie-taboubi-continue-de-torpiller-le-projet-daccord-avec-le-fmi/
- headline 2022-02-13 | Tunisie : Kaïs Saïed ne recule pas et signe de décret portant création du CSPM (kapitalis.com) [law_energy] score 0.52  http://kapitalis.com/tunisie/2022/02/13/tunisie-kais-saied-ne-recule-pas-et-signe-de-decret-portant-creation-du-cspm/
- headline 2022-05-16 | Tunisie : La STEG décide une augmentation des tarifs de l’électricité et du gaz (gnet.tn) [law_energy] score 0.52  https://news.gnet.tn/tunisie-la-steg-decide-une-augmentation-des-tarifs-de-lelectricite-et-du-gaz/
- headline 2022-07-21 | Un décret pour couper l'électricité des particuliers cet hiver est-il à l'étude ? - TF1 Info (TF1 Info) [law_energy] score 0.51  https://news.google.com/rss/articles/CBMi4AFBVV95cUxOX1o1Rk42cVUxcVZ4YUUwR2tUTzF6ZmhzUEJ2cGpsUEN2NktYUG1GSElNMlhhRUU1bGRmSm9uNXUzQlo2VGVxbzhLR0xvUVNjQlZldDVIMGVHQVVMdXIzZEVZRWUwU3JBUVdrcVUyMEFsZmlCRWQxMklmcDFhTXQ4V0hfNjNEMklieFRGdVdWRGRJQm5BVEpUN3d4elRiR3B0UUY3NTk5RnQxcGFTMWUzY1BCSkdBaHZtMHQzbENxRC1GNEcteTNUd09vUU5LUGxhcjBOdTRrVlFsaXUxSEZVTw?oc=5
- headline 2022-06-09 | Tunisie : Hmaïdi annonce le prolongement de la grève d'une deuxième semaine, si le décret présidentiel n'est pas annulé (gnet.tn) [law_energy] score 0.50  https://news.gnet.tn/tunisie-hmaidi-annonce-le-prolongement-de-la-greve-dune-deuxieme-semaine-si-le-decret-presidentiel-nest-pas-annule/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2022-06-11 | media_cloud | Tunisie : la Steg annonce une coupure d'électricité dimanche à Monastir | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/06/11/tunisie-la-steg-annonce-une-coupure-delectricite-dimanche-a-monastir/
- 2022-06-04 | media_cloud | Tunisie : Coupures d’électricité, dimanche 5 juin 2022, dans 3 gouvernorats (Steg) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/06/04/tunisie-coupures-delectricite-dimanche-5-juin-2022-dans-3-gouvernorats-steg/
- 2022-02-05 | media_cloud | Tunisie-Steg : Coupures d’électricité, dimanche 6 février, dans 3 gouvernorats | Publisher: kapitalis.com | http://kapitalis.com/tunisie/2022/02/05/tunisie-steg-coupures-delectricite-dimanche-6-fevrier-dans-3-gouvernorats/
- 2022-05-16 | media_cloud | Tunisie : Oui à la production de l'électricité à partir des énergies renouvelables, non à la privatisation de certaines activités de la STEG | Publisher: gnet.tn | https://news.gnet.tn/tunisie-oui-a-la-production-de-lelectricite-a-partir-des-energies-renouvelables-non-a-la-privatisation-de-certaines-activites-de-la-steg/
- 2022-04-16 | media_cloud | Steg-Tunisie : Les zones concernées par les coupures d’électricité prévues dimanche 17 avril 2022 | Publisher: kapitalis.com | http://kapitalis.com/tunisie/2022/04/16/steg-tunisie-les-zones-concernees-par-les-coupures-delectricite-prevues-dimanche-17-avril-2022/
- 2022-05-16 | media_cloud | Tunisie : La STEG décide une augmentation des tarifs de l’électricité et du gaz | Publisher: gnet.tn | https://news.gnet.tn/tunisie-la-steg-decide-une-augmentation-des-tarifs-de-lelectricite-et-du-gaz/
- 2022-05-16 | media_cloud | Tunisie : La Steg explique la nouvelle hausse des prix du gaz et de l'électricité | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/05/16/tunisie-la-steg-explique-la-nouvelle-hausse-des-prix-du-gaz-et-de-lelectricite/
- 2022-02-15 | media_cloud | STEG : Coupure d'électricité à Gabès les 15 et 18 février | Publisher: realites.com.tn | https://www.realites.com.tn/2022/02/steg-coupure-delectricite-a-gabes-les-15-et-18-fevrier/
- 2022-02-15 | media_cloud | Steg : Coupure d'électricité à Gabès mardi 15 et vendredi 18 février 2022 | Publisher: lapresse.tn | https://lapresse.tn/123202/steg-coupure-delectricite-a-gabes-mardi-15-et-vendredi-18-fevrier-2022/
- 2022-05-12 | media_cloud | Tunisie : Les nouveaux tarifs de la Steg | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/05/12/tunisie-les-nouveaux-tarifs-de-la-steg/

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

- 2023-07-09 | STEG: La Tunisie a connu samedi son 1er pic de consommation électrique de l'été (lapresse.tn) [electricity_sector] score 0.79  https://lapresse.tn/162884/la-tunisie-a-connu-samedi-son-1er-pic-de-consommation-electrique-de-lete-steg/
- 2023-07-20 | Coupure d'électricité et sur-consommation: la solution de la STEG (realites.com.tn) [electricity_outage, electricity_sector] score 0.79  https://realites.com.tn/fr/coupure-delectricite-et-sur-consommation-la-solution-de-la-steg/
- 2023-07-10 | STEG : premier pic de demande d'électricité de la saison enregistré (realites.com.tn) [electricity_sector] score 0.76  https://realites.com.tn/fr/steg-premier-pic-de-demande-delectricite-de-la-saison-enregistre/
- 2023-07-10 | Vague de chaleur et pic de consommation électrique en Tunisie (kapitalis.com) [heat_cold] score 0.72  https://kapitalis.com/tunisie/2023/07/10/vague-de-chaleur-et-pic-de-consommation-electrique-en-tunisie/
- 2023-07-11 | Consommation d'électricité: la Tunisie bat un nouveau record (realites.com.tn) [electricity_sector] score 0.66  https://realites.com.tn/fr/consommation-delectricite-la-tunisie-bat-un-nouveau-record/
- 2023-08-15 | Tunisie : baisse de la production globale d’électricité (-8%) (kapitalis.com) [electricity_sector] score 0.65  https://kapitalis.com/tunisie/2023/08/15/tunisie-baisse-de-la-production-globale-delectricite-8/
- 2023-07-20 | Nouveau pic de consommation d'énergie (lapresse.tn) [untagged] score 0.63  https://lapresse.tn/163593/nouveau-pic-de-consommation-denergie-la-steg-fait-recourt-au-delestage-electrique-periodique/
- 2023-07-15 | Tunisie: la production d’électricité a baissé de 5% (leconomistemaghrebin.com) [electricity_sector] score 0.62  https://www.leconomistemaghrebin.com/2023/07/15/tunisie-la-production-delectricite-a-baisse-de-5/
- 2023-07-13 | STEG: coupure de courant à Monastir ce dimanche (realites.com.tn) [electricity_outage, electricity_sector] score 0.58  https://realites.com.tn/fr/steg-coupure-de-courant-a-monastir-ce-dimanche/
- 2023-04-12 | Tunisie : distribution de 4 millions d’ampoules LED à faible consommation d’énergie (kapitalis.com) [untagged] score 0.57  https://kapitalis.com/tunisie/2023/04/12/tunisie-distribution-de-4-millions-dampoules-led-a-faible-consommation-denergie/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2023-06-23 | Accord entre la Tunisie et le FMI sur un programme de réformes "juste" (leconomistemaghrebin.com) [law_money] score 0.55  https://www.leconomistemaghrebin.com/2023/06/23/accord-entre-la-tunisie-et-le-fmi-sur-un-programme-de-reformes-juste/
- headline 2023-04-26 | La Tunisie a de bonnes raisons de rejeter l’accord avec le FMI (kapitalis.com) [law_money] score 0.55  https://kapitalis.com/tunisie/2023/04/26/la-tunisie-a-de-bonnes-raisons-de-rejeter-laccord-avec-le-fmi/
- headline 2023-06-22 | Tunisie: 9,8 milliards de dinars évités grâce à la maîtrise de l'énergie en 12 ans (leconomistemaghrebin.com) [law_money] score 0.54  https://www.leconomistemaghrebin.com/2023/06/22/tunisie-98-milliards-de-dinars-evites-grace-a-la-maitrise-de-lenergie-en-12-ans/
- headline 2023-04-10 | Tunisie : Chebbi critique les déclarations du chef de l'Etat sur le FMI, et avertit contre "un effondrement imminent" (gnet.tn) [law_money] score 0.53  https://news.gnet.tn/tunisie-chebbi-critique-les-declarations-du-chef-de-letat-sur-le-fmi-et-avertit-contre-un-effondrement-imminent/
- headline 2023-04-11 | Le FMI ne ferme pas la porte devant la Tunisie (kapitalis.com) [law_money] score 0.52  https://kapitalis.com/tunisie/2023/04/11/le-fmi-ne-ferme-pas-la-porte-devant-la-tunisie/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2023-07-09 | media_cloud | STEG: La Tunisie a connu samedi son 1er pic de consommation électrique de l'été | Publisher: lapresse.tn | https://lapresse.tn/162884/la-tunisie-a-connu-samedi-son-1er-pic-de-consommation-electrique-de-lete-steg/
- 2023-07-20 | media_cloud | Coupure d'électricité et sur-consommation: la solution de la STEG | Publisher: realites.com.tn | https://realites.com.tn/fr/coupure-delectricite-et-sur-consommation-la-solution-de-la-steg/
- 2023-07-10 | media_cloud | STEG : premier pic de demande d'électricité de la saison enregistré | Publisher: realites.com.tn | https://realites.com.tn/fr/steg-premier-pic-de-demande-delectricite-de-la-saison-enregistre/
- 2023-07-10 | media_cloud | Vague de chaleur et pic de consommation électrique en Tunisie | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2023/07/10/vague-de-chaleur-et-pic-de-consommation-electrique-en-tunisie/
- 2023-07-11 | media_cloud | Consommation d'électricité: la Tunisie bat un nouveau record | Publisher: realites.com.tn | https://realites.com.tn/fr/consommation-delectricite-la-tunisie-bat-un-nouveau-record/
- 2023-08-15 | media_cloud | Tunisie : baisse de la production globale d’électricité (-8%) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2023/08/15/tunisie-baisse-de-la-production-globale-delectricite-8/
- 2023-07-20 | media_cloud | Nouveau pic de consommation d'énergie | Publisher: lapresse.tn | https://lapresse.tn/163593/nouveau-pic-de-consommation-denergie-la-steg-fait-recourt-au-delestage-electrique-periodique/
- 2023-07-15 | media_cloud | Tunisie: la production d’électricité a baissé de 5% | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2023/07/15/tunisie-la-production-delectricite-a-baisse-de-5/
- 2023-07-13 | media_cloud | STEG: coupure de courant à Monastir ce dimanche | Publisher: realites.com.tn | https://realites.com.tn/fr/steg-coupure-de-courant-a-monastir-ce-dimanche/
- 2023-04-12 | media_cloud | Tunisie : distribution de 4 millions d’ampoules LED à faible consommation d’énergie | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2023/04/12/tunisie-distribution-de-4-millions-dampoules-led-a-faible-consommation-denergie/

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

- 2013-11-13 | Des ajustements prévus au niveau des factures de consommation de la STEG (leconomistemaghrebin.com) [electricity_sector] score 0.56  http://www.leconomistemaghrebin.com/2013/11/13/des-ajustements-prevus-au-niveau-des-factures-de-consommation-de-la-steg/
- 2013-10-07 | Tunisie : Le PDG de la STEG annonce l'annulation de la facture intermédiaire (leconomistemaghrebin.com) [electricity_sector] score 0.55  http://www.leconomistemaghrebin.com/2013/10/07/le-pdg-de-la-steg-annonce-lannulation-de-la-facture-intermediaire/
- 2013-09-29 | Tunisia leads Arab countries in sustainable energy - Utilities Middle East (Utilities Middle East) [untagged] score 0.53  https://news.google.com/rss/articles/CBMingFBVV95cUxQVkx1Q2FYTjNIblpTSXFZUGFwLUtzcklFM3lpRjcyVlNsdTNGVXg0UmpTYlpjZXNZQjJINmZSclNQNHdTc1lnQjBCTTFUeVgyYWw1d2dNY1phZEpvM0hYLXpTT2NUQkJUNmdHYzJzS01QYk9yb0c1Z1lYTURMa2tEVU9lM3p2cUNHUnRoTmZoSDJIN0R5OVNVSG5RdGhfQQ?oc=5
- 2013-09-20 | Tunisie : Les agents et les cadres de la STEG observent un sit-in de protestation (leconomistemaghrebin.com) [electricity_sector, unrest_strike] score 0.48  http://www.leconomistemaghrebin.com/2013/09/20/les-agents-et-les-cadres-de-la-steg-observent-un-sit-in-de-protestation/
- 2013-09-16 | Political Deadlock in Tunisia: 9oddem el UIB - Creative Time Reports (Creative Time Reports) [untagged] score 0.44  https://news.google.com/rss/articles/CBMingFBVV95cUxQYTZmMzhjanZySmlDRG9zQVhIY0o3OER3dGg4UzJlbk90ODJ4NDdwbmFoTmVXUmRoTDJ0dXNjWVozeWdkR3RkWV9QQmczVWRtQWpRN2paYzRLN2pCVF93UjdGMTRsaElFUUZ4OVQwWEoza2Y4UTVNXzAtLURVR3MzNzktQ1FlZlFKaWNYYUc2TFY5NU1WVGRYeHhfdWhwZw?oc=5
- 2013-11-04 | Rachid Dali nommé PDG de la Société Tunisienne de l’Electricité et du Gaz(STEG) (leconomistemaghrebin.com) [electricity_sector, fuel_gas_supply] score 0.44  http://www.leconomistemaghrebin.com/2013/11/04/rachid-dali-nomme-pdg-de-la-societe-tunisienne-de-lelectricite-et-du-gazsteg/
- 2013-09-24 | Coûts de production de l’électricité en France - Connaissance des Énergies (Connaissance des Énergies) [electricity_sector] score 0.44  https://news.google.com/rss/articles/CBMivAFBVV95cUxONGczdVI2ajF6UHVGbmU1dy1DRU1fcUpVa3hwemJodV9vS3A0Rl83NVJrSV9fTXpheEFscFNtbXBTSmtpRGhUMktjdXh5T1lmVnFDWUxRdGdrZzQyczdlQ0xZUkVSUkd0Q2Myc2JuOWs2amVWOU5Qb09zcHhGek45Sjd1VFp2aTN3Z0tMd1lzUkstUHZKWDNUamNrVGVEc1FPSGJZSXpEZE5xN1JPNElNSDlHbXJsVHlyMEswdA?oc=5
- 2013-09-20 | Tunisie : Vers la suppression de la subvention destinée aux industries énergivores (leconomistemaghrebin.com) [prices_economy, law_money] score 0.44  http://www.leconomistemaghrebin.com/2013/09/20/vers-la-suppression-de-la-subvention-destinee-aux-industries-energivores/
- 2013-11-15 | Tunisie : Journée d'information sur les biens et avoirs confisqués par l'Etat (leconomistemaghrebin.com) [untagged] score 0.44  http://www.leconomistemaghrebin.com/2013/11/15/journee-dinformation-sur-les-biens-et-avoirs-confisques-par-letat/
- 2013-09-17 | Tunisie-Médias : Chronique d'une journée de grève générale - Kapitalis (Kapitalis) [unrest_strike] score 0.43  https://news.google.com/rss/articles/CBMipAFBVV95cUxQdTdENnROdDVpXzZNU05lYVlkVjdaWjhfaXc4ZklxMkpXN0p5N2JneDJ0dzMwSXpVd2dZdWdvRnhKeU9xcS1YMTh0V3hpbUJfNmdHak9HSGgyVmNsUlVTZk5sZTZmZ3pXWVRlbmFsWnFpMy02RndZMk9oc1pTUndUOS1MTGhSZFhpenVlLS0zamk2eGhobDJRUFcwdzlwVE5uYkhyYw?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2013-09-20 | Tunisie : Vers la suppression de la subvention destinée aux industries énergivores (leconomistemaghrebin.com) [law_money] score 0.64  http://www.leconomistemaghrebin.com/2013/09/20/vers-la-suppression-de-la-subvention-destinee-aux-industries-energivores/
- headline 2013-11-14 | France/Tunisie : subvention de 1,3 million de DT pour les régions déshéritées (leconomistemaghrebin.com) [law_money] score 0.60  http://www.leconomistemaghrebin.com/2013/11/14/francetunisie-subvention-de-13-million-de-dt-pour-les-regions-desheritees/
- headline 2013-11-21 | Nidhal Ouerfelli : le montant de la subvention de l’énergie sera revu à la baisse (leconomistemaghrebin.com) [law_money] score 0.59  http://www.leconomistemaghrebin.com/2013/11/21/nidhal-ouerfelli-la-subvention-de-lenergie-sera-revu-a-la-baisse/
- headline 2013-11-14 | UTICA : création d’un comité de suivi de la Loi de finances et du budget 2014 (leconomistemaghrebin.com) [law_money] score 0.57  http://www.leconomistemaghrebin.com/2013/11/14/utica-creation-dun-comite-de-suivi-de-la-loi-de-finances-et-du-budget-2014/
- headline 2013-09-20 | Une délégation du FMI au chevet de l’économie tunisienne (leconomistemaghrebin.com) [law_money] score 0.49  http://www.leconomistemaghrebin.com/2013/09/20/une-delegation-du-fmi-au-chevet-de-leconomie-tunisienne/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2013-11-13 | media_cloud | Des ajustements prévus au niveau des factures de consommation de la STEG | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2013/11/13/des-ajustements-prevus-au-niveau-des-factures-de-consommation-de-la-steg/
- 2013-10-07 | media_cloud | Tunisie : Le PDG de la STEG annonce l'annulation de la facture intermédiaire | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2013/10/07/le-pdg-de-la-steg-annonce-lannulation-de-la-facture-intermediaire/
- 2013-09-29 | google_news_rss | Tunisia leads Arab countries in sustainable energy - Utilities Middle East | Publisher: Utilities Middle East | https://news.google.com/rss/articles/CBMingFBVV95cUxQVkx1Q2FYTjNIblpTSXFZUGFwLUtzcklFM3lpRjcyVlNsdTNGVXg0UmpTYlpjZXNZQjJINmZSclNQNHdTc1lnQjBCTTFUeVgyYWw1d2dNY1phZEpvM0hYLXpTT2NUQkJUNmdHYzJzS01QYk9yb0c1Z1lYTURMa2tEVU9lM3p2cUNHUnRoTmZoSDJIN0R5OVNVSG5RdGhfQQ?oc=5
- 2013-09-20 | media_cloud | Tunisie : Les agents et les cadres de la STEG observent un sit-in de protestation | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2013/09/20/les-agents-et-les-cadres-de-la-steg-observent-un-sit-in-de-protestation/
- 2013-09-16 | google_news_rss | Political Deadlock in Tunisia: 9oddem el UIB - Creative Time Reports | Publisher: Creative Time Reports | https://news.google.com/rss/articles/CBMingFBVV95cUxQYTZmMzhjanZySmlDRG9zQVhIY0o3OER3dGg4UzJlbk90ODJ4NDdwbmFoTmVXUmRoTDJ0dXNjWVozeWdkR3RkWV9QQmczVWRtQWpRN2paYzRLN2pCVF93UjdGMTRsaElFUUZ4OVQwWEoza2Y4UTVNXzAtLURVR3MzNzktQ1FlZlFKaWNYYUc2TFY5NU1WVGRYeHhfdWhwZw?oc=5
- 2013-11-04 | media_cloud | Rachid Dali nommé PDG de la Société Tunisienne de l’Electricité et du Gaz(STEG) | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2013/11/04/rachid-dali-nomme-pdg-de-la-societe-tunisienne-de-lelectricite-et-du-gazsteg/
- 2013-09-24 | google_news_rss | Coûts de production de l’électricité en France - Connaissance des Énergies | Publisher: Connaissance des Énergies | https://news.google.com/rss/articles/CBMivAFBVV95cUxONGczdVI2ajF6UHVGbmU1dy1DRU1fcUpVa3hwemJodV9vS3A0Rl83NVJrSV9fTXpheEFscFNtbXBTSmtpRGhUMktjdXh5T1lmVnFDWUxRdGdrZzQyczdlQ0xZUkVSUkd0Q2Myc2JuOWs2amVWOU5Qb09zcHhGek45Sjd1VFp2aTN3Z0tMd1lzUkstUHZKWDNUamNrVGVEc1FPSGJZSXpEZE5xN1JPNElNSDlHbXJsVHlyMEswdA?oc=5
- 2013-09-20 | media_cloud | Tunisie : Vers la suppression de la subvention destinée aux industries énergivores | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2013/09/20/vers-la-suppression-de-la-subvention-destinee-aux-industries-energivores/
- 2013-11-15 | media_cloud | Tunisie : Journée d'information sur les biens et avoirs confisqués par l'Etat | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2013/11/15/journee-dinformation-sur-les-biens-et-avoirs-confisques-par-letat/
- 2013-09-17 | google_news_rss | Tunisie-Médias : Chronique d'une journée de grève générale - Kapitalis | Publisher: Kapitalis | https://news.google.com/rss/articles/CBMipAFBVV95cUxQdTdENnROdDVpXzZNU05lYVlkVjdaWjhfaXc4ZklxMkpXN0p5N2JneDJ0dzMwSXpVd2dZdWdvRnhKeU9xcS1YMTh0V3hpbUJfNmdHak9HSGgyVmNsUlVTZk5sZTZmZ3pXWVRlbmFsWnFpMy02RndZMk9oc1pTUndUOS1MTGhSZFhpenVlLS0zamk2eGhobDJRUFcwdzlwVE5uYkhyYw?oc=5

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

- 2016-12-03 | STEG: Kasserine privée d’électricité, demain (realites.com.tn) [electricity_sector] score 0.58  http://www.realites.com.tn/2016/12/steg-kasserine-privee-delectricite-demain/?pk_campaign=feed&pk_kwd=steg-kasserine-privee-delectricite-demain
- 2016-12-12 | Coupure générale d'électricité - franceguyane.fr (franceguyane.fr) [electricity_outage, electricity_sector] score 0.51  https://news.google.com/rss/articles/CBMioAFBVV95cUxNY0RBVzY1UVNfZFRXRHF0blp6a19xM0c3THVQZ0FNUGhRWTVfTFZibTVwU3lFc3V6T29jRW56VGxfNTNEN2FuUVRRN3M4Y05hdjFGVDE0RF9QSEpleVVCOUd4VWFLcVZfb25pemcwS2tNenJ3bXBoX3FCQ0hUV0N5Mnp2LVRfYnNWb05obUk3VllVUXhDMEpIUTBwYUtmOHlh?oc=5
- 2016-11-02 | 2 morts dans une clinique à Tunis à cause d’une coupure de l’électricité (realites.com.tn) [electricity_outage, electricity_sector] score 0.50  http://www.realites.com.tn/2016/11/2-morts-dans-une-clinique-a-tunis-a-cause-dune-coupure-de-lelectricite/?pk_campaign=feed&pk_kwd=2-morts-dans-une-clinique-a-tunis-a-cause-dune-coupure-de-lelectricite
- 2016-11-22 | Un ingénieur tunisien invente un dos d’âne générateur d’électricité (realites.com.tn) [electricity_sector] score 0.47  http://www.realites.com.tn/2016/11/un-ingenieur-tunisien-invente-un-dos-dane-generateur-delectricite/?pk_campaign=feed&pk_kwd=un-ingenieur-tunisien-invente-un-dos-dane-generateur-delectricite
- 2016-11-03 | La STEG sous le poids d’une dette astronomique (realites.com.tn) [electricity_sector, law_money] score 0.47  http://www.realites.com.tn/2016/11/la-steg-sous-le-poids-dune-dette-astronomique/?pk_campaign=feed&pk_kwd=la-steg-sous-le-poids-dune-dette-astronomique
- 2016-08-29 | Le Grand Tunis sans électricité la nuit du 29 août (realites.com.tn) [electricity_sector] score 0.45  http://www.realites.com.tn/2016/08/le-grand-tunis-sans-electricite-la-nuit-du-29-aout/
- 2016-11-22 | la Tunisie à l’épreuve de la transition économique (leconomistemaghrebin.com) [untagged] score 0.45  http://www.leconomistemaghrebin.com/2016/11/22/tunisia-2020-regards-croises-conference-internationale-investissement/
- 2016-11-29 | Tunisia 2020 (leconomistemaghrebin.com) [untagged] score 0.44  http://www.leconomistemaghrebin.com/2016/11/29/tunisia-2020-programme-officiel/
- 2016-11-08 | La France menacée de coupures d’électricité cet hiver - l'Opinion (l'Opinion) [electricity_outage, electricity_sector] score 0.44  https://news.google.com/rss/articles/CBMijgFBVV95cUxOQWFJSXZhMWNMSTNKRGtQQnZleXY2Wk81NVNFSUJQMThvMWhrQkp3a1RCRmpkZUZFS3NDTTdud213SGlBd09SdDFTSXc0Y2lxUXhyYzAzRDJPcmJkVHBQQ2RZdzFhOE15ejRKSHJpc3Q4SHR0aGQtREZ0cGZDcEdmQkJjcDh0ZFpsdkJMeHF3?oc=5
- 2016-11-28 | Tunisia 2020: la BEI signera de nouveaux financements de 502 millions d'euros (leconomistemaghrebin.com) [untagged] score 0.44  http://www.leconomistemaghrebin.com/2016/11/28/tunisia-2020-bei-signera-de-nouveaux-financements-de-502-millions-deuros/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2016-12-03 | Loi de finances 2017 (realites.com.tn) [law_money] score 0.70  http://www.realites.com.tn/2016/12/loi-de-finances-2017-les-avocats-encore-en-rogne/?pk_campaign=feed&pk_kwd=loi-de-finances-2017-les-avocats-encore-en-rogne
- headline 2016-12-13 | Adoption de la loi de Finances 2017 … Et après ! (realites.com.tn) [law_money] score 0.64  http://www.realites.com.tn/2016/12/adoption-de-la-loi-de-finances-2017-et-apres/?pk_campaign=feed&pk_kwd=adoption-de-la-loi-de-finances-2017-et-apres
- headline 2016-11-04 | des factures « électrisantes » faute de subvention de l’Etat (realites.com.tn) [law_money] score 0.51  http://www.realites.com.tn/2017/07/steg-des-factures-electrisantes-faute-de-subvention-de-letat/
- headline 2016-12-03 | Accord gouvernement-UGTT: le FMI serait-il contre? (realites.com.tn) [law_money, regime_politics] score 0.45  http://www.realites.com.tn/2016/12/accord-gouvernement-ugtt-le-fmi-serait-il-contre/?pk_campaign=feed&pk_kwd=accord-gouvernement-ugtt-le-fmi-serait-il-contre
- headline 2016-07-02 | Dette publique de la Tunisie (leconomistemaghrebin.com) [law_money] score 0.38  http://www.leconomistemaghrebin.com/2016/07/02/dette-publique-tunisie-taux-perspectives/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2016-12-03 | media_cloud | STEG: Kasserine privée d’électricité, demain | Publisher: realites.com.tn | http://www.realites.com.tn/2016/12/steg-kasserine-privee-delectricite-demain/?pk_campaign=feed&pk_kwd=steg-kasserine-privee-delectricite-demain
- 2016-12-12 | google_news_rss | Coupure générale d'électricité - franceguyane.fr | Publisher: franceguyane.fr | https://news.google.com/rss/articles/CBMioAFBVV95cUxNY0RBVzY1UVNfZFRXRHF0blp6a19xM0c3THVQZ0FNUGhRWTVfTFZibTVwU3lFc3V6T29jRW56VGxfNTNEN2FuUVRRN3M4Y05hdjFGVDE0RF9QSEpleVVCOUd4VWFLcVZfb25pemcwS2tNenJ3bXBoX3FCQ0hUV0N5Mnp2LVRfYnNWb05obUk3VllVUXhDMEpIUTBwYUtmOHlh?oc=5
- 2016-11-02 | media_cloud | 2 morts dans une clinique à Tunis à cause d’une coupure de l’électricité | Publisher: realites.com.tn | http://www.realites.com.tn/2016/11/2-morts-dans-une-clinique-a-tunis-a-cause-dune-coupure-de-lelectricite/?pk_campaign=feed&pk_kwd=2-morts-dans-une-clinique-a-tunis-a-cause-dune-coupure-de-lelectricite
- 2016-11-22 | media_cloud | Un ingénieur tunisien invente un dos d’âne générateur d’électricité | Publisher: realites.com.tn | http://www.realites.com.tn/2016/11/un-ingenieur-tunisien-invente-un-dos-dane-generateur-delectricite/?pk_campaign=feed&pk_kwd=un-ingenieur-tunisien-invente-un-dos-dane-generateur-delectricite
- 2016-11-03 | media_cloud | La STEG sous le poids d’une dette astronomique | Publisher: realites.com.tn | http://www.realites.com.tn/2016/11/la-steg-sous-le-poids-dune-dette-astronomique/?pk_campaign=feed&pk_kwd=la-steg-sous-le-poids-dune-dette-astronomique
- 2016-08-29 | media_cloud | Le Grand Tunis sans électricité la nuit du 29 août | Publisher: realites.com.tn | http://www.realites.com.tn/2016/08/le-grand-tunis-sans-electricite-la-nuit-du-29-aout/
- 2016-11-22 | media_cloud | la Tunisie à l’épreuve de la transition économique | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2016/11/22/tunisia-2020-regards-croises-conference-internationale-investissement/
- 2016-11-29 | media_cloud | Tunisia 2020 | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2016/11/29/tunisia-2020-programme-officiel/
- 2016-11-08 | google_news_rss | La France menacée de coupures d’électricité cet hiver - l'Opinion | Publisher: l'Opinion | https://news.google.com/rss/articles/CBMijgFBVV95cUxOQWFJSXZhMWNMSTNKRGtQQnZleXY2Wk81NVNFSUJQMThvMWhrQkp3a1RCRmpkZUZFS3NDTTdud213SGlBd09SdDFTSXc0Y2lxUXhyYzAzRDJPcmJkVHBQQ2RZdzFhOE15ejRKSHJpc3Q4SHR0aGQtREZ0cGZDcEdmQkJjcDh0ZFpsdkJMeHF3?oc=5
- 2016-11-28 | media_cloud | Tunisia 2020: la BEI signera de nouveaux financements de 502 millions d'euros | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2016/11/28/tunisia-2020-bei-signera-de-nouveaux-financements-de-502-millions-deuros/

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

- 2017-08-04 | Consommation record de l’électricité: La STEG recourt à l’importation (realites.com.tn) [electricity_sector] score 0.62  http://www.realites.com.tn/2017/08/consommation-record-de-lelectricite-la-steg-recourt-a-limportation/
- 2017-07-06 | La STEG face aux défis de la surconsommation estivale d’électricité (realites.com.tn) [electricity_sector] score 0.57  http://www.realites.com.tn/2017/07/la-steg-face-aux-defis-de-la-surconsommation-estivale-delectricite/
- 2017-08-03 | TuNur, un projet de production et d'exportation d’électricité vers l’Europe (leconomistemaghrebin.com) [electricity_sector] score 0.51  http://www.leconomistemaghrebin.com/2017/08/03/tunisie-tunur-projet-de-production-dexportation-delectricite-vers-leurope/
- 2017-07-04 | Saint-Saëns. L'accident d'une ambulance provoque une coupure d'électricité - Actu.fr (Actu.fr) [electricity_outage, electricity_sector] score 0.44  https://news.google.com/rss/articles/CBMixgFBVV95cUxORzd6TWxfTzBIZUdCdjJyMkxNelM4UWliczVsWGc0ajc2dTdreC1VZmZkUFFDX1lvb1ZtdFZEQVY2QS10eEctaFZhSlNBVUNWQkUyQjdvTGUyUEdUS1NNRmQ2b28xbkEyM2NfaDlrU3pRZ0dpUFQzY2VXdnN4NmE4QThhM1FrLUV5S29LR21BNjIxRjJoVHFKTG9ZNlZXbHltMU1jdXlUWG9HdHlVaGw1U3FHY3QtUHNiX1hLRjRkdUZlVGl1UEE?oc=5
- 2017-06-23 | La canicule s’installe en Tunisie ce lundi (realites.com.tn) [heat_cold] score 0.44  http://www.realites.com.tn/2017/06/la-canicule-sinstalle-en-tunisie-ce-lundi/
- 2017-08-18 | Le magasin Carrefour Cité Europe est fermé en raison d'une coupure d'électricité interne ! - radio6.fr (radio6.fr) [electricity_outage, electricity_sector, fuel_gas_supply] score 0.42  https://news.google.com/rss/articles/CBMixAFBVV95cUxPekxTQkNyWVdRTHBTSkpqTW9tZ1dFSlJwUXpqd2NOaGlwM1JmSWtYR21iX1haQlR1cXVHMlhRMWpyQzhGb1oyYlpxRVoxNEhnVXk3R1hWUzBkem9yZndvQk9uUlMyV3d5ZHBDMGpfUFZCQzdBX2dmQldDZm9YZFlZd3Atczh6LWZiV0R6Rkw4NU9XRnhLakpDNXdpd1ZyRzJ4Qi1YZGd6UFBhNG16LVhwa3dlMTBWU0tXa1U4eExRVHZPdWVQ?oc=5
- 2017-07-06 | Les tarifs d'électricité augmentent entre 18 et 42% pour les ménages en Egypte - VOA Afrique (VOA Afrique) [electricity_sector, law_energy] score 0.42  https://news.google.com/rss/articles/CBMiyAFBVV95cUxQSnFYbmxWTHVPaGNKdjQ1QThLaDgwY3FlOEs3UXlxUFlLU0pMWlU4cGVPQzNSVWRXNnZ2b1I4bUEyZVZlb2ZNWVFWVTNMRVZFQ09jRmFYQUM5Vnk5TWVRUHdnVTBKbm9KS25GaFhYYU5TM3Jqdl9hWW1lNjMxOGRpRnlnR0JlQWhHMjhsLW9idTUwdVBKLS15QnNrbG1LdjBXQV9sbmVlNWpCQzIwcW1sT3dvdURyVXpOR1lzY3hXdS1lMFRLM1VhStIBywFBVV95cUxOM0M2bWJmQlpZbFJ1WHRvX3Y4WEVOeldvalVDR2NEcTlIdTUtdzVTSGtldDZrREZpRlZ1dGs1MlFOMUNPVU40enRUc1RqSGFrYWQyV21CUHgwb2pHRmhpVGFfNC1DaVBiODNLQ2VfNTZDaFJ0UHhGM3JjMm90VG5hbjlueV9mZ0FEalBJblpJbUNMU3NTcWRla3NWVThtRXdVSFVsT1JYUmVDNXBEMGRONFVhZ1pBMDhTbW1BZ1JYS1ZUMXNlYlgtYTNORQ?oc=5
- 2017-08-30 | Quand Total veut distribuer de l'électricité en France - Challenges (Challenges) [electricity_sector] score 0.41  https://news.google.com/rss/articles/CBMiqgFBVV95cUxNX2N3Vk95V2hmYW13cEp0TV9jTUUyUEJnUUVsSFhfeHNocFV4RnRHZWVUM192X3VVbEs5MXQ3YWU5LTRQN1k4eE51dXJjT1JobHNwS1VYaXNscTdRMDVaVFI5ckFLUTNoTl9UcFotb1l4bnBGenUwclhBMl9LRVNERUFTLWJoS3poT1E1UGhKdGtwcmQxc0lLVnR4azhiQmFLZVlKclhyTkFjZw?oc=5
- 2017-09-25 | Gambie: pénurie d'eau et d'électricité - BBC (BBC) [electricity_sector, fuel_gas_supply] score 0.41  https://news.google.com/rss/articles/CBMiVkFVX3lxTE5jbXZvVmwtU1ZwTG14X3hfNGZ2NENjMVMzbnZUV01vMXpuX1BVcXZoWXJ5bWlwdWw4b2RJNFZ4Y3RxVDBLcl9xVnlUaFNUckp5TkREeThB0gFbQVVfeXFMT2FxX3dYa1c0bGtYT2hEdEtNRHo0UUVIZUIzS1RFQWh0UlRDOGM4ajJtbjZHQTFlWmlKY2VDSVBqa1pqRXNpZDFxaFBGTHJKWXNFNXlrVmJVOTNiSQ?oc=5
- 2017-09-14 | L’énergie éolienne en Tunisie (leconomistemaghrebin.com) [untagged] score 0.40  http://www.leconomistemaghrebin.com/2017/09/14/lnergie-eolienne-tunisie/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2017-08-10 | la loi de finances 2018 doit être audacieuse (leconomistemaghrebin.com) [law_money] score 0.64  http://www.leconomistemaghrebin.com/2017/08/10/kais-allani-loi-de-finances-2018-etre-audacieuse/
- headline 2017-07-29 | Que reproche-t-on à la lettre d’intention signée entre le FMI et la Tunisie ? (realites.com.tn) [law_money] score 0.50  http://www.realites.com.tn/2017/08/que-reproche-t-on-a-la-lettre-dintention-signee-entre-le-fmi-et-la-tunisie/
- headline 2017-08-30 | Electricité : AD Majoris inaugure le décret sur l'autoconsommation - Les Echos (Les Echos) [law_energy] score 0.43  https://news.google.com/rss/articles/CBMipAFBVV95cUxOREtKZmxWQVhkb3pBV0dJeFd0QUFpczFaOHJSOGs4YnA3R0pVQlJkTHR1RHZaS1JKaUE2R1VLcmVCb2Z5bGZoaTN2TjByY1B2TDBTX1FWZC13a0cwMmhic2poU3BEU2k5UGI4a1liMjNmMnBmNEF5V3pGUnZZbVAtTnNWUzZPODJzalFSYzdmRFQzRWpNbHk2OUQ2bmRHM2szRnk4dg?oc=5
- headline 2017-07-06 | Les tarifs d'électricité augmentent entre 18 et 42% pour les ménages en Egypte - VOA Afrique (VOA Afrique) [law_energy] score 0.37  https://news.google.com/rss/articles/CBMiyAFBVV95cUxQSnFYbmxWTHVPaGNKdjQ1QThLaDgwY3FlOEs3UXlxUFlLU0pMWlU4cGVPQzNSVWRXNnZ2b1I4bUEyZVZlb2ZNWVFWVTNMRVZFQ09jRmFYQUM5Vnk5TWVRUHdnVTBKbm9KS25GaFhYYU5TM3Jqdl9hWW1lNjMxOGRpRnlnR0JlQWhHMjhsLW9idTUwdVBKLS15QnNrbG1LdjBXQV9sbmVlNWpCQzIwcW1sT3dvdURyVXpOR1lzY3hXdS1lMFRLM1VhStIBywFBVV95cUxOM0M2bWJmQlpZbFJ1WHRvX3Y4WEVOeldvalVDR2NEcTlIdTUtdzVTSGtldDZrREZpRlZ1dGs1MlFOMUNPVU40enRUc1RqSGFrYWQyV21CUHgwb2pHRmhpVGFfNC1DaVBiODNLQ2VfNTZDaFJ0UHhGM3JjMm90VG5hbjlueV9mZ0FEalBJblpJbUNMU3NTcWRla3NWVThtRXdVSFVsT1JYUmVDNXBEMGRONFVhZ1pBMDhTbW1BZ1JYS1ZUMXNlYlgtYTNORQ?oc=5
- headline 2017-09-10 | Tarifs, monopole, contrats... les réponses à vos questions sur la Régie d'électricité d'Elbeuf - Actu.fr (Actu.fr) [law_energy] score 0.35  https://news.google.com/rss/articles/CBMiwwFBVV95cUxQeGVXTkZPOFZxWEx0ZVlPUWcwRDJpcFc2Wm43b1FwR3F5cVRUWHpWLWxfUEdpOUVJR0N0RkxHYjYtcUdYSS1JQVZ2LW5ZTGRRY2FBMlh6NlFVbnV3Z3lFUVE4TnNVWUdsTkx5Wkd6bDMxOXhTZmJ5d1pJVlJscVJlLWUwQzlrYkJ2OUNzNnRhNmZDRzhRVUpTRXFoTlJmSHJEaHBvaTExVE5aYmZUX2FYNGdzLVluUVotOC1aZ0Q1UWlvSFE?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2017-08-04 | media_cloud | Consommation record de l’électricité: La STEG recourt à l’importation | Publisher: realites.com.tn | http://www.realites.com.tn/2017/08/consommation-record-de-lelectricite-la-steg-recourt-a-limportation/
- 2017-07-06 | media_cloud | La STEG face aux défis de la surconsommation estivale d’électricité | Publisher: realites.com.tn | http://www.realites.com.tn/2017/07/la-steg-face-aux-defis-de-la-surconsommation-estivale-delectricite/
- 2017-08-03 | media_cloud | TuNur, un projet de production et d'exportation d’électricité vers l’Europe | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2017/08/03/tunisie-tunur-projet-de-production-dexportation-delectricite-vers-leurope/
- 2017-07-04 | google_news_rss | Saint-Saëns. L'accident d'une ambulance provoque une coupure d'électricité - Actu.fr | Publisher: Actu.fr | https://news.google.com/rss/articles/CBMixgFBVV95cUxORzd6TWxfTzBIZUdCdjJyMkxNelM4UWliczVsWGc0ajc2dTdreC1VZmZkUFFDX1lvb1ZtdFZEQVY2QS10eEctaFZhSlNBVUNWQkUyQjdvTGUyUEdUS1NNRmQ2b28xbkEyM2NfaDlrU3pRZ0dpUFQzY2VXdnN4NmE4QThhM1FrLUV5S29LR21BNjIxRjJoVHFKTG9ZNlZXbHltMU1jdXlUWG9HdHlVaGw1U3FHY3QtUHNiX1hLRjRkdUZlVGl1UEE?oc=5
- 2017-06-23 | media_cloud | La canicule s’installe en Tunisie ce lundi | Publisher: realites.com.tn | http://www.realites.com.tn/2017/06/la-canicule-sinstalle-en-tunisie-ce-lundi/
- 2017-08-18 | google_news_rss | Le magasin Carrefour Cité Europe est fermé en raison d'une coupure d'électricité interne ! - radio6.fr | Publisher: radio6.fr | https://news.google.com/rss/articles/CBMixAFBVV95cUxPekxTQkNyWVdRTHBTSkpqTW9tZ1dFSlJwUXpqd2NOaGlwM1JmSWtYR21iX1haQlR1cXVHMlhRMWpyQzhGb1oyYlpxRVoxNEhnVXk3R1hWUzBkem9yZndvQk9uUlMyV3d5ZHBDMGpfUFZCQzdBX2dmQldDZm9YZFlZd3Atczh6LWZiV0R6Rkw4NU9XRnhLakpDNXdpd1ZyRzJ4Qi1YZGd6UFBhNG16LVhwa3dlMTBWU0tXa1U4eExRVHZPdWVQ?oc=5
- 2017-07-06 | google_news_rss | Les tarifs d'électricité augmentent entre 18 et 42% pour les ménages en Egypte - VOA Afrique | Publisher: VOA Afrique | https://news.google.com/rss/articles/CBMiyAFBVV95cUxQSnFYbmxWTHVPaGNKdjQ1QThLaDgwY3FlOEs3UXlxUFlLU0pMWlU4cGVPQzNSVWRXNnZ2b1I4bUEyZVZlb2ZNWVFWVTNMRVZFQ09jRmFYQUM5Vnk5TWVRUHdnVTBKbm9KS25GaFhYYU5TM3Jqdl9hWW1lNjMxOGRpRnlnR0JlQWhHMjhsLW9idTUwdVBKLS15QnNrbG1LdjBXQV9sbmVlNWpCQzIwcW1sT3dvdURyVXpOR1lzY3hXdS1lMFRLM1VhStIBywFBVV95cUxOM0M2bWJmQlpZbFJ1WHRvX3Y4WEVOeldvalVDR2NEcTlIdTUtdzVTSGtldDZrREZpRlZ1dGs1MlFOMUNPVU40enRUc1RqSGFrYWQyV21CUHgwb2pHRmhpVGFfNC1DaVBiODNLQ2VfNTZDaFJ0UHhGM3JjMm90VG5hbjlueV9mZ0FEalBJblpJbUNMU3NTcWRla3NWVThtRXdVSFVsT1JYUmVDNXBEMGRONFVhZ1pBMDhTbW1BZ1JYS1ZUMXNlYlgtYTNORQ?oc=5
- 2017-08-30 | google_news_rss | Quand Total veut distribuer de l'électricité en France - Challenges | Publisher: Challenges | https://news.google.com/rss/articles/CBMiqgFBVV95cUxNX2N3Vk95V2hmYW13cEp0TV9jTUUyUEJnUUVsSFhfeHNocFV4RnRHZWVUM192X3VVbEs5MXQ3YWU5LTRQN1k4eE51dXJjT1JobHNwS1VYaXNscTdRMDVaVFI5ckFLUTNoTl9UcFotb1l4bnBGenUwclhBMl9LRVNERUFTLWJoS3poT1E1UGhKdGtwcmQxc0lLVnR4azhiQmFLZVlKclhyTkFjZw?oc=5
- 2017-09-25 | google_news_rss | Gambie: pénurie d'eau et d'électricité - BBC | Publisher: BBC | https://news.google.com/rss/articles/CBMiVkFVX3lxTE5jbXZvVmwtU1ZwTG14X3hfNGZ2NENjMVMzbnZUV01vMXpuX1BVcXZoWXJ5bWlwdWw4b2RJNFZ4Y3RxVDBLcl9xVnlUaFNUckp5TkREeThB0gFbQVVfeXFMT2FxX3dYa1c0bGtYT2hEdEtNRHo0UUVIZUIzS1RFQWh0UlRDOGM4ajJtbjZHQTFlWmlKY2VDSVBqa1pqRXNpZDFxaFBGTHJKWXNFNXlrVmJVOTNiSQ?oc=5
- 2017-09-14 | media_cloud | L’énergie éolienne en Tunisie | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2017/09/14/lnergie-eolienne-tunisie/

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

- 2017-08-04 | Consommation record de l’électricité: La STEG recourt à l’importation (realites.com.tn) [electricity_sector] score 0.62  http://www.realites.com.tn/2017/08/consommation-record-de-lelectricite-la-steg-recourt-a-limportation/
- 2017-07-06 | La STEG face aux défis de la surconsommation estivale d’électricité (realites.com.tn) [electricity_sector] score 0.57  http://www.realites.com.tn/2017/07/la-steg-face-aux-defis-de-la-surconsommation-estivale-delectricite/
- 2017-08-03 | TuNur, un projet de production et d'exportation d’électricité vers l’Europe (leconomistemaghrebin.com) [electricity_sector] score 0.51  http://www.leconomistemaghrebin.com/2017/08/03/tunisie-tunur-projet-de-production-dexportation-delectricite-vers-leurope/
- 2017-11-09 | COP23 vs l'augmentation de la consommation française d'électricité - Fondation IFRAP (Fondation IFRAP) [electricity_sector] score 0.50  https://news.google.com/rss/articles/CBMirgFBVV95cUxNRFhrRWlnc2FiQUpZZllDeGV1V3B0MVhScTlOVGIzczlYRDFnOGRLMUZlWXhFeFdoR2V0WXFGQ3htODFxTjVHRGFlOEx2N25IVUdrUHZfVUdzZnl4U3NHdkJfNW1FWUN4b1hBczNNalY5T0o4VVRsSll6NVptSGIySGdGMGJhOTU0OWlXNGVfWWxfOXpzMk1icDJPSi1wLTAyWTFfa29DLUxzckFNc0E?oc=5
- 2017-12-07 | L'expert journal -L’inflation en Tunisie s’accéléré au mois de novembre pour atteindre un record à 6,3% (année de base 2010) - (lexpertjournal.net) [prices_economy] score 0.50  http://www.lexpertjournal.net/fr/5272/linflation-en-tunisie-saccelere-au-mois-de-novembre-pour-atteindre-un-record-a-63-annee-de-base-2010/
- 2017-11-16 | Factures STEG des mosquées: il est temps d'arrêter l'hémorragie (tunisiefocus.com) [electricity_sector] score 0.49  http://www.tunisiefocus.com/culture/factures-steg-mosquees-temps-darreter-lhemorragie-180618/
- 2017-12-06 | le taux d'inflation atteint 6.3 (leconomistemaghrebin.com) [prices_economy] score 0.47  http://www.leconomistemaghrebin.com/2017/12/06/ins-le-taux-dinflation-atteint-6-3/
- 2017-10-20 | Tunisie: fin de semaine sans carburant (realites.com.tn) [fuel_gas_supply] score 0.46  http://www.realites.com.tn/2017/10/tunisie-fin-de-semaine-sans-carburant/
- 2017-12-30 | Efficience énergétique en Tunisie (leaders.com.tn) [untagged] score 0.45  http://www.leaders.com.tn/article/23782-efficience-energetique-un-deuxieme-round
- 2017-07-04 | Saint-Saëns. L'accident d'une ambulance provoque une coupure d'électricité - Actu.fr (Actu.fr) [electricity_outage, electricity_sector] score 0.44  https://news.google.com/rss/articles/CBMixgFBVV95cUxORzd6TWxfTzBIZUdCdjJyMkxNelM4UWliczVsWGc0ajc2dTdreC1VZmZkUFFDX1lvb1ZtdFZEQVY2QS10eEctaFZhSlNBVUNWQkUyQjdvTGUyUEdUS1NNRmQ2b28xbkEyM2NfaDlrU3pRZ0dpUFQzY2VXdnN4NmE4QThhM1FrLUV5S29LR21BNjIxRjJoVHFKTG9ZNlZXbHltMU1jdXlUWG9HdHlVaGw1U3FHY3QtUHNiX1hLRjRkdUZlVGl1UEE?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2017-08-10 | la loi de finances 2018 doit être audacieuse (leconomistemaghrebin.com) [law_money] score 0.64  http://www.leconomistemaghrebin.com/2017/08/10/kais-allani-loi-de-finances-2018-etre-audacieuse/
- headline 2017-07-29 | Que reproche-t-on à la lettre d’intention signée entre le FMI et la Tunisie ? (realites.com.tn) [law_money] score 0.50  http://www.realites.com.tn/2017/08/que-reproche-t-on-a-la-lettre-dintention-signee-entre-le-fmi-et-la-tunisie/
- headline 2017-08-30 | Electricité : AD Majoris inaugure le décret sur l'autoconsommation - Les Echos (Les Echos) [law_energy] score 0.43  https://news.google.com/rss/articles/CBMipAFBVV95cUxOREtKZmxWQVhkb3pBV0dJeFd0QUFpczFaOHJSOGs4YnA3R0pVQlJkTHR1RHZaS1JKaUE2R1VLcmVCb2Z5bGZoaTN2TjByY1B2TDBTX1FWZC13a0cwMmhic2poU3BEU2k5UGI4a1liMjNmMnBmNEF5V3pGUnZZbVAtTnNWUzZPODJzalFSYzdmRFQzRWpNbHk2OUQ2bmRHM2szRnk4dg?oc=5
- headline 2017-07-06 | Les tarifs d'électricité augmentent entre 18 et 42% pour les ménages en Egypte - VOA Afrique (VOA Afrique) [law_energy] score 0.37  https://news.google.com/rss/articles/CBMiyAFBVV95cUxQSnFYbmxWTHVPaGNKdjQ1QThLaDgwY3FlOEs3UXlxUFlLU0pMWlU4cGVPQzNSVWRXNnZ2b1I4bUEyZVZlb2ZNWVFWVTNMRVZFQ09jRmFYQUM5Vnk5TWVRUHdnVTBKbm9KS25GaFhYYU5TM3Jqdl9hWW1lNjMxOGRpRnlnR0JlQWhHMjhsLW9idTUwdVBKLS15QnNrbG1LdjBXQV9sbmVlNWpCQzIwcW1sT3dvdURyVXpOR1lzY3hXdS1lMFRLM1VhStIBywFBVV95cUxOM0M2bWJmQlpZbFJ1WHRvX3Y4WEVOeldvalVDR2NEcTlIdTUtdzVTSGtldDZrREZpRlZ1dGs1MlFOMUNPVU40enRUc1RqSGFrYWQyV21CUHgwb2pHRmhpVGFfNC1DaVBiODNLQ2VfNTZDaFJ0UHhGM3JjMm90VG5hbjlueV9mZ0FEalBJblpJbUNMU3NTcWRla3NWVThtRXdVSFVsT1JYUmVDNXBEMGRONFVhZ1pBMDhTbW1BZ1JYS1ZUMXNlYlgtYTNORQ?oc=5
- headline 2017-09-10 | Tarifs, monopole, contrats... les réponses à vos questions sur la Régie d'électricité d'Elbeuf - Actu.fr (Actu.fr) [law_energy] score 0.35  https://news.google.com/rss/articles/CBMiwwFBVV95cUxQeGVXTkZPOFZxWEx0ZVlPUWcwRDJpcFc2Wm43b1FwR3F5cVRUWHpWLWxfUEdpOUVJR0N0RkxHYjYtcUdYSS1JQVZ2LW5ZTGRRY2FBMlh6NlFVbnV3Z3lFUVE4TnNVWUdsTkx5Wkd6bDMxOXhTZmJ5d1pJVlJscVJlLWUwQzlrYkJ2OUNzNnRhNmZDRzhRVUpTRXFoTlJmSHJEaHBvaTExVE5aYmZUX2FYNGdzLVluUVotOC1aZ0Q1UWlvSFE?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2017-08-04 | media_cloud | Consommation record de l’électricité: La STEG recourt à l’importation | Publisher: realites.com.tn | http://www.realites.com.tn/2017/08/consommation-record-de-lelectricite-la-steg-recourt-a-limportation/
- 2017-07-06 | media_cloud | La STEG face aux défis de la surconsommation estivale d’électricité | Publisher: realites.com.tn | http://www.realites.com.tn/2017/07/la-steg-face-aux-defis-de-la-surconsommation-estivale-delectricite/
- 2017-08-03 | media_cloud | TuNur, un projet de production et d'exportation d’électricité vers l’Europe | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2017/08/03/tunisie-tunur-projet-de-production-dexportation-delectricite-vers-leurope/
- 2017-11-09 | google_news_rss | COP23 vs l'augmentation de la consommation française d'électricité - Fondation IFRAP | Publisher: Fondation IFRAP | https://news.google.com/rss/articles/CBMirgFBVV95cUxNRFhrRWlnc2FiQUpZZllDeGV1V3B0MVhScTlOVGIzczlYRDFnOGRLMUZlWXhFeFdoR2V0WXFGQ3htODFxTjVHRGFlOEx2N25IVUdrUHZfVUdzZnl4U3NHdkJfNW1FWUN4b1hBczNNalY5T0o4VVRsSll6NVptSGIySGdGMGJhOTU0OWlXNGVfWWxfOXpzMk1icDJPSi1wLTAyWTFfa29DLUxzckFNc0E?oc=5
- 2017-12-07 | media_cloud | L'expert journal -L’inflation en Tunisie s’accéléré au mois de novembre pour atteindre un record à 6,3% (année de base 2010) - | Publisher: lexpertjournal.net | http://www.lexpertjournal.net/fr/5272/linflation-en-tunisie-saccelere-au-mois-de-novembre-pour-atteindre-un-record-a-63-annee-de-base-2010/
- 2017-11-16 | media_cloud | Factures STEG des mosquées: il est temps d'arrêter l'hémorragie | Publisher: tunisiefocus.com | http://www.tunisiefocus.com/culture/factures-steg-mosquees-temps-darreter-lhemorragie-180618/
- 2017-12-06 | media_cloud | le taux d'inflation atteint 6.3 | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2017/12/06/ins-le-taux-dinflation-atteint-6-3/
- 2017-10-20 | media_cloud | Tunisie: fin de semaine sans carburant | Publisher: realites.com.tn | http://www.realites.com.tn/2017/10/tunisie-fin-de-semaine-sans-carburant/
- 2017-12-30 | media_cloud | Efficience énergétique en Tunisie | Publisher: leaders.com.tn | http://www.leaders.com.tn/article/23782-efficience-energetique-un-deuxieme-round
- 2017-07-04 | google_news_rss | Saint-Saëns. L'accident d'une ambulance provoque une coupure d'électricité - Actu.fr | Publisher: Actu.fr | https://news.google.com/rss/articles/CBMixgFBVV95cUxORzd6TWxfTzBIZUdCdjJyMkxNelM4UWliczVsWGc0ajc2dTdreC1VZmZkUFFDX1lvb1ZtdFZEQVY2QS10eEctaFZhSlNBVUNWQkUyQjdvTGUyUEdUS1NNRmQ2b28xbkEyM2NfaDlrU3pRZ0dpUFQzY2VXdnN4NmE4QThhM1FrLUV5S29LR21BNjIxRjJoVHFKTG9ZNlZXbHltMU1jdXlUWG9HdHlVaGw1U3FHY3QtUHNiX1hLRjRkdUZlVGl1UEE?oc=5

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

- 2019-07-10 | Pic de chaleur : après la SONEDE, la STEG appelle à éviter la sur-consommation d'électricité (realites.com.tn) [electricity_sector, heat_cold] score 0.72  https://www.realites.com.tn/2019/07/pic-de-chaleur-apres-la-sonede-la-steg-appelle-a-eviter-la-sur-consommation-delectricite/
- 2019-05-28 | Tunisie: les agents de la STEG en grève de deux jours (realites.com.tn) [electricity_sector, unrest_strike] score 0.53  https://www.realites.com.tn/2019/05/tunisie-les-agents-de-la-steg-en-greve-de-deux-jours/
- 2019-06-25 | Gaz et électricité : la STEG aurait augmenté ses tarifs (realites.com.tn) [electricity_sector, fuel_gas_supply, law_energy] score 0.53  https://www.realites.com.tn/2019/06/gaz-et-electricite-la-steg-aurait-augmente-ses-tarifs/
- 2019-06-08 | Tunisie: Annulation de la grève des agents de la STEG (realites.com.tn) [electricity_sector, unrest_strike] score 0.51  https://www.realites.com.tn/2019/06/tunisie-annulation-de-la-greve-des-agents-de-la-steg/
- 2019-06-25 | La STEG revoit à la hausse les tarifs de l’électricité et du gaz de 12 à 15 % (gnet.tn) [electricity_sector, fuel_gas_supply, law_energy] score 0.50  https://news.gnet.tn/la-steg-revoit-a-la-hausse-les-tarifs-de-lelectricite-et-du-gaz-de-12-a-15/
- 2019-06-28 | Actualités Tunisie Focus (tunisiefocus.com) [untagged] score 0.48  http://www.tunisiefocus.com/politique/rappelez-vous-211292/
- 2019-05-14 | Bretagne : une production d’électricité d’origine renouvelable (EnR) en hausse de 12 % - Bretagne Économique (Bretagne Économique) [electricity_sector] score 0.47  https://news.google.com/rss/articles/CBMixAFBVV95cUxOVkZzUDhtUmhRUkZTZ2hrd3lRanpJOXRsd1Z2djR5eWZjSUoxTjVnOGkwQ0xGNG9PVVpiWUNvNzZmQUhnVGpad2J5TE5jZWpyU21OcVoyWmhZMngzektHem50ZFl6ZGxheU1Ramtwd3BtZGNDZFNjWnhLNDE3T3hMY2FwWVdPdzZuUmpWc0s5YV94SmZpU2xKeldSZWlRS05vNWdES2NPbjRsM3FMZWtuZUJqbW9vdnptM1NoVnFEeHdPUGpJ?oc=5
- 2019-05-31 | Électricité : 9 conseils pour réduire sa consommation - RTL (RTL) [electricity_sector] score 0.46  https://news.google.com/rss/articles/CBMirAFBVV95cUxPZFFaSWVUd1dxbHpLc0VNX05TaGotSkU5QVdROXR3NkFhLXV2aThRbGdwZURfNk9maWIxNDlhQ2JicDVic3I0b3ZzcUFDQnhHN3NrYndhU2JEbzFNNE5rc2ZLS2phV2d4RUJTVUtmNXVwa3pGNmtnQm5OSlNkbUlFSEVUVlNva1NMcHNZS2t5aDh5c2pQeFROWjljcjNTTU51NWI4MnFPUmgxeEdp?oc=5
- 2019-03-21 | Quand EDF tente de limiter la consommation d'électricité des Indiens - Le Point (Le Point) [electricity_sector] score 0.44  https://news.google.com/rss/articles/CBMixAFBVV95cUxQcHJsaUNTVjdVMDRFckhoLWVVTWdHbXhRNGNNUVdxTl9vUEhfUE9GNDZDWlpKa2kycXU4Zk9lOXc1b0pOeERwQTBkZTVyV0tTNHMyYVlXN2s1ekZFaXZRTUF4V2hOTkRfNnQ2MnRtMGc3OVJYczBYN05XZmowWEhfOGh0dzdVcmhvbmN1QVl2SEozZ09aTlFXZHdyU0cxd3NhbzZPNXZidldEeUlSSjcxS1A4ZDhCeGJSSTdfamlVc3dOM3U0?oc=5
- 2019-05-07 | Plan canicule et plan grand froid - Ville de Charleville-Mézières (Ville de Charleville-Mézières) [heat_cold] score 0.44  https://news.google.com/rss/articles/CBMihwFBVV95cUxNVXAxbUppcHJFc3FtMjhLbjlZS2tzdGRaNWxLdW92c0ozZUFvaVh5T19fYUZXaHk5M1V1SUo3SVU4YW4xQWpoaTZHSDJ1WHVFTU1lMjNYVmEwWHN2cTlIRUMyUFdKS0MxamxORTFIc29qVUIyWU41RnRITWZZSi1NTGdaT1h5Qms?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2019-05-31 | ​Hausse du tarif réglementé : comment est calculé le prix de l’électricité ? - lanouvellerepublique.fr (lanouvellerepublique.fr) [law_energy] score 0.50  https://news.google.com/rss/articles/CBMikwFBVV95cUxPR3NkdmRHUHl6MU9FMW9HMEYwTlRZZ1FxeTNpSVhfbDhQYXpaQnBTM09sVTA2Yjd4RHhOcHNUdG9BWi12MlMyUE96MGFDaFBSRkhFazdIWV9OczUzenhnTjhvRk1XSXd5X2d6UnBhTzJzZnBJTjlXRnFYZGNYN20wZ1JyWjJ3UjBYNU03UldVNU8tdmc?oc=5
- headline 2019-05-31 | Prix de l’électricité : non, le tarif en France n’est pas parmi les plus bas d’Europe - Ouest-France (Ouest-France) [law_energy] score 0.49  https://news.google.com/rss/articles/CBMi2wFBVV95cUxNbk9IR2pEaUxLenl6ZkJBNjVWWFJhUXUzOHpfQ0dOYTlFclF3YzRhLWVGakVIdVk5UkFYR1FDMTRHZFc1OXJNUkh0NU5CNGZVT3FTZFE1aFVscF9xeVRYTFlKVnpuNm11NWxPMFYzTXE5MmpMcjNkMTFlUktSakROX2NPTExSNExIaXhwT3NLbURvQXE5TjBldzh6R2FFelo3R2JzOW5MSE9hVlBqSGVWNEFmNG9iWF9TZHBiclI3dnc4Z05kcmJ4eVY3RmVSWlBNUDNkVkcyWW1hZnM?oc=5
- headline 2019-07-31 | Évolution des tarifs réglementés de vente d’électricité et de gaz naturel au 1er août 2019 - énergie-info (énergie-info) [law_energy] score 0.45  https://news.google.com/rss/articles/CBMiugFBVV95cUxPSVRBRnpfYURub1l6Ty15Tl9VcW12WXV4RHRZWlVNZll3cjlrTzVzVlRORHVQYlNiUGFCLVozS0dQdXVQYUNHWEgzNDdrV1NOUVhPOE41dzZJMTI4MjJOTDhjZVNJbHd2ZGJRbGhIUHhRVlJETEpocHp4WjU1elJOc0JCQ2cwNGxkVjltYzdDaDBZT3Z5ZXFHVTV2ODY0NFF5cVMwdnV1Q2YtNGJ4QVJ3a1UtTXNnajFST1E?oc=5
- headline 2019-06-07 | Forum en juin sur les énergies renouvelables en Tunisie (gnet.tn) [law_energy] score 0.38  https://news.gnet.tn/forum-en-juin-a-tunis-sur-les-energies-renouvelables-en-tunisie/
- headline 2019-06-26 | Hausse des tarifs d'électricité : le ministère de l'Industrie s'explique (realites.com.tn) [law_energy] score 0.38  https://www.realites.com.tn/2019/06/hausse-des-tarifs-delectricite-le-ministere-de-lindustrie-sexplique/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2019-07-10 | media_cloud | Pic de chaleur : après la SONEDE, la STEG appelle à éviter la sur-consommation d'électricité | Publisher: realites.com.tn | https://www.realites.com.tn/2019/07/pic-de-chaleur-apres-la-sonede-la-steg-appelle-a-eviter-la-sur-consommation-delectricite/
- 2019-05-28 | media_cloud | Tunisie: les agents de la STEG en grève de deux jours | Publisher: realites.com.tn | https://www.realites.com.tn/2019/05/tunisie-les-agents-de-la-steg-en-greve-de-deux-jours/
- 2019-06-25 | media_cloud | Gaz et électricité : la STEG aurait augmenté ses tarifs | Publisher: realites.com.tn | https://www.realites.com.tn/2019/06/gaz-et-electricite-la-steg-aurait-augmente-ses-tarifs/
- 2019-06-08 | media_cloud | Tunisie: Annulation de la grève des agents de la STEG | Publisher: realites.com.tn | https://www.realites.com.tn/2019/06/tunisie-annulation-de-la-greve-des-agents-de-la-steg/
- 2019-06-25 | media_cloud | La STEG revoit à la hausse les tarifs de l’électricité et du gaz de 12 à 15 % | Publisher: gnet.tn | https://news.gnet.tn/la-steg-revoit-a-la-hausse-les-tarifs-de-lelectricite-et-du-gaz-de-12-a-15/
- 2019-06-28 | media_cloud | Actualités Tunisie Focus | Publisher: tunisiefocus.com | http://www.tunisiefocus.com/politique/rappelez-vous-211292/
- 2019-05-14 | google_news_rss | Bretagne : une production d’électricité d’origine renouvelable (EnR) en hausse de 12 % - Bretagne Économique | Publisher: Bretagne Économique | https://news.google.com/rss/articles/CBMixAFBVV95cUxOVkZzUDhtUmhRUkZTZ2hrd3lRanpJOXRsd1Z2djR5eWZjSUoxTjVnOGkwQ0xGNG9PVVpiWUNvNzZmQUhnVGpad2J5TE5jZWpyU21OcVoyWmhZMngzektHem50ZFl6ZGxheU1Ramtwd3BtZGNDZFNjWnhLNDE3T3hMY2FwWVdPdzZuUmpWc0s5YV94SmZpU2xKeldSZWlRS05vNWdES2NPbjRsM3FMZWtuZUJqbW9vdnptM1NoVnFEeHdPUGpJ?oc=5
- 2019-05-31 | google_news_rss | Électricité : 9 conseils pour réduire sa consommation - RTL | Publisher: RTL | https://news.google.com/rss/articles/CBMirAFBVV95cUxPZFFaSWVUd1dxbHpLc0VNX05TaGotSkU5QVdROXR3NkFhLXV2aThRbGdwZURfNk9maWIxNDlhQ2JicDVic3I0b3ZzcUFDQnhHN3NrYndhU2JEbzFNNE5rc2ZLS2phV2d4RUJTVUtmNXVwa3pGNmtnQm5OSlNkbUlFSEVUVlNva1NMcHNZS2t5aDh5c2pQeFROWjljcjNTTU51NWI4MnFPUmgxeEdp?oc=5
- 2019-03-21 | google_news_rss | Quand EDF tente de limiter la consommation d'électricité des Indiens - Le Point | Publisher: Le Point | https://news.google.com/rss/articles/CBMixAFBVV95cUxQcHJsaUNTVjdVMDRFckhoLWVVTWdHbXhRNGNNUVdxTl9vUEhfUE9GNDZDWlpKa2kycXU4Zk9lOXc1b0pOeERwQTBkZTVyV0tTNHMyYVlXN2s1ekZFaXZRTUF4V2hOTkRfNnQ2MnRtMGc3OVJYczBYN05XZmowWEhfOGh0dzdVcmhvbmN1QVl2SEozZ09aTlFXZHdyU0cxd3NhbzZPNXZidldEeUlSSjcxS1A4ZDhCeGJSSTdfamlVc3dOM3U0?oc=5
- 2019-05-07 | google_news_rss | Plan canicule et plan grand froid - Ville de Charleville-Mézières | Publisher: Ville de Charleville-Mézières | https://news.google.com/rss/articles/CBMihwFBVV95cUxNVXAxbUppcHJFc3FtMjhLbjlZS2tzdGRaNWxLdW92c0ozZUFvaVh5T19fYUZXaHk5M1V1SUo3SVU4YW4xQWpoaTZHSDJ1WHVFTU1lMjNYVmEwWHN2cTlIRUMyUFdKS0MxamxORTFIc29qVUIyWU41RnRITWZZSi1NTGdaT1h5Qms?oc=5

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

- 2019-07-10 | Pic de chaleur : après la SONEDE, la STEG appelle à éviter la sur-consommation d'électricité (realites.com.tn) [electricity_sector, heat_cold] score 0.72  https://www.realites.com.tn/2019/07/pic-de-chaleur-apres-la-sonede-la-steg-appelle-a-eviter-la-sur-consommation-delectricite/
- 2019-05-28 | Tunisie: les agents de la STEG en grève de deux jours (realites.com.tn) [electricity_sector, unrest_strike] score 0.53  https://www.realites.com.tn/2019/05/tunisie-les-agents-de-la-steg-en-greve-de-deux-jours/
- 2019-06-25 | Gaz et électricité : la STEG aurait augmenté ses tarifs (realites.com.tn) [electricity_sector, fuel_gas_supply, law_energy] score 0.53  https://www.realites.com.tn/2019/06/gaz-et-electricite-la-steg-aurait-augmente-ses-tarifs/
- 2019-06-08 | Tunisie: Annulation de la grève des agents de la STEG (realites.com.tn) [electricity_sector, unrest_strike] score 0.51  https://www.realites.com.tn/2019/06/tunisie-annulation-de-la-greve-des-agents-de-la-steg/
- 2019-09-03 | Kairouan: 2 établissements scolaires privés de l’électricité pour non paiement des factures de la STEG (realites.com.tn) [electricity_sector] score 0.50  https://www.realites.com.tn/2019/09/kairouan-2-etablissements-scolaires-prives-de-lelectricite-pour-non-paiement-des-factures-de-la-steg/
- 2019-06-25 | La STEG revoit à la hausse les tarifs de l’électricité et du gaz de 12 à 15 % (gnet.tn) [electricity_sector, fuel_gas_supply, law_energy] score 0.50  https://news.gnet.tn/la-steg-revoit-a-la-hausse-les-tarifs-de-lelectricite-et-du-gaz-de-12-a-15/
- 2019-08-12 | Coupures d'électricité au jour de l'Aïd Al Idha : tout sera rétabli ce lundi selon la STEG (realites.com.tn) [electricity_outage, electricity_sector] score 0.48  https://www.realites.com.tn/2019/08/coupures-delectricite-au-jour-de-laid-al-idha-tout-sera-retabli-ce-lundi-selon-la-steg/
- 2019-06-28 | Actualités Tunisie Focus (tunisiefocus.com) [untagged] score 0.48  http://www.tunisiefocus.com/politique/rappelez-vous-211292/
- 2019-05-14 | Bretagne : une production d’électricité d’origine renouvelable (EnR) en hausse de 12 % - Bretagne Économique (Bretagne Économique) [electricity_sector] score 0.47  https://news.google.com/rss/articles/CBMixAFBVV95cUxOVkZzUDhtUmhRUkZTZ2hrd3lRanpJOXRsd1Z2djR5eWZjSUoxTjVnOGkwQ0xGNG9PVVpiWUNvNzZmQUhnVGpad2J5TE5jZWpyU21OcVoyWmhZMngzektHem50ZFl6ZGxheU1Ramtwd3BtZGNDZFNjWnhLNDE3T3hMY2FwWVdPdzZuUmpWc0s5YV94SmZpU2xKeldSZWlRS05vNWdES2NPbjRsM3FMZWtuZUJqbW9vdnptM1NoVnFEeHdPUGpJ?oc=5
- 2019-05-31 | Électricité : 9 conseils pour réduire sa consommation - RTL (RTL) [electricity_sector] score 0.46  https://news.google.com/rss/articles/CBMirAFBVV95cUxPZFFaSWVUd1dxbHpLc0VNX05TaGotSkU5QVdROXR3NkFhLXV2aThRbGdwZURfNk9maWIxNDlhQ2JicDVic3I0b3ZzcUFDQnhHN3NrYndhU2JEbzFNNE5rc2ZLS2phV2d4RUJTVUtmNXVwa3pGNmtnQm5OSlNkbUlFSEVUVlNva1NMcHNZS2t5aDh5c2pQeFROWjljcjNTTU51NWI4MnFPUmgxeEdp?oc=5

**Policy, law and regime**
- 2019-07-25 [regime] President Essebsi dies (reference list, UNVERIFIED)
- headline 2019-05-31 | ​Hausse du tarif réglementé : comment est calculé le prix de l’électricité ? - lanouvellerepublique.fr (lanouvellerepublique.fr) [law_energy] score 0.50  https://news.google.com/rss/articles/CBMikwFBVV95cUxPR3NkdmRHUHl6MU9FMW9HMEYwTlRZZ1FxeTNpSVhfbDhQYXpaQnBTM09sVTA2Yjd4RHhOcHNUdG9BWi12MlMyUE96MGFDaFBSRkhFazdIWV9OczUzenhnTjhvRk1XSXd5X2d6UnBhTzJzZnBJTjlXRnFYZGNYN20wZ1JyWjJ3UjBYNU03UldVNU8tdmc?oc=5
- headline 2019-05-31 | Prix de l’électricité : non, le tarif en France n’est pas parmi les plus bas d’Europe - Ouest-France (Ouest-France) [law_energy] score 0.49  https://news.google.com/rss/articles/CBMi2wFBVV95cUxNbk9IR2pEaUxLenl6ZkJBNjVWWFJhUXUzOHpfQ0dOYTlFclF3YzRhLWVGakVIdVk5UkFYR1FDMTRHZFc1OXJNUkh0NU5CNGZVT3FTZFE1aFVscF9xeVRYTFlKVnpuNm11NWxPMFYzTXE5MmpMcjNkMTFlUktSakROX2NPTExSNExIaXhwT3NLbURvQXE5TjBldzh6R2FFelo3R2JzOW5MSE9hVlBqSGVWNEFmNG9iWF9TZHBiclI3dnc4Z05kcmJ4eVY3RmVSWlBNUDNkVkcyWW1hZnM?oc=5
- headline 2019-07-31 | Évolution des tarifs réglementés de vente d’électricité et de gaz naturel au 1er août 2019 - énergie-info (énergie-info) [law_energy] score 0.45  https://news.google.com/rss/articles/CBMiugFBVV95cUxPSVRBRnpfYURub1l6Ty15Tl9VcW12WXV4RHRZWlVNZll3cjlrTzVzVlRORHVQYlNiUGFCLVozS0dQdXVQYUNHWEgzNDdrV1NOUVhPOE41dzZJMTI4MjJOTDhjZVNJbHd2ZGJRbGhIUHhRVlJETEpocHp4WjU1elJOc0JCQ2cwNGxkVjltYzdDaDBZT3Z5ZXFHVTV2ODY0NFF5cVMwdnV1Q2YtNGJ4QVJ3a1UtTXNnajFST1E?oc=5
- headline 2019-06-07 | Forum en juin sur les énergies renouvelables en Tunisie (gnet.tn) [law_energy] score 0.38  https://news.gnet.tn/forum-en-juin-a-tunis-sur-les-energies-renouvelables-en-tunisie/
- headline 2019-06-26 | Hausse des tarifs d'électricité : le ministère de l'Industrie s'explique (realites.com.tn) [law_energy] score 0.38  https://www.realites.com.tn/2019/06/hausse-des-tarifs-delectricite-le-ministere-de-lindustrie-sexplique/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2019-07-10 | media_cloud | Pic de chaleur : après la SONEDE, la STEG appelle à éviter la sur-consommation d'électricité | Publisher: realites.com.tn | https://www.realites.com.tn/2019/07/pic-de-chaleur-apres-la-sonede-la-steg-appelle-a-eviter-la-sur-consommation-delectricite/
- 2019-05-28 | media_cloud | Tunisie: les agents de la STEG en grève de deux jours | Publisher: realites.com.tn | https://www.realites.com.tn/2019/05/tunisie-les-agents-de-la-steg-en-greve-de-deux-jours/
- 2019-06-25 | media_cloud | Gaz et électricité : la STEG aurait augmenté ses tarifs | Publisher: realites.com.tn | https://www.realites.com.tn/2019/06/gaz-et-electricite-la-steg-aurait-augmente-ses-tarifs/
- 2019-06-08 | media_cloud | Tunisie: Annulation de la grève des agents de la STEG | Publisher: realites.com.tn | https://www.realites.com.tn/2019/06/tunisie-annulation-de-la-greve-des-agents-de-la-steg/
- 2019-09-03 | media_cloud | Kairouan: 2 établissements scolaires privés de l’électricité pour non paiement des factures de la STEG | Publisher: realites.com.tn | https://www.realites.com.tn/2019/09/kairouan-2-etablissements-scolaires-prives-de-lelectricite-pour-non-paiement-des-factures-de-la-steg/
- 2019-06-25 | media_cloud | La STEG revoit à la hausse les tarifs de l’électricité et du gaz de 12 à 15 % | Publisher: gnet.tn | https://news.gnet.tn/la-steg-revoit-a-la-hausse-les-tarifs-de-lelectricite-et-du-gaz-de-12-a-15/
- 2019-08-12 | media_cloud | Coupures d'électricité au jour de l'Aïd Al Idha : tout sera rétabli ce lundi selon la STEG | Publisher: realites.com.tn | https://www.realites.com.tn/2019/08/coupures-delectricite-au-jour-de-laid-al-idha-tout-sera-retabli-ce-lundi-selon-la-steg/
- 2019-06-28 | media_cloud | Actualités Tunisie Focus | Publisher: tunisiefocus.com | http://www.tunisiefocus.com/politique/rappelez-vous-211292/
- 2019-05-14 | google_news_rss | Bretagne : une production d’électricité d’origine renouvelable (EnR) en hausse de 12 % - Bretagne Économique | Publisher: Bretagne Économique | https://news.google.com/rss/articles/CBMixAFBVV95cUxOVkZzUDhtUmhRUkZTZ2hrd3lRanpJOXRsd1Z2djR5eWZjSUoxTjVnOGkwQ0xGNG9PVVpiWUNvNzZmQUhnVGpad2J5TE5jZWpyU21OcVoyWmhZMngzektHem50ZFl6ZGxheU1Ramtwd3BtZGNDZFNjWnhLNDE3T3hMY2FwWVdPdzZuUmpWc0s5YV94SmZpU2xKeldSZWlRS05vNWdES2NPbjRsM3FMZWtuZUJqbW9vdnptM1NoVnFEeHdPUGpJ?oc=5
- 2019-05-31 | google_news_rss | Électricité : 9 conseils pour réduire sa consommation - RTL | Publisher: RTL | https://news.google.com/rss/articles/CBMirAFBVV95cUxPZFFaSWVUd1dxbHpLc0VNX05TaGotSkU5QVdROXR3NkFhLXV2aThRbGdwZURfNk9maWIxNDlhQ2JicDVic3I0b3ZzcUFDQnhHN3NrYndhU2JEbzFNNE5rc2ZLS2phV2d4RUJTVUtmNXVwa3pGNmtnQm5OSlNkbUlFSEVUVlNva1NMcHNZS2t5aDh5c2pQeFROWjljcjNTTU51NWI4MnFPUmgxeEdp?oc=5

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

- 2020-03-16 | Coronavirus-STEG: Le paiement des factures d'électricité est disponible en ligne (lapresse.tn) [electricity_sector] score 0.58  https://lapresse.tn/53203/covid-19-le-paiement-des-factures-delectricite-est-disponible-en-ligne-steg/
- 2020-01-27 | Avec Tunisie Télécom: Consultation et paiement des factures de la STEG à partir de votre mobile (leaders.com.tn) [electricity_sector] score 0.58  http://www.leaders.com.tn/article/28969-avec-tunisie-telecom-consultation-et-paiement-des-factures-de-la-steg-a-partir-de-votre-mobile
- 2020-03-17 | Le paiement des factures d'électricité est disponible en ligne (STEG) (leconomistemaghrebin.com) [electricity_sector] score 0.57  https://www.leconomistemaghrebin.com/2020/03/17/paiement-factures-electricite-disponible-ligne-steg/
- 2020-01-25 | Avec TUNISIE TELECOM : consultation et paiement des factures de la STEG à partir de votre mobile (realites.com.tn) [electricity_sector] score 0.57  https://www.realites.com.tn/2020/01/avec-tunisie-telecom-consultation-et-paiement-des-factures-de-la-steg-a-partir-de-votre-mobile/
- 2020-01-27 | Avec TUNISIE TELECOM : consultation et paiement des factures de la STEG à partir de votre mobile (tunivisions.net) [electricity_sector] score 0.57  https://tunivisions.net/35915/avec-tunisie-telecom-consultation-et-paiement-des-factures-de-la-steg-a-partir-de-votre-mobile/
- 2020-02-22 | STEG : Des coupures d’électricité prévues pour ce dimanche 23 février 2020 à Sousse (gnet.tn) [electricity_outage, electricity_sector] score 0.56  https://news.gnet.tn/steg-des-coupures-delectricite-prevues-pour-ce-dimanche-23-fevrier-2020-a-sousse/
- 2020-04-29 | Accès aux données de consommation d’électricité et de gaz naturel - economie.gouv.fr (economie.gouv.fr) [electricity_sector, fuel_gas_supply] score 0.53  https://news.google.com/rss/articles/CBMixAFBVV95cUxQaWpoY0xVT2VYSzNrLV9ZWTduYnhqYkZwUndINnNVMFQ3QS0yaDc0Mmc3dkQ4TElQMmZ1c1hWVEV6VUdJZXFfcWhjczd0OVVqTkhIRTdkUUNiSjBIUTVqUjFVcDFkSk5VXzFUVHhxcDFwN1FpdVdfM0twTVlqTTlUNXVBOThrN2V6T3BQRlo5SlNaLVJZOVZFeUFzS2RBRjBKbDVBNWtqdzlwWjVaMTBQa29weHJxWVZORDhJQ2ZuTEUtS3Jz?oc=5
- 2020-02-01 | Le PDG de la STEG: "Pas d'augmentation du prix de l'électricité dans le proche avenir" (realites.com.tn) [electricity_sector, prices_economy] score 0.51  https://www.realites.com.tn/2020/02/le-pdg-de-la-steg-pas-daugmentation-du-prix-de-lelectricite-dans-le-proche-avenir/
- 2020-03-10 | la Tunisie au coeur de la transition énergétique (leconomistemaghrebin.com) [law_energy] score 0.48  https://www.leconomistemaghrebin.com/2020/03/10/allemagne-tunisie-coeur-transition-energetique/
- 2020-04-03 | La consommation d’électricité baisse de 50 % - lexpress.mu (lexpress.mu) [electricity_sector] score 0.47  https://news.google.com/rss/articles/CBMifEFVX3lxTFBKT0V0T1FrQVlJb1k1WWRwdG11SWh5aFoyZUl4ZnJkUVdIaXFDanoyMEZsbXF1Rk9JZWNtbFJiUEROczJBLW5HbFFlV2dONnk0NDlDdUJxdWN5QWRMdlQzYkVYTTE3b3FuS3dLOWtRVy1pUjNmMmF5MUs5NHQ?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2019-12-23 | Vers la fin du tarif réglementé de l’électricité pour particuliers ? - Choisir.com (Choisir.com) [law_energy] score 0.51  https://news.google.com/rss/articles/CBMiswFBVV95cUxNa0ZDSXJnSkF0eFlQQWxWLXVXOUtuMDFVb2hzcXppZE1ONTRCcTBYUVktTkZlenBjc1B6QWtCTmk5alg1ZVM3VG9heFRRWndLZWdzR1Ryb0lqT2lsTWtRUWpUcmJ3UzRSXzdHcnBwWV9CRFo3eUlhS3gzeUE0c2xjWmhYY3k5RUFZZ0R2YVlBYmU2Z1h5bzNTcHdPU3BRSXV4bkhfUWp2VnI2NF9URTlFLXR6UQ?oc=5
- headline 2020-04-07 | PRISE EN CHARGE DES FACTURES D’EAU ET D’ÉLECTRICITÉ : Les mises au point du gouvernement - Enqueteplus (Enqueteplus) [regime_politics] score 0.44  https://news.google.com/rss/articles/CBMi4gFBVV95cUxNb3pEOGo4Y3RnUFBIbU9vUlNhdUs2eGZ4MWZLNVk5VU9uM2VOVHlMZmswaEpQRDh4R19vN2F3aU42c0tSQnhtR0FGOVI4ekdQd2Z0ZVlDYm1PNVM2VzdQSG0zZFB6Y01mSVd1NmF0bDY1eEwwU1lQM2twa2tYc1FKR21GZW5hbGEzbjN1YUJ4N0lKRGstNjJZV1ZFQ0Zfa3haeEdwbTJqN3BPQ0FYMWEtOUlCZHBQd3ZqMGVyak9VM0twRTJLQTdRWWNPekFaVkdVeGYyQkFMS043aUtBM0xKdi1B?oc=5
- headline 2020-03-10 | la Tunisie au coeur de la transition énergétique (leconomistemaghrebin.com) [law_energy] score 0.44  https://www.leconomistemaghrebin.com/2020/03/10/allemagne-tunisie-coeur-transition-energetique/
- headline 2019-12-14 | Retraites: au 10e jour de grève, passe d’armes gouvernement-syndicats sur Noël - Public Sénat (Public Sénat) [regime_politics] score 0.32  https://news.google.com/rss/articles/CBMiwgFBVV95cUxNOWxHNWRncmRocTRqZ3Z5WlhNbFpDeVhYaEI3QkswenNnS3VCZ3NoRXk5TzZucmRndU8xX1BPYnBWUjI3V05TZk1kTFhPcmZaS1dxbEViX3lMTHBveGp1Q2FxTW5OSlZqWFFUOFUyRi11cHBNbmVWa2xYaERFOGpGenNrY21PQnAxaFZTNWlGZnZVZGJVUDVyVWdKSXRpU29SR3d5MmhMVU1zUXd5UV9lREpBSUhEejU5aWRrS2NVWWd0QQ?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality. Caveats: COVID restrictions overlap this window.


**Retrieved source records**

- 2020-03-16 | media_cloud | Coronavirus-STEG: Le paiement des factures d'électricité est disponible en ligne | Publisher: lapresse.tn | https://lapresse.tn/53203/covid-19-le-paiement-des-factures-delectricite-est-disponible-en-ligne-steg/
- 2020-01-27 | media_cloud | Avec Tunisie Télécom: Consultation et paiement des factures de la STEG à partir de votre mobile | Publisher: leaders.com.tn | http://www.leaders.com.tn/article/28969-avec-tunisie-telecom-consultation-et-paiement-des-factures-de-la-steg-a-partir-de-votre-mobile
- 2020-03-17 | media_cloud | Le paiement des factures d'électricité est disponible en ligne (STEG) | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/03/17/paiement-factures-electricite-disponible-ligne-steg/
- 2020-01-25 | media_cloud | Avec TUNISIE TELECOM : consultation et paiement des factures de la STEG à partir de votre mobile | Publisher: realites.com.tn | https://www.realites.com.tn/2020/01/avec-tunisie-telecom-consultation-et-paiement-des-factures-de-la-steg-a-partir-de-votre-mobile/
- 2020-01-27 | media_cloud | Avec TUNISIE TELECOM : consultation et paiement des factures de la STEG à partir de votre mobile | Publisher: tunivisions.net | https://tunivisions.net/35915/avec-tunisie-telecom-consultation-et-paiement-des-factures-de-la-steg-a-partir-de-votre-mobile/
- 2020-02-22 | media_cloud | STEG : Des coupures d’électricité prévues pour ce dimanche 23 février 2020 à Sousse | Publisher: gnet.tn | https://news.gnet.tn/steg-des-coupures-delectricite-prevues-pour-ce-dimanche-23-fevrier-2020-a-sousse/
- 2020-04-29 | google_news_rss | Accès aux données de consommation d’électricité et de gaz naturel - economie.gouv.fr | Publisher: economie.gouv.fr | https://news.google.com/rss/articles/CBMixAFBVV95cUxQaWpoY0xVT2VYSzNrLV9ZWTduYnhqYkZwUndINnNVMFQ3QS0yaDc0Mmc3dkQ4TElQMmZ1c1hWVEV6VUdJZXFfcWhjczd0OVVqTkhIRTdkUUNiSjBIUTVqUjFVcDFkSk5VXzFUVHhxcDFwN1FpdVdfM0twTVlqTTlUNXVBOThrN2V6T3BQRlo5SlNaLVJZOVZFeUFzS2RBRjBKbDVBNWtqdzlwWjVaMTBQa29weHJxWVZORDhJQ2ZuTEUtS3Jz?oc=5
- 2020-02-01 | media_cloud | Le PDG de la STEG: "Pas d'augmentation du prix de l'électricité dans le proche avenir" | Publisher: realites.com.tn | https://www.realites.com.tn/2020/02/le-pdg-de-la-steg-pas-daugmentation-du-prix-de-lelectricite-dans-le-proche-avenir/
- 2020-03-10 | media_cloud | la Tunisie au coeur de la transition énergétique | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/03/10/allemagne-tunisie-coeur-transition-energetique/
- 2020-04-03 | google_news_rss | La consommation d’électricité baisse de 50 % - lexpress.mu | Publisher: lexpress.mu | https://news.google.com/rss/articles/CBMifEFVX3lxTFBKT0V0T1FrQVlJb1k1WWRwdG11SWh5aFoyZUl4ZnJkUVdIaXFDanoyMEZsbXF1Rk9JZWNtbFJiUEROczJBLW5HbFFlV2dONnk0NDlDdUJxdWN5QWRMdlQzYkVYTTE3b3FuS3dLOWtRVy1pUjNmMmF5MUs5NHQ?oc=5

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

- 2021-08-11 | Tunisie : La Consommation d’électricité atteint son pic, la STEG recommande la rationalisation et une climatisation à 26° (gnet.tn) [electricity_sector] score 0.85  https://news.gnet.tn/tunisie-la-consommation-delectricite-atteint-son-pic-la-steg-recommande-la-rationalisation-et-une-climatisation-a-26/
- 2021-08-10 | Tunisie - Canicule : Enregistrement d'un pic de consommation de l'électricité (kapitalis.com) [electricity_sector, heat_cold] score 0.82  http://kapitalis.com/tunisie/2021/08/10/tunisie-canicule-enregistrement-dun-pic-de-consommation-de-lelectricite/
- 2021-08-09 | Tunisie : Longue coupure d’électricité ce lundi au quartier des Jardins d’El-Menzah I (gnet.tn) [electricity_outage, electricity_sector] score 0.58  https://news.gnet.tn/tunisie-longue-coupure-delectricite-ce-lundi-au-quartier-des-jardins-del-menzah-i/
- 2021-09-19 | Steg: La production de près de 4 centrales électriques consacrée à la couverture des besoins croissants d'énergie (leconomistemaghrebin.com) [electricity_sector] score 0.50  https://www.leconomistemaghrebin.com/2021/09/19/steg-production-4-centrales-electriques-consacree-couverture-besoins-croissants-energie-lutilisation-climatiseurs/
- 2021-11-26 | Tunisie : La STEG annonce l’ouverture de ses guichets les samedis (gnet.tn) [electricity_sector] score 0.49  https://news.gnet.tn/tunisie-la-steg-annonce-louverture-de-ses-guichets-les-samedis/
- 2021-07-06 | Actualités Tunisie Focus (tunisiefocus.com) [untagged] score 0.48  https://www.tunisiefocus.com/%d8%b9%d8%b1%d8%a8%d9%8a/%d8%b1%d8%a8%d9%91-%d8%b6%d8%a7%d8%b1%d9%91%d8%a9-%d9%86%d8%a7%d9%81%d8%b9%d8%a9-257038/
- 2021-08-09 | Actualités Tunisie Focus (tunisiefocus.com) [untagged] score 0.48  https://www.tunisiefocus.com/%d8%b9%d8%b1%d8%a8%d9%8a/%d8%a7%d9%84%d8%b4%d9%91%d8%b9%d8%a8-%d9%88%d8%a7%d9%84%d8%b1%d8%a6%d9%8a%d8%b3-259377/
- 2021-11-24 | Tunisie : Coupure d’eau demain jeudi dans des cités de l’Ariana (gnet.tn) [electricity_outage] score 0.48  https://news.gnet.tn/tunisie-coupure-deau-demain-jeudi-dans-des-cites-de-lariana/
- 2021-11-13 | La BERD va financer en Tunisie, des projets de production d’énergies renouvelables (realites.com.tn) [law_energy] score 0.48  https://www.realites.com.tn/2021/11/la-berd-va-financer-en-tunisie-des-projets-de-production-denergies-renouvelables/
- 2021-11-15 | Crise économique et financière en Tunisie: Un immobilisme intrigant (lapresse.tn) [prices_economy] score 0.47  https://lapresse.tn/114871/crise-economique-et-financiere-en-tunisie-un-immobilisme-intrigant/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2021-10-02 | Tunisie : la flambée des prix de l’énergie, 1er test pour le gouvernement Bouden (kapitalis.com) [regime_politics] score 0.65  http://kapitalis.com/tunisie/2021/10/02/tunisie-la-flambee-des-prix-de-lenergie-1er-test-pour-le-gouvernement-bouden/
- headline 2021-11-17 | "Pas besoin de parlement pour avoir une loi de finances (leconomistemaghrebin.com) [law_money, regime_politics] score 0.62  https://www.leconomistemaghrebin.com/2021/11/17/anis-wahabi-besoin-parlement-loi-finances/
- headline 2021-11-13 | FMI-Tunisie : Les réformes de la dernière chance (realites.com.tn) [law_money] score 0.56  https://www.realites.com.tn/2021/11/fmi-tunisie-les-reformes-de-la-derniere-chance/
- headline 2021-12-03 | Yadh Elloumi : «Kais Saied pourrait bien changer le nom de la Tunisie par décret présidentiel ?» (kapitalis.com) [law_energy] score 0.46  http://kapitalis.com/tunisie/2021/12/03/yadh-elloumi-kais-saied-pourrait-bien-changer-le-nom-de-la-tunisie-par-decret-presidentiel/
- headline 2021-10-25 | Tunisie: Que doit faire le gouvernement en priorité? (leaders.com.tn) [regime_politics] score 0.45  http://www.leaders.com.tn/article/32572-tunisie-que-doit-faire-le-gouvernement-en-priorite

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2021-08-11 | media_cloud | Tunisie : La Consommation d’électricité atteint son pic, la STEG recommande la rationalisation et une climatisation à 26° | Publisher: gnet.tn | https://news.gnet.tn/tunisie-la-consommation-delectricite-atteint-son-pic-la-steg-recommande-la-rationalisation-et-une-climatisation-a-26/
- 2021-08-10 | media_cloud | Tunisie - Canicule : Enregistrement d'un pic de consommation de l'électricité | Publisher: kapitalis.com | http://kapitalis.com/tunisie/2021/08/10/tunisie-canicule-enregistrement-dun-pic-de-consommation-de-lelectricite/
- 2021-08-09 | media_cloud | Tunisie : Longue coupure d’électricité ce lundi au quartier des Jardins d’El-Menzah I | Publisher: gnet.tn | https://news.gnet.tn/tunisie-longue-coupure-delectricite-ce-lundi-au-quartier-des-jardins-del-menzah-i/
- 2021-09-19 | media_cloud | Steg: La production de près de 4 centrales électriques consacrée à la couverture des besoins croissants d'énergie | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2021/09/19/steg-production-4-centrales-electriques-consacree-couverture-besoins-croissants-energie-lutilisation-climatiseurs/
- 2021-11-26 | media_cloud | Tunisie : La STEG annonce l’ouverture de ses guichets les samedis | Publisher: gnet.tn | https://news.gnet.tn/tunisie-la-steg-annonce-louverture-de-ses-guichets-les-samedis/
- 2021-07-06 | media_cloud | Actualités Tunisie Focus | Publisher: tunisiefocus.com | https://www.tunisiefocus.com/%d8%b9%d8%b1%d8%a8%d9%8a/%d8%b1%d8%a8%d9%91-%d8%b6%d8%a7%d8%b1%d9%91%d8%a9-%d9%86%d8%a7%d9%81%d8%b9%d8%a9-257038/
- 2021-08-09 | media_cloud | Actualités Tunisie Focus | Publisher: tunisiefocus.com | https://www.tunisiefocus.com/%d8%b9%d8%b1%d8%a8%d9%8a/%d8%a7%d9%84%d8%b4%d9%91%d8%b9%d8%a8-%d9%88%d8%a7%d9%84%d8%b1%d8%a6%d9%8a%d8%b3-259377/
- 2021-11-24 | media_cloud | Tunisie : Coupure d’eau demain jeudi dans des cités de l’Ariana | Publisher: gnet.tn | https://news.gnet.tn/tunisie-coupure-deau-demain-jeudi-dans-des-cites-de-lariana/
- 2021-11-13 | media_cloud | La BERD va financer en Tunisie, des projets de production d’énergies renouvelables | Publisher: realites.com.tn | https://www.realites.com.tn/2021/11/la-berd-va-financer-en-tunisie-des-projets-de-production-denergies-renouvelables/
- 2021-11-15 | media_cloud | Crise économique et financière en Tunisie: Un immobilisme intrigant | Publisher: lapresse.tn | https://lapresse.tn/114871/crise-economique-et-financiere-en-tunisie-un-immobilisme-intrigant/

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

- 2022-02-05 | Tunisie-Steg : Coupures d’électricité, dimanche 6 février, dans 3 gouvernorats (kapitalis.com) [electricity_outage, electricity_sector] score 0.68  http://kapitalis.com/tunisie/2022/02/05/tunisie-steg-coupures-delectricite-dimanche-6-fevrier-dans-3-gouvernorats/
- 2022-02-15 | STEG : Coupure d'électricité à Gabès les 15 et 18 février (realites.com.tn) [electricity_outage, electricity_sector] score 0.63  https://www.realites.com.tn/2022/02/steg-coupure-delectricite-a-gabes-les-15-et-18-fevrier/
- 2022-02-15 | Steg : Coupure d'électricité à Gabès mardi 15 et vendredi 18 février 2022 (lapresse.tn) [electricity_outage, electricity_sector] score 0.61  https://lapresse.tn/123202/steg-coupure-delectricite-a-gabes-mardi-15-et-vendredi-18-fevrier-2022/
- 2022-01-22 | Tunisie : Le déficit net de la Steg en 2019 s'est élevé à 544 MDT (kapitalis.com) [electricity_sector] score 0.57  http://kapitalis.com/tunisie/2022/01/22/tunisie-le-deficit-net-de-la-steg-en-2019-sest-eleve-a-544-mdt/
- 2022-01-31 | Tunisie : La STEG en grève les 09 et 10 Mars 2022 (gnet.tn) [electricity_sector, unrest_strike] score 0.55  https://news.gnet.tn/tunisie-la-steg-en-greve-les-09-et-10-mars-2022/
- 2022-01-31 | Tunisie: Les agents de la STEG en grève générale de 2 jours (realites.com.tn) [electricity_sector, unrest_strike] score 0.53  https://www.realites.com.tn/2022/01/tunisie-les-agents-de-la-steg-en-greve-generale-de-2-jours/
- 2022-01-31 | Tunisie : Les agents de la Steg en grève de deux jours (kapitalis.com) [electricity_sector, unrest_strike] score 0.52  http://kapitalis.com/tunisie/2022/01/31/tunisie-les-agents-de-la-steg-en-greve-de-deux-jours/
- 2021-09-19 | Steg: La production de près de 4 centrales électriques consacrée à la couverture des besoins croissants d'énergie (leconomistemaghrebin.com) [electricity_sector] score 0.50  https://www.leconomistemaghrebin.com/2021/09/19/steg-production-4-centrales-electriques-consacree-couverture-besoins-croissants-energie-lutilisation-climatiseurs/
- 2022-01-26 | Électricité : la France rate la marche des énergies renouvelables - Techniques de l'Ingénieur (Techniques de l'Ingénieur) [electricity_sector, law_energy] score 0.50  https://news.google.com/rss/articles/CBMixAFBVV95cUxQVEVIMm5rSksyT3lhYVVKc0lsYnVLVm9FcmVHU1M1V05tbmx0NUYzSHlPajNISTBOWGlWeURPTEQ2dEVRRzY4V2NNTElxTVUwRUVCR2VzNHF6OUVXbEZSLWxack9TOWlwMDBBM2p4NTlkSlFRcGEwZ1l1cDR4c2RGUXZvR0NjT243NVg4OERKQWU3TUQtVTZCMmxoZDlqZGF5SHBScDU1SDlKZzhTcWZYckRVMHhQbDl0WXg0cnhKZGsxZlcz0gHKAUFVX3lxTE9zX3hKelNEVl9OLWxJR1Q5MTV4UDdQYlhOZWJaVFZhdjBVaVpFYlZ0ZDBMcHdCZkdaeGVxUWNyeEl4a3ZYZTNUcHdUaWJINVR5bkJGY1Z2a2NoZm9XeUd5VGpKRGhRN0hXTWwyVDFwQ2xfNjVCRmktdXEzUWMxNnRhUWNMQzVHNDZyQzlwV0xRYmVjd2xTYW0zQjlTakNoTG5wUzZmc09mTUNva1dlRzlxaDFkWk5kWGpTZjJMTUMtd0tXWFlDa1l1TVE?oc=5
- 2021-11-26 | Tunisie : La STEG annonce l’ouverture de ses guichets les samedis (gnet.tn) [electricity_sector] score 0.49  https://news.gnet.tn/tunisie-la-steg-annonce-louverture-de-ses-guichets-les-samedis/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2021-10-02 | Tunisie : la flambée des prix de l’énergie, 1er test pour le gouvernement Bouden (kapitalis.com) [regime_politics] score 0.65  http://kapitalis.com/tunisie/2021/10/02/tunisie-la-flambee-des-prix-de-lenergie-1er-test-pour-le-gouvernement-bouden/
- headline 2021-11-17 | "Pas besoin de parlement pour avoir une loi de finances (leconomistemaghrebin.com) [law_money, regime_politics] score 0.62  https://www.leconomistemaghrebin.com/2021/11/17/anis-wahabi-besoin-parlement-loi-finances/
- headline 2022-01-14 | Le Gouvernement veut limiter la hausse du tarif de l'électricité à 4% - info.gouv.fr (info.gouv.fr) [law_energy, regime_politics] score 0.60  https://news.google.com/rss/articles/CBMipgFBVV95cUxNNHNaTmE2Y0VlNjFzSDliZ3owNnhkMzZLZjNiYURBY2YxMlM4OVMwWGNtUm1KTnJiT2w4aGxLam9iZjVyTVMtWER4Mnl6a1JZanIyLWwyekhPQ1d5eFFaQ1gyV0x5cGpSX2F0WjR2eGI2NFlONFhuTTFUZHRxTno2dlRxRXlVTlNKVkc4ZUc3YW9mQ1RYTmpHTHdoZEo1V3lpX2RnelhB?oc=5
- headline 2022-01-31 | Tunisie : La subvention des prix sera remplacée par la subvention des revenus (Rabhi) (gnet.tn) [law_money] score 0.60  https://news.gnet.tn/tunisie-la-subvention-des-prix-sera-remplacee-par-la-subvention-des-revenus-rabhi/
- headline 2021-11-13 | FMI-Tunisie : Les réformes de la dernière chance (realites.com.tn) [law_money] score 0.56  https://www.realites.com.tn/2021/11/fmi-tunisie-les-reformes-de-la-derniere-chance/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2022-02-05 | media_cloud | Tunisie-Steg : Coupures d’électricité, dimanche 6 février, dans 3 gouvernorats | Publisher: kapitalis.com | http://kapitalis.com/tunisie/2022/02/05/tunisie-steg-coupures-delectricite-dimanche-6-fevrier-dans-3-gouvernorats/
- 2022-02-15 | media_cloud | STEG : Coupure d'électricité à Gabès les 15 et 18 février | Publisher: realites.com.tn | https://www.realites.com.tn/2022/02/steg-coupure-delectricite-a-gabes-les-15-et-18-fevrier/
- 2022-02-15 | media_cloud | Steg : Coupure d'électricité à Gabès mardi 15 et vendredi 18 février 2022 | Publisher: lapresse.tn | https://lapresse.tn/123202/steg-coupure-delectricite-a-gabes-mardi-15-et-vendredi-18-fevrier-2022/
- 2022-01-22 | media_cloud | Tunisie : Le déficit net de la Steg en 2019 s'est élevé à 544 MDT | Publisher: kapitalis.com | http://kapitalis.com/tunisie/2022/01/22/tunisie-le-deficit-net-de-la-steg-en-2019-sest-eleve-a-544-mdt/
- 2022-01-31 | media_cloud | Tunisie : La STEG en grève les 09 et 10 Mars 2022 | Publisher: gnet.tn | https://news.gnet.tn/tunisie-la-steg-en-greve-les-09-et-10-mars-2022/
- 2022-01-31 | media_cloud | Tunisie: Les agents de la STEG en grève générale de 2 jours | Publisher: realites.com.tn | https://www.realites.com.tn/2022/01/tunisie-les-agents-de-la-steg-en-greve-generale-de-2-jours/
- 2022-01-31 | media_cloud | Tunisie : Les agents de la Steg en grève de deux jours | Publisher: kapitalis.com | http://kapitalis.com/tunisie/2022/01/31/tunisie-les-agents-de-la-steg-en-greve-de-deux-jours/
- 2021-09-19 | media_cloud | Steg: La production de près de 4 centrales électriques consacrée à la couverture des besoins croissants d'énergie | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2021/09/19/steg-production-4-centrales-electriques-consacree-couverture-besoins-croissants-energie-lutilisation-climatiseurs/
- 2022-01-26 | google_news_rss | Électricité : la France rate la marche des énergies renouvelables - Techniques de l'Ingénieur | Publisher: Techniques de l'Ingénieur | https://news.google.com/rss/articles/CBMixAFBVV95cUxQVEVIMm5rSksyT3lhYVVKc0lsYnVLVm9FcmVHU1M1V05tbmx0NUYzSHlPajNISTBOWGlWeURPTEQ2dEVRRzY4V2NNTElxTVUwRUVCR2VzNHF6OUVXbEZSLWxack9TOWlwMDBBM2p4NTlkSlFRcGEwZ1l1cDR4c2RGUXZvR0NjT243NVg4OERKQWU3TUQtVTZCMmxoZDlqZGF5SHBScDU1SDlKZzhTcWZYckRVMHhQbDl0WXg0cnhKZGsxZlcz0gHKAUFVX3lxTE9zX3hKelNEVl9OLWxJR1Q5MTV4UDdQYlhOZWJaVFZhdjBVaVpFYlZ0ZDBMcHdCZkdaeGVxUWNyeEl4a3ZYZTNUcHdUaWJINVR5bkJGY1Z2a2NoZm9XeUd5VGpKRGhRN0hXTWwyVDFwQ2xfNjVCRmktdXEzUWMxNnRhUWNMQzVHNDZyQzlwV0xRYmVjd2xTYW0zQjlTakNoTG5wUzZmc09mTUNva1dlRzlxaDFkWk5kWGpTZjJMTUMtd0tXWFlDa1l1TVE?oc=5
- 2021-11-26 | media_cloud | Tunisie : La STEG annonce l’ouverture de ses guichets les samedis | Publisher: gnet.tn | https://news.gnet.tn/tunisie-la-steg-annonce-louverture-de-ses-guichets-les-samedis/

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

- 2022-06-11 | Tunisie : la Steg annonce une coupure d'électricité dimanche à Monastir (kapitalis.com) [electricity_outage, electricity_sector] score 0.75  https://kapitalis.com/tunisie/2022/06/11/tunisie-la-steg-annonce-une-coupure-delectricite-dimanche-a-monastir/
- 2022-09-13 | Tunisie : Mise au point de la STEG autour de ses difficultés financières et l'approvisionnement en électricité (gnet.tn) [electricity_sector] score 0.69  https://news.gnet.tn/tunisie-mise-au-point-de-la-steg-autour-de-ses-difficultes-financieres-et-lapprovisionnement-en-electricite/
- 2022-06-04 | Tunisie : Coupures d’électricité, dimanche 5 juin 2022, dans 3 gouvernorats (Steg) (kapitalis.com) [electricity_outage, electricity_sector] score 0.68  https://kapitalis.com/tunisie/2022/06/04/tunisie-coupures-delectricite-dimanche-5-juin-2022-dans-3-gouvernorats-steg/
- 2022-05-16 | Tunisie : Oui à la production de l'électricité à partir des énergies renouvelables, non à la privatisation de certaines activités de la STEG (gnet.tn) [electricity_sector, law_energy] score 0.67  https://news.gnet.tn/tunisie-oui-a-la-production-de-lelectricite-a-partir-des-energies-renouvelables-non-a-la-privatisation-de-certaines-activites-de-la-steg/
- 2022-04-16 | Steg-Tunisie : Les zones concernées par les coupures d’électricité prévues dimanche 17 avril 2022 (kapitalis.com) [electricity_outage, electricity_sector] score 0.65  http://kapitalis.com/tunisie/2022/04/16/steg-tunisie-les-zones-concernees-par-les-coupures-delectricite-prevues-dimanche-17-avril-2022/
- 2022-05-16 | Tunisie : La STEG décide une augmentation des tarifs de l’électricité et du gaz (gnet.tn) [electricity_sector, fuel_gas_supply, law_energy] score 0.65  https://news.gnet.tn/tunisie-la-steg-decide-une-augmentation-des-tarifs-de-lelectricite-et-du-gaz/
- 2022-05-16 | Tunisie : La Steg explique la nouvelle hausse des prix du gaz et de l'électricité (kapitalis.com) [electricity_sector, fuel_gas_supply, prices_economy] score 0.64  https://kapitalis.com/tunisie/2022/05/16/tunisie-la-steg-explique-la-nouvelle-hausse-des-prix-du-gaz-et-de-lelectricite/
- 2022-05-12 | Tunisie : Les nouveaux tarifs de la Steg (kapitalis.com) [electricity_sector, law_energy] score 0.57  https://kapitalis.com/tunisie/2022/05/12/tunisie-les-nouveaux-tarifs-de-la-steg/
- 2022-06-10 | Tunisie : La peur d'une inflation à deux chiffres inquiète, analyse d'un économiste (gnet.tn) [prices_economy] score 0.57  https://news.gnet.tn/91895-2/
- 2022-04-09 | STEG : Coupures d’électricité prévues ce dimanche à Sfax (realites.com.tn) [electricity_outage, electricity_sector] score 0.57  https://www.realites.com.tn/2022/04/steg-coupures-delectricite-prevues-ce-dimanche-a-sfax/

**Policy, law and regime**
- 2022-07-25 [regime] Constitutional referendum (reference list, UNVERIFIED)
- headline 2022-06-11 | Tunisie : Taboubi continue de torpiller le projet d'accord avec le FMI (kapitalis.com) [law_money] score 0.55  https://kapitalis.com/tunisie/2022/06/11/tunisie-taboubi-continue-de-torpiller-le-projet-daccord-avec-le-fmi/
- headline 2022-09-16 | Tunisie | Fitch Ratings : "Un accord avec le FMI est désormais fort probable" (lapresse.tn) [law_money] score 0.52  https://lapresse.tn/139648/tunisie-fitch-ratings-un-accord-avec-le-fmi-est-desormais-fort-probable/
- headline 2022-09-21 | Le PDL conteste le décret-loi électoral devant le Tribunal administratif (lapresse.tn) [law_energy] score 0.52  https://lapresse.tn/140055/le-pdl-conteste-le-decret-loi-electoral-devant-le-tribunal-administratif/
- headline 2022-05-16 | Tunisie : La STEG décide une augmentation des tarifs de l’électricité et du gaz (gnet.tn) [law_energy] score 0.52  https://news.gnet.tn/tunisie-la-steg-decide-une-augmentation-des-tarifs-de-lelectricite-et-du-gaz/
- headline 2022-07-21 | Un décret pour couper l'électricité des particuliers cet hiver est-il à l'étude ? - TF1 Info (TF1 Info) [law_energy] score 0.51  https://news.google.com/rss/articles/CBMi4AFBVV95cUxOX1o1Rk42cVUxcVZ4YUUwR2tUTzF6ZmhzUEJ2cGpsUEN2NktYUG1GSElNMlhhRUU1bGRmSm9uNXUzQlo2VGVxbzhLR0xvUVNjQlZldDVIMGVHQVVMdXIzZEVZRWUwU3JBUVdrcVUyMEFsZmlCRWQxMklmcDFhTXQ4V0hfNjNEMklieFRGdVdWRGRJQm5BVEpUN3d4elRiR3B0UUY3NTk5RnQxcGFTMWUzY1BCSkdBaHZtMHQzbENxRC1GNEcteTNUd09vUU5LUGxhcjBOdTRrVlFsaXUxSEZVTw?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2022-06-11 | media_cloud | Tunisie : la Steg annonce une coupure d'électricité dimanche à Monastir | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/06/11/tunisie-la-steg-annonce-une-coupure-delectricite-dimanche-a-monastir/
- 2022-09-13 | media_cloud | Tunisie : Mise au point de la STEG autour de ses difficultés financières et l'approvisionnement en électricité | Publisher: gnet.tn | https://news.gnet.tn/tunisie-mise-au-point-de-la-steg-autour-de-ses-difficultes-financieres-et-lapprovisionnement-en-electricite/
- 2022-06-04 | media_cloud | Tunisie : Coupures d’électricité, dimanche 5 juin 2022, dans 3 gouvernorats (Steg) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/06/04/tunisie-coupures-delectricite-dimanche-5-juin-2022-dans-3-gouvernorats-steg/
- 2022-05-16 | media_cloud | Tunisie : Oui à la production de l'électricité à partir des énergies renouvelables, non à la privatisation de certaines activités de la STEG | Publisher: gnet.tn | https://news.gnet.tn/tunisie-oui-a-la-production-de-lelectricite-a-partir-des-energies-renouvelables-non-a-la-privatisation-de-certaines-activites-de-la-steg/
- 2022-04-16 | media_cloud | Steg-Tunisie : Les zones concernées par les coupures d’électricité prévues dimanche 17 avril 2022 | Publisher: kapitalis.com | http://kapitalis.com/tunisie/2022/04/16/steg-tunisie-les-zones-concernees-par-les-coupures-delectricite-prevues-dimanche-17-avril-2022/
- 2022-05-16 | media_cloud | Tunisie : La STEG décide une augmentation des tarifs de l’électricité et du gaz | Publisher: gnet.tn | https://news.gnet.tn/tunisie-la-steg-decide-une-augmentation-des-tarifs-de-lelectricite-et-du-gaz/
- 2022-05-16 | media_cloud | Tunisie : La Steg explique la nouvelle hausse des prix du gaz et de l'électricité | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/05/16/tunisie-la-steg-explique-la-nouvelle-hausse-des-prix-du-gaz-et-de-lelectricite/
- 2022-05-12 | media_cloud | Tunisie : Les nouveaux tarifs de la Steg | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/05/12/tunisie-les-nouveaux-tarifs-de-la-steg/
- 2022-06-10 | media_cloud | Tunisie : La peur d'une inflation à deux chiffres inquiète, analyse d'un économiste | Publisher: gnet.tn | https://news.gnet.tn/91895-2/
- 2022-04-09 | media_cloud | STEG : Coupures d’électricité prévues ce dimanche à Sfax | Publisher: realites.com.tn | https://www.realites.com.tn/2022/04/steg-coupures-delectricite-prevues-ce-dimanche-a-sfax/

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

- 2022-06-11 | Tunisie : la Steg annonce une coupure d'électricité dimanche à Monastir (kapitalis.com) [electricity_outage, electricity_sector] score 0.75  https://kapitalis.com/tunisie/2022/06/11/tunisie-la-steg-annonce-une-coupure-delectricite-dimanche-a-monastir/
- 2022-09-13 | Tunisie : Mise au point de la STEG autour de ses difficultés financières et l'approvisionnement en électricité (gnet.tn) [electricity_sector] score 0.69  https://news.gnet.tn/tunisie-mise-au-point-de-la-steg-autour-de-ses-difficultes-financieres-et-lapprovisionnement-en-electricite/
- 2022-06-04 | Tunisie : Coupures d’électricité, dimanche 5 juin 2022, dans 3 gouvernorats (Steg) (kapitalis.com) [electricity_outage, electricity_sector] score 0.68  https://kapitalis.com/tunisie/2022/06/04/tunisie-coupures-delectricite-dimanche-5-juin-2022-dans-3-gouvernorats-steg/
- 2022-11-24 | Tunisie : La fédération de l’électricité et de gaz annonce une grève de deux jours à la STEG (gnet.tn) [electricity_sector, unrest_strike, fuel_gas_supply] score 0.61  https://news.gnet.tn/tunisie-la-federation-de-lelectricite-et-de-gaz-annonce-une-greve-de-deux-jours-a-la-steg/
- 2022-11-07 | Tunisie : L'inflation atteint 9,2 % au mois d'octobre 2022 (gnet.tn) [prices_economy] score 0.58  https://news.gnet.tn/tunisie-linflation-atteint-92-au-mois-doctobre-2022/
- 2022-06-10 | Tunisie : La peur d'une inflation à deux chiffres inquiète, analyse d'un économiste (gnet.tn) [prices_economy] score 0.57  https://news.gnet.tn/91895-2/
- 2022-10-05 | Tunisie : L'inflation grimpe à 9,1 % (INS) (gnet.tn) [prices_economy] score 0.56  https://news.gnet.tn/tunisie-linflation-grimpe-a-91-ins/
- 2022-06-06 | Tunisie : l'inflation poursuit sa hausse irréversible (kapitalis.com) [prices_economy] score 0.54  https://kapitalis.com/tunisie/2022/06/06/tunisie-linflation-poursuit-sa-hausse-irreversible/
- 2022-08-03 | Tunisie : la Steg réalise une enquête auprès de ses clients basse tension (kapitalis.com) [electricity_sector] score 0.54  https://kapitalis.com/tunisie/2022/08/03/tunisie-la-steg-realise-une-enquete-aupres-de-ses-clients-basse-tension/
- 2022-07-06 | Tunisie : la centrale solaire de Tataouine bientôt raccordée au réseau de la Steg (kapitalis.com) [electricity_sector] score 0.53  https://kapitalis.com/tunisie/2022/07/06/tunisie-la-centrale-solaire-de-tataouine-bientot-raccordee-au-reseau-de-la-steg/

**Policy, law and regime**
- 2022-10-15 [law_money] IMF staff-level agreement (about 1.9 bn USD) (reference list, UNVERIFIED)
- headline 2022-10-26 | Tunisie : Le gouvernement présente les termes de son accord avec le FMI (gnet.tn) [law_money, regime_politics] score 0.66  https://news.gnet.tn/tunisie-le-gouvernement-presente-les-termes-de-son-accord-avec-le-fmi/
- headline 2022-11-01 | Tunisie : Samir Saïed explique les axes de la réforme de la subvention, et des entreprises publiques (gnet.tn) [law_money] score 0.57  https://news.gnet.tn/tunisie-samir-saied-explique-la-reforme-de-la-subvention-fondee-sur-les-transferts-financiers-et-la-hausse-des-prix/
- headline 2022-06-11 | Tunisie : Taboubi continue de torpiller le projet d'accord avec le FMI (kapitalis.com) [law_money] score 0.55  https://kapitalis.com/tunisie/2022/06/11/tunisie-taboubi-continue-de-torpiller-le-projet-daccord-avec-le-fmi/
- headline 2022-11-01 | Tunisie : le FMI n’est pas une fatalité (kapitalis.com) [law_money] score 0.55  https://kapitalis.com/tunisie/2022/11/01/tunisie-le-fmi-nest-pas-une-fatalite/
- headline 2022-10-18 | Tunisie - FMI : prouesse gouvernementale ou aveu d’échec collectif ? (kapitalis.com) [law_money, regime_politics] score 0.54  https://kapitalis.com/tunisie/2022/10/18/tunisie-fmi-prouesse-gouvernementale-ou-aveu-dechec-collectif/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2022-06-11 | media_cloud | Tunisie : la Steg annonce une coupure d'électricité dimanche à Monastir | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/06/11/tunisie-la-steg-annonce-une-coupure-delectricite-dimanche-a-monastir/
- 2022-09-13 | media_cloud | Tunisie : Mise au point de la STEG autour de ses difficultés financières et l'approvisionnement en électricité | Publisher: gnet.tn | https://news.gnet.tn/tunisie-mise-au-point-de-la-steg-autour-de-ses-difficultes-financieres-et-lapprovisionnement-en-electricite/
- 2022-06-04 | media_cloud | Tunisie : Coupures d’électricité, dimanche 5 juin 2022, dans 3 gouvernorats (Steg) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/06/04/tunisie-coupures-delectricite-dimanche-5-juin-2022-dans-3-gouvernorats-steg/
- 2022-11-24 | media_cloud | Tunisie : La fédération de l’électricité et de gaz annonce une grève de deux jours à la STEG | Publisher: gnet.tn | https://news.gnet.tn/tunisie-la-federation-de-lelectricite-et-de-gaz-annonce-une-greve-de-deux-jours-a-la-steg/
- 2022-11-07 | media_cloud | Tunisie : L'inflation atteint 9,2 % au mois d'octobre 2022 | Publisher: gnet.tn | https://news.gnet.tn/tunisie-linflation-atteint-92-au-mois-doctobre-2022/
- 2022-06-10 | media_cloud | Tunisie : La peur d'une inflation à deux chiffres inquiète, analyse d'un économiste | Publisher: gnet.tn | https://news.gnet.tn/91895-2/
- 2022-10-05 | media_cloud | Tunisie : L'inflation grimpe à 9,1 % (INS) | Publisher: gnet.tn | https://news.gnet.tn/tunisie-linflation-grimpe-a-91-ins/
- 2022-06-06 | media_cloud | Tunisie : l'inflation poursuit sa hausse irréversible | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/06/06/tunisie-linflation-poursuit-sa-hausse-irreversible/
- 2022-08-03 | media_cloud | Tunisie : la Steg réalise une enquête auprès de ses clients basse tension | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/08/03/tunisie-la-steg-realise-une-enquete-aupres-de-ses-clients-basse-tension/
- 2022-07-06 | media_cloud | Tunisie : la centrale solaire de Tataouine bientôt raccordée au réseau de la Steg | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/07/06/tunisie-la-centrale-solaire-de-tataouine-bientot-raccordee-au-reseau-de-la-steg/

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

- 2023-07-09 | STEG: La Tunisie a connu samedi son 1er pic de consommation électrique de l'été (lapresse.tn) [electricity_sector] score 0.79  https://lapresse.tn/162884/la-tunisie-a-connu-samedi-son-1er-pic-de-consommation-electrique-de-lete-steg/
- 2023-07-20 | Coupure d'électricité et sur-consommation: la solution de la STEG (realites.com.tn) [electricity_outage, electricity_sector] score 0.79  https://realites.com.tn/fr/coupure-delectricite-et-sur-consommation-la-solution-de-la-steg/
- 2023-07-10 | STEG : premier pic de demande d'électricité de la saison enregistré (realites.com.tn) [electricity_sector] score 0.76  https://realites.com.tn/fr/steg-premier-pic-de-demande-delectricite-de-la-saison-enregistre/
- 2023-07-10 | Vague de chaleur et pic de consommation électrique en Tunisie (kapitalis.com) [heat_cold] score 0.72  https://kapitalis.com/tunisie/2023/07/10/vague-de-chaleur-et-pic-de-consommation-electrique-en-tunisie/
- 2023-07-11 | Consommation d'électricité: la Tunisie bat un nouveau record (realites.com.tn) [electricity_sector] score 0.66  https://realites.com.tn/fr/consommation-delectricite-la-tunisie-bat-un-nouveau-record/
- 2023-08-15 | Tunisie : baisse de la production globale d’électricité (-8%) (kapitalis.com) [electricity_sector] score 0.65  https://kapitalis.com/tunisie/2023/08/15/tunisie-baisse-de-la-production-globale-delectricite-8/
- 2023-09-20 | Tunisie : une coupure générale d’électricité et des interrogations ? (kapitalis.com) [electricity_outage, electricity_sector] score 0.63  https://kapitalis.com/tunisie/2023/09/20/tunisie-une-coupure-generale-delectricite-et-des-interrogations/
- 2023-07-20 | Nouveau pic de consommation d'énergie (lapresse.tn) [untagged] score 0.63  https://lapresse.tn/163593/nouveau-pic-de-consommation-denergie-la-steg-fait-recourt-au-delestage-electrique-periodique/
- 2023-07-15 | Tunisie: la production d’électricité a baissé de 5% (leconomistemaghrebin.com) [electricity_sector] score 0.62  https://www.leconomistemaghrebin.com/2023/07/15/tunisie-la-production-delectricite-a-baisse-de-5/
- 2023-09-20 | Tunisie : Longue coupure d'électricité dans la nuit du mardi à mercredi, les raisons inconnues (gnet.tn) [electricity_outage, electricity_sector] score 0.61  https://news.gnet.tn/tunisie-longue-coupure-delectricite-dans-la-nuit-du-mardi-a-mercredi-les-raisons-inconnues/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2023-06-23 | Accord entre la Tunisie et le FMI sur un programme de réformes "juste" (leconomistemaghrebin.com) [law_money] score 0.55  https://www.leconomistemaghrebin.com/2023/06/23/accord-entre-la-tunisie-et-le-fmi-sur-un-programme-de-reformes-juste/
- headline 2023-06-22 | Tunisie: 9,8 milliards de dinars évités grâce à la maîtrise de l'énergie en 12 ans (leconomistemaghrebin.com) [law_money] score 0.54  https://www.leconomistemaghrebin.com/2023/06/22/tunisie-98-milliards-de-dinars-evites-grace-a-la-maitrise-de-lenergie-en-12-ans/
- headline 2023-09-19 | Le Liban est à court de cash : l'aide du FMI a disparu ! (realites.com.tn) [law_money] score 0.41  https://realites.com.tn/fr/le-liban-est-a-court-de-cash-laide-du-fmi-a-disparu/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2023-07-09 | media_cloud | STEG: La Tunisie a connu samedi son 1er pic de consommation électrique de l'été | Publisher: lapresse.tn | https://lapresse.tn/162884/la-tunisie-a-connu-samedi-son-1er-pic-de-consommation-electrique-de-lete-steg/
- 2023-07-20 | media_cloud | Coupure d'électricité et sur-consommation: la solution de la STEG | Publisher: realites.com.tn | https://realites.com.tn/fr/coupure-delectricite-et-sur-consommation-la-solution-de-la-steg/
- 2023-07-10 | media_cloud | STEG : premier pic de demande d'électricité de la saison enregistré | Publisher: realites.com.tn | https://realites.com.tn/fr/steg-premier-pic-de-demande-delectricite-de-la-saison-enregistre/
- 2023-07-10 | media_cloud | Vague de chaleur et pic de consommation électrique en Tunisie | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2023/07/10/vague-de-chaleur-et-pic-de-consommation-electrique-en-tunisie/
- 2023-07-11 | media_cloud | Consommation d'électricité: la Tunisie bat un nouveau record | Publisher: realites.com.tn | https://realites.com.tn/fr/consommation-delectricite-la-tunisie-bat-un-nouveau-record/
- 2023-08-15 | media_cloud | Tunisie : baisse de la production globale d’électricité (-8%) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2023/08/15/tunisie-baisse-de-la-production-globale-delectricite-8/
- 2023-09-20 | media_cloud | Tunisie : une coupure générale d’électricité et des interrogations ? | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2023/09/20/tunisie-une-coupure-generale-delectricite-et-des-interrogations/
- 2023-07-20 | media_cloud | Nouveau pic de consommation d'énergie | Publisher: lapresse.tn | https://lapresse.tn/163593/nouveau-pic-de-consommation-denergie-la-steg-fait-recourt-au-delestage-electrique-periodique/
- 2023-07-15 | media_cloud | Tunisie: la production d’électricité a baissé de 5% | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2023/07/15/tunisie-la-production-delectricite-a-baisse-de-5/
- 2023-09-20 | media_cloud | Tunisie : Longue coupure d'électricité dans la nuit du mardi à mercredi, les raisons inconnues | Publisher: gnet.tn | https://news.gnet.tn/tunisie-longue-coupure-delectricite-dans-la-nuit-du-mardi-a-mercredi-les-raisons-inconnues/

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

- 2024-07-11 | Tunisie : la production totale d’électricité baisse de 0,5% en mai 2024 (kapitalis.com) [electricity_sector] score 0.63  https://kapitalis.com/tunisie/2024/07/11/tunisie-la-production-totale-delectricite-baisse-de-05-en-mai-2024/
- 2024-06-25 | STEG : Préparation à d'éventuelles coupures de courant en été en raison de la forte demande (gnet.tn) [electricity_outage, electricity_sector] score 0.60  https://news.gnet.tn/steg-preparation-a-deventuelles-coupures-de-courant-en-ete-en-raison-de-la-forte-demande/
- 2024-06-07 | Inflation climatique en Tunisie (lapresse.tn) [prices_economy] score 0.57  https://lapresse.tn/2024/06/07/inflation-climatique-en-tunisie-defis-et-opportunites-pour-lavenir/
- 2024-06-12 | ANME et STEG, la main dans la main pour une consommation d'énergie maîtrisée (leconomistemaghrebin.com) [electricity_sector] score 0.56  https://www.leconomistemaghrebin.com/2024/06/12/anme-et-steg-la-main-dans-la-main-pour-une-consommation-denergie-maitrisee/
- 2024-07-06 | Steg : Pas de coupures d'électricité à l'Ariana suite au report des travaux (kapitalis.com) [electricity_outage, electricity_sector] score 0.56  https://kapitalis.com/tunisie/2024/07/06/steg-pas-de-coupures-delectricite-a-lariana-suite-au-report-des-travaux/
- 2024-09-28 | Coupures d'électricité, ce dimanche, à Monastir : Les zones concernées (Steg) (kapitalis.com) [electricity_outage, electricity_sector] score 0.55  https://kapitalis.com/tunisie/2024/09/28/coupures-delectricite-ce-dimanche-a-monastir-les-zones-concernees-steg/
- 2024-09-20 | STEG: Réhabilitation des réseaux électriques à Tataouine après des intempéries (gnet.tn) [electricity_sector] score 0.54  https://news.gnet.tn/steg-rehabilitation-des-reseaux-electriques-a-tataouine-apres-des-intemperies/
- 2024-06-22 | Promis juré, il n’y aura pas de coupures d’électricité cet été en Tunisie (kapitalis.com) [electricity_outage, electricity_sector] score 0.54  https://kapitalis.com/tunisie/2024/06/22/promis-jure-il-ny-aura-pas-de-coupures-delectricite-cet-ete-en-tunisie/
- 2024-07-01 | Tunisie-Séance unique : Les horaires de la Steg (kapitalis.com) [electricity_sector] score 0.52  https://kapitalis.com/tunisie/2024/07/01/tunisie-seance-unique-les-horaires-de-la-steg/
- 2024-06-14 | Tunisie : la production de pétrole brut chute de 13% (4 mois 2024) (kapitalis.com) [untagged] score 0.50  https://kapitalis.com/tunisie/2024/06/14/tunisie-la-production-de-petrole-brut-chute-de-13-4-mois-2024/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2024-09-20 | Le tarif d’acheminement de l’électricité (TURPE) augmente le 1er novembre - énergie-info (énergie-info) [law_energy] score 0.60  https://news.google.com/rss/articles/CBMifEFVX3lxTFBWTVdXXzN0WlNWLUF3YXN2eTRVTWFjcDEyZDVvbERlN1ZpeGZCTDNJekgxVEJtWGZkR0JZcE9keV9vSWs1UUZiODdmbTFnUGpDZmYyMG1IVmh1QTdWSTh0ZDlWcEYxX05FcDdKZFY1SXZudm1rZWtFaHJ4WWU?oc=5
- headline 2024-07-02 | L’autorisation de fourniture d’électricité - Le décret tant attendu est paru - Bird & Bird (Bird & Bird) [law_energy] score 0.53  https://news.google.com/rss/articles/CBMixAFBVV95cUxOTW1OcGdXS0dQX3F2THE2Z0h0RUF1V01md2R5aW9ONkk3cnJUbzBQSnNKTnhGak02MjRWemxzWGN1ZGRianU1ZXhVMGxBWWxLT1BrdGlsUDVVRFhQQ0lrZk1pQncxRGdFeENIeldVRlhvdC1kc0JHYy1aMHp6VDZOb0xsbGxvTjFQUE9TRWVPYkpIc0hVeHZUZEEyS0pRZHBPeHpOclhjRkVBU2g0WnJJYlZkd2hReVpFb29wYTJjOF9kYlU0?oc=5
- headline 2024-07-15 | Prix de l’électricité : le gouvernement renonce à appliquer l’augmentation prévue au premier août - Ouest-France (Ouest-France) [regime_politics] score 0.49  https://news.google.com/rss/articles/CBMimAJBVV95cUxOLV9FMWVKVmstNXQ5TWl3eG9HVkJhU0o0YnNXTkpjdWE1b09FbURyRm9IdGQwd2VDbmw4b3ZzbjRRV0hNUm93aHhBRFJXbG1OdXpVRjRvN2hIcWlTWmhjbVBwTHR1aWRyZEpaUm1Oc3EtTFlZY1BoQTJzTmx5aElTYUFkN1NITkFva2w1UWpKSlZoaWZlelVscVQ0T1gwdXUyTVZDWGphOUJqRUp5RmZITDB3UFM1U0JhSmxpcUFzR2lSMXpTT0NnZnAyZlNhZ1F1Uk9QdDZyQ183Mkl6dnVFclNsZEllZnNyeVQyMWQ3RVpTT2c4YzU2VFFfSWtEREtIckxfVFhCaGVWQXBNV3NJeHBIbm5TN2wy?oc=5
- headline 2024-07-11 | Projet Elmed: Le gouvernement autorise la construction d'une ligne électrique haute tension Tunisie-Italie (gnet.tn) [regime_politics] score 0.47  https://news.gnet.tn/projet-elmed-le-gouvernement-autorise-la-construction-dune-ligne-electrique-haute-tension-tunisie-italie/
- headline 2024-06-27 | PPA - Vente directe d’électricité par les producteurs : publication du décret du 27 juin 2024 relatif à l'autorisation de fourniture d'électricité - Cabinet Gossement AVOCATS (Cabinet Gossement AVOCATS) [law_energy] score 0.44  https://news.google.com/rss/articles/CBMiigJBVV95cUxNdjFjVkctc3NhOGJTNDlXRHk4OTJzTW9BR0dVNXk3cF9NcXF5TGkzQVhmc3liSjdVZnd1NVFpMkNKZ2FReU1HS3J6QWdBMHJLNTV6d2tDNFk1eE1wQWdVTWJjd2JxbVJ4T2liOEZZTHVreU1TOGs1Vkt1aW1aaFlQb0pzNmpzUm5iMU5sem1aMkQtaXBtdVUxTXMxS3h1MXdZWnRJUTZUVGd0b3JIM1hKOFpqejBHdHdfMVJFT0pRSFZEVDg1ejExaUJmQXlpTUhtNGNNckV3a1lWTXBRc0VyYVJNRkpEZGtxc3VUU09mb1hoNTlhbmQyeS0xWjBZM0stbEh6aXZ1eHhDUQ?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2024-07-11 | media_cloud | Tunisie : la production totale d’électricité baisse de 0,5% en mai 2024 | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/07/11/tunisie-la-production-totale-delectricite-baisse-de-05-en-mai-2024/
- 2024-06-25 | media_cloud | STEG : Préparation à d'éventuelles coupures de courant en été en raison de la forte demande | Publisher: gnet.tn | https://news.gnet.tn/steg-preparation-a-deventuelles-coupures-de-courant-en-ete-en-raison-de-la-forte-demande/
- 2024-06-07 | media_cloud | Inflation climatique en Tunisie | Publisher: lapresse.tn | https://lapresse.tn/2024/06/07/inflation-climatique-en-tunisie-defis-et-opportunites-pour-lavenir/
- 2024-06-12 | media_cloud | ANME et STEG, la main dans la main pour une consommation d'énergie maîtrisée | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2024/06/12/anme-et-steg-la-main-dans-la-main-pour-une-consommation-denergie-maitrisee/
- 2024-07-06 | media_cloud | Steg : Pas de coupures d'électricité à l'Ariana suite au report des travaux | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/07/06/steg-pas-de-coupures-delectricite-a-lariana-suite-au-report-des-travaux/
- 2024-09-28 | media_cloud | Coupures d'électricité, ce dimanche, à Monastir : Les zones concernées (Steg) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/09/28/coupures-delectricite-ce-dimanche-a-monastir-les-zones-concernees-steg/
- 2024-09-20 | media_cloud | STEG: Réhabilitation des réseaux électriques à Tataouine après des intempéries | Publisher: gnet.tn | https://news.gnet.tn/steg-rehabilitation-des-reseaux-electriques-a-tataouine-apres-des-intemperies/
- 2024-06-22 | media_cloud | Promis juré, il n’y aura pas de coupures d’électricité cet été en Tunisie | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/06/22/promis-jure-il-ny-aura-pas-de-coupures-delectricite-cet-ete-en-tunisie/
- 2024-07-01 | media_cloud | Tunisie-Séance unique : Les horaires de la Steg | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/07/01/tunisie-seance-unique-les-horaires-de-la-steg/
- 2024-06-14 | media_cloud | Tunisie : la production de pétrole brut chute de 13% (4 mois 2024) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/06/14/tunisie-la-production-de-petrole-brut-chute-de-13-4-mois-2024/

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

- 2025-04-20 | la production d’électricité en Tunisie augmente de 2 % à fin février 2025 (lapresse.tn) [electricity_sector] score 0.61  https://lapresse.tn/2025/04/20/energie-la-production-delectricite-en-tunisie-augmente-de-2-a-fin-fevrier-2025/
- 2025-06-14 | Coupures d’électricité le 15 juin : Les zones concernées (Steg) (kapitalis.com) [electricity_outage, electricity_sector] score 0.51  https://kapitalis.com/tunisie/2025/06/14/coupures-delectricite-le-15-juin-les-zones-concernees-steg/
- 2025-05-23 | Tunisie │ Décès de Mokhtar Dakhlia, premier DG de la Steg (kapitalis.com) [electricity_sector] score 0.51  https://kapitalis.com/tunisie/2025/05/23/tunisie-%E2%94%82-deces-de-mokhtar-dakhlia-premier-dg-de-la-steg/
- 2025-05-17 | Coupure d’électricité prévue à Sousse et Gabès (lapresse.tn) [electricity_outage, electricity_sector] score 0.49  https://lapresse.tn/2025/05/17/tunisie-coupure-delectricite-prevue-a-sousse-et-gabes/
- 2025-05-31 | Déficit énergétique: 10,8 milliards de dinars en 2024 en Tunisie (lapresse.tn) [law_money] score 0.48  https://lapresse.tn/2025/05/31/deficit-energetique-108-milliards-de-dinars-en-2024-en-tunisie/
- 2025-04-30 | La STEG prévient d’interruptions de courant dans cette ville (realites.com.tn) [electricity_sector] score 0.48  https://realites.com.tn/fr/la-steg-previent-dinterruptions-de-courant-dans-cette-ville/
- 2025-04-28 | RTE confirme que la coupure d'électricité massive a touché (temporairement) la France - BFM (BFM) [electricity_outage, electricity_sector] score 0.48  https://news.google.com/rss/articles/CBMi6wFBVV95cUxPTTFEQXJXLXIyYUhNQ1hkVk5hNWlLMldtUTNOc1NtbWdvcnNiSEo4bUFRZ1lyLVBCU1FkQkVjdzQ2eGM0ajNEdS1abFRrT18xdFQ1UnlkLXM0T2MtWXJIbEYzYnVSbVJwWWw5WUhoNWhVeXRvaEJTVGlVOTZwREYtOUhLRERZeGNkU3JzXzRFZmVaaFFYNlVWc3dNbTNHY0h2NkRNQ0llblUtc0NqNElsVlpaeU1EemhXaGpKeFBpVlJ4eHJYWDF0NFJZd19HTmhYdTdOVElNYkhHR3lKZGlkX052d3gxT2lsajY4?oc=5
- 2025-06-14 | Coupure d’électricité dans plusieurs zones de Sousse, Monastir et Jemmal (lapresse.tn) [electricity_outage, electricity_sector] score 0.47  https://lapresse.tn/2025/06/14/demain-coupure-delectricite-dans-plusieurs-zones-de-sousse-monastir-et-jemmal/
- 2025-04-29 | Ce jour où une coupure d’électricité géante a plongé la France dans le noir et semé la pagaille - Ouest-France (Ouest-France) [electricity_outage, electricity_sector] score 0.46  https://news.google.com/rss/articles/CBMilAJBVV95cUxNcTlsZ0Y0THZBUlpzQ1oyZE1mLW13RlJ3c0ZRQWtQQnlyOFotUmVFMi1aMWJMLVlJOG5JNV9BZEtCQkcxcG1aS2ZBMDBSOFVLSWs0bDlEOHZjWllVNFRaYVNjQ1h1VzZGbnF5V3l2V0tfaTkyN0NJWHRkdUNybnZaMWV5YmJlRXJSYW1lOTZGemJwZ1NJWVQ0bnBwRWszaVE1blVwcE5VVG5qSXJ2RXRlMUVSOXdLMktfdTZKNkllUkxIOW1BRnducGRJQk0wdUpkRWxNSHpxQ2FGbzdMdHg1bDdHVTJXLVhuQ1V3VHRfdmpwbkw2WmY0OEllR2laMlJNcTJxV1BVM3lob1JfazJYd2UwNFA?oc=5
- 2025-04-30 | Quelles sont les hypothèses pour expliquer la coupure d’électricité géante en Espagne et au Portugal - Touteleurope.eu (Touteleurope.eu) [electricity_outage, electricity_sector] score 0.46  https://news.google.com/rss/articles/CBMi4gFBVV95cUxObHVwX0ctN1F3RUkxUmlUc05zUGM1WVdsaEVLZElhZ0VRR1k2MFBSNTBMTnNvWW05ZWxmNDJfMmo0ZjBYWDBDZ0QyeG5zUFJJc0dJck41Tl9STEpvUkRYandDeUxPM3pVU0gza0J2Ny1ya0ViZW5scUdfbDc0a0JfYXF2TF9WQ0pnU2VJUXNsZnZMWXlvYldsZmxnZ3NCNjc4M3g0aTJLOVFoYUl6anBNWWl1aThMT1I3eFBuM2hWTG13Qm9pUFdrVEs5SDNoaFNzOHhsMmh1b3ZjWUJVNzUteUJB?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2025-04-22 | FMI: Perspectives économiques contrastées pour la Tunisie et ses voisins en 2025 (realites.com.tn) [law_money] score 0.47  https://realites.com.tn/fr/fmi-perspectives-economiques-contrastees-pour-la-tunisie-et-ses-voisins-en-2025/
- headline 2025-05-31 | Déficit énergétique: 10,8 milliards de dinars en 2024 en Tunisie (lapresse.tn) [law_money] score 0.45  https://lapresse.tn/2025/05/31/deficit-energetique-108-milliards-de-dinars-en-2024-en-tunisie/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2025-04-20 | media_cloud | la production d’électricité en Tunisie augmente de 2 % à fin février 2025 | Publisher: lapresse.tn | https://lapresse.tn/2025/04/20/energie-la-production-delectricite-en-tunisie-augmente-de-2-a-fin-fevrier-2025/
- 2025-06-14 | media_cloud | Coupures d’électricité le 15 juin : Les zones concernées (Steg) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2025/06/14/coupures-delectricite-le-15-juin-les-zones-concernees-steg/
- 2025-05-23 | media_cloud | Tunisie │ Décès de Mokhtar Dakhlia, premier DG de la Steg | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2025/05/23/tunisie-%E2%94%82-deces-de-mokhtar-dakhlia-premier-dg-de-la-steg/
- 2025-05-17 | media_cloud | Coupure d’électricité prévue à Sousse et Gabès | Publisher: lapresse.tn | https://lapresse.tn/2025/05/17/tunisie-coupure-delectricite-prevue-a-sousse-et-gabes/
- 2025-05-31 | media_cloud | Déficit énergétique: 10,8 milliards de dinars en 2024 en Tunisie | Publisher: lapresse.tn | https://lapresse.tn/2025/05/31/deficit-energetique-108-milliards-de-dinars-en-2024-en-tunisie/
- 2025-04-30 | media_cloud | La STEG prévient d’interruptions de courant dans cette ville | Publisher: realites.com.tn | https://realites.com.tn/fr/la-steg-previent-dinterruptions-de-courant-dans-cette-ville/
- 2025-04-28 | google_news_rss | RTE confirme que la coupure d'électricité massive a touché (temporairement) la France - BFM | Publisher: BFM | https://news.google.com/rss/articles/CBMi6wFBVV95cUxPTTFEQXJXLXIyYUhNQ1hkVk5hNWlLMldtUTNOc1NtbWdvcnNiSEo4bUFRZ1lyLVBCU1FkQkVjdzQ2eGM0ajNEdS1abFRrT18xdFQ1UnlkLXM0T2MtWXJIbEYzYnVSbVJwWWw5WUhoNWhVeXRvaEJTVGlVOTZwREYtOUhLRERZeGNkU3JzXzRFZmVaaFFYNlVWc3dNbTNHY0h2NkRNQ0llblUtc0NqNElsVlpaeU1EemhXaGpKeFBpVlJ4eHJYWDF0NFJZd19HTmhYdTdOVElNYkhHR3lKZGlkX052d3gxT2lsajY4?oc=5
- 2025-06-14 | media_cloud | Coupure d’électricité dans plusieurs zones de Sousse, Monastir et Jemmal | Publisher: lapresse.tn | https://lapresse.tn/2025/06/14/demain-coupure-delectricite-dans-plusieurs-zones-de-sousse-monastir-et-jemmal/
- 2025-04-29 | google_news_rss | Ce jour où une coupure d’électricité géante a plongé la France dans le noir et semé la pagaille - Ouest-France | Publisher: Ouest-France | https://news.google.com/rss/articles/CBMilAJBVV95cUxNcTlsZ0Y0THZBUlpzQ1oyZE1mLW13RlJ3c0ZRQWtQQnlyOFotUmVFMi1aMWJMLVlJOG5JNV9BZEtCQkcxcG1aS2ZBMDBSOFVLSWs0bDlEOHZjWllVNFRaYVNjQ1h1VzZGbnF5V3l2V0tfaTkyN0NJWHRkdUNybnZaMWV5YmJlRXJSYW1lOTZGemJwZ1NJWVQ0bnBwRWszaVE1blVwcE5VVG5qSXJ2RXRlMUVSOXdLMktfdTZKNkllUkxIOW1BRnducGRJQk0wdUpkRWxNSHpxQ2FGbzdMdHg1bDdHVTJXLVhuQ1V3VHRfdmpwbkw2WmY0OEllR2laMlJNcTJxV1BVM3lob1JfazJYd2UwNFA?oc=5
- 2025-04-30 | google_news_rss | Quelles sont les hypothèses pour expliquer la coupure d’électricité géante en Espagne et au Portugal - Touteleurope.eu | Publisher: Touteleurope.eu | https://news.google.com/rss/articles/CBMi4gFBVV95cUxObHVwX0ctN1F3RUkxUmlUc05zUGM1WVdsaEVLZElhZ0VRR1k2MFBSNTBMTnNvWW05ZWxmNDJfMmo0ZjBYWDBDZ0QyeG5zUFJJc0dJck41Tl9STEpvUkRYandDeUxPM3pVU0gza0J2Ny1ya0ViZW5scUdfbDc0a0JfYXF2TF9WQ0pnU2VJUXNsZnZMWXlvYldsZmxnZ3NCNjc4M3g0aTJLOVFoYUl6anBNWWl1aThMT1I3eFBuM2hWTG13Qm9pUFdrVEs5SDNoaFNzOHhsMmh1b3ZjWUJVNzUteUJB?oc=5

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

- 2013-02-08 | Tunisie: consommation touchée, mais un secteur encore en expansion - LSA conso (LSA conso) [untagged] score 0.53  https://news.google.com/rss/articles/CBMingFBVV95cUxPZWNKaWlrUTJHSlZ3STZHRGlvUGVjODhxbzhSVm9YRWt0RWVYV3h3TFJYanRrM3JhbTUzMUJ5OUpjN0lyTkxwWTBaNndqWHZ2ekg4N2tzUVM5em42dUxTSlByc1JNdms5dkxYcUFWdU42RzFtdl94aF9qYWNPQkN0TkU5SGxMaEExQnd0QjhpcVIxOUYyZVNXYTFZQTJ3Zw?oc=5
- 2013-01-15 | Grosse coupure d'électricité ce matin sur le littoral - franceguyane.fr (franceguyane.fr) [electricity_outage, electricity_sector] score 0.47  https://news.google.com/rss/articles/CBMiwAFBVV95cUxOWVBWOG41ZmFXVVFmMTR1R1NUN05BMVNUSDYyMEdrdlZyQXRsajkzaGlJUXNrVkxWUHRiZTdsZGdJeUU2Z1NJUThDZWM0UzVuY1dpTXJtWEstTEx6UGd3dG5aMkZLM1ctcnpZRUN4MVhDSEJyNFFFVU1WWDRGN3V0TnMzeERjZkhzbWYxcjY2S1U1S0VtT2dNSEdlN3JKYXgzTHJ1dTNxZ0k4dng5bXRLYW9jc2NoR0k5SFljSkthaGI?oc=5
- 2013-01-03 | EDF: "Le pic a été de 125.000 foyers privés d’électricité" - Zinfos974 (Zinfos974) [electricity_sector] score 0.47  https://news.google.com/rss/articles/CBMihwFBVV95cUxOVTBnbGUtQlh1ZUE0dHB2VDR2NThTT3ZTWlJLQTJtQWhHUmVvWmxjZmc0NTRzUERTRFU2MW11Rm95ZWFnMWpyeHpad0RTaHJ6WGxaT2RCVVQwX0N3WW55bHh6SlpFZk5TVzFnblBFV1p2a3RDeE9YYm5vbkVUY1ZSQjNVUWFWM2s?oc=5
- 2013-01-22 | Energie. La consommation d'électricité en France a augmenté en 2012 - L'Alsace (L'Alsace) [electricity_sector] score 0.45  https://news.google.com/rss/articles/CBMipAFBVV95cUxQejRYcmRiQVZoek5vV0pidy1YNEdxNmNvOFhMY1JYeVVHYWRBUXBzMGFzbDVtZDI4VXgzc3RNUThKbzZZcU4wUUxvTEg3b1gzS3Y4X3oyUnFrbEhzX0djRFk1STA4NVg3UVI5MndtemdGaFZ4Nk03eTZlekZPdF9HM1dOclk5SXdpOEJiVHhZZnJGNDJiWkJoNjN6ZGFGRGVXSmhFNQ?oc=5
- 2013-02-05 | Tunisie: Une enveloppe d'un million de dinars - Webmanagercenter (Webmanagercenter) [law_money] score 0.44  https://news.google.com/rss/articles/CBMi9AFBVV95cUxOdUktTmo2a2lLTXJ5V2lQOUJpZV9aenI1ajN4R2dFX19TcjJqUXhsRnB3cnZRamJFb3A3RmZ4UF9aOWM3UFROZERlOTFicHZGYUE0TzROT1pCOFRGUVZYV3p5bUxWLWJwNDRzZ2hZQmh3NnpWV1hZYnFJXzFrTGZFUkhuRmdrS082QmFxWGxBb0VFR3NfYkhKLUp1MXd0Ym1FTDM3aFBoWlh2dkFzRDlpOWlUdHY5S3BvVXNhLXpHel9QZ3NXM2Y3NHJkT0hLcGFzcWNaQXBLMFdDbEhrNzNXNjNaRkJOXzRYSC1oNUppRUNyTXhw?oc=5
- 2013-01-14 | Panne géante d'électricité : la situation reste précaire - Le Parisien (Le Parisien) [electricity_outage, electricity_sector] score 0.43  https://news.google.com/rss/articles/CBMimAFBVV95cUxNYzlfNjBhVUU0YkN0MU9MRUE4b05SOUFKRS14b3N1Zk55dU51a0JRR3RCSFpmS0I3VW9sMDNEb0hrSUZWUHBYbGFOd29ncmIwVXoyUjVXdy1UZ0VqSFdEYmVWbUJoMmtUVXpiUTdnUGFHVHdrT1R0b2ZOMF84TTFfbFhZdGo2QlNjemZtY09ESFlkQWdLZmxVcw?oc=5
- 2013-02-26 | Pour alléger ses factures d'eau et d'électricité - martinique.franceantilles.fr (martinique.franceantilles.fr) [electricity_sector] score 0.42  https://news.google.com/rss/articles/CBMiugFBVV95cUxOaGJVTF9hcmFoUGIybFpVQkZsVk91WTNlYUdmZmx6VEcwWmRKUzdvYVZObW1KRDVYdVh6aEFDZXMwVUY5WE5lSDVQZGh1MFkxeThhc0NkMVkwXzhpTmVJQ0JreFpoU1Q2eHZ5R3o1MW1OZmlKLWpZUUJBQjVPeUdfZUhHQ3lMWUZMc0VkNXhUcU9IX2FZRDFnZlBWV1JfQ3F0cmdNaVlGVFJHalFDRXBkQklNd3dLM0xzV0E?oc=5
- 2013-01-10 | REGARDEZ - Philippe Labro : "La France manque d'électricité" - Le Point (Le Point) [electricity_sector] score 0.42  https://news.google.com/rss/articles/CBMirgFBVV95cUxOQkE1S0hmWl9VZzZKQWVoVmRHaHRNb3RSaVNrZUl6Sm9JWkt2TE1oZDB4Zm82Vy1nWDJySXloVDVLU241OHdwNXJvdVZoekpNbU9ocUlCLVB4S1FqUU5jV0taejVGLVU3OENHd0FTckNsOTlVRTBxeUVTTjZ1MG5kOTlzcnN4Ym9hTkVYTzRGaE9haVYyUDV1dllHTU5lMGVETF80MHF5QkNtbDBwbFE?oc=5
- 2013-03-22 | Guinée: émeutes à Conakry contre les coupures d'électricité - RFI (RFI) [electricity_outage, electricity_sector, unrest_strike] score 0.41  https://news.google.com/rss/articles/CBMikwFBVV95cUxOTy0wZFFDOUw2RWF6c0lraHdJMDdLMG9YUU5palV5cXVqdktWNmhtZVdxMXpKMlZIS1IxNno0QlQ4bVpYWTUzSWMzM25TaWt2TVlOVzYxR2xlUGNUNVQ4Y2N2X2V4N2xRZUt3bEx2WHYtNlZobEljUk1UT0xmSmEyajRPVElQNk1UaERnb09DcnAtYVk?oc=5
- 2013-02-22 | Pour réduire la facture d'électricité - martinique.franceantilles.fr (martinique.franceantilles.fr) [electricity_sector] score 0.41  https://news.google.com/rss/articles/CBMiqAFBVV95cUxOV2FidF9peHZic2ttYUtVTDljLVE4VG80OC1qRERRX1IzV3VtRUs0RC1zbzBmNGdtOUdBNHBFVnBVZjJSRnZ0VFZHQmdpeGl1U3FWQ0J1OHpjcVcwMC00MlE4bnhpNFFtQ3loLW5iUTNOQWJuRnFhaHZkRmZfQ05JNVhDNUVyYlEyeVBjdzFhSWZTWk9pRDRSUkx2eFMzRE15aDVvWE5jMGs?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2013-01-03 | Allocataires de l'AAH : droit au tarif social de l'énergie ! - Handicap.fr (Handicap.fr) [law_energy] score 0.51  https://news.google.com/rss/articles/CBMickFVX3lxTE5qeUw2dlhFOERJMDd3Vlp2S1VXdHRTVms1Ukp5eXNJUG53OGNmUVl0ZzhEUmFvOGY1Z3JOT29SM0g4cThQc0NsTUtYNkY5c1pEMGVXXzRYRVVlTVBxTWQzQlZtc1NzbUxKdm55ZGZLQ1UzZw?oc=5
- headline 2013-02-08 | Grève en Tunisie, incertitudes sur un gouvernement apolitique - Mali Actu (Mali Actu) [regime_politics] score 0.48  https://news.google.com/rss/articles/CBMiigFBVV95cUxPTGoyV0hOTmdPSkh5N2xDYmZqOWpuQVhyQTF3REN4dXYyRlYwMWZDREtUTG9UWnhQdVVkVlpDR0dueUlyZFFPMEV0UlNsZ3dQM0N5akxVZEJwQXZnVTF6clVGcG1jTmdQd0x4eVRqNWEwNlJOX0RRMTEyS1R1NmdZM3dtMlYxaHhqU1HSAZIBQVVfeXFMUDZpbzhNWjI4ejc3c05hZlItZ2VIb2tvQm90U3lWTmtEWl9Ya2dxeXhUTTRBUTRreV84cWN2cmhYa3RrRXNLZk1kZXRqTU1USlBvM3I5Q0t4eVdUd1NfaG84am5JOXVmQ0pqR2NreWhxaDRCTFh0bVRkQUcwRjdpbUQtNTdXUGFPS0piVnZYeS1RNWc?oc=5
- headline 2013-02-15 | Tunisie: ultimes consultations sur un gouvernement apolitique - Mali Actu (Mali Actu) [regime_politics] score 0.47  https://news.google.com/rss/articles/CBMiigFBVV95cUxNc3lkVzF3NkFiZHNLenlVazdDUmlOTndLaWRISFd2ckRUeW5CM1FYeXMwcFl4dV92Y3Z3MGxKRDJvNnZORkFLZmx0QVozUzY4dklyQnN3dUw3Q1c1SmNvOEJVYWctSmQtT0UxQ2JmcDhZcmlpZ0FZSmYwMm1wY1ZpZVBkRWRIbGJNbWfSAZIBQVVfeXFMTVhWTW9jSzJnMEdySFNEQWxIQ3lFNWRMazdsNGpZNDZyRkRqemttaGQzZU55c0NIbG01RlJqTThSSk5BYm56by0zUkdJeTM2b0RGd0NOXzJGVlFmckJpcmJ2eXI0V0o2ZkM1UVMwLUZ4TzFRbm1DY050UWRtQnE4cnFmZ05XX3AySzZ6Tnd0bFhvTXc?oc=5
- headline 2013-02-07 | Tunisie: vers un nouveau gouvernement après l’assassinat d’un opposant - Mali Actu (Mali Actu) [regime_politics] score 0.44  https://news.google.com/rss/articles/CBMikwFBVV95cUxPWDZZM0lIQWprOEw3WTRTcE5PQ3dCNGszMTYwdW1DandlY0RCMGVma3d6dWR6cHQ5cnNGVlcwMHBtVVAtalFWOGpmbkNlOVNObGFCR0JlZDlzRFVIX1NjblNYXzZZb3drOUNoUDZHQ2dqZ2RXQlRrMlA3eHY5SkJXNndZU0gzQnRxaDJIanhQS2hYaEHSAZsBQVVfeXFMT05ES3hTa3hkZGc4OVVyOEMySUFCMG5oQ09IXzVDLUx5NnFMWG1UVzBMaDNKWWFBbWpYclRjTXdvS29XSTRpQ051cHJHYmtaQzBkZ3RreERPS1MyaXBoLXRpeW5LNXpSLVNQczhDR3N1NFlBUkFtbUNNN29VNWRYNUtzeGpEc0xJblZpbXUzNE1qc3RHQl9CQzZSbTA?oc=5
- headline 2013-02-06 | Tunisie : le Premier ministre annonce la dissolution du gouvernement - [Videos] - Cridem (Cridem) [regime_politics] score 0.43  https://news.google.com/rss/articles/CBMiV0FVX3lxTE16THM1Uk93NnAybGVSaVNldnVES2JWLUtQUXBycmVIR3VxUkYxMFJ3WkxLOUJYVkxJeVYwMjNKc0pKazk5Y2E1Q3Q1dkNkdUxEVG5aLUVuNA?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2013-02-08 | google_news_rss | Tunisie: consommation touchée, mais un secteur encore en expansion - LSA conso | Publisher: LSA conso | https://news.google.com/rss/articles/CBMingFBVV95cUxPZWNKaWlrUTJHSlZ3STZHRGlvUGVjODhxbzhSVm9YRWt0RWVYV3h3TFJYanRrM3JhbTUzMUJ5OUpjN0lyTkxwWTBaNndqWHZ2ekg4N2tzUVM5em42dUxTSlByc1JNdms5dkxYcUFWdU42RzFtdl94aF9qYWNPQkN0TkU5SGxMaEExQnd0QjhpcVIxOUYyZVNXYTFZQTJ3Zw?oc=5
- 2013-01-15 | google_news_rss | Grosse coupure d'électricité ce matin sur le littoral - franceguyane.fr | Publisher: franceguyane.fr | https://news.google.com/rss/articles/CBMiwAFBVV95cUxOWVBWOG41ZmFXVVFmMTR1R1NUN05BMVNUSDYyMEdrdlZyQXRsajkzaGlJUXNrVkxWUHRiZTdsZGdJeUU2Z1NJUThDZWM0UzVuY1dpTXJtWEstTEx6UGd3dG5aMkZLM1ctcnpZRUN4MVhDSEJyNFFFVU1WWDRGN3V0TnMzeERjZkhzbWYxcjY2S1U1S0VtT2dNSEdlN3JKYXgzTHJ1dTNxZ0k4dng5bXRLYW9jc2NoR0k5SFljSkthaGI?oc=5
- 2013-01-03 | google_news_rss | EDF: "Le pic a été de 125.000 foyers privés d’électricité" - Zinfos974 | Publisher: Zinfos974 | https://news.google.com/rss/articles/CBMihwFBVV95cUxOVTBnbGUtQlh1ZUE0dHB2VDR2NThTT3ZTWlJLQTJtQWhHUmVvWmxjZmc0NTRzUERTRFU2MW11Rm95ZWFnMWpyeHpad0RTaHJ6WGxaT2RCVVQwX0N3WW55bHh6SlpFZk5TVzFnblBFV1p2a3RDeE9YYm5vbkVUY1ZSQjNVUWFWM2s?oc=5
- 2013-01-22 | google_news_rss | Energie. La consommation d'électricité en France a augmenté en 2012 - L'Alsace | Publisher: L'Alsace | https://news.google.com/rss/articles/CBMipAFBVV95cUxQejRYcmRiQVZoek5vV0pidy1YNEdxNmNvOFhMY1JYeVVHYWRBUXBzMGFzbDVtZDI4VXgzc3RNUThKbzZZcU4wUUxvTEg3b1gzS3Y4X3oyUnFrbEhzX0djRFk1STA4NVg3UVI5MndtemdGaFZ4Nk03eTZlekZPdF9HM1dOclk5SXdpOEJiVHhZZnJGNDJiWkJoNjN6ZGFGRGVXSmhFNQ?oc=5
- 2013-02-05 | google_news_rss | Tunisie: Une enveloppe d'un million de dinars - Webmanagercenter | Publisher: Webmanagercenter | https://news.google.com/rss/articles/CBMi9AFBVV95cUxOdUktTmo2a2lLTXJ5V2lQOUJpZV9aenI1ajN4R2dFX19TcjJqUXhsRnB3cnZRamJFb3A3RmZ4UF9aOWM3UFROZERlOTFicHZGYUE0TzROT1pCOFRGUVZYV3p5bUxWLWJwNDRzZ2hZQmh3NnpWV1hZYnFJXzFrTGZFUkhuRmdrS082QmFxWGxBb0VFR3NfYkhKLUp1MXd0Ym1FTDM3aFBoWlh2dkFzRDlpOWlUdHY5S3BvVXNhLXpHel9QZ3NXM2Y3NHJkT0hLcGFzcWNaQXBLMFdDbEhrNzNXNjNaRkJOXzRYSC1oNUppRUNyTXhw?oc=5
- 2013-01-14 | google_news_rss | Panne géante d'électricité : la situation reste précaire - Le Parisien | Publisher: Le Parisien | https://news.google.com/rss/articles/CBMimAFBVV95cUxNYzlfNjBhVUU0YkN0MU9MRUE4b05SOUFKRS14b3N1Zk55dU51a0JRR3RCSFpmS0I3VW9sMDNEb0hrSUZWUHBYbGFOd29ncmIwVXoyUjVXdy1UZ0VqSFdEYmVWbUJoMmtUVXpiUTdnUGFHVHdrT1R0b2ZOMF84TTFfbFhZdGo2QlNjemZtY09ESFlkQWdLZmxVcw?oc=5
- 2013-02-26 | google_news_rss | Pour alléger ses factures d'eau et d'électricité - martinique.franceantilles.fr | Publisher: martinique.franceantilles.fr | https://news.google.com/rss/articles/CBMiugFBVV95cUxOaGJVTF9hcmFoUGIybFpVQkZsVk91WTNlYUdmZmx6VEcwWmRKUzdvYVZObW1KRDVYdVh6aEFDZXMwVUY5WE5lSDVQZGh1MFkxeThhc0NkMVkwXzhpTmVJQ0JreFpoU1Q2eHZ5R3o1MW1OZmlKLWpZUUJBQjVPeUdfZUhHQ3lMWUZMc0VkNXhUcU9IX2FZRDFnZlBWV1JfQ3F0cmdNaVlGVFJHalFDRXBkQklNd3dLM0xzV0E?oc=5
- 2013-01-10 | google_news_rss | REGARDEZ - Philippe Labro : "La France manque d'électricité" - Le Point | Publisher: Le Point | https://news.google.com/rss/articles/CBMirgFBVV95cUxOQkE1S0hmWl9VZzZKQWVoVmRHaHRNb3RSaVNrZUl6Sm9JWkt2TE1oZDB4Zm82Vy1nWDJySXloVDVLU241OHdwNXJvdVZoekpNbU9ocUlCLVB4S1FqUU5jV0taejVGLVU3OENHd0FTckNsOTlVRTBxeUVTTjZ1MG5kOTlzcnN4Ym9hTkVYTzRGaE9haVYyUDV1dllHTU5lMGVETF80MHF5QkNtbDBwbFE?oc=5
- 2013-03-22 | google_news_rss | Guinée: émeutes à Conakry contre les coupures d'électricité - RFI | Publisher: RFI | https://news.google.com/rss/articles/CBMikwFBVV95cUxOTy0wZFFDOUw2RWF6c0lraHdJMDdLMG9YUU5palV5cXVqdktWNmhtZVdxMXpKMlZIS1IxNno0QlQ4bVpYWTUzSWMzM25TaWt2TVlOVzYxR2xlUGNUNVQ4Y2N2X2V4N2xRZUt3bEx2WHYtNlZobEljUk1UT0xmSmEyajRPVElQNk1UaERnb09DcnAtYVk?oc=5
- 2013-02-22 | google_news_rss | Pour réduire la facture d'électricité - martinique.franceantilles.fr | Publisher: martinique.franceantilles.fr | https://news.google.com/rss/articles/CBMiqAFBVV95cUxOV2FidF9peHZic2ttYUtVTDljLVE4VG80OC1qRERRX1IzV3VtRUs0RC1zbzBmNGdtOUdBNHBFVnBVZjJSRnZ0VFZHQmdpeGl1U3FWQ0J1OHpjcVcwMC00MlE4bnhpNFFtQ3loLW5iUTNOQWJuRnFhaHZkRmZfQ05JNVhDNUVyYlEyeVBjdzFhSWZTWk9pRDRSUkx2eFMzRE15aDVvWE5jMGs?oc=5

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

- 2013-11-13 | Des ajustements prévus au niveau des factures de consommation de la STEG (leconomistemaghrebin.com) [electricity_sector] score 0.56  http://www.leconomistemaghrebin.com/2013/11/13/des-ajustements-prevus-au-niveau-des-factures-de-consommation-de-la-steg/
- 2014-02-25 | Grosse coupure d'électricité - franceguyane.fr (franceguyane.fr) [electricity_outage, electricity_sector] score 0.51  https://news.google.com/rss/articles/CBMinwFBVV95cUxQR25VRFpVRG1aN2szeUl2SEl1UmhGTjl5bFlIUldCdW53dWo1X1pndlJWdzhscDR3dG5jR3d0aEJHdy1SZHdMbU83MGNSMFB5VnJWWjlraVQwekY2VVh3YWYyd3UyRDNiWmFZZENDb2NQZ3Bib3BpS1BHOTlodk9vN1JBOG12NkxoQVFXbUxLdV9Fd0VYSkVSSEt4SzdNNWM?oc=5
- 2014-03-08 | Tunis - Des cadres de la STEG dénoncent le projet de loi des énergies renouvelables (leconomistemaghrebin.com) [electricity_sector, law_energy] score 0.48  http://www.leconomistemaghrebin.com/2014/03/08/tunis-cadres-steg-denoncent-loi-energies/
- 2013-11-04 | Rachid Dali nommé PDG de la Société Tunisienne de l’Electricité et du Gaz(STEG) (leconomistemaghrebin.com) [electricity_sector, fuel_gas_supply] score 0.44  http://www.leconomistemaghrebin.com/2013/11/04/rachid-dali-nomme-pdg-de-la-societe-tunisienne-de-lelectricite-et-du-gazsteg/
- 2013-11-15 | Tunisie : Journée d'information sur les biens et avoirs confisqués par l'Etat (leconomistemaghrebin.com) [untagged] score 0.44  http://www.leconomistemaghrebin.com/2013/11/15/journee-dinformation-sur-les-biens-et-avoirs-confisques-par-letat/
- 2014-01-09 | ‘Surge of nostalgia’ for Ben Ali in Tunisia - France 24 (France 24) [untagged] score 0.42  https://news.google.com/rss/articles/CBMiiAFBVV95cUxPc3lKemtPODlXN1dEZVk5UkRKR2hVdEQydlUxX1VTcGJyeDAyQzY3RVBuUl9fcGJhVTRoZzU2bEcxWW1DRWdCc1pWNGpUT19fakhQdkhXV2JtSUNrcS1rLWlzWVRjTm5PV0Q2bnlBbDVNYUlRVjRBTGlxMnFnNFVMZEpING1LaUtz?oc=5
- 2014-03-22 | Coupures d'électricité. Une pétition lancée - Le Télégramme (Le Télégramme) [electricity_outage, electricity_sector] score 0.41  https://news.google.com/rss/articles/CBMiuAFBVV95cUxOall1VWFWUUV6dFd5OUlhNU1ibkhUR3pwdXlISk96MXExV2d3QkY2REtNdWwxMVhhd0VOVGlXRXdYUTdkeXY3clhkLXZIYjZwOER0dVpBWTFHOVdubkFaQnFtMGJWMkZ3UEZKckxrY3BfemZBUU9vb2FkWjI3UGVIR2NLM1R1ejV6ZXlaSEswTC1NOW16eXB5TTJ4cVNhWkhKZzRiNDRZOXdUTmk0Q0FhdVBUQUFEOUJt?oc=5
- 2014-01-29 | Panne d'électricité. « Pas de panique » - Le Télégramme (Le Télégramme) [electricity_outage, electricity_sector] score 0.41  https://news.google.com/rss/articles/CBMirAFBVV95cUxQV0tmTldUYTdOWHEyUnJLRUtPSkhkWkY5ZVByNmh1Z1R6RHpvTUxMeWVRZF9iM3ZUN29UR0hQS0NVeFBaQ0F4WVAwWDRkZjdhb0xHQ2dMTkYzM3ViYmR1WlFBOVZsc1pXRkJvX01wekxSc0JMWUFRelRQbmliN1pNbzNtVGtPd2t0WEhILVRfaDRrUjRJVGItdVBRV2NCNHZiaTRfR3NrX2s1Mmhl?oc=5
- 2013-11-14 | France/Tunisie : subvention de 1,3 million de DT pour les régions déshéritées (leconomistemaghrebin.com) [prices_economy, law_money] score 0.41  http://www.leconomistemaghrebin.com/2013/11/14/francetunisie-subvention-de-13-million-de-dt-pour-les-regions-desheritees/
- 2014-03-10 | Tunisie - Hydrocarbures : pas de pénurie malgré la grève annoncée (leconomistemaghrebin.com) [unrest_strike, fuel_gas_supply] score 0.40  http://www.leconomistemaghrebin.com/2014/03/10/tunisie-hydrocarbures-greve/

**Policy, law and regime**
- 2014-01-26 [regime] New constitution adopted (reference list, UNVERIFIED)
- headline 2013-11-14 | France/Tunisie : subvention de 1,3 million de DT pour les régions déshéritées (leconomistemaghrebin.com) [law_money] score 0.60  http://www.leconomistemaghrebin.com/2013/11/14/francetunisie-subvention-de-13-million-de-dt-pour-les-regions-desheritees/
- headline 2013-11-21 | Nidhal Ouerfelli : le montant de la subvention de l’énergie sera revu à la baisse (leconomistemaghrebin.com) [law_money] score 0.59  http://www.leconomistemaghrebin.com/2013/11/21/nidhal-ouerfelli-la-subvention-de-lenergie-sera-revu-a-la-baisse/
- headline 2013-11-14 | UTICA : création d’un comité de suivi de la Loi de finances et du budget 2014 (leconomistemaghrebin.com) [law_money] score 0.57  http://www.leconomistemaghrebin.com/2013/11/14/utica-creation-dun-comite-de-suivi-de-la-loi-de-finances-et-du-budget-2014/
- headline 2014-03-08 | Tunis - Des cadres de la STEG dénoncent le projet de loi des énergies renouvelables (leconomistemaghrebin.com) [law_energy] score 0.54  http://www.leconomistemaghrebin.com/2014/03/08/tunis-cadres-steg-denoncent-loi-energies/
- headline 2014-01-24 | Tunisie : Ben Jaafar: «Le peuple a participé significativement à l’élaboration de la Constitution» (leconomistemaghrebin.com) [regime_politics] score 0.36  http://www.leconomistemaghrebin.com/2014/01/24/ben-jaafar-peuple-participe-significativement-elaboration-constitution/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2013-11-13 | media_cloud | Des ajustements prévus au niveau des factures de consommation de la STEG | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2013/11/13/des-ajustements-prevus-au-niveau-des-factures-de-consommation-de-la-steg/
- 2014-02-25 | google_news_rss | Grosse coupure d'électricité - franceguyane.fr | Publisher: franceguyane.fr | https://news.google.com/rss/articles/CBMinwFBVV95cUxQR25VRFpVRG1aN2szeUl2SEl1UmhGTjl5bFlIUldCdW53dWo1X1pndlJWdzhscDR3dG5jR3d0aEJHdy1SZHdMbU83MGNSMFB5VnJWWjlraVQwekY2VVh3YWYyd3UyRDNiWmFZZENDb2NQZ3Bib3BpS1BHOTlodk9vN1JBOG12NkxoQVFXbUxLdV9Fd0VYSkVSSEt4SzdNNWM?oc=5
- 2014-03-08 | media_cloud | Tunis - Des cadres de la STEG dénoncent le projet de loi des énergies renouvelables | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/03/08/tunis-cadres-steg-denoncent-loi-energies/
- 2013-11-04 | media_cloud | Rachid Dali nommé PDG de la Société Tunisienne de l’Electricité et du Gaz(STEG) | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2013/11/04/rachid-dali-nomme-pdg-de-la-societe-tunisienne-de-lelectricite-et-du-gazsteg/
- 2013-11-15 | media_cloud | Tunisie : Journée d'information sur les biens et avoirs confisqués par l'Etat | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2013/11/15/journee-dinformation-sur-les-biens-et-avoirs-confisques-par-letat/
- 2014-01-09 | google_news_rss | ‘Surge of nostalgia’ for Ben Ali in Tunisia - France 24 | Publisher: France 24 | https://news.google.com/rss/articles/CBMiiAFBVV95cUxPc3lKemtPODlXN1dEZVk5UkRKR2hVdEQydlUxX1VTcGJyeDAyQzY3RVBuUl9fcGJhVTRoZzU2bEcxWW1DRWdCc1pWNGpUT19fakhQdkhXV2JtSUNrcS1rLWlzWVRjTm5PV0Q2bnlBbDVNYUlRVjRBTGlxMnFnNFVMZEpING1LaUtz?oc=5
- 2014-03-22 | google_news_rss | Coupures d'électricité. Une pétition lancée - Le Télégramme | Publisher: Le Télégramme | https://news.google.com/rss/articles/CBMiuAFBVV95cUxOall1VWFWUUV6dFd5OUlhNU1ibkhUR3pwdXlISk96MXExV2d3QkY2REtNdWwxMVhhd0VOVGlXRXdYUTdkeXY3clhkLXZIYjZwOER0dVpBWTFHOVdubkFaQnFtMGJWMkZ3UEZKckxrY3BfemZBUU9vb2FkWjI3UGVIR2NLM1R1ejV6ZXlaSEswTC1NOW16eXB5TTJ4cVNhWkhKZzRiNDRZOXdUTmk0Q0FhdVBUQUFEOUJt?oc=5
- 2014-01-29 | google_news_rss | Panne d'électricité. « Pas de panique » - Le Télégramme | Publisher: Le Télégramme | https://news.google.com/rss/articles/CBMirAFBVV95cUxQV0tmTldUYTdOWHEyUnJLRUtPSkhkWkY5ZVByNmh1Z1R6RHpvTUxMeWVRZF9iM3ZUN29UR0hQS0NVeFBaQ0F4WVAwWDRkZjdhb0xHQ2dMTkYzM3ViYmR1WlFBOVZsc1pXRkJvX01wekxSc0JMWUFRelRQbmliN1pNbzNtVGtPd2t0WEhILVRfaDRrUjRJVGItdVBRV2NCNHZiaTRfR3NrX2s1Mmhl?oc=5
- 2013-11-14 | media_cloud | France/Tunisie : subvention de 1,3 million de DT pour les régions déshéritées | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2013/11/14/francetunisie-subvention-de-13-million-de-dt-pour-les-regions-desheritees/
- 2014-03-10 | media_cloud | Tunisie - Hydrocarbures : pas de pénurie malgré la grève annoncée | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/03/10/tunisie-hydrocarbures-greve/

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

- 2018-06-29 | STEG: augmentation en vue des prix de l'électricité (realites.com.tn) [electricity_sector, prices_economy] score 0.59  https://www.realites.com.tn/2018/06/steg-augmentation-en-vue-des-prix-de-lelectricite/
- 2018-03-15 | Coupure d'électricité à Monastir ce dimanche (realites.com.tn) [electricity_outage, electricity_sector] score 0.51  https://www.realites.com.tn/2018/03/coupure-delectricite-a-monastir-ce-dimanche/
- 2018-05-28 | Comment la climatisation va faire exploser la demande mondiale d'électricité - BFM (BFM) [electricity_sector] score 0.49  https://news.google.com/rss/articles/CBMi4gFBVV95cUxNdEJETl9DTGQwQi1xdjh6NTFtTHo1aFE3WVZua2pMTWg1NllPWm9mZUN1aGVRQTFSVURlaGFsR3J0dHFFNC0zMlg1b1lHM3BzYzBNZ1VYWnMwWEhHR19ueTE0ZDB5RmZjQV9xYzVrY2RjaTRYbkduMFhteFhJVU1HVHdRNWN5SXhQS056cE1oNG5YdFZfZjhsbFFpV0xfWGI0MDFiaWczSTVHMzRvLUNxNTBxVVhqM250NkNiUUQ1QUwxOG8wOE85ZEVneWVIWlYzZUpQRUxneEtwNGhhNXI4UGV3?oc=5
- 2018-05-05 | Gabès et Sfax: coupure d'électricité ce week-end (realites.com.tn) [electricity_outage, electricity_sector] score 0.48  https://www.realites.com.tn/2018/05/gabes-et-sfax-coupure-delectricite-ce-week-end/
- 2018-05-25 | STEG: bientôt installation de compteurs intelligents (realites.com.tn) [electricity_sector] score 0.48  https://www.realites.com.tn/2018/05/steg-bientot-installation-de-compteurs-intelligents/
- 2018-06-30 | Inflation, taux d'intérêt et croissance (leconomistemaghrebin.com) [prices_economy] score 0.47  https://www.leconomistemaghrebin.com/2018/06/30/inflation-taux-directeur-inflation-choisir/
- 2018-04-05 | Etat des lieux et objectifs des programmes d’efficacité énergétique en Tunisie (leconomistemaghrebin.com) [untagged] score 0.45  https://www.leconomistemaghrebin.com/2018/04/05/efficacite-energetique-tunisie-etat-lieux-objectifs/
- 2018-03-09 | Quadran Tunisie: Accompagner la Tunisie dans sa transition énergétique (leaders.com.tn) [law_energy] score 0.45  http://www.leaders.com.tn/article/24221-quadran-tunisie-accompagner-la-tunisie-dans-sa-transition-energetique
- 2018-05-04 | Mission d’exploration du Tunisia Africa Business Council du Sénégal (realites.com.tn) [untagged] score 0.43  https://www.realites.com.tn/2018/05/mission-dexploration-du-tunisia-africa-business-council-du-senegal/
- 2018-03-22 | Earth Hour Tunisie : il est temps de s’y mettre (realites.com.tn) [untagged] score 0.42  https://www.realites.com.tn/2018/03/earth-hour-tunisie-il-est-temps-de-sy-mettre/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2018-06-30 | Bénin: la Cour constitutionnelle valide une loi limitant le droit de grève - RFI (RFI) [regime_politics] score 0.46  https://news.google.com/rss/articles/CBMimAFBVV95cUxNbEhBYzc4eERkVlYtTlpLcnJuQTZsaWdBQy1LUi1nZEp0N0JVOHFGdmE2S0d1SW8tZDZYU3BqS29oYkpHYjFCeENSYjQ0ZDhObVFVSVBwZjF2WTN6MmFsMFRiWENpcWYwUktoaFNOQW81T0lGc0pVYWNEaTJXdE1nS1VyZmVSSUZqVUVXcU5sU0tCNUNoZkNvbg?oc=5
- headline 2018-03-26 | Approbation de l'augmentation du tarif des taxis individuels (realites.com.tn) [law_energy] score 0.41  https://www.realites.com.tn/2018/03/approbation-de-laugmentation-du-tarif-des-taxis-individuels/
- headline 2018-03-09 | Quadran Tunisie: Accompagner la Tunisie dans sa transition énergétique (leaders.com.tn) [law_energy] score 0.40  http://www.leaders.com.tn/article/24221-quadran-tunisie-accompagner-la-tunisie-dans-sa-transition-energetique
- headline 2018-06-26 | Hausse en vue des tarifs d’électricité et du Gaz (realites.com.tn) [law_energy] score 0.35  https://www.realites.com.tn/2018/06/hausse-en-vue-des-tarifs-delectricite-et-du-gaz/
- headline 2018-04-17 | Grève SNCF : Laurent Brun, l artisan de la grève perlée qui tient tête au gouvernement - RTL (RTL) [regime_politics] score 0.34  https://news.google.com/rss/articles/CBMixwFBVV95cUxOWS1EWXZmNkQ4Vm45RlJKWnNCdU5qblRhZUNvZUFCamI2elJSdUVab185VzZvdS0za0NCU05ObG5pMkd6Uk5TR1p4UHdvdDQtcWUzTThnZ3BJelZZNVVjS3pqYzZoZG1QWjMwek5reS1oZkJpc2FJNV81WmVUTWhKZXAtaWp1ZHNDWHU3OGlQZjd5QnhoV0Q5Tm1QSGs5OC1BTHN1WUwyQVhRRE1YaGR3QTBpVlVkNWdjQ19sUjVBY1F5eWROX3BB?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2018-06-29 | media_cloud | STEG: augmentation en vue des prix de l'électricité | Publisher: realites.com.tn | https://www.realites.com.tn/2018/06/steg-augmentation-en-vue-des-prix-de-lelectricite/
- 2018-03-15 | media_cloud | Coupure d'électricité à Monastir ce dimanche | Publisher: realites.com.tn | https://www.realites.com.tn/2018/03/coupure-delectricite-a-monastir-ce-dimanche/
- 2018-05-28 | google_news_rss | Comment la climatisation va faire exploser la demande mondiale d'électricité - BFM | Publisher: BFM | https://news.google.com/rss/articles/CBMi4gFBVV95cUxNdEJETl9DTGQwQi1xdjh6NTFtTHo1aFE3WVZua2pMTWg1NllPWm9mZUN1aGVRQTFSVURlaGFsR3J0dHFFNC0zMlg1b1lHM3BzYzBNZ1VYWnMwWEhHR19ueTE0ZDB5RmZjQV9xYzVrY2RjaTRYbkduMFhteFhJVU1HVHdRNWN5SXhQS056cE1oNG5YdFZfZjhsbFFpV0xfWGI0MDFiaWczSTVHMzRvLUNxNTBxVVhqM250NkNiUUQ1QUwxOG8wOE85ZEVneWVIWlYzZUpQRUxneEtwNGhhNXI4UGV3?oc=5
- 2018-05-05 | media_cloud | Gabès et Sfax: coupure d'électricité ce week-end | Publisher: realites.com.tn | https://www.realites.com.tn/2018/05/gabes-et-sfax-coupure-delectricite-ce-week-end/
- 2018-05-25 | media_cloud | STEG: bientôt installation de compteurs intelligents | Publisher: realites.com.tn | https://www.realites.com.tn/2018/05/steg-bientot-installation-de-compteurs-intelligents/
- 2018-06-30 | media_cloud | Inflation, taux d'intérêt et croissance | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2018/06/30/inflation-taux-directeur-inflation-choisir/
- 2018-04-05 | media_cloud | Etat des lieux et objectifs des programmes d’efficacité énergétique en Tunisie | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2018/04/05/efficacite-energetique-tunisie-etat-lieux-objectifs/
- 2018-03-09 | media_cloud | Quadran Tunisie: Accompagner la Tunisie dans sa transition énergétique | Publisher: leaders.com.tn | http://www.leaders.com.tn/article/24221-quadran-tunisie-accompagner-la-tunisie-dans-sa-transition-energetique
- 2018-05-04 | media_cloud | Mission d’exploration du Tunisia Africa Business Council du Sénégal | Publisher: realites.com.tn | https://www.realites.com.tn/2018/05/mission-dexploration-du-tunisia-africa-business-council-du-senegal/
- 2018-03-22 | media_cloud | Earth Hour Tunisie : il est temps de s’y mettre | Publisher: realites.com.tn | https://www.realites.com.tn/2018/03/earth-hour-tunisie-il-est-temps-de-sy-mettre/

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

- 2021-01-02 | STEG: Coupure de courant dimanche à Sousse (realites.com.tn) [electricity_outage, electricity_sector] score 0.58  https://www.realites.com.tn/2021/01/steg-coupure-de-courant-dimanche-a-sousse/
- 2020-09-21 | Perspectives de production d'électricité (lapresse.tn) [electricity_sector] score 0.56  https://lapresse.tn/73967/perspectives-de-production-delectricite-integration-des-technologies-des-energies-renouvelables/
- 2020-09-30 | Gabès : Panne technique à la station d’électricité (STEG) de Ghannouch (realites.com.tn) [electricity_outage, electricity_sector] score 0.55  https://www.realites.com.tn/2020/09/gabes-panne-technique-a-la-station-delectricite-steg-de-ghannouch/
- 2020-12-03 | Tunisie : Les créances de la Steg auprès de ses clients dépassent les deux milliards de dinars (kapitalis.com) [electricity_sector, law_money] score 0.53  http://kapitalis.com/tunisie/2020/12/03/tunisie-les-creances-de-la-steg-aupres-de-ses-clients-depassent-les-deux-milliards-de-dinars/
- 2021-01-09 | En Tunisie, les industriels sont les plus grands consommateurs d’électricité (leconomistemaghrebin.com) [electricity_sector] score 0.53  https://www.leconomistemaghrebin.com/2021/01/09/tunisie-industriels-restent-grands-consommateurs-electricite/
- 2021-02-01 | Tunisie : La STEG va exploiter le gazoduc "Tunis-Mabtouh-Bizerte" (realites.com.tn) [electricity_sector, fuel_gas_supply] score 0.53  https://www.realites.com.tn/2021/02/tunisie-la-steg-exploiter-le-gazoduc-tunis-mabtouh-bizerte/
- 2020-08-31 | La Tunisie rembourse les dettes de la STEG auprès de la compagnie algérienne Sonatrach (realites.com.tn) [electricity_sector, fuel_gas_supply, law_money] score 0.52  https://www.realites.com.tn/2020/08/la-tunisie-rembourse-les-dettes-de-la-steg-aupres-de-la-compagnie-algerienne-sonatrach/
- 2020-09-28 | Innovation : Qair et la Steg expérimentent le solaire flottant en Tunisie - Jeune Afrique (Jeune Afrique) [electricity_sector] score 0.51  https://news.google.com/rss/articles/CBMizwFBVV95cUxPWHNsT3Z6cVNXZ2VnXzJ1c1NlNzVJdks0dWF4VldCSm9jdzJObHNRRzhjeXptOGFQcERxYzVIS1B2dFdCYmMtMHpTY0hwY0cybm1jQVZxa2xhbFFTaWlBY2FsSGRYa0xTVjAxSjIwanNtMkZaZ0tmVHYtWXk2aUp0SHg2SUJoLWlCRUc2YkNwd0hxNlJnZGZzY3psS1hEYmJQNXRZa1NZeTJqY0pScWVVWndvRExnRXQxeXVyYno2TENIeXd4ZFdxTE5DbWx0RVk?oc=5
- 2020-09-14 | Intempéries et risque d'électrocution : la mise en garde de la STEG (realites.com.tn) [electricity_sector] score 0.50  https://www.realites.com.tn/2020/09/intemperies-et-risque-delectrocution-la-mise-en-garde-de-la-steg/
- 2020-10-02 | Cinq choses à faire (ou pas) en cas de coupure d’électricité - Ouest-France (Ouest-France) [electricity_outage, electricity_sector] score 0.49  https://news.google.com/rss/articles/CBMi4gFBVV95cUxNNlV2RVFYOWpFNnFvRmpkUDhMMDZ3TG01NU5MV29nRU1YMENLbm9KRGt3Y21PblFkWU94OERTQzF4NGxkVnVOVTFzQkxEckVneWhXdFVGMjlvSDFrWnVLR2lnNGQyaW14N1JVYzRmcUNPQWxYbUxkcFVjRTltRFBLdWx2YWMtS1ExSWo0Y2gyWmpHWnFQUG1PazZFby1mRDl0LVM5cHdIQXNTYlFJSEJ1R1I2SjAxdTNzenZZelJUWWREMXJFeXUzM09PNkNLVmREdE04SnhhYWxyZlhVM0dfYnhR?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2020-10-20 | Tunisie : Le SNJT rejette l’amendement du décret-loi 116 et n’exclut pas une grève générale (gnet.tn) [law_energy] score 0.68  https://news.gnet.tn/tunisie-le-snjt-rejette-lamendement-du-decret-loi-116-et-nexclut-pas-une-greve-generale/
- headline 2020-08-20 | Le nouveau Casting du gouvernement serait-il la clé de voûte pour sortir de la crise politique en Tunisie? Voix libre ou libre voie? (leaders.com.tn) [regime_politics] score 0.60  http://www.leaders.com.tn/article/30449-le-nouveau-casting-du-gouvernement-serait-il-la-cle-de-voute-pour-sortir-de-la-crise-politique-en-tunisie-voix-libre-ou-libre-voie
- headline 2020-09-23 | Le décret royal sur l'autoconsommation d'électricité relance l'énergie solaire en Espagne - Idealista (Idealista) [law_energy] score 0.58  https://news.google.com/rss/articles/CBMi5AFBVV95cUxOTWRuSTJLekhucWRBTlF3WkNNMXQzMGRhTHc3X19BdkxLVUpFdnhmalN6Q2xoN0lTQUpoc1lpRExCMzJ6MDRVZnVBYjkxei10N0VWWktWWlZJUW1QcWxiNm8wV1FoQzNnRURuRkd2RmRveW1hNFVCNGNNdUM2OUlJRjBMeTRyd242dFV2R1p4QlBwbDBYR01aTWpWLVRoMFZtYW5JODl1S0xGR29zdlFqVGtkc2RIaW54Q1pieWczVklFOWVuMnpPMU91djZxWWdWUmw3WVo0WFgzZm1sOFBSNGFjRmzSAeoBQVVfeXFMUG1idUNQMGN2dm40OW9rVWVLQlV2UGhsSG9iSWwxODZCSFFMRE1Vb1JkYmJPM1J6WmJTazB1dEFJNWZxeWRPcElUVDFzbk14a0tJV0FJWWJBTnBhY3FrTE5na2x1ZkNkd3N5WXA2VFBNMWt2d3dSV0tJSFZKNVRwZXFKVnhlc0hGSlNfZ2tQX2cxenVIdVJDdlJWUWxnTGoxTUZuNUpER05ySzFFaXFzbWo5ajFIdFg4SjBGU2J4T0p4bFV4aXZfd2RZNUlSeE9UQU83S2FPWWxLX1pCNGxqYU42SmpsRXRpU0tB?oc=5
- headline 2020-10-19 | Projet d'amendement du décret-loi 116 : Le coup de pouce de Mechihci à «l'alliance du mal» (kapitalis.com) [law_energy] score 0.54  http://kapitalis.com/tunisie/2020/10/19/projet-damendement-du-decret-loi-116-le-coup-de-pouce-de-mechihci-a-lalliance-du-mal/
- headline 2020-10-19 | Projet d'amendement du décret-loi 116 : Le coup de pouce de Mechichi à «l'alliance du mal» (kapitalis.com) [law_energy] score 0.54  http://kapitalis.com/tunisie/2020/10/19/projet-damendement-du-decret-loi-116-le-coup-de-pouce-de-mechichi-a-lalliance-du-mal/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all consommation anomalies, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2021-01-02 | media_cloud | STEG: Coupure de courant dimanche à Sousse | Publisher: realites.com.tn | https://www.realites.com.tn/2021/01/steg-coupure-de-courant-dimanche-a-sousse/
- 2020-09-21 | media_cloud | Perspectives de production d'électricité | Publisher: lapresse.tn | https://lapresse.tn/73967/perspectives-de-production-delectricite-integration-des-technologies-des-energies-renouvelables/
- 2020-09-30 | media_cloud | Gabès : Panne technique à la station d’électricité (STEG) de Ghannouch | Publisher: realites.com.tn | https://www.realites.com.tn/2020/09/gabes-panne-technique-a-la-station-delectricite-steg-de-ghannouch/
- 2020-12-03 | media_cloud | Tunisie : Les créances de la Steg auprès de ses clients dépassent les deux milliards de dinars | Publisher: kapitalis.com | http://kapitalis.com/tunisie/2020/12/03/tunisie-les-creances-de-la-steg-aupres-de-ses-clients-depassent-les-deux-milliards-de-dinars/
- 2021-01-09 | media_cloud | En Tunisie, les industriels sont les plus grands consommateurs d’électricité | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2021/01/09/tunisie-industriels-restent-grands-consommateurs-electricite/
- 2021-02-01 | media_cloud | Tunisie : La STEG va exploiter le gazoduc "Tunis-Mabtouh-Bizerte" | Publisher: realites.com.tn | https://www.realites.com.tn/2021/02/tunisie-la-steg-exploiter-le-gazoduc-tunis-mabtouh-bizerte/
- 2020-08-31 | media_cloud | La Tunisie rembourse les dettes de la STEG auprès de la compagnie algérienne Sonatrach | Publisher: realites.com.tn | https://www.realites.com.tn/2020/08/la-tunisie-rembourse-les-dettes-de-la-steg-aupres-de-la-compagnie-algerienne-sonatrach/
- 2020-09-28 | google_news_rss | Innovation : Qair et la Steg expérimentent le solaire flottant en Tunisie - Jeune Afrique | Publisher: Jeune Afrique | https://news.google.com/rss/articles/CBMizwFBVV95cUxPWHNsT3Z6cVNXZ2VnXzJ1c1NlNzVJdks0dWF4VldCSm9jdzJObHNRRzhjeXptOGFQcERxYzVIS1B2dFdCYmMtMHpTY0hwY0cybm1jQVZxa2xhbFFTaWlBY2FsSGRYa0xTVjAxSjIwanNtMkZaZ0tmVHYtWXk2aUp0SHg2SUJoLWlCRUc2YkNwd0hxNlJnZGZzY3psS1hEYmJQNXRZa1NZeTJqY0pScWVVWndvRExnRXQxeXVyYno2TENIeXd4ZFdxTE5DbWx0RVk?oc=5
- 2020-09-14 | media_cloud | Intempéries et risque d'électrocution : la mise en garde de la STEG | Publisher: realites.com.tn | https://www.realites.com.tn/2020/09/intemperies-et-risque-delectrocution-la-mise-en-garde-de-la-steg/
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

- 2014-08-22 | Tunisie- STEG : coupure d’électricité aux mauvais clients (leconomistemaghrebin.com) [electricity_outage, electricity_sector] score 0.76  http://www.leconomistemaghrebin.com/2014/08/22/tunisie-steg-coupure-delectricite-aux-mauvais-clients/
- 2014-05-25 | Tunisie – Energies : Le PDG de la STEG détaille les augmentations du prix de l’électricité - Webmanagercenter (Webmanagercenter) [electricity_sector, prices_economy] score 0.69  https://news.google.com/rss/articles/CBMi1AFBVV95cUxQdHpMNU1sWEhuT3ZtZ1l4aWRTUXVEX0hTaTNTLTZ3MVlUZ3pZYS1wUWJvSlREczBncjhoT0U0YnRLblQ5TW5LQkxHRjRLTFVkV2tqQ01xVDc3S3ZISEJfckEyZmw4MFZvVG9NdVJWOWxfSURoTVFHM3ozaFJfNUU0SC1jbDlqbzcwYTZaRWpjNlM0MVdwdFJnV2tzRmw4bk5WMG9NaERoOVRYcnVoZC00MksxNjVqZXFtcGZNamlOY2JzZzBPb3Nhd0pheURpZEJTU2l1Nw?oc=5
- 2014-06-14 | Petrofac contrainte d’arrêter sa production en Tunisie (leconomistemaghrebin.com) [untagged] score 0.63  http://www.leconomistemaghrebin.com/2014/06/14/petrofac-contrainte-darreter-sa-production-en-tunisie/
- 2014-05-13 | Tunisie - STEG : recouvrement des factures impayées au sud tunisien (leconomistemaghrebin.com) [electricity_sector] score 0.61  http://www.leconomistemaghrebin.com/2014/05/13/tunisie-steg-recouvrement-impayes-sud/
- 2014-05-03 | Tunisie- STEG : recouvrement de 573,6 MD d'impayés des clients (leconomistemaghrebin.com) [electricity_sector] score 0.59  http://www.leconomistemaghrebin.com/2014/05/03/tunisie-steg-recuperation-de-5736-md-des-impayes-des-clients/
- 2014-09-17 | Tunisie - STEG : grève confirmée pour les 17 et 18 septembre (leconomistemaghrebin.com) [electricity_sector, unrest_strike] score 0.59  http://www.leconomistemaghrebin.com/2014/09/17/tunisie-steg-greve-confirmee-17-18-septembre/
- 2014-08-29 | Tunisie - STEG : le PDG contre la privatisation et pour une bonne gouverance (leconomistemaghrebin.com) [electricity_sector] score 0.58  http://www.leconomistemaghrebin.com/2014/08/29/tunisie-steg-pdg-contre-privatisation/
- 2014-06-18 | « La production d’électricité en outre-mer provient principalement des EnR » - Connaissance des Énergies (Connaissance des Énergies) [electricity_sector] score 0.57  https://news.google.com/rss/articles/CBMizgFBVV95cUxNOVlQWGwxM3FuVFgzVDU1Mlg0QkUzN1FFR3ZYMW1SLVgxeTc3UnlHbGc5T0ttUXVaZTVPZnFvV19lT3NjWTFBTFRzNzZWZlQyNWc5VFFPc0d1X3VNRzRRa0Z0SzhEYkZGMjdZenBtZlJ5dTBPTEdacDgzN2xEcVJLRW1PZVg0WGNaSk5YRVh5aUdxSWgzOE00MXBBVWpQMGdCSHBnWE53ZDNCdE9yTmtPc0E0b1BDNkl0THVwVl9oTE02VFZISnBxVEg2NE9hQQ?oc=5
- 2014-07-09 | Tunis - STEG : ces climatiseurs qui réchauffent les factures ! (leconomistemaghrebin.com) [electricity_sector] score 0.56  http://www.leconomistemaghrebin.com/2014/07/09/tunis-steg-climatiseurs-rechauffent-factures/
- 2014-08-31 | La Tunisie privée d'électricité pendant deux heures - Tribune de Genève (Tribune de Genève) [electricity_sector] score 0.56  https://news.google.com/rss/articles/CBMiiwFBVV95cUxOQXM2VmFIUHd6Uy1OYzBKMUNFdXJ3YjQ0WkdianVhM01EbE1yYXB6WjV2VzBQVXNRdno5VkNlWGtEd0JWei1aclYwNjBZaXphZFo0bGdqNkdjb1ZBVlIwUmhxVzR3TTBTeTdiYzd3SWwzRjU2UmFheHZ5aDV2bXNPUW5WRHJnTnNXSFBZ?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2014-05-07 | Tarif bonifié de l'éolien : le rapporteur public demande au Conseil d'Etat son annulation - Batiactu (Batiactu) [law_energy] score 0.46  https://news.google.com/rss/articles/CBMilgFBVV95cUxNamk5cXItVlVIYTF1RDM3M1NPNzV0SDZQT2U3bHRMVktBZTJaWm1ZV3MxMVRvaDFkazhMZDhvNE5Rd08ySGE2ZV8tOEVERjAyUnFWcWxHSjVKRF94TDBSbTQ1UU11bnNEU1J2NDhvVEg3YnQ5VktNZE5Oa0hNcGlCRGdqektDN3BaV3ItbDF0WXBmY0lVcGc?oc=5
- headline 2014-08-15 | Les CESC du Pacifique demandent à bénéficier du régime de la péréquation tarifaire de l’électricité - Radio1 Tahiti (Radio1 Tahiti) [law_energy] score 0.40  https://news.google.com/rss/articles/CBMivgFBVV95cUxPTXpyTDJGNzdXZjNfRGh4T2xSR0xSLXEtd1J3Z0d0VERVMTQxLURnZjFxdVF6UTlfcXZydjNMUF82TDE2bV9KMjFXTTVtN3ZSV05EZjNMeGVBOWV6Smxsai10c1Y5UDUyVHJad28yR18tTTFvZTdMX1h0b0ZmX3pKV3k4WXBTb2NFUlZsY201UnB5ZEo1Tk53TmZRUVZxWXV4Tllid2xTNy1TdVM1dndwTTZfU01GR3VsQ1k4MWx30gHDAUFVX3lxTE4wNndGaEVmR1F0TlBBWGNUVmNBNEtydDFlWjVrOWNid3c0ckEzUkxBLXpveDZfSWZkX3NySGNrcHFGY055OXpJa0g2UkN6ODF1NWVzeG0tMEl6Vnh6M0hiQndQcEIxY3hhSjcxLTYzTUh3Q3Y2RnBxcmZGZ3hZZklKbDZQN0hWcW9GNWZoV2ptdXcwc1FHTHltTzBpcklNQTFDV0JkZ1BUUWJDZUFyYURKeVV2cS14UmhZeWR0ci0xQ0g5cw?oc=5
- headline 2014-08-15 | Péréquation tarifaire de l’électricité: les CESC du Pacifique souhaitent bénéficier du régime de la CSPE - TAHITI INFOS (TAHITI INFOS) [law_energy] score 0.39  https://news.google.com/rss/articles/CBMi3gFBVV95cUxQNHY1WGFzLUhrMFQ3X2VCejZrT0FIeWwzOFBtdFNPaHFZdjBrSENjd1h5ZEdMbkZ1WkxOQnlhQ1U3blRORVZrNmJMN3drcTAxYkpxWXR3dllWVzZEaUVVQnpWNy02dGVpZ2JUcEhoZk1VdG5zS2Y5T0VZMktBZ0txUmw4STFSaWhUN0d4d0pUUzdjNGhqblR5ZjZHdFkwTFVPa1YtVWJuSUZDRXVCYTNlbERRYlpfbmpBQzdqejYwN3RsRFMzaDNxRmx3MW9KUEhKM016bTNvMzVtNE1pZ0E?oc=5
- headline 2014-07-16 | Tunisie : la BCT face aux pressions baissières sur le dinar (1) (leconomistemaghrebin.com) [law_money] score 0.35  http://www.leconomistemaghrebin.com/2014/07/16/tunisie-bct-face-pressions-baissieres-dinar/
- headline 2014-06-30 | Le Japon accorde à la Tunisie deux prêts d’un montant global de 730 millions de dinar (leconomistemaghrebin.com) [law_money] score 0.35  http://www.leconomistemaghrebin.com/2014/06/30/le-japon-accorde-la-tunisie-deux-prets-dun-montant-global-de-730-millions-de-dinar/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2014-08-22 | media_cloud | Tunisie- STEG : coupure d’électricité aux mauvais clients | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/08/22/tunisie-steg-coupure-delectricite-aux-mauvais-clients/
- 2014-05-25 | google_news_rss | Tunisie – Energies : Le PDG de la STEG détaille les augmentations du prix de l’électricité - Webmanagercenter | Publisher: Webmanagercenter | https://news.google.com/rss/articles/CBMi1AFBVV95cUxQdHpMNU1sWEhuT3ZtZ1l4aWRTUXVEX0hTaTNTLTZ3MVlUZ3pZYS1wUWJvSlREczBncjhoT0U0YnRLblQ5TW5LQkxHRjRLTFVkV2tqQ01xVDc3S3ZISEJfckEyZmw4MFZvVG9NdVJWOWxfSURoTVFHM3ozaFJfNUU0SC1jbDlqbzcwYTZaRWpjNlM0MVdwdFJnV2tzRmw4bk5WMG9NaERoOVRYcnVoZC00MksxNjVqZXFtcGZNamlOY2JzZzBPb3Nhd0pheURpZEJTU2l1Nw?oc=5
- 2014-06-14 | media_cloud | Petrofac contrainte d’arrêter sa production en Tunisie | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/06/14/petrofac-contrainte-darreter-sa-production-en-tunisie/
- 2014-05-13 | media_cloud | Tunisie - STEG : recouvrement des factures impayées au sud tunisien | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/05/13/tunisie-steg-recouvrement-impayes-sud/
- 2014-05-03 | media_cloud | Tunisie- STEG : recouvrement de 573,6 MD d'impayés des clients | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/05/03/tunisie-steg-recuperation-de-5736-md-des-impayes-des-clients/
- 2014-09-17 | media_cloud | Tunisie - STEG : grève confirmée pour les 17 et 18 septembre | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/09/17/tunisie-steg-greve-confirmee-17-18-septembre/
- 2014-08-29 | media_cloud | Tunisie - STEG : le PDG contre la privatisation et pour une bonne gouverance | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/08/29/tunisie-steg-pdg-contre-privatisation/
- 2014-06-18 | google_news_rss | « La production d’électricité en outre-mer provient principalement des EnR » - Connaissance des Énergies | Publisher: Connaissance des Énergies | https://news.google.com/rss/articles/CBMizgFBVV95cUxNOVlQWGwxM3FuVFgzVDU1Mlg0QkUzN1FFR3ZYMW1SLVgxeTc3UnlHbGc5T0ttUXVaZTVPZnFvV19lT3NjWTFBTFRzNzZWZlQyNWc5VFFPc0d1X3VNRzRRa0Z0SzhEYkZGMjdZenBtZlJ5dTBPTEdacDgzN2xEcVJLRW1PZVg0WGNaSk5YRVh5aUdxSWgzOE00MXBBVWpQMGdCSHBnWE53ZDNCdE9yTmtPc0E0b1BDNkl0THVwVl9oTE02VFZISnBxVEg2NE9hQQ?oc=5
- 2014-07-09 | media_cloud | Tunis - STEG : ces climatiseurs qui réchauffent les factures ! | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/07/09/tunis-steg-climatiseurs-rechauffent-factures/
- 2014-08-31 | google_news_rss | La Tunisie privée d'électricité pendant deux heures - Tribune de Genève | Publisher: Tribune de Genève | https://news.google.com/rss/articles/CBMiiwFBVV95cUxOQXM2VmFIUHd6Uy1OYzBKMUNFdXJ3YjQ0WkdianVhM01EbE1yYXB6WjV2VzBQVXNRdno5VkNlWGtEd0JWei1aclYwNjBZaXphZFo0bGdqNkdjb1ZBVlIwUmhxVzR3TTBTeTdiYzd3SWwzRjU2UmFheHZ5aDV2bXNPUW5WRHJnTnNXSFBZ?oc=5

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

- 2018-07-16 | STEG: Une nouvelle centrale électrique entre en fonction (realites.com.tn) [electricity_sector] score 0.67  https://www.realites.com.tn/2018/07/steg-une-nouvelle-centrale-electrique-entre-en-fonction/
- 2018-07-14 | STEG: coupures d’électricité dans plusieurs régions dimanche (realites.com.tn) [electricity_outage, electricity_sector] score 0.64  https://www.realites.com.tn/2018/07/steg-coupures-delectricite-dans-plusieurs-regions-dimanche/
- 2018-06-29 | STEG: augmentation en vue des prix de l'électricité (realites.com.tn) [electricity_sector, prices_economy] score 0.64  https://www.realites.com.tn/2018/06/steg-augmentation-en-vue-des-prix-de-lelectricite/
- 2018-09-30 | Production d’électricité: Photovoltaïque et valorisation des déchets comme solutions (letemps.com.tn) [electricity_sector] score 0.60  http://www.letemps.com.tn/article/110408/production-d%E2%80%99%C3%A9lectricit%C3%A9-photovolta%C3%AFque-et-valorisation-des-d%C3%A9chets-comme-solutions
- 2018-07-13 | STEG : l'électricité de nos voisins pour faire face à la surconsommation (realites.com.tn) [electricity_sector] score 0.59  https://www.realites.com.tn/2018/07/steg-lelectricite-de-nos-voisins-pour-faire-face-a-la-surconsommation/
- 2018-07-19 | Mornaguia: La société italienne Ansaldo construit une 4ème station de production d'électricité (realites.com.tn) [electricity_sector] score 0.58  https://www.realites.com.tn/2018/07/mornaguia-la-societe-italienne-ansaldo-construit-une-4eme-station-de-production-delectricite/
- 2018-07-23 | Mort électrocuté suite à une panne de courant : les précisions de la STEG (realites.com.tn) [electricity_outage, electricity_sector] score 0.57  https://www.realites.com.tn/2018/07/mort-electrocute-suite-a-une-panne-de-courant-les-precisions-de-la-steg/
- 2018-05-25 | STEG: bientôt installation de compteurs intelligents (realites.com.tn) [electricity_sector] score 0.51  https://www.realites.com.tn/2018/05/steg-bientot-installation-de-compteurs-intelligents/
- 2018-06-26 | Hausse en vue des tarifs d’électricité et du Gaz (realites.com.tn) [electricity_sector, fuel_gas_supply, law_energy] score 0.50  https://www.realites.com.tn/2018/06/hausse-en-vue-des-tarifs-delectricite-et-du-gaz/
- 2018-03-21 | Banque Centrale de Tunisie: Dernier délai d’échange des billets de 50 dinars (leaders.com.tn) [law_money] score 0.50  http://www.leaders.com.tn/article/24303-dernier-delai-d-echange-des-billets-de-50-dinars-type-2008-30-dinars-type-1997-et-20-dinars-type-1992

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2018-07-25 | De nouvelles mesures pour une Loi de Finances 2019 pro-croissance (leconomistemaghrebin.com) [law_money] score 0.61  https://www.leconomistemaghrebin.com/2018/07/25/loi-finances-2019-mesures/
- headline 2018-09-02 | La liquidation du ministère de l’énergie, des mines et des énergies renouvelables : un coup fatal pour la transition énergétique en Tunisie ? (realites.com.tn) [law_energy] score 0.48  https://www.realites.com.tn/2018/09/la-liquidation-du-ministere-de-lenergie-des-mines-et-des-energies-renouvelables-un-coup-fatal-pour-la-transition-energetique-en-tunisie/
- headline 2018-06-30 | Bénin: la Cour constitutionnelle valide une loi limitant le droit de grève - RFI (RFI) [regime_politics] score 0.46  https://news.google.com/rss/articles/CBMimAFBVV95cUxNbEhBYzc4eERkVlYtTlpLcnJuQTZsaWdBQy1LUi1nZEp0N0JVOHFGdmE2S0d1SW8tZDZYU3BqS29oYkpHYjFCeENSYjQ0ZDhObVFVSVBwZjF2WTN6MmFsMFRiWENpcWYwUktoaFNOQW81T0lGc0pVYWNEaTJXdE1nS1VyZmVSSUZqVUVXcU5sU0tCNUNoZkNvbg?oc=5
- headline 2018-03-26 | Approbation de l'augmentation du tarif des taxis individuels (realites.com.tn) [law_energy] score 0.41  https://www.realites.com.tn/2018/03/approbation-de-laugmentation-du-tarif-des-taxis-individuels/
- headline 2018-03-09 | Quadran Tunisie: Accompagner la Tunisie dans sa transition énergétique (leaders.com.tn) [law_energy] score 0.40  http://www.leaders.com.tn/article/24221-quadran-tunisie-accompagner-la-tunisie-dans-sa-transition-energetique

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2018-07-16 | media_cloud | STEG: Une nouvelle centrale électrique entre en fonction | Publisher: realites.com.tn | https://www.realites.com.tn/2018/07/steg-une-nouvelle-centrale-electrique-entre-en-fonction/
- 2018-07-14 | media_cloud | STEG: coupures d’électricité dans plusieurs régions dimanche | Publisher: realites.com.tn | https://www.realites.com.tn/2018/07/steg-coupures-delectricite-dans-plusieurs-regions-dimanche/
- 2018-06-29 | media_cloud | STEG: augmentation en vue des prix de l'électricité | Publisher: realites.com.tn | https://www.realites.com.tn/2018/06/steg-augmentation-en-vue-des-prix-de-lelectricite/
- 2018-09-30 | media_cloud | Production d’électricité: Photovoltaïque et valorisation des déchets comme solutions | Publisher: letemps.com.tn | http://www.letemps.com.tn/article/110408/production-d%E2%80%99%C3%A9lectricit%C3%A9-photovolta%C3%AFque-et-valorisation-des-d%C3%A9chets-comme-solutions
- 2018-07-13 | media_cloud | STEG : l'électricité de nos voisins pour faire face à la surconsommation | Publisher: realites.com.tn | https://www.realites.com.tn/2018/07/steg-lelectricite-de-nos-voisins-pour-faire-face-a-la-surconsommation/
- 2018-07-19 | media_cloud | Mornaguia: La société italienne Ansaldo construit une 4ème station de production d'électricité | Publisher: realites.com.tn | https://www.realites.com.tn/2018/07/mornaguia-la-societe-italienne-ansaldo-construit-une-4eme-station-de-production-delectricite/
- 2018-07-23 | media_cloud | Mort électrocuté suite à une panne de courant : les précisions de la STEG | Publisher: realites.com.tn | https://www.realites.com.tn/2018/07/mort-electrocute-suite-a-une-panne-de-courant-les-precisions-de-la-steg/
- 2018-05-25 | media_cloud | STEG: bientôt installation de compteurs intelligents | Publisher: realites.com.tn | https://www.realites.com.tn/2018/05/steg-bientot-installation-de-compteurs-intelligents/
- 2018-06-26 | media_cloud | Hausse en vue des tarifs d’électricité et du Gaz | Publisher: realites.com.tn | https://www.realites.com.tn/2018/06/hausse-en-vue-des-tarifs-delectricite-et-du-gaz/
- 2018-03-21 | media_cloud | Banque Centrale de Tunisie: Dernier délai d’échange des billets de 50 dinars | Publisher: leaders.com.tn | http://www.leaders.com.tn/article/24303-dernier-delai-d-echange-des-billets-de-50-dinars-type-2008-30-dinars-type-1997-et-20-dinars-type-1992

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

- 2019-06-25 | Gaz et électricité : la STEG aurait augmenté ses tarifs (realites.com.tn) [electricity_sector, fuel_gas_supply, law_energy] score 0.68  https://www.realites.com.tn/2019/06/gaz-et-electricite-la-steg-aurait-augmente-ses-tarifs/
- 2019-06-25 | La STEG revoit à la hausse les tarifs de l’électricité et du gaz de 12 à 15 % (gnet.tn) [electricity_sector, fuel_gas_supply, law_energy] score 0.61  https://news.gnet.tn/la-steg-revoit-a-la-hausse-les-tarifs-de-lelectricite-et-du-gaz-de-12-a-15/
- 2019-05-14 | Bretagne : une production d’électricité d’origine renouvelable (EnR) en hausse de 12 % - Bretagne Économique (Bretagne Économique) [electricity_sector] score 0.59  https://news.google.com/rss/articles/CBMixAFBVV95cUxOVkZzUDhtUmhRUkZTZ2hrd3lRanpJOXRsd1Z2djR5eWZjSUoxTjVnOGkwQ0xGNG9PVVpiWUNvNzZmQUhnVGpad2J5TE5jZWpyU21OcVoyWmhZMngzektHem50ZFl6ZGxheU1Ramtwd3BtZGNDZFNjWnhLNDE3T3hMY2FwWVdPdzZuUmpWc0s5YV94SmZpU2xKeldSZWlRS05vNWdES2NPbjRsM3FMZWtuZUJqbW9vdnptM1NoVnFEeHdPUGpJ?oc=5
- 2019-05-28 | Tunisie: les agents de la STEG en grève de deux jours (realites.com.tn) [electricity_sector, unrest_strike] score 0.58  https://www.realites.com.tn/2019/05/tunisie-les-agents-de-la-steg-en-greve-de-deux-jours/
- 2019-06-08 | Tunisie: Annulation de la grève des agents de la STEG (realites.com.tn) [electricity_sector, unrest_strike] score 0.56  https://www.realites.com.tn/2019/06/tunisie-annulation-de-la-greve-des-agents-de-la-steg/
- 2019-07-10 | Pic de chaleur : après la SONEDE, la STEG appelle à éviter la sur-consommation d'électricité (realites.com.tn) [electricity_sector, heat_cold] score 0.56  https://www.realites.com.tn/2019/07/pic-de-chaleur-apres-la-sonede-la-steg-appelle-a-eviter-la-sur-consommation-delectricite/
- 2019-08-07 | Youssef Chahed inaugure à Tozeur la production d’électricité photovoltaïque de la Station Tozeur 1 et le démarrage de la réalisation de Tozeur 2 (tunivisions.net) [electricity_sector] score 0.55  https://tunivisions.net/28015/youssef-chahed-a-tozeur-inaugure-la-production-delectricite-photovoltaique-de-la-station-tozeur-1-et-le-demarrage-de-la-realisation-de-tozeur-2/
- 2019-05-10 | Une première depuis 1882 pour la production britannique d’électricité… - Connaissance des Énergies (Connaissance des Énergies) [electricity_sector] score 0.53  https://news.google.com/rss/articles/CBMitgFBVV95cUxNQ3RWXy1vU0J1UWc2U09EN2U3THVqTi1rVzFJd1MtT2lMdkhVMDRiRFNFa1lHTE10ZVJRRUFfNzV1UE5aOXM1TUR6QjhiT0xRQ1hBaDN0Z2NFVHRxcVFMVFJQMWxMa3ZMcEdmaFdvc01fVDYyenpBc2xzcFJ1eWstanFhcnFoMEl6RUZiZ3ZhMkVQc194ZE9QN3B1NkM4V3JzR094Mi1HR3pHWU84VkdfZDVWTmtvZw?oc=5
- 2019-09-03 | Kairouan: 2 établissements scolaires privés de l’électricité pour non paiement des factures de la STEG (realites.com.tn) [electricity_sector] score 0.53  https://www.realites.com.tn/2019/09/kairouan-2-etablissements-scolaires-prives-de-lelectricite-pour-non-paiement-des-factures-de-la-steg/
- 2019-08-12 | Coupures d'électricité au jour de l'Aïd Al Idha : tout sera rétabli ce lundi selon la STEG (realites.com.tn) [electricity_outage, electricity_sector] score 0.52  https://www.realites.com.tn/2019/08/coupures-delectricite-au-jour-de-laid-al-idha-tout-sera-retabli-ce-lundi-selon-la-steg/

**Policy, law and regime**
- 2019-07-25 [regime] President Essebsi dies (reference list, UNVERIFIED)
- headline 2019-05-31 | ​Hausse du tarif réglementé : comment est calculé le prix de l’électricité ? - lanouvellerepublique.fr (lanouvellerepublique.fr) [law_energy] score 0.50  https://news.google.com/rss/articles/CBMikwFBVV95cUxPR3NkdmRHUHl6MU9FMW9HMEYwTlRZZ1FxeTNpSVhfbDhQYXpaQnBTM09sVTA2Yjd4RHhOcHNUdG9BWi12MlMyUE96MGFDaFBSRkhFazdIWV9OczUzenhnTjhvRk1XSXd5X2d6UnBhTzJzZnBJTjlXRnFYZGNYN20wZ1JyWjJ3UjBYNU03UldVNU8tdmc?oc=5
- headline 2019-05-31 | Prix de l’électricité : non, le tarif en France n’est pas parmi les plus bas d’Europe - Ouest-France (Ouest-France) [law_energy] score 0.49  https://news.google.com/rss/articles/CBMi2wFBVV95cUxNbk9IR2pEaUxLenl6ZkJBNjVWWFJhUXUzOHpfQ0dOYTlFclF3YzRhLWVGakVIdVk5UkFYR1FDMTRHZFc1OXJNUkh0NU5CNGZVT3FTZFE1aFVscF9xeVRYTFlKVnpuNm11NWxPMFYzTXE5MmpMcjNkMTFlUktSakROX2NPTExSNExIaXhwT3NLbURvQXE5TjBldzh6R2FFelo3R2JzOW5MSE9hVlBqSGVWNEFmNG9iWF9TZHBiclI3dnc4Z05kcmJ4eVY3RmVSWlBNUDNkVkcyWW1hZnM?oc=5
- headline 2019-07-31 | Évolution des tarifs réglementés de vente d’électricité et de gaz naturel au 1er août 2019 - énergie-info (énergie-info) [law_energy] score 0.45  https://news.google.com/rss/articles/CBMiugFBVV95cUxPSVRBRnpfYURub1l6Ty15Tl9VcW12WXV4RHRZWlVNZll3cjlrTzVzVlRORHVQYlNiUGFCLVozS0dQdXVQYUNHWEgzNDdrV1NOUVhPOE41dzZJMTI4MjJOTDhjZVNJbHd2ZGJRbGhIUHhRVlJETEpocHp4WjU1elJOc0JCQ2cwNGxkVjltYzdDaDBZT3Z5ZXFHVTV2ODY0NFF5cVMwdnV1Q2YtNGJ4QVJ3a1UtTXNnajFST1E?oc=5
- headline 2019-06-07 | Forum en juin sur les énergies renouvelables en Tunisie (gnet.tn) [law_energy] score 0.38  https://news.gnet.tn/forum-en-juin-a-tunis-sur-les-energies-renouvelables-en-tunisie/
- headline 2019-06-26 | Hausse des tarifs d'électricité : le ministère de l'Industrie s'explique (realites.com.tn) [law_energy] score 0.38  https://www.realites.com.tn/2019/06/hausse-des-tarifs-delectricite-le-ministere-de-lindustrie-sexplique/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2019-06-25 | media_cloud | Gaz et électricité : la STEG aurait augmenté ses tarifs | Publisher: realites.com.tn | https://www.realites.com.tn/2019/06/gaz-et-electricite-la-steg-aurait-augmente-ses-tarifs/
- 2019-06-25 | media_cloud | La STEG revoit à la hausse les tarifs de l’électricité et du gaz de 12 à 15 % | Publisher: gnet.tn | https://news.gnet.tn/la-steg-revoit-a-la-hausse-les-tarifs-de-lelectricite-et-du-gaz-de-12-a-15/
- 2019-05-14 | google_news_rss | Bretagne : une production d’électricité d’origine renouvelable (EnR) en hausse de 12 % - Bretagne Économique | Publisher: Bretagne Économique | https://news.google.com/rss/articles/CBMixAFBVV95cUxOVkZzUDhtUmhRUkZTZ2hrd3lRanpJOXRsd1Z2djR5eWZjSUoxTjVnOGkwQ0xGNG9PVVpiWUNvNzZmQUhnVGpad2J5TE5jZWpyU21OcVoyWmhZMngzektHem50ZFl6ZGxheU1Ramtwd3BtZGNDZFNjWnhLNDE3T3hMY2FwWVdPdzZuUmpWc0s5YV94SmZpU2xKeldSZWlRS05vNWdES2NPbjRsM3FMZWtuZUJqbW9vdnptM1NoVnFEeHdPUGpJ?oc=5
- 2019-05-28 | media_cloud | Tunisie: les agents de la STEG en grève de deux jours | Publisher: realites.com.tn | https://www.realites.com.tn/2019/05/tunisie-les-agents-de-la-steg-en-greve-de-deux-jours/
- 2019-06-08 | media_cloud | Tunisie: Annulation de la grève des agents de la STEG | Publisher: realites.com.tn | https://www.realites.com.tn/2019/06/tunisie-annulation-de-la-greve-des-agents-de-la-steg/
- 2019-07-10 | media_cloud | Pic de chaleur : après la SONEDE, la STEG appelle à éviter la sur-consommation d'électricité | Publisher: realites.com.tn | https://www.realites.com.tn/2019/07/pic-de-chaleur-apres-la-sonede-la-steg-appelle-a-eviter-la-sur-consommation-delectricite/
- 2019-08-07 | media_cloud | Youssef Chahed inaugure à Tozeur la production d’électricité photovoltaïque de la Station Tozeur 1 et le démarrage de la réalisation de Tozeur 2 | Publisher: tunivisions.net | https://tunivisions.net/28015/youssef-chahed-a-tozeur-inaugure-la-production-delectricite-photovoltaique-de-la-station-tozeur-1-et-le-demarrage-de-la-realisation-de-tozeur-2/
- 2019-05-10 | google_news_rss | Une première depuis 1882 pour la production britannique d’électricité… - Connaissance des Énergies | Publisher: Connaissance des Énergies | https://news.google.com/rss/articles/CBMitgFBVV95cUxNQ3RWXy1vU0J1UWc2U09EN2U3THVqTi1rVzFJd1MtT2lMdkhVMDRiRFNFa1lHTE10ZVJRRUFfNzV1UE5aOXM1TUR6QjhiT0xRQ1hBaDN0Z2NFVHRxcVFMVFJQMWxMa3ZMcEdmaFdvc01fVDYyenpBc2xzcFJ1eWstanFhcnFoMEl6RUZiZ3ZhMkVQc194ZE9QN3B1NkM4V3JzR094Mi1HR3pHWU84VkdfZDVWTmtvZw?oc=5
- 2019-09-03 | media_cloud | Kairouan: 2 établissements scolaires privés de l’électricité pour non paiement des factures de la STEG | Publisher: realites.com.tn | https://www.realites.com.tn/2019/09/kairouan-2-etablissements-scolaires-prives-de-lelectricite-pour-non-paiement-des-factures-de-la-steg/
- 2019-08-12 | media_cloud | Coupures d'électricité au jour de l'Aïd Al Idha : tout sera rétabli ce lundi selon la STEG | Publisher: realites.com.tn | https://www.realites.com.tn/2019/08/coupures-delectricite-au-jour-de-laid-al-idha-tout-sera-retabli-ce-lundi-selon-la-steg/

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

- 2020-03-30 | démarrage du pompage du gaz vers la STEG (leconomistemaghrebin.com) [electricity_sector, fuel_gas_supply] score 0.63  https://www.leconomistemaghrebin.com/2020/03/30/champ-nawara-demararge-pompage-gaz-vers-steg/
- 2020-03-17 | Le paiement des factures d'électricité est disponible en ligne (STEG) (leconomistemaghrebin.com) [electricity_sector] score 0.62  https://www.leconomistemaghrebin.com/2020/03/17/paiement-factures-electricite-disponible-ligne-steg/
- 2020-03-16 | Coronavirus-STEG: Le paiement des factures d'électricité est disponible en ligne (lapresse.tn) [electricity_sector] score 0.61  https://lapresse.tn/53203/covid-19-le-paiement-des-factures-delectricite-est-disponible-en-ligne-steg/
- 2020-01-27 | Avec Tunisie Télécom: Consultation et paiement des factures de la STEG à partir de votre mobile (leaders.com.tn) [electricity_sector] score 0.61  http://www.leaders.com.tn/article/28969-avec-tunisie-telecom-consultation-et-paiement-des-factures-de-la-steg-a-partir-de-votre-mobile
- 2020-01-25 | Avec TUNISIE TELECOM : consultation et paiement des factures de la STEG à partir de votre mobile (realites.com.tn) [electricity_sector] score 0.60  https://www.realites.com.tn/2020/01/avec-tunisie-telecom-consultation-et-paiement-des-factures-de-la-steg-a-partir-de-votre-mobile/
- 2020-01-27 | Avec TUNISIE TELECOM : consultation et paiement des factures de la STEG à partir de votre mobile (tunivisions.net) [electricity_sector] score 0.60  https://tunivisions.net/35915/avec-tunisie-telecom-consultation-et-paiement-des-factures-de-la-steg-a-partir-de-votre-mobile/
- 2020-02-22 | STEG : Des coupures d’électricité prévues pour ce dimanche 23 février 2020 à Sousse (gnet.tn) [electricity_outage, electricity_sector] score 0.58  https://news.gnet.tn/steg-des-coupures-delectricite-prevues-pour-ce-dimanche-23-fevrier-2020-a-sousse/
- 2020-02-28 | Le point sur la production américaine d'électricité en 2019 - Connaissance des Énergies (Connaissance des Énergies) [electricity_sector] score 0.58  https://news.google.com/rss/articles/CBMiqAFBVV95cUxQNTJCNHhCdTNzREJrVFpyNjhpV0phY3VnUUYtNno3cmRiLTBXQTVZb19qRHNHSmVGc1JqN3BxLURFaWlHZWxvVjlDYk54TnZ2Z25iUE91Y1VTT0JVNGlmVnpzQ29rTVZHTjlhdnY1RmRab25icGZJbkx4bmEwUjFaOWJGRHZGMEExbmRBTzlUUG12ak5MRlBMM1kzRk5CN3d4YXdsV2xUeTI?oc=5
- 2020-04-16 | La STEG commence à s’approvisionner en gaz naturel du Champ Nawara (gnet.tn) [electricity_sector, fuel_gas_supply] score 0.56  https://news.gnet.tn/la-steg-commence-a-sapprovisionner-de-gaz-naturel-du-champ-nawara/
- 2020-02-01 | Le PDG de la STEG: "Pas d'augmentation du prix de l'électricité dans le proche avenir" (realites.com.tn) [electricity_sector, prices_economy] score 0.56  https://www.realites.com.tn/2020/02/le-pdg-de-la-steg-pas-daugmentation-du-prix-de-lelectricite-dans-le-proche-avenir/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2019-12-23 | Vers la fin du tarif réglementé de l’électricité pour particuliers ? - Choisir.com (Choisir.com) [law_energy] score 0.51  https://news.google.com/rss/articles/CBMiswFBVV95cUxNa0ZDSXJnSkF0eFlQQWxWLXVXOUtuMDFVb2hzcXppZE1ONTRCcTBYUVktTkZlenBjc1B6QWtCTmk5alg1ZVM3VG9heFRRWndLZWdzR1Ryb0lqT2lsTWtRUWpUcmJ3UzRSXzdHcnBwWV9CRFo3eUlhS3gzeUE0c2xjWmhYY3k5RUFZZ0R2YVlBYmU2Z1h5bzNTcHdPU3BRSXV4bkhfUWp2VnI2NF9URTlFLXR6UQ?oc=5
- headline 2020-05-28 | Tarif Bleu EDF : le Tarif Réglementé de l’électricité en France - Choisir.com (Choisir.com) [law_energy] score 0.51  https://news.google.com/rss/articles/CBMirAFBVV95cUxOTnhnUGNGdFVpZzllWGVIYWNTa0d4dGN5ejhYLU9lV0U4SzlJZGF4MkhDMTRzazdRWGpESlZtdzVQZnR4Y09ndXc0RHlVdkN3TmJNSW91YWZIbHhUM1M4VWg3ZTFiNHNtZVowaFY5bFZ3VkM2RV90M1laR1ZDc0VQbWNHRlNMTVQ4VDlQN1ZoTUN5dlFuaFVEOVAwVnlRakNlVFdiRVp3M2JSdUI2?oc=5
- headline 2020-05-11 | TPN : tout savoir sur le Tarif de première nécessité de l’électricité - Choisir.com (Choisir.com) [law_energy] score 0.50  https://news.google.com/rss/articles/CBMinwFBVV95cUxNb29YRnk1MEpRMEU0VU1NUUoyYkRVN0s4bzdFWlN4RnJUSUpaUWRWYUdTTGNPaVBuQXlwMmphV0FaU19mdy0tSUVYYzgtQzNiYlBJeGVVTkwyMGtQVXFTVDc1MTlsaXhwT2tnV0ExMmI2ZWFmUHpTODJrbVd0cjY1dmx1V2ZtaDlxOFd2Mlp4elRQSEZ2Vm5zU0hLMFRRZkU?oc=5
- headline 2020-04-07 | PRISE EN CHARGE DES FACTURES D’EAU ET D’ÉLECTRICITÉ : Les mises au point du gouvernement - Enqueteplus (Enqueteplus) [regime_politics] score 0.44  https://news.google.com/rss/articles/CBMi4gFBVV95cUxNb3pEOGo4Y3RnUFBIbU9vUlNhdUs2eGZ4MWZLNVk5VU9uM2VOVHlMZmswaEpQRDh4R19vN2F3aU42c0tSQnhtR0FGOVI4ekdQd2Z0ZVlDYm1PNVM2VzdQSG0zZFB6Y01mSVd1NmF0bDY1eEwwU1lQM2twa2tYc1FKR21GZW5hbGEzbjN1YUJ4N0lKRGstNjJZV1ZFQ0Zfa3haeEdwbTJqN3BPQ0FYMWEtOUlCZHBQd3ZqMGVyak9VM0twRTJLQTdRWWNPekFaVkdVeGYyQkFMS043aUtBM0xKdi1B?oc=5
- headline 2020-03-10 | la Tunisie au coeur de la transition énergétique (leconomistemaghrebin.com) [law_energy] score 0.44  https://www.leconomistemaghrebin.com/2020/03/10/allemagne-tunisie-coeur-transition-energetique/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality. Caveats: COVID restrictions overlap this window.


**Retrieved source records**

- 2020-03-30 | media_cloud | démarrage du pompage du gaz vers la STEG | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/03/30/champ-nawara-demararge-pompage-gaz-vers-steg/
- 2020-03-17 | media_cloud | Le paiement des factures d'électricité est disponible en ligne (STEG) | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/03/17/paiement-factures-electricite-disponible-ligne-steg/
- 2020-03-16 | media_cloud | Coronavirus-STEG: Le paiement des factures d'électricité est disponible en ligne | Publisher: lapresse.tn | https://lapresse.tn/53203/covid-19-le-paiement-des-factures-delectricite-est-disponible-en-ligne-steg/
- 2020-01-27 | media_cloud | Avec Tunisie Télécom: Consultation et paiement des factures de la STEG à partir de votre mobile | Publisher: leaders.com.tn | http://www.leaders.com.tn/article/28969-avec-tunisie-telecom-consultation-et-paiement-des-factures-de-la-steg-a-partir-de-votre-mobile
- 2020-01-25 | media_cloud | Avec TUNISIE TELECOM : consultation et paiement des factures de la STEG à partir de votre mobile | Publisher: realites.com.tn | https://www.realites.com.tn/2020/01/avec-tunisie-telecom-consultation-et-paiement-des-factures-de-la-steg-a-partir-de-votre-mobile/
- 2020-01-27 | media_cloud | Avec TUNISIE TELECOM : consultation et paiement des factures de la STEG à partir de votre mobile | Publisher: tunivisions.net | https://tunivisions.net/35915/avec-tunisie-telecom-consultation-et-paiement-des-factures-de-la-steg-a-partir-de-votre-mobile/
- 2020-02-22 | media_cloud | STEG : Des coupures d’électricité prévues pour ce dimanche 23 février 2020 à Sousse | Publisher: gnet.tn | https://news.gnet.tn/steg-des-coupures-delectricite-prevues-pour-ce-dimanche-23-fevrier-2020-a-sousse/
- 2020-02-28 | google_news_rss | Le point sur la production américaine d'électricité en 2019 - Connaissance des Énergies | Publisher: Connaissance des Énergies | https://news.google.com/rss/articles/CBMiqAFBVV95cUxQNTJCNHhCdTNzREJrVFpyNjhpV0phY3VnUUYtNno3cmRiLTBXQTVZb19qRHNHSmVGc1JqN3BxLURFaWlHZWxvVjlDYk54TnZ2Z25iUE91Y1VTT0JVNGlmVnpzQ29rTVZHTjlhdnY1RmRab25icGZJbkx4bmEwUjFaOWJGRHZGMEExbmRBTzlUUG12ak5MRlBMM1kzRk5CN3d4YXdsV2xUeTI?oc=5
- 2020-04-16 | media_cloud | La STEG commence à s’approvisionner en gaz naturel du Champ Nawara | Publisher: gnet.tn | https://news.gnet.tn/la-steg-commence-a-sapprovisionner-de-gaz-naturel-du-champ-nawara/
- 2020-02-01 | media_cloud | Le PDG de la STEG: "Pas d'augmentation du prix de l'électricité dans le proche avenir" | Publisher: realites.com.tn | https://www.realites.com.tn/2020/02/le-pdg-de-la-steg-pas-daugmentation-du-prix-de-lelectricite-dans-le-proche-avenir/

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

- 2020-09-21 | Perspectives de production d'électricité (lapresse.tn) [electricity_sector] score 0.72  https://lapresse.tn/73967/perspectives-de-production-delectricite-integration-des-technologies-des-energies-renouvelables/
- 2020-09-01 | Polémique autour de l’approvisionnement de la STEG en gaz naturel (lapresse.tn) [electricity_sector, fuel_gas_supply] score 0.72  https://lapresse.tn/72257/polemique-autour-de-lapprovisionnement-de-la-steg-en-gaz-naturel-plus-de-bruit-que-de-mal/
- 2020-09-30 | Gabès : Panne technique à la station d’électricité (STEG) de Ghannouch (realites.com.tn) [electricity_outage, electricity_sector] score 0.72  https://www.realites.com.tn/2020/09/gabes-panne-technique-a-la-station-delectricite-steg-de-ghannouch/
- 2020-09-22 | La STEG annonce la reprise en fin d’après-midi, de l'approvisionnement en gaz à Oued Ellil (realites.com.tn) [electricity_sector, fuel_gas_supply] score 0.70  https://www.realites.com.tn/2020/09/la-steg-annonce-la-reprise-en-fin-dapres-midi-de-lapprovisionnement-en-gaz-a-oued-ellil/
- 2020-07-10 | STEG : La réalisation, bientôt, d'une centrale photovoltaïque flottante, aux Berges du Lac de Tunis (lapresse.tn) [electricity_sector] score 0.67  https://lapresse.tn/67710/steg-la-realisation-bientot-dune-centrale-photovoltaique-flottante-aux-berges-du-lac-de-tunis/
- 2020-06-15 | Gaz algérien/Tunisie: réduction de 10% sur l'ancien prix d'achat (leconomistemaghrebin.com) [fuel_gas_supply, prices_economy] score 0.67  https://www.leconomistemaghrebin.com/2020/06/15/gaz-algerien-tunisie-reduction-10-ancien-prix-achat/
- 2020-08-31 | Éventuelle suspension de l’approvisionnement en gaz naturel algérien: le ministère de l'Energie précise (realites.com.tn) [fuel_gas_supply] score 0.66  https://www.realites.com.tn/2020/08/eventuelle-suspension-de-lapprovisionnement-en-gaz-naturel-algerien-le-ministere-de-lenergie-precise/
- 2020-08-31 | Il n’y a aucun problème de ravitaillement de la Tunisie en gaz algérien" (ministère) (gnet.tn) [fuel_gas_supply] score 0.62  https://news.gnet.tn/il-ny-a-aucun-probleme-de-ravitaillement-de-la-tunisie-en-gaz-algerien-ministere/
- 2020-06-11 | Hausse des tarifs de l'électricité, la STEG précise (realites.com.tn) [electricity_sector, law_energy] score 0.58  https://www.realites.com.tn/2020/06/hausse-des-tarifs-de-lelectricite-la-steg-precise/
- 2020-08-31 | La Tunisie rembourse les dettes de la STEG auprès de la compagnie algérienne Sonatrach (realites.com.tn) [electricity_sector, fuel_gas_supply, law_money] score 0.58  https://www.realites.com.tn/2020/08/la-tunisie-rembourse-les-dettes-de-la-steg-aupres-de-la-compagnie-algerienne-sonatrach/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2020-10-20 | Tunisie : Le SNJT rejette l’amendement du décret-loi 116 et n’exclut pas une grève générale (gnet.tn) [law_energy] score 0.68  https://news.gnet.tn/tunisie-le-snjt-rejette-lamendement-du-decret-loi-116-et-nexclut-pas-une-greve-generale/
- headline 2020-08-20 | Le nouveau Casting du gouvernement serait-il la clé de voûte pour sortir de la crise politique en Tunisie? Voix libre ou libre voie? (leaders.com.tn) [regime_politics] score 0.60  http://www.leaders.com.tn/article/30449-le-nouveau-casting-du-gouvernement-serait-il-la-cle-de-voute-pour-sortir-de-la-crise-politique-en-tunisie-voix-libre-ou-libre-voie
- headline 2020-09-23 | Le décret royal sur l'autoconsommation d'électricité relance l'énergie solaire en Espagne - Idealista (Idealista) [law_energy] score 0.58  https://news.google.com/rss/articles/CBMi5AFBVV95cUxOTWRuSTJLekhucWRBTlF3WkNNMXQzMGRhTHc3X19BdkxLVUpFdnhmalN6Q2xoN0lTQUpoc1lpRExCMzJ6MDRVZnVBYjkxei10N0VWWktWWlZJUW1QcWxiNm8wV1FoQzNnRURuRkd2RmRveW1hNFVCNGNNdUM2OUlJRjBMeTRyd242dFV2R1p4QlBwbDBYR01aTWpWLVRoMFZtYW5JODl1S0xGR29zdlFqVGtkc2RIaW54Q1pieWczVklFOWVuMnpPMU91djZxWWdWUmw3WVo0WFgzZm1sOFBSNGFjRmzSAeoBQVVfeXFMUG1idUNQMGN2dm40OW9rVWVLQlV2UGhsSG9iSWwxODZCSFFMRE1Vb1JkYmJPM1J6WmJTazB1dEFJNWZxeWRPcElUVDFzbk14a0tJV0FJWWJBTnBhY3FrTE5na2x1ZkNkd3N5WXA2VFBNMWt2d3dSV0tJSFZKNVRwZXFKVnhlc0hGSlNfZ2tQX2cxenVIdVJDdlJWUWxnTGoxTUZuNUpER05ySzFFaXFzbWo5ajFIdFg4SjBGU2J4T0p4bFV4aXZfd2RZNUlSeE9UQU83S2FPWWxLX1pCNGxqYU42SmpsRXRpU0tB?oc=5
- headline 2020-10-19 | Projet d'amendement du décret-loi 116 : Le coup de pouce de Mechihci à «l'alliance du mal» (kapitalis.com) [law_energy] score 0.54  http://kapitalis.com/tunisie/2020/10/19/projet-damendement-du-decret-loi-116-le-coup-de-pouce-de-mechihci-a-lalliance-du-mal/
- headline 2020-10-19 | Projet d'amendement du décret-loi 116 : Le coup de pouce de Mechichi à «l'alliance du mal» (kapitalis.com) [law_energy] score 0.54  http://kapitalis.com/tunisie/2020/10/19/projet-damendement-du-decret-loi-116-le-coup-de-pouce-de-mechichi-a-lalliance-du-mal/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality. Caveats: COVID restrictions overlap this window.


**Retrieved source records**

- 2020-09-21 | media_cloud | Perspectives de production d'électricité | Publisher: lapresse.tn | https://lapresse.tn/73967/perspectives-de-production-delectricite-integration-des-technologies-des-energies-renouvelables/
- 2020-09-01 | media_cloud | Polémique autour de l’approvisionnement de la STEG en gaz naturel | Publisher: lapresse.tn | https://lapresse.tn/72257/polemique-autour-de-lapprovisionnement-de-la-steg-en-gaz-naturel-plus-de-bruit-que-de-mal/
- 2020-09-30 | media_cloud | Gabès : Panne technique à la station d’électricité (STEG) de Ghannouch | Publisher: realites.com.tn | https://www.realites.com.tn/2020/09/gabes-panne-technique-a-la-station-delectricite-steg-de-ghannouch/
- 2020-09-22 | media_cloud | La STEG annonce la reprise en fin d’après-midi, de l'approvisionnement en gaz à Oued Ellil | Publisher: realites.com.tn | https://www.realites.com.tn/2020/09/la-steg-annonce-la-reprise-en-fin-dapres-midi-de-lapprovisionnement-en-gaz-a-oued-ellil/
- 2020-07-10 | media_cloud | STEG : La réalisation, bientôt, d'une centrale photovoltaïque flottante, aux Berges du Lac de Tunis | Publisher: lapresse.tn | https://lapresse.tn/67710/steg-la-realisation-bientot-dune-centrale-photovoltaique-flottante-aux-berges-du-lac-de-tunis/
- 2020-06-15 | media_cloud | Gaz algérien/Tunisie: réduction de 10% sur l'ancien prix d'achat | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/06/15/gaz-algerien-tunisie-reduction-10-ancien-prix-achat/
- 2020-08-31 | media_cloud | Éventuelle suspension de l’approvisionnement en gaz naturel algérien: le ministère de l'Energie précise | Publisher: realites.com.tn | https://www.realites.com.tn/2020/08/eventuelle-suspension-de-lapprovisionnement-en-gaz-naturel-algerien-le-ministere-de-lenergie-precise/
- 2020-08-31 | media_cloud | Il n’y a aucun problème de ravitaillement de la Tunisie en gaz algérien" (ministère) | Publisher: gnet.tn | https://news.gnet.tn/il-ny-a-aucun-probleme-de-ravitaillement-de-la-tunisie-en-gaz-algerien-ministere/
- 2020-06-11 | media_cloud | Hausse des tarifs de l'électricité, la STEG précise | Publisher: realites.com.tn | https://www.realites.com.tn/2020/06/hausse-des-tarifs-de-lelectricite-la-steg-precise/
- 2020-08-31 | media_cloud | La Tunisie rembourse les dettes de la STEG auprès de la compagnie algérienne Sonatrach | Publisher: realites.com.tn | https://www.realites.com.tn/2020/08/la-tunisie-rembourse-les-dettes-de-la-steg-aupres-de-la-compagnie-algerienne-sonatrach/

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

- 2021-08-11 | Tunisie : La Consommation d’électricité atteint son pic, la STEG recommande la rationalisation et une climatisation à 26° (gnet.tn) [electricity_sector] score 0.70  https://news.gnet.tn/tunisie-la-consommation-delectricite-atteint-son-pic-la-steg-recommande-la-rationalisation-et-une-climatisation-a-26/
- 2021-03-15 | Production électricité : mix énergétique, modes production, tout savoir - Choisir.com (Choisir.com) [electricity_sector] score 0.60  https://news.google.com/rss/articles/CBMitwFBVV95cUxNYThOZndRT1hPOWdTMVA3M3g2a01SWTE2alNRMzd1LTUweTlmMHpKT095RkJmSTg0S2ZxMkNYZHA0SUYtS3RhbjVtVUhmMnVUUmdKbDktV0dFVUU1OVE5TjFid0Fic0p6NGFWNVJkdUp3T0U2M0ZFd3V0dXgwNFJ6TU1NekNSSkFvVXdiUFpMTEdnWUpTV2pBUWNremJsSU5SalZwcWFzd2FCcFp0N0NjYndMSkNaX1k?oc=5
- 2021-04-08 | La sortie du charbon pour la production d’électricité en Allemagne - Connaissance des Énergies (Connaissance des Énergies) [electricity_sector] score 0.57  https://news.google.com/rss/articles/CBMisgFBVV95cUxNSFJVc0lFSWptdFU0LTdON2UtYV9mM3dqT1d6cnlFYTlWT19Ec3RHemJPYVhEZFBtRXZ0MjAtUzZjVTRJVEtNR0s2UExicm5MUlhxXzhUb2t5clpaRnZmVU53bi1TQWV4SVFLMGFTY2hNZEJudWpJS1dReFVycHdlMnBERkx4RHc1M1V3blpnTFgxV2w2d1Y1c0dxT2Ytd2JyeHpSZWxUZ3BoWUxpYl9wbXFn?oc=5
- 2021-08-10 | Tunisie - Canicule : Enregistrement d'un pic de consommation de l'électricité (kapitalis.com) [electricity_sector, heat_cold] score 0.57  http://kapitalis.com/tunisie/2021/08/10/tunisie-canicule-enregistrement-dun-pic-de-consommation-de-lelectricite/
- 2021-03-03 | Dans le bilan RTE de la production d'électricité en 2020, l’éolien a le vent en poupe - L'Usine Nouvelle (L'Usine Nouvelle) [electricity_sector] score 0.54  https://news.google.com/rss/articles/CBMinAFBVV95cUxQOWhsWk5vSzJIQy1CbmN4MWR3NHp5cFRhTk5GNGkxWGZtNm9Ta1ZnVTlXclhrenYzZnV3VHF5UlpwcWd2cFhZeXJ3QktpMmhJNHpkSVc1c1FFei1xWTl2QUJITTNScnNMV0hNR1RrbFlwN0RiMUptTzFwNU0wWG1XRmZIZlE2UGwyM3VGZnlud2VGOG1mYWZnbUNkOWw?oc=5
- 2021-04-06 | La sortie du charbon pour la production d’électricité en Allemagne : un modèle pour l’Europe - l'Institut français des relations internationales (IFRI) (l'Institut français des relations internationales (IFRI)) [electricity_sector] score 0.54  https://news.google.com/rss/articles/CBMiuwFBVV95cUxQX3YzT0FWN3poaDNiU3YzTVUzQmFTa2ZPNF96T2I0OXk1dmxycFBTNjZTaVRIRWdZQWFtR2JfdnllajZLdTg3ZlNBZVhfYUNKVUVmSm9QRzJqenRYMHFHdmxFMzlMLWRoSkFSVTVGZkJoMURwQVFIZklnQUZpRUtHUUxoNElnbkZXYmJpZEp4eTdGTkNEc0dWZW5Wak1TNjd6aTdXMlpUZEdaRGN6azNleEg3SlQwMzkzOXVZ?oc=5
- 2021-06-03 | Rapport d'information déposé par la commission des affaires européennes sur l’évolution du cadre juridique européen applicable à la production d’électricité (Mme Sabine Thillaye), n° 4218 - 15e législature - Assemblée nationale (Assemblée nationale) [electricity_sector] score 0.54  https://news.google.com/rss/articles/CBMie0FVX3lxTE1YRnJKTGdySUFQazBLeDR1aGVjd3E4dWNSNE9qb1oyZVNkVUtpNHo4Zi11UVVLMVhjM1RsbzlydWpZd2pydjU2U1piWVBTWXdSV3ZqSGJNUU5EM3Y1eG1VS1RfZEhNdG8xNm9wSGQ2c2ZHTDI2X2xLM3NSaw?oc=5
- 2021-03-02 | L’ONU plaide pour l’élimination progressive de la production d’électricité à partir du charbon - UN News (UN News) [electricity_sector] score 0.52  https://news.google.com/rss/articles/CBMiV0FVX3lxTFBzbGVzN29ZbmV5QkhCMDNTMUNHa2xUbmRXbUg0N0FhN2hoNTUxdTB1WkcwdmQ2cFdGd3pIS1RlZzJJUHJjNy1UbHdReWxVdC1sdWdicmpvTQ?oc=5
- 2021-08-28 | Pour la première fois, la production mondiale d'électricité par le solaire ou l'éolien dépasse celle du nucléaire - NeozOne (NeozOne) [electricity_sector] score 0.51  https://news.google.com/rss/articles/CBMivgFBVV95cUxQUnk0bkJZUHctekVQcVBISUw2M3BjMGJoWVNod1VWY0dmQmozTWFrbzFBdnFuUzRTeW5BRjZVLTBPMW93R1Bndk5zSmFMaUZsdWxYdGYzTDBfU2xveFJ0Zy1pU2dNV29QUzViNkRWeGRRV1FUamxFWnRKb2o1TXdZT21kYXpCNWhnTm5pYjd2ZEYyMjZWQnAxUWxRNnk5eGFyc0laUURTOGRoR1MtNG80Y0syT3FiZjNydDVqRVd3?oc=5
- 2021-08-09 | Tunisie : Longue coupure d’électricité ce lundi au quartier des Jardins d’El-Menzah I (gnet.tn) [electricity_outage, electricity_sector] score 0.50  https://news.gnet.tn/tunisie-longue-coupure-delectricite-ce-lundi-au-quartier-des-jardins-del-menzah-i/

**Policy, law and regime**
- 2021-07-25 [regime] President suspends parliament and dismisses government (reference list, UNVERIFIED)
- headline 2021-07-10 | Photovoltaïque : Des acteurs de la filière "inquiets" après la baisse de la subvention accordée aux équipements PV (lapresse.tn) [law_money] score 0.42  https://lapresse.tn/102859/photovoltaique-des-acteurs-de-la-filiere-inquiets-apres-la-baisse-de-la-subvention-accordee-aux-equipements-pv/
- headline 2021-04-14 | Tunisie : Après "l’incursion de la police dans les locaux de la TAP, poursuite du sit-in et boycott des activités du gouvernement" (Syndicats) (gnet.tn) [regime_politics] score 0.42  https://news.gnet.tn/tunisie-apres-lincursion-de-la-police-dans-les-locaux-de-la-tap-poursuite-du-sit-in-et-boycott-des-activites-du-gouvernement-syndicats/
- headline 2021-07-03 | Photovoltaïque: «Sans subvention la filière se porterait mieux » (leconomistemaghrebin.com) [law_money] score 0.41  https://www.leconomistemaghrebin.com/2021/07/03/photovoltaique-sans-subvention-la-filiere-se-porterait-mieux-ali-kanzari-president-de-la-cspv/
- headline 2021-06-03 | Pour l’accélération du déploiement des énergies renouvelables en Tunisie (kapitalis.com) [law_energy] score 0.38  http://kapitalis.com/tunisie/2021/06/03/pour-lacceleration-du-deploiement-des-energies-renouvelables-en-tunisie/
- headline 2021-06-10 | Tunisie : Des députés de différents blocs parlementaires expriment leur solidarité avec Nabil Karoui (gnet.tn) [regime_politics] score 0.37  https://news.gnet.tn/tunisie-des-deputes-de-differents-blocs-parlementaires-expriment-leur-solidarite-avec-nabil-karoui/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2021-08-11 | media_cloud | Tunisie : La Consommation d’électricité atteint son pic, la STEG recommande la rationalisation et une climatisation à 26° | Publisher: gnet.tn | https://news.gnet.tn/tunisie-la-consommation-delectricite-atteint-son-pic-la-steg-recommande-la-rationalisation-et-une-climatisation-a-26/
- 2021-03-15 | google_news_rss | Production électricité : mix énergétique, modes production, tout savoir - Choisir.com | Publisher: Choisir.com | https://news.google.com/rss/articles/CBMitwFBVV95cUxNYThOZndRT1hPOWdTMVA3M3g2a01SWTE2alNRMzd1LTUweTlmMHpKT095RkJmSTg0S2ZxMkNYZHA0SUYtS3RhbjVtVUhmMnVUUmdKbDktV0dFVUU1OVE5TjFid0Fic0p6NGFWNVJkdUp3T0U2M0ZFd3V0dXgwNFJ6TU1NekNSSkFvVXdiUFpMTEdnWUpTV2pBUWNremJsSU5SalZwcWFzd2FCcFp0N0NjYndMSkNaX1k?oc=5
- 2021-04-08 | google_news_rss | La sortie du charbon pour la production d’électricité en Allemagne - Connaissance des Énergies | Publisher: Connaissance des Énergies | https://news.google.com/rss/articles/CBMisgFBVV95cUxNSFJVc0lFSWptdFU0LTdON2UtYV9mM3dqT1d6cnlFYTlWT19Ec3RHemJPYVhEZFBtRXZ0MjAtUzZjVTRJVEtNR0s2UExicm5MUlhxXzhUb2t5clpaRnZmVU53bi1TQWV4SVFLMGFTY2hNZEJudWpJS1dReFVycHdlMnBERkx4RHc1M1V3blpnTFgxV2w2d1Y1c0dxT2Ytd2JyeHpSZWxUZ3BoWUxpYl9wbXFn?oc=5
- 2021-08-10 | media_cloud | Tunisie - Canicule : Enregistrement d'un pic de consommation de l'électricité | Publisher: kapitalis.com | http://kapitalis.com/tunisie/2021/08/10/tunisie-canicule-enregistrement-dun-pic-de-consommation-de-lelectricite/
- 2021-03-03 | google_news_rss | Dans le bilan RTE de la production d'électricité en 2020, l’éolien a le vent en poupe - L'Usine Nouvelle | Publisher: L'Usine Nouvelle | https://news.google.com/rss/articles/CBMinAFBVV95cUxQOWhsWk5vSzJIQy1CbmN4MWR3NHp5cFRhTk5GNGkxWGZtNm9Ta1ZnVTlXclhrenYzZnV3VHF5UlpwcWd2cFhZeXJ3QktpMmhJNHpkSVc1c1FFei1xWTl2QUJITTNScnNMV0hNR1RrbFlwN0RiMUptTzFwNU0wWG1XRmZIZlE2UGwyM3VGZnlud2VGOG1mYWZnbUNkOWw?oc=5
- 2021-04-06 | google_news_rss | La sortie du charbon pour la production d’électricité en Allemagne : un modèle pour l’Europe - l'Institut français des relations internationales (IFRI) | Publisher: l'Institut français des relations internationales (IFRI) | https://news.google.com/rss/articles/CBMiuwFBVV95cUxQX3YzT0FWN3poaDNiU3YzTVUzQmFTa2ZPNF96T2I0OXk1dmxycFBTNjZTaVRIRWdZQWFtR2JfdnllajZLdTg3ZlNBZVhfYUNKVUVmSm9QRzJqenRYMHFHdmxFMzlMLWRoSkFSVTVGZkJoMURwQVFIZklnQUZpRUtHUUxoNElnbkZXYmJpZEp4eTdGTkNEc0dWZW5Wak1TNjd6aTdXMlpUZEdaRGN6azNleEg3SlQwMzkzOXVZ?oc=5
- 2021-06-03 | google_news_rss | Rapport d'information déposé par la commission des affaires européennes sur l’évolution du cadre juridique européen applicable à la production d’électricité (Mme Sabine Thillaye), n° 4218 - 15e législature - Assemblée nationale | Publisher: Assemblée nationale | https://news.google.com/rss/articles/CBMie0FVX3lxTE1YRnJKTGdySUFQazBLeDR1aGVjd3E4dWNSNE9qb1oyZVNkVUtpNHo4Zi11UVVLMVhjM1RsbzlydWpZd2pydjU2U1piWVBTWXdSV3ZqSGJNUU5EM3Y1eG1VS1RfZEhNdG8xNm9wSGQ2c2ZHTDI2X2xLM3NSaw?oc=5
- 2021-03-02 | google_news_rss | L’ONU plaide pour l’élimination progressive de la production d’électricité à partir du charbon - UN News | Publisher: UN News | https://news.google.com/rss/articles/CBMiV0FVX3lxTFBzbGVzN29ZbmV5QkhCMDNTMUNHa2xUbmRXbUg0N0FhN2hoNTUxdTB1WkcwdmQ2cFdGd3pIS1RlZzJJUHJjNy1UbHdReWxVdC1sdWdicmpvTQ?oc=5
- 2021-08-28 | google_news_rss | Pour la première fois, la production mondiale d'électricité par le solaire ou l'éolien dépasse celle du nucléaire - NeozOne | Publisher: NeozOne | https://news.google.com/rss/articles/CBMivgFBVV95cUxQUnk0bkJZUHctekVQcVBISUw2M3BjMGJoWVNod1VWY0dmQmozTWFrbzFBdnFuUzRTeW5BRjZVLTBPMW93R1Bndk5zSmFMaUZsdWxYdGYzTDBfU2xveFJ0Zy1pU2dNV29QUzViNkRWeGRRV1FUamxFWnRKb2o1TXdZT21kYXpCNWhnTm5pYjd2ZEYyMjZWQnAxUWxRNnk5eGFyc0laUURTOGRoR1MtNG80Y0syT3FiZjNydDVqRVd3?oc=5
- 2021-08-09 | media_cloud | Tunisie : Longue coupure d’électricité ce lundi au quartier des Jardins d’El-Menzah I | Publisher: gnet.tn | https://news.gnet.tn/tunisie-longue-coupure-delectricite-ce-lundi-au-quartier-des-jardins-del-menzah-i/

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

- 2022-05-16 | Tunisie : Oui à la production de l'électricité à partir des énergies renouvelables, non à la privatisation de certaines activités de la STEG (gnet.tn) [electricity_sector, law_energy] score 0.82  https://news.gnet.tn/tunisie-oui-a-la-production-de-lelectricite-a-partir-des-energies-renouvelables-non-a-la-privatisation-de-certaines-activites-de-la-steg/
- 2022-05-19 | La Tunisie menacée de rupture d'approvisionnement en gaz algérien (Précisions de la ministre) (gnet.tn) [fuel_gas_supply] score 0.80  https://news.gnet.tn/la-tunisie-menacee-de-rupture-dapprovisionnement-par-le-gaz-algerien-precisions-de-la-ministre/
- 2022-05-16 | Tunisie : La STEG décide une augmentation des tarifs de l’électricité et du gaz (gnet.tn) [electricity_sector, fuel_gas_supply, law_energy] score 0.78  https://news.gnet.tn/tunisie-la-steg-decide-une-augmentation-des-tarifs-de-lelectricite-et-du-gaz/
- 2022-05-16 | Tunisie : La Steg explique la nouvelle hausse des prix du gaz et de l'électricité (kapitalis.com) [electricity_sector, fuel_gas_supply, prices_economy] score 0.77  https://kapitalis.com/tunisie/2022/05/16/tunisie-la-steg-explique-la-nouvelle-hausse-des-prix-du-gaz-et-de-lelectricite/
- 2022-06-04 | Tunisie : Coupures d’électricité, dimanche 5 juin 2022, dans 3 gouvernorats (Steg) (kapitalis.com) [electricity_outage, electricity_sector] score 0.72  https://kapitalis.com/tunisie/2022/06/04/tunisie-coupures-delectricite-dimanche-5-juin-2022-dans-3-gouvernorats-steg/
- 2022-06-11 | Tunisie : la Steg annonce une coupure d'électricité dimanche à Monastir (kapitalis.com) [electricity_outage, electricity_sector] score 0.71  https://kapitalis.com/tunisie/2022/06/11/tunisie-la-steg-annonce-une-coupure-delectricite-dimanche-a-monastir/
- 2022-02-05 | Tunisie-Steg : Coupures d’électricité, dimanche 6 février, dans 3 gouvernorats (kapitalis.com) [electricity_outage, electricity_sector] score 0.71  http://kapitalis.com/tunisie/2022/02/05/tunisie-steg-coupures-delectricite-dimanche-6-fevrier-dans-3-gouvernorats/
- 2022-05-15 | STEG : Augmentation des tarifs du gaz naturel et de l’électricité (lapresse.tn) [electricity_sector, fuel_gas_supply, law_energy] score 0.70  https://lapresse.tn/130449/steg-augmentation-des-tarifs-du-gaz-naturel-et-de-lelectricite/
- 2022-07-06 | Tunisie : la centrale solaire de Tataouine bientôt raccordée au réseau de la Steg (kapitalis.com) [electricity_sector] score 0.70  https://kapitalis.com/tunisie/2022/07/06/tunisie-la-centrale-solaire-de-tataouine-bientot-raccordee-au-reseau-de-la-steg/
- 2022-05-15 | La STEG annonce une nouvelle augmentation des factures de gaz et d’électricité (realites.com.tn) [electricity_sector, fuel_gas_supply] score 0.69  https://www.realites.com.tn/2022/05/la-steg-annonce-une-nouvelle-augmentation-des-factures-de-gaz-et-delectricite/

**Policy, law and regime**
- 2022-07-25 [regime] Constitutional referendum (reference list, UNVERIFIED)
- headline 2022-06-11 | Tunisie : Taboubi continue de torpiller le projet d'accord avec le FMI (kapitalis.com) [law_money] score 0.55  https://kapitalis.com/tunisie/2022/06/11/tunisie-taboubi-continue-de-torpiller-le-projet-daccord-avec-le-fmi/
- headline 2022-02-13 | Tunisie : Kaïs Saïed ne recule pas et signe de décret portant création du CSPM (kapitalis.com) [law_energy] score 0.52  http://kapitalis.com/tunisie/2022/02/13/tunisie-kais-saied-ne-recule-pas-et-signe-de-decret-portant-creation-du-cspm/
- headline 2022-05-16 | Tunisie : La STEG décide une augmentation des tarifs de l’électricité et du gaz (gnet.tn) [law_energy] score 0.52  https://news.gnet.tn/tunisie-la-steg-decide-une-augmentation-des-tarifs-de-lelectricite-et-du-gaz/
- headline 2022-07-21 | Un décret pour couper l'électricité des particuliers cet hiver est-il à l'étude ? - TF1 Info (TF1 Info) [law_energy] score 0.51  https://news.google.com/rss/articles/CBMi4AFBVV95cUxOX1o1Rk42cVUxcVZ4YUUwR2tUTzF6ZmhzUEJ2cGpsUEN2NktYUG1GSElNMlhhRUU1bGRmSm9uNXUzQlo2VGVxbzhLR0xvUVNjQlZldDVIMGVHQVVMdXIzZEVZRWUwU3JBUVdrcVUyMEFsZmlCRWQxMklmcDFhTXQ4V0hfNjNEMklieFRGdVdWRGRJQm5BVEpUN3d4elRiR3B0UUY3NTk5RnQxcGFTMWUzY1BCSkdBaHZtMHQzbENxRC1GNEcteTNUd09vUU5LUGxhcjBOdTRrVlFsaXUxSEZVTw?oc=5
- headline 2022-06-09 | Tunisie : Hmaïdi annonce le prolongement de la grève d'une deuxième semaine, si le décret présidentiel n'est pas annulé (gnet.tn) [law_energy] score 0.50  https://news.gnet.tn/tunisie-hmaidi-annonce-le-prolongement-de-la-greve-dune-deuxieme-semaine-si-le-decret-presidentiel-nest-pas-annule/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2022-05-16 | media_cloud | Tunisie : Oui à la production de l'électricité à partir des énergies renouvelables, non à la privatisation de certaines activités de la STEG | Publisher: gnet.tn | https://news.gnet.tn/tunisie-oui-a-la-production-de-lelectricite-a-partir-des-energies-renouvelables-non-a-la-privatisation-de-certaines-activites-de-la-steg/
- 2022-05-19 | media_cloud | La Tunisie menacée de rupture d'approvisionnement en gaz algérien (Précisions de la ministre) | Publisher: gnet.tn | https://news.gnet.tn/la-tunisie-menacee-de-rupture-dapprovisionnement-par-le-gaz-algerien-precisions-de-la-ministre/
- 2022-05-16 | media_cloud | Tunisie : La STEG décide une augmentation des tarifs de l’électricité et du gaz | Publisher: gnet.tn | https://news.gnet.tn/tunisie-la-steg-decide-une-augmentation-des-tarifs-de-lelectricite-et-du-gaz/
- 2022-05-16 | media_cloud | Tunisie : La Steg explique la nouvelle hausse des prix du gaz et de l'électricité | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/05/16/tunisie-la-steg-explique-la-nouvelle-hausse-des-prix-du-gaz-et-de-lelectricite/
- 2022-06-04 | media_cloud | Tunisie : Coupures d’électricité, dimanche 5 juin 2022, dans 3 gouvernorats (Steg) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/06/04/tunisie-coupures-delectricite-dimanche-5-juin-2022-dans-3-gouvernorats-steg/
- 2022-06-11 | media_cloud | Tunisie : la Steg annonce une coupure d'électricité dimanche à Monastir | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/06/11/tunisie-la-steg-annonce-une-coupure-delectricite-dimanche-a-monastir/
- 2022-02-05 | media_cloud | Tunisie-Steg : Coupures d’électricité, dimanche 6 février, dans 3 gouvernorats | Publisher: kapitalis.com | http://kapitalis.com/tunisie/2022/02/05/tunisie-steg-coupures-delectricite-dimanche-6-fevrier-dans-3-gouvernorats/
- 2022-05-15 | media_cloud | STEG : Augmentation des tarifs du gaz naturel et de l’électricité | Publisher: lapresse.tn | https://lapresse.tn/130449/steg-augmentation-des-tarifs-du-gaz-naturel-et-de-lelectricite/
- 2022-07-06 | media_cloud | Tunisie : la centrale solaire de Tataouine bientôt raccordée au réseau de la Steg | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2022/07/06/tunisie-la-centrale-solaire-de-tataouine-bientot-raccordee-au-reseau-de-la-steg/
- 2022-05-15 | media_cloud | La STEG annonce une nouvelle augmentation des factures de gaz et d’électricité | Publisher: realites.com.tn | https://www.realites.com.tn/2022/05/la-steg-annonce-une-nouvelle-augmentation-des-factures-de-gaz-et-delectricite/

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

- 2023-08-15 | Tunisie : baisse de la production globale d’électricité (-8%) (kapitalis.com) [electricity_sector] score 0.79  https://kapitalis.com/tunisie/2023/08/15/tunisie-baisse-de-la-production-globale-delectricite-8/
- 2023-07-15 | Tunisie: la production d’électricité a baissé de 5% (leconomistemaghrebin.com) [electricity_sector] score 0.75  https://www.leconomistemaghrebin.com/2023/07/15/tunisie-la-production-delectricite-a-baisse-de-5/
- 2023-04-09 | Tunisie : la Steg affirme payer toutes ses importations de gaz algériens (kapitalis.com) [electricity_sector, fuel_gas_supply] score 0.74  https://kapitalis.com/tunisie/2023/04/09/tunisie-la-steg-affirme-payer-toutes-ses-importations-de-gaz-algeriens/
- 2023-04-03 | Tunisie : Octroi d'une autorisation pour la production de l'électricité à partir de l'énergie photovoltaïque à Sidi Bouzid (gnet.tn) [electricity_sector] score 0.67  https://news.gnet.tn/tunisie-octroi-dune-autorisation-pour-la-production-de-lelectricite-a-partir-de-lenergie-photovoltaique-a-sidi-bouzid/
- 2023-08-15 | Tunisie : baisse de la production et de la demande de gaz et de pétrole (kapitalis.com) [fuel_gas_supply] score 0.67  https://kapitalis.com/tunisie/2023/08/15/tunisie-baisse-de-la-production-et-de-la-demande-de-gaz-et-de-petrole/
- 2023-07-20 | Coupure d'électricité et sur-consommation: la solution de la STEG (realites.com.tn) [electricity_outage, electricity_sector] score 0.65  https://realites.com.tn/fr/coupure-delectricite-et-sur-consommation-la-solution-de-la-steg/
- 2023-07-09 | STEG: La Tunisie a connu samedi son 1er pic de consommation électrique de l'été (lapresse.tn) [electricity_sector] score 0.63  https://lapresse.tn/162884/la-tunisie-a-connu-samedi-son-1er-pic-de-consommation-electrique-de-lete-steg/
- 2023-08-14 | La production tunisienne de pétrole et de gaz en baisse (leconomistemaghrebin.com) [fuel_gas_supply] score 0.62  https://www.leconomistemaghrebin.com/2023/08/14/tunisie-seulement-784-kt-de-production-de-petrole-brut/
- 2023-07-10 | STEG : premier pic de demande d'électricité de la saison enregistré (realites.com.tn) [electricity_sector] score 0.61  https://realites.com.tn/fr/steg-premier-pic-de-demande-delectricite-de-la-saison-enregistre/
- 2023-03-04 | STEG: Coupures d'électricité à prévoir ce dimanche dans plusieurs régions (gnet.tn) [electricity_outage, electricity_sector] score 0.59  https://news.gnet.tn/steg-coupures-delectricite-a-prevoir-ce-dimanche-dans-plusieurs-regions/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2023-06-23 | Accord entre la Tunisie et le FMI sur un programme de réformes "juste" (leconomistemaghrebin.com) [law_money] score 0.55  https://www.leconomistemaghrebin.com/2023/06/23/accord-entre-la-tunisie-et-le-fmi-sur-un-programme-de-reformes-juste/
- headline 2023-04-26 | La Tunisie a de bonnes raisons de rejeter l’accord avec le FMI (kapitalis.com) [law_money] score 0.55  https://kapitalis.com/tunisie/2023/04/26/la-tunisie-a-de-bonnes-raisons-de-rejeter-laccord-avec-le-fmi/
- headline 2023-06-22 | Tunisie: 9,8 milliards de dinars évités grâce à la maîtrise de l'énergie en 12 ans (leconomistemaghrebin.com) [law_money] score 0.54  https://www.leconomistemaghrebin.com/2023/06/22/tunisie-98-milliards-de-dinars-evites-grace-a-la-maitrise-de-lenergie-en-12-ans/
- headline 2023-04-10 | Tunisie : Chebbi critique les déclarations du chef de l'Etat sur le FMI, et avertit contre "un effondrement imminent" (gnet.tn) [law_money] score 0.53  https://news.gnet.tn/tunisie-chebbi-critique-les-declarations-du-chef-de-letat-sur-le-fmi-et-avertit-contre-un-effondrement-imminent/
- headline 2023-04-11 | Le FMI ne ferme pas la porte devant la Tunisie (kapitalis.com) [law_money] score 0.52  https://kapitalis.com/tunisie/2023/04/11/le-fmi-ne-ferme-pas-la-porte-devant-la-tunisie/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2023-08-15 | media_cloud | Tunisie : baisse de la production globale d’électricité (-8%) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2023/08/15/tunisie-baisse-de-la-production-globale-delectricite-8/
- 2023-07-15 | media_cloud | Tunisie: la production d’électricité a baissé de 5% | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2023/07/15/tunisie-la-production-delectricite-a-baisse-de-5/
- 2023-04-09 | media_cloud | Tunisie : la Steg affirme payer toutes ses importations de gaz algériens | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2023/04/09/tunisie-la-steg-affirme-payer-toutes-ses-importations-de-gaz-algeriens/
- 2023-04-03 | media_cloud | Tunisie : Octroi d'une autorisation pour la production de l'électricité à partir de l'énergie photovoltaïque à Sidi Bouzid | Publisher: gnet.tn | https://news.gnet.tn/tunisie-octroi-dune-autorisation-pour-la-production-de-lelectricite-a-partir-de-lenergie-photovoltaique-a-sidi-bouzid/
- 2023-08-15 | media_cloud | Tunisie : baisse de la production et de la demande de gaz et de pétrole | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2023/08/15/tunisie-baisse-de-la-production-et-de-la-demande-de-gaz-et-de-petrole/
- 2023-07-20 | media_cloud | Coupure d'électricité et sur-consommation: la solution de la STEG | Publisher: realites.com.tn | https://realites.com.tn/fr/coupure-delectricite-et-sur-consommation-la-solution-de-la-steg/
- 2023-07-09 | media_cloud | STEG: La Tunisie a connu samedi son 1er pic de consommation électrique de l'été | Publisher: lapresse.tn | https://lapresse.tn/162884/la-tunisie-a-connu-samedi-son-1er-pic-de-consommation-electrique-de-lete-steg/
- 2023-08-14 | media_cloud | La production tunisienne de pétrole et de gaz en baisse | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2023/08/14/tunisie-seulement-784-kt-de-production-de-petrole-brut/
- 2023-07-10 | media_cloud | STEG : premier pic de demande d'électricité de la saison enregistré | Publisher: realites.com.tn | https://realites.com.tn/fr/steg-premier-pic-de-demande-delectricite-de-la-saison-enregistre/
- 2023-03-04 | media_cloud | STEG: Coupures d'électricité à prévoir ce dimanche dans plusieurs régions | Publisher: gnet.tn | https://news.gnet.tn/steg-coupures-delectricite-a-prevoir-ce-dimanche-dans-plusieurs-regions/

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

- 2023-08-15 | Tunisie : baisse de la production globale d’électricité (-8%) (kapitalis.com) [electricity_sector] score 0.79  https://kapitalis.com/tunisie/2023/08/15/tunisie-baisse-de-la-production-globale-delectricite-8/
- 2023-07-15 | Tunisie: la production d’électricité a baissé de 5% (leconomistemaghrebin.com) [electricity_sector] score 0.75  https://www.leconomistemaghrebin.com/2023/07/15/tunisie-la-production-delectricite-a-baisse-de-5/
- 2023-09-21 | Blackout: le réseau électrique algérien au secours de la STEG (realites.com.tn) [electricity_outage, electricity_sector, fuel_gas_supply] score 0.71  https://realites.com.tn/fr/blackout-le-reseau-electrique-algerien-au-secours-de-la-steg/
- 2023-09-22 | Tunisie : Le PDG de la STEG explique les vraies raisons de la panne électrique du mercredi 20 septembre (gnet.tn) [electricity_outage, electricity_sector] score 0.70  https://news.gnet.tn/tunisie-le-pdg-de-la-steg-explique-les-vraies-raisons-de-la-panne-electrique-du-mercredi-20-septembre/
- 2023-08-15 | Tunisie : baisse de la production et de la demande de gaz et de pétrole (kapitalis.com) [fuel_gas_supply] score 0.67  https://kapitalis.com/tunisie/2023/08/15/tunisie-baisse-de-la-production-et-de-la-demande-de-gaz-et-de-petrole/
- 2023-09-20 | Tunisie : La panne électrique est due à des raisons techniques, et n'a rien à voir avec une quelconque explosion (responsable de la STEG) (gnet.tn) [electricity_outage, electricity_sector] score 0.67  https://news.gnet.tn/tunisie-la-panne-electrique-est-due-a-des-raisons-techniques-et-na-rien-a-voir-avec-une-quelconque-explosion-steg/
- 2023-09-20 | La Steg et l’alternative énergétique en Tunisie (kapitalis.com) [electricity_sector] score 0.66  https://kapitalis.com/tunisie/2023/09/20/la-steg-et-lalternative-energetique-en-tunisie/
- 2023-07-20 | Coupure d'électricité et sur-consommation: la solution de la STEG (realites.com.tn) [electricity_outage, electricity_sector] score 0.65  https://realites.com.tn/fr/coupure-delectricite-et-sur-consommation-la-solution-de-la-steg/
- 2023-07-09 | STEG: La Tunisie a connu samedi son 1er pic de consommation électrique de l'été (lapresse.tn) [electricity_sector] score 0.63  https://lapresse.tn/162884/la-tunisie-a-connu-samedi-son-1er-pic-de-consommation-electrique-de-lete-steg/
- 2023-09-22 | L’énergie solaire pour la production de l’hydrogène vert en Tunisie (kapitalis.com) [untagged] score 0.62  https://kapitalis.com/tunisie/2023/09/22/lenergie-solaire-pour-la-production-de-lhydrogene-vert-en-tunisie/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2023-06-23 | Accord entre la Tunisie et le FMI sur un programme de réformes "juste" (leconomistemaghrebin.com) [law_money] score 0.55  https://www.leconomistemaghrebin.com/2023/06/23/accord-entre-la-tunisie-et-le-fmi-sur-un-programme-de-reformes-juste/
- headline 2023-06-22 | Tunisie: 9,8 milliards de dinars évités grâce à la maîtrise de l'énergie en 12 ans (leconomistemaghrebin.com) [law_money] score 0.54  https://www.leconomistemaghrebin.com/2023/06/22/tunisie-98-milliards-de-dinars-evites-grace-a-la-maitrise-de-lenergie-en-12-ans/
- headline 2023-05-02 | Tunisie : La transition énergétique mise à mal par des difficultés institutionnelles et financières (Expert) (gnet.tn) [law_energy] score 0.43  https://news.gnet.tn/transition-energetique/
- headline 2023-09-19 | Le Liban est à court de cash : l'aide du FMI a disparu ! (realites.com.tn) [law_money] score 0.41  https://realites.com.tn/fr/le-liban-est-a-court-de-cash-laide-du-fmi-a-disparu/
- headline 2023-05-22 | Restructuration imposée par le FMI (lapresse.tn) [law_money] score 0.40  https://lapresse.tn/159013/restructuration-imposee-par-le-fmi-la-steg-sous-lemprise-des-reformes/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2023-08-15 | media_cloud | Tunisie : baisse de la production globale d’électricité (-8%) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2023/08/15/tunisie-baisse-de-la-production-globale-delectricite-8/
- 2023-07-15 | media_cloud | Tunisie: la production d’électricité a baissé de 5% | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2023/07/15/tunisie-la-production-delectricite-a-baisse-de-5/
- 2023-09-21 | media_cloud | Blackout: le réseau électrique algérien au secours de la STEG | Publisher: realites.com.tn | https://realites.com.tn/fr/blackout-le-reseau-electrique-algerien-au-secours-de-la-steg/
- 2023-09-22 | media_cloud | Tunisie : Le PDG de la STEG explique les vraies raisons de la panne électrique du mercredi 20 septembre | Publisher: gnet.tn | https://news.gnet.tn/tunisie-le-pdg-de-la-steg-explique-les-vraies-raisons-de-la-panne-electrique-du-mercredi-20-septembre/
- 2023-08-15 | media_cloud | Tunisie : baisse de la production et de la demande de gaz et de pétrole | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2023/08/15/tunisie-baisse-de-la-production-et-de-la-demande-de-gaz-et-de-petrole/
- 2023-09-20 | media_cloud | Tunisie : La panne électrique est due à des raisons techniques, et n'a rien à voir avec une quelconque explosion (responsable de la STEG) | Publisher: gnet.tn | https://news.gnet.tn/tunisie-la-panne-electrique-est-due-a-des-raisons-techniques-et-na-rien-a-voir-avec-une-quelconque-explosion-steg/
- 2023-09-20 | media_cloud | La Steg et l’alternative énergétique en Tunisie | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2023/09/20/la-steg-et-lalternative-energetique-en-tunisie/
- 2023-07-20 | media_cloud | Coupure d'électricité et sur-consommation: la solution de la STEG | Publisher: realites.com.tn | https://realites.com.tn/fr/coupure-delectricite-et-sur-consommation-la-solution-de-la-steg/
- 2023-07-09 | media_cloud | STEG: La Tunisie a connu samedi son 1er pic de consommation électrique de l'été | Publisher: lapresse.tn | https://lapresse.tn/162884/la-tunisie-a-connu-samedi-son-1er-pic-de-consommation-electrique-de-lete-steg/
- 2023-09-22 | media_cloud | L’énergie solaire pour la production de l’hydrogène vert en Tunisie | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2023/09/22/lenergie-solaire-pour-la-production-de-lhydrogene-vert-en-tunisie/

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

- 2014-08-22 | Tunisie- STEG : coupure d’électricité aux mauvais clients (leconomistemaghrebin.com) [electricity_outage, electricity_sector] score 0.76  http://www.leconomistemaghrebin.com/2014/08/22/tunisie-steg-coupure-delectricite-aux-mauvais-clients/
- 2014-05-25 | Tunisie – Energies : Le PDG de la STEG détaille les augmentations du prix de l’électricité - Webmanagercenter (Webmanagercenter) [electricity_sector, prices_economy] score 0.69  https://news.google.com/rss/articles/CBMi1AFBVV95cUxQdHpMNU1sWEhuT3ZtZ1l4aWRTUXVEX0hTaTNTLTZ3MVlUZ3pZYS1wUWJvSlREczBncjhoT0U0YnRLblQ5TW5LQkxHRjRLTFVkV2tqQ01xVDc3S3ZISEJfckEyZmw4MFZvVG9NdVJWOWxfSURoTVFHM3ozaFJfNUU0SC1jbDlqbzcwYTZaRWpjNlM0MVdwdFJnV2tzRmw4bk5WMG9NaERoOVRYcnVoZC00MksxNjVqZXFtcGZNamlOY2JzZzBPb3Nhd0pheURpZEJTU2l1Nw?oc=5
- 2014-06-14 | Petrofac contrainte d’arrêter sa production en Tunisie (leconomistemaghrebin.com) [untagged] score 0.63  http://www.leconomistemaghrebin.com/2014/06/14/petrofac-contrainte-darreter-sa-production-en-tunisie/
- 2014-05-13 | Tunisie - STEG : recouvrement des factures impayées au sud tunisien (leconomistemaghrebin.com) [electricity_sector] score 0.61  http://www.leconomistemaghrebin.com/2014/05/13/tunisie-steg-recouvrement-impayes-sud/
- 2014-05-03 | Tunisie- STEG : recouvrement de 573,6 MD d'impayés des clients (leconomistemaghrebin.com) [electricity_sector] score 0.59  http://www.leconomistemaghrebin.com/2014/05/03/tunisie-steg-recuperation-de-5736-md-des-impayes-des-clients/
- 2014-08-29 | Tunisie - STEG : le PDG contre la privatisation et pour une bonne gouverance (leconomistemaghrebin.com) [electricity_sector] score 0.58  http://www.leconomistemaghrebin.com/2014/08/29/tunisie-steg-pdg-contre-privatisation/
- 2014-06-18 | « La production d’électricité en outre-mer provient principalement des EnR » - Connaissance des Énergies (Connaissance des Énergies) [electricity_sector] score 0.57  https://news.google.com/rss/articles/CBMizgFBVV95cUxNOVlQWGwxM3FuVFgzVDU1Mlg0QkUzN1FFR3ZYMW1SLVgxeTc3UnlHbGc5T0ttUXVaZTVPZnFvV19lT3NjWTFBTFRzNzZWZlQyNWc5VFFPc0d1X3VNRzRRa0Z0SzhEYkZGMjdZenBtZlJ5dTBPTEdacDgzN2xEcVJLRW1PZVg0WGNaSk5YRVh5aUdxSWgzOE00MXBBVWpQMGdCSHBnWE53ZDNCdE9yTmtPc0E0b1BDNkl0THVwVl9oTE02VFZISnBxVEg2NE9hQQ?oc=5
- 2014-07-09 | Tunis - STEG : ces climatiseurs qui réchauffent les factures ! (leconomistemaghrebin.com) [electricity_sector] score 0.56  http://www.leconomistemaghrebin.com/2014/07/09/tunis-steg-climatiseurs-rechauffent-factures/
- 2014-08-31 | La Tunisie privée d'électricité pendant deux heures - Tribune de Genève (Tribune de Genève) [electricity_sector] score 0.56  https://news.google.com/rss/articles/CBMiiwFBVV95cUxOQXM2VmFIUHd6Uy1OYzBKMUNFdXJ3YjQ0WkdianVhM01EbE1yYXB6WjV2VzBQVXNRdno5VkNlWGtEd0JWei1aclYwNjBZaXphZFo0bGdqNkdjb1ZBVlIwUmhxVzR3TTBTeTdiYzd3SWwzRjU2UmFheHZ5aDV2bXNPUW5WRHJnTnNXSFBZ?oc=5
- 2014-05-17 | Tunis - STEG : 565 millions de dinars de factures impayées (leconomistemaghrebin.com) [electricity_sector, law_money] score 0.55  http://www.leconomistemaghrebin.com/2014/05/17/tunis-steg-565-millions-de-dinars-de-factures-impayees/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2014-03-08 | Tunis - Des cadres de la STEG dénoncent le projet de loi des énergies renouvelables (leconomistemaghrebin.com) [law_energy] score 0.54  http://www.leconomistemaghrebin.com/2014/03/08/tunis-cadres-steg-denoncent-loi-energies/
- headline 2014-05-07 | Tarif bonifié de l'éolien : le rapporteur public demande au Conseil d'Etat son annulation - Batiactu (Batiactu) [law_energy] score 0.46  https://news.google.com/rss/articles/CBMilgFBVV95cUxNamk5cXItVlVIYTF1RDM3M1NPNzV0SDZQT2U3bHRMVktBZTJaWm1ZV3MxMVRvaDFkazhMZDhvNE5Rd08ySGE2ZV8tOEVERjAyUnFWcWxHSjVKRF94TDBSbTQ1UU11bnNEU1J2NDhvVEg3YnQ5VktNZE5Oa0hNcGlCRGdqektDN3BaV3ItbDF0WXBmY0lVcGc?oc=5
- headline 2014-08-15 | Les CESC du Pacifique demandent à bénéficier du régime de la péréquation tarifaire de l’électricité - Radio1 Tahiti (Radio1 Tahiti) [law_energy] score 0.40  https://news.google.com/rss/articles/CBMivgFBVV95cUxPTXpyTDJGNzdXZjNfRGh4T2xSR0xSLXEtd1J3Z0d0VERVMTQxLURnZjFxdVF6UTlfcXZydjNMUF82TDE2bV9KMjFXTTVtN3ZSV05EZjNMeGVBOWV6Smxsai10c1Y5UDUyVHJad28yR18tTTFvZTdMX1h0b0ZmX3pKV3k4WXBTb2NFUlZsY201UnB5ZEo1Tk53TmZRUVZxWXV4Tllid2xTNy1TdVM1dndwTTZfU01GR3VsQ1k4MWx30gHDAUFVX3lxTE4wNndGaEVmR1F0TlBBWGNUVmNBNEtydDFlWjVrOWNid3c0ckEzUkxBLXpveDZfSWZkX3NySGNrcHFGY055OXpJa0g2UkN6ODF1NWVzeG0tMEl6Vnh6M0hiQndQcEIxY3hhSjcxLTYzTUh3Q3Y2RnBxcmZGZ3hZZklKbDZQN0hWcW9GNWZoV2ptdXcwc1FHTHltTzBpcklNQTFDV0JkZ1BUUWJDZUFyYURKeVV2cS14UmhZeWR0ci0xQ0g5cw?oc=5
- headline 2014-08-15 | Péréquation tarifaire de l’électricité: les CESC du Pacifique souhaitent bénéficier du régime de la CSPE - TAHITI INFOS (TAHITI INFOS) [law_energy] score 0.39  https://news.google.com/rss/articles/CBMi3gFBVV95cUxQNHY1WGFzLUhrMFQ3X2VCejZrT0FIeWwzOFBtdFNPaHFZdjBrSENjd1h5ZEdMbkZ1WkxOQnlhQ1U3blRORVZrNmJMN3drcTAxYkpxWXR3dllWVzZEaUVVQnpWNy02dGVpZ2JUcEhoZk1VdG5zS2Y5T0VZMktBZ0txUmw4STFSaWhUN0d4d0pUUzdjNGhqblR5ZjZHdFkwTFVPa1YtVWJuSUZDRXVCYTNlbERRYlpfbmpBQzdqejYwN3RsRFMzaDNxRmx3MW9KUEhKM016bTNvMzVtNE1pZ0E?oc=5
- headline 2014-07-16 | Tunisie : la BCT face aux pressions baissières sur le dinar (1) (leconomistemaghrebin.com) [law_money] score 0.35  http://www.leconomistemaghrebin.com/2014/07/16/tunisie-bct-face-pressions-baissieres-dinar/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2014-08-22 | media_cloud | Tunisie- STEG : coupure d’électricité aux mauvais clients | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/08/22/tunisie-steg-coupure-delectricite-aux-mauvais-clients/
- 2014-05-25 | google_news_rss | Tunisie – Energies : Le PDG de la STEG détaille les augmentations du prix de l’électricité - Webmanagercenter | Publisher: Webmanagercenter | https://news.google.com/rss/articles/CBMi1AFBVV95cUxQdHpMNU1sWEhuT3ZtZ1l4aWRTUXVEX0hTaTNTLTZ3MVlUZ3pZYS1wUWJvSlREczBncjhoT0U0YnRLblQ5TW5LQkxHRjRLTFVkV2tqQ01xVDc3S3ZISEJfckEyZmw4MFZvVG9NdVJWOWxfSURoTVFHM3ozaFJfNUU0SC1jbDlqbzcwYTZaRWpjNlM0MVdwdFJnV2tzRmw4bk5WMG9NaERoOVRYcnVoZC00MksxNjVqZXFtcGZNamlOY2JzZzBPb3Nhd0pheURpZEJTU2l1Nw?oc=5
- 2014-06-14 | media_cloud | Petrofac contrainte d’arrêter sa production en Tunisie | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/06/14/petrofac-contrainte-darreter-sa-production-en-tunisie/
- 2014-05-13 | media_cloud | Tunisie - STEG : recouvrement des factures impayées au sud tunisien | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/05/13/tunisie-steg-recouvrement-impayes-sud/
- 2014-05-03 | media_cloud | Tunisie- STEG : recouvrement de 573,6 MD d'impayés des clients | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/05/03/tunisie-steg-recuperation-de-5736-md-des-impayes-des-clients/
- 2014-08-29 | media_cloud | Tunisie - STEG : le PDG contre la privatisation et pour une bonne gouverance | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/08/29/tunisie-steg-pdg-contre-privatisation/
- 2014-06-18 | google_news_rss | « La production d’électricité en outre-mer provient principalement des EnR » - Connaissance des Énergies | Publisher: Connaissance des Énergies | https://news.google.com/rss/articles/CBMizgFBVV95cUxNOVlQWGwxM3FuVFgzVDU1Mlg0QkUzN1FFR3ZYMW1SLVgxeTc3UnlHbGc5T0ttUXVaZTVPZnFvV19lT3NjWTFBTFRzNzZWZlQyNWc5VFFPc0d1X3VNRzRRa0Z0SzhEYkZGMjdZenBtZlJ5dTBPTEdacDgzN2xEcVJLRW1PZVg0WGNaSk5YRVh5aUdxSWgzOE00MXBBVWpQMGdCSHBnWE53ZDNCdE9yTmtPc0E0b1BDNkl0THVwVl9oTE02VFZISnBxVEg2NE9hQQ?oc=5
- 2014-07-09 | media_cloud | Tunis - STEG : ces climatiseurs qui réchauffent les factures ! | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/07/09/tunis-steg-climatiseurs-rechauffent-factures/
- 2014-08-31 | google_news_rss | La Tunisie privée d'électricité pendant deux heures - Tribune de Genève | Publisher: Tribune de Genève | https://news.google.com/rss/articles/CBMiiwFBVV95cUxOQXM2VmFIUHd6Uy1OYzBKMUNFdXJ3YjQ0WkdianVhM01EbE1yYXB6WjV2VzBQVXNRdno5VkNlWGtEd0JWei1aclYwNjBZaXphZFo0bGdqNkdjb1ZBVlIwUmhxVzR3TTBTeTdiYzd3SWwzRjU2UmFheHZ5aDV2bXNPUW5WRHJnTnNXSFBZ?oc=5
- 2014-05-17 | media_cloud | Tunis - STEG : 565 millions de dinars de factures impayées | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2014/05/17/tunis-steg-565-millions-de-dinars-de-factures-impayees/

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

- 2016-09-01 | Fiabiliser l'approvisionnement en électricité dans l'ensemble du pays | AFD - AFD - Agence Française de Développement (AFD - Agence Française de Développement) [electricity_sector] score 0.50  https://news.google.com/rss/articles/CBMingFBVV95cUxQQUZzUzV1cWVLSmRNUXp4RGVMZFBkbDBPbzdtd0MzdlpKMmFWblk5MDlsT2s3a1JrU1VvTHkxVU1vRDc1OTVzNXVVTnNFUmJJQ2F1Q1lTZEhfdHRBV05mdkdFQ1JUV0NTU21LSHNLTC0tc3JqOERMQ1NkWFR2QUdEWUQzblJJYmY2N1BDYV95bDhmSVIyTC1PTkdfck9HUQ?oc=5
- 2016-05-18 | Ce pays d'Afrique utilise des "gaz mortels" pour produire son électricité - BFM (BFM) [electricity_sector, fuel_gas_supply] score 0.49  https://news.google.com/rss/articles/CBMi2wFBVV95cUxQa2x0dzJIZjFZc3BoMXdub3VjbDFydENiUDF5eDZVM0lzZHRtMTRQMXVpR3ZNYVJSWUlmNmFnM1lGOXlPUFNyYlBNdjJPX0dwdmYxdUVZelBXa0NOUkowZmRXazdISU1DamlYb014NVM3cndyU24xSjB2WkloNUJtellWdlE3NVFxZ05FZm10MmhnUDVVdFJCRXpyODg5bTVvZ3ZNVV9XNk5hQ2Jid1FBa1lhNHc3NFRiOEJTLUhHZk9rZmpVcDl3U2dwZzV1SVV0ZVk4MlFiakZXODA?oc=5
- 2016-06-19 | Eau, électricité et gaz : que se passe-t-il en cas d’impayés - Force Ouvrière (Force Ouvrière) [electricity_sector, fuel_gas_supply] score 0.48  https://news.google.com/rss/articles/CBMikAFBVV95cUxQZTkxXzhFUENIcm0xY01jRUtRT0I1Tk96dm93V2hfS25FMzgxYmlOc19VLVppU3JmUUtNV1NwMUJBZ0dCdjd6VVpNZUI2c1BIZ0hCUHlpSVROSUd4ZXh5d0sySU9WRkhaNW4zRjhwVGVaWnpseVJ1enRWaXJFbmpJRWZMWXR6WjZTRnRKNVhPdlQ?oc=5
- 2016-06-24 | STEG: Des crédits de 940 millions de dinars (realites.com.tn) [electricity_sector, law_money] score 0.48  http://www.realites.com.tn/2016/06/steg-des-credits-de-940-millions-de-dinars/
- 2016-06-03 | La grève des raffineries perturbe la production d'Inovyn à Tavaux - L'Usine Nouvelle (L'Usine Nouvelle) [unrest_strike] score 0.47  https://news.google.com/rss/articles/CBMisAFBVV95cUxOOXdHWmhaRTBhZmJDdTA4SXhRQjV4blp5b3Nwak5CczQwT3Q4TVJJaDN0MGgwZmhwSWo4TndEWHVnTVBhOWRXRWw4S1hXcWgxd09MbHg0LVpXNzNseFJIY1ItR3VFSTZuTF9hRHFEVl9lMUNkMnBqNm4ybk5ONzRpbkpJczZFMXNJLXF3bE1OUzBCdGdrTWlKZS1ZTHdJZWw1LXZIQ3ZmemF2enMwUllrMw?oc=5
- 2016-06-21 | CHOISIRENSEMBLE.FR - Faisons baisser la facture d'électricité et de gaz - Que Choisir (Que Choisir) [electricity_sector, fuel_gas_supply] score 0.46  https://news.google.com/rss/articles/CBMixgFBVV95cUxNU2dsRmJkMnE3OVRzY1lNdlRUZzJzdDJlRDlRQVEzVjNrOER1LXlDajhMUnhBckZTX2tqV3BuaWRuWWJwUnNPOVk3Vklhc0xVSzhhU24ybmJRMWRTcHBjemlRZEFtdF9QVGo0eDYxbzd6RTRUVktwV3NMa2tLZEFRdkVQUDZpMnY2c2phUEFtSmpXaGQ2Q1AydVRnUDN3ZlF0QzdxSVhsWkVHekRuQzFTYmM4YlB1V1QtYm5LU1JOSzVoYklxS2c?oc=5
- 2016-06-29 | La dette des clients de la STEG explose (realites.com.tn) [electricity_sector, law_money] score 0.46  http://www.realites.com.tn/2016/06/la-dette-des-clients-de-la-steg-explose/
- 2016-08-29 | Le Grand Tunis sans électricité la nuit du 29 août (realites.com.tn) [electricity_sector] score 0.44  http://www.realites.com.tn/2016/08/le-grand-tunis-sans-electricite-la-nuit-du-29-aout/
- 2016-07-20 | quand la STEG fait le contraire de ce qu’elle recommande (realites.com.tn) [electricity_sector] score 0.43  http://www.realites.com.tn/2016/07/photo-du-jour-quand-la-steg-fait-le-contraire-de-ce-quelle-recommande/
- 2016-09-06 | STEG-SONEDE: comment alléger les charges sur le citoyen ? (realites.com.tn) [electricity_sector] score 0.42  http://www.realites.com.tn/2016/09/steg-sonede-comment-alleger-les-charges-sur-le-citoyen/

**Policy, law and regime**
- 2016-05-20 [law_money] IMF Extended Fund Facility approved (reference list, UNVERIFIED)
- headline 2016-07-02 | Dette publique de la Tunisie (leconomistemaghrebin.com) [law_money] score 0.38  http://www.leconomistemaghrebin.com/2016/07/02/dette-publique-tunisie-taux-perspectives/
- headline 2016-07-22 | Les Ivoiriens en colère contre la hausse des tarifs de l'électricité - RFI (RFI) [law_energy] score 0.36  https://news.google.com/rss/articles/CBMirAFBVV95cUxNaDVhSHB5Y2w3ZUxxZUR4WHFYMUtWbHVzNlV4U0RCLURzRVJuUm83dTVfMHN4YlJhUmF1Rmd6dGwtNzBHdm1XMzJ0RUlHNnhOczlhZlZ6NlhmV2dBcG5Pa3lJSTVjM1RNdmY1czlEUm1xcUg2UmlOX0Q5SkJydGNhaEFmZ09ZQVpiX240UTJ4SndFSS1kVF90WjhnbnpaMXVEbHQ4eXJ2TUtXcFdu?oc=5
- headline 2016-07-14 | L’endettement des communes en Tunisie (leconomistemaghrebin.com) [law_money] score 0.34  http://www.leconomistemaghrebin.com/2016/07/14/endettement-communes-tunisie/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2016-09-01 | google_news_rss | Fiabiliser l'approvisionnement en électricité dans l'ensemble du pays | AFD - AFD - Agence Française de Développement | Publisher: AFD - Agence Française de Développement | https://news.google.com/rss/articles/CBMingFBVV95cUxQQUZzUzV1cWVLSmRNUXp4RGVMZFBkbDBPbzdtd0MzdlpKMmFWblk5MDlsT2s3a1JrU1VvTHkxVU1vRDc1OTVzNXVVTnNFUmJJQ2F1Q1lTZEhfdHRBV05mdkdFQ1JUV0NTU21LSHNLTC0tc3JqOERMQ1NkWFR2QUdEWUQzblJJYmY2N1BDYV95bDhmSVIyTC1PTkdfck9HUQ?oc=5
- 2016-05-18 | google_news_rss | Ce pays d'Afrique utilise des "gaz mortels" pour produire son électricité - BFM | Publisher: BFM | https://news.google.com/rss/articles/CBMi2wFBVV95cUxQa2x0dzJIZjFZc3BoMXdub3VjbDFydENiUDF5eDZVM0lzZHRtMTRQMXVpR3ZNYVJSWUlmNmFnM1lGOXlPUFNyYlBNdjJPX0dwdmYxdUVZelBXa0NOUkowZmRXazdISU1DamlYb014NVM3cndyU24xSjB2WkloNUJtellWdlE3NVFxZ05FZm10MmhnUDVVdFJCRXpyODg5bTVvZ3ZNVV9XNk5hQ2Jid1FBa1lhNHc3NFRiOEJTLUhHZk9rZmpVcDl3U2dwZzV1SVV0ZVk4MlFiakZXODA?oc=5
- 2016-06-19 | google_news_rss | Eau, électricité et gaz : que se passe-t-il en cas d’impayés - Force Ouvrière | Publisher: Force Ouvrière | https://news.google.com/rss/articles/CBMikAFBVV95cUxQZTkxXzhFUENIcm0xY01jRUtRT0I1Tk96dm93V2hfS25FMzgxYmlOc19VLVppU3JmUUtNV1NwMUJBZ0dCdjd6VVpNZUI2c1BIZ0hCUHlpSVROSUd4ZXh5d0sySU9WRkhaNW4zRjhwVGVaWnpseVJ1enRWaXJFbmpJRWZMWXR6WjZTRnRKNVhPdlQ?oc=5
- 2016-06-24 | media_cloud | STEG: Des crédits de 940 millions de dinars | Publisher: realites.com.tn | http://www.realites.com.tn/2016/06/steg-des-credits-de-940-millions-de-dinars/
- 2016-06-03 | google_news_rss | La grève des raffineries perturbe la production d'Inovyn à Tavaux - L'Usine Nouvelle | Publisher: L'Usine Nouvelle | https://news.google.com/rss/articles/CBMisAFBVV95cUxOOXdHWmhaRTBhZmJDdTA4SXhRQjV4blp5b3Nwak5CczQwT3Q4TVJJaDN0MGgwZmhwSWo4TndEWHVnTVBhOWRXRWw4S1hXcWgxd09MbHg0LVpXNzNseFJIY1ItR3VFSTZuTF9hRHFEVl9lMUNkMnBqNm4ybk5ONzRpbkpJczZFMXNJLXF3bE1OUzBCdGdrTWlKZS1ZTHdJZWw1LXZIQ3ZmemF2enMwUllrMw?oc=5
- 2016-06-21 | google_news_rss | CHOISIRENSEMBLE.FR - Faisons baisser la facture d'électricité et de gaz - Que Choisir | Publisher: Que Choisir | https://news.google.com/rss/articles/CBMixgFBVV95cUxNU2dsRmJkMnE3OVRzY1lNdlRUZzJzdDJlRDlRQVEzVjNrOER1LXlDajhMUnhBckZTX2tqV3BuaWRuWWJwUnNPOVk3Vklhc0xVSzhhU24ybmJRMWRTcHBjemlRZEFtdF9QVGo0eDYxbzd6RTRUVktwV3NMa2tLZEFRdkVQUDZpMnY2c2phUEFtSmpXaGQ2Q1AydVRnUDN3ZlF0QzdxSVhsWkVHekRuQzFTYmM4YlB1V1QtYm5LU1JOSzVoYklxS2c?oc=5
- 2016-06-29 | media_cloud | La dette des clients de la STEG explose | Publisher: realites.com.tn | http://www.realites.com.tn/2016/06/la-dette-des-clients-de-la-steg-explose/
- 2016-08-29 | media_cloud | Le Grand Tunis sans électricité la nuit du 29 août | Publisher: realites.com.tn | http://www.realites.com.tn/2016/08/le-grand-tunis-sans-electricite-la-nuit-du-29-aout/
- 2016-07-20 | media_cloud | quand la STEG fait le contraire de ce qu’elle recommande | Publisher: realites.com.tn | http://www.realites.com.tn/2016/07/photo-du-jour-quand-la-steg-fait-le-contraire-de-ce-quelle-recommande/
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

- 2020-03-30 | démarrage du pompage du gaz vers la STEG (leconomistemaghrebin.com) [electricity_sector, fuel_gas_supply] score 0.63  https://www.leconomistemaghrebin.com/2020/03/30/champ-nawara-demararge-pompage-gaz-vers-steg/
- 2020-03-17 | Le paiement des factures d'électricité est disponible en ligne (STEG) (leconomistemaghrebin.com) [electricity_sector] score 0.62  https://www.leconomistemaghrebin.com/2020/03/17/paiement-factures-electricite-disponible-ligne-steg/
- 2020-03-16 | Coronavirus-STEG: Le paiement des factures d'électricité est disponible en ligne (lapresse.tn) [electricity_sector] score 0.61  https://lapresse.tn/53203/covid-19-le-paiement-des-factures-delectricite-est-disponible-en-ligne-steg/
- 2020-01-27 | Avec Tunisie Télécom: Consultation et paiement des factures de la STEG à partir de votre mobile (leaders.com.tn) [electricity_sector] score 0.61  http://www.leaders.com.tn/article/28969-avec-tunisie-telecom-consultation-et-paiement-des-factures-de-la-steg-a-partir-de-votre-mobile
- 2020-01-25 | Avec TUNISIE TELECOM : consultation et paiement des factures de la STEG à partir de votre mobile (realites.com.tn) [electricity_sector] score 0.60  https://www.realites.com.tn/2020/01/avec-tunisie-telecom-consultation-et-paiement-des-factures-de-la-steg-a-partir-de-votre-mobile/
- 2020-01-27 | Avec TUNISIE TELECOM : consultation et paiement des factures de la STEG à partir de votre mobile (tunivisions.net) [electricity_sector] score 0.60  https://tunivisions.net/35915/avec-tunisie-telecom-consultation-et-paiement-des-factures-de-la-steg-a-partir-de-votre-mobile/
- 2020-02-22 | STEG : Des coupures d’électricité prévues pour ce dimanche 23 février 2020 à Sousse (gnet.tn) [electricity_outage, electricity_sector] score 0.58  https://news.gnet.tn/steg-des-coupures-delectricite-prevues-pour-ce-dimanche-23-fevrier-2020-a-sousse/
- 2020-02-28 | Le point sur la production américaine d'électricité en 2019 - Connaissance des Énergies (Connaissance des Énergies) [electricity_sector] score 0.58  https://news.google.com/rss/articles/CBMiqAFBVV95cUxQNTJCNHhCdTNzREJrVFpyNjhpV0phY3VnUUYtNno3cmRiLTBXQTVZb19qRHNHSmVGc1JqN3BxLURFaWlHZWxvVjlDYk54TnZ2Z25iUE91Y1VTT0JVNGlmVnpzQ29rTVZHTjlhdnY1RmRab25icGZJbkx4bmEwUjFaOWJGRHZGMEExbmRBTzlUUG12ak5MRlBMM1kzRk5CN3d4YXdsV2xUeTI?oc=5
- 2020-02-01 | Le PDG de la STEG: "Pas d'augmentation du prix de l'électricité dans le proche avenir" (realites.com.tn) [electricity_sector, prices_economy] score 0.56  https://www.realites.com.tn/2020/02/le-pdg-de-la-steg-pas-daugmentation-du-prix-de-lelectricite-dans-le-proche-avenir/
- 2020-01-13 | STEG: le déficit de 2000 MD est dû à l’achat de gaz naturel en devises (lapresse.tn) [electricity_sector, fuel_gas_supply] score 0.53  https://lapresse.tn/44149/steg-le-deficit-de-2000-md-est-du-a-lachat-de-gaz-naturel-en-devises/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2019-12-23 | Vers la fin du tarif réglementé de l’électricité pour particuliers ? - Choisir.com (Choisir.com) [law_energy] score 0.51  https://news.google.com/rss/articles/CBMiswFBVV95cUxNa0ZDSXJnSkF0eFlQQWxWLXVXOUtuMDFVb2hzcXppZE1ONTRCcTBYUVktTkZlenBjc1B6QWtCTmk5alg1ZVM3VG9heFRRWndLZWdzR1Ryb0lqT2lsTWtRUWpUcmJ3UzRSXzdHcnBwWV9CRFo3eUlhS3gzeUE0c2xjWmhYY3k5RUFZZ0R2YVlBYmU2Z1h5bzNTcHdPU3BRSXV4bkhfUWp2VnI2NF9URTlFLXR6UQ?oc=5
- headline 2020-03-10 | la Tunisie au coeur de la transition énergétique (leconomistemaghrebin.com) [law_energy] score 0.44  https://www.leconomistemaghrebin.com/2020/03/10/allemagne-tunisie-coeur-transition-energetique/
- headline 2019-10-03 | Tunisie: les communes s'allient pour la transition énergétique (realites.com.tn) [law_energy] score 0.39  https://www.realites.com.tn/2019/10/tunisie-les-communes-sallient-pour-la-transition-energetique/
- headline 2019-10-25 | Une grève des camionneurs amplifie la crise contre le gouvernement au Chili - L’actualité (L’actualité) [regime_politics] score 0.37  https://news.google.com/rss/articles/CBMirwFBVV95cUxOOWlDX3VNU1NLdmJGb0ZoY2NjSHUyU3ljV2h0VFZyNjZYMVRROEZGVlVZRkd2T2lrUU1DSUZKMVE3Y3o0LWpMNXNCRjA2dloxajBra0k3eU5VMWg1WkVONWhtLXo0RnFYTF8xV2pPSjE0c0dvYXdaZThJSnMxWm5DZmxUOEI3T1ZxQ3ZYZElseTdJenp6LUhkMnJadU41Y2JUd2lxeDlSTXkyTlVpZVRz?oc=5
- headline 2019-12-14 | Retraites: au 10e jour de grève, passe d’armes gouvernement-syndicats sur Noël - Public Sénat (Public Sénat) [regime_politics] score 0.32  https://news.google.com/rss/articles/CBMiwgFBVV95cUxNOWxHNWRncmRocTRqZ3Z5WlhNbFpDeVhYaEI3QkswenNnS3VCZ3NoRXk5TzZucmRndU8xX1BPYnBWUjI3V05TZk1kTFhPcmZaS1dxbEViX3lMTHBveGp1Q2FxTW5OSlZqWFFUOFUyRi11cHBNbmVWa2xYaERFOGpGenNrY21PQnAxaFZTNWlGZnZVZGJVUDVyVWdKSXRpU29SR3d5MmhMVU1zUXd5UV9lREpBSUhEejU5aWRrS2NVWWd0QQ?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2020-03-30 | media_cloud | démarrage du pompage du gaz vers la STEG | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/03/30/champ-nawara-demararge-pompage-gaz-vers-steg/
- 2020-03-17 | media_cloud | Le paiement des factures d'électricité est disponible en ligne (STEG) | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2020/03/17/paiement-factures-electricite-disponible-ligne-steg/
- 2020-03-16 | media_cloud | Coronavirus-STEG: Le paiement des factures d'électricité est disponible en ligne | Publisher: lapresse.tn | https://lapresse.tn/53203/covid-19-le-paiement-des-factures-delectricite-est-disponible-en-ligne-steg/
- 2020-01-27 | media_cloud | Avec Tunisie Télécom: Consultation et paiement des factures de la STEG à partir de votre mobile | Publisher: leaders.com.tn | http://www.leaders.com.tn/article/28969-avec-tunisie-telecom-consultation-et-paiement-des-factures-de-la-steg-a-partir-de-votre-mobile
- 2020-01-25 | media_cloud | Avec TUNISIE TELECOM : consultation et paiement des factures de la STEG à partir de votre mobile | Publisher: realites.com.tn | https://www.realites.com.tn/2020/01/avec-tunisie-telecom-consultation-et-paiement-des-factures-de-la-steg-a-partir-de-votre-mobile/
- 2020-01-27 | media_cloud | Avec TUNISIE TELECOM : consultation et paiement des factures de la STEG à partir de votre mobile | Publisher: tunivisions.net | https://tunivisions.net/35915/avec-tunisie-telecom-consultation-et-paiement-des-factures-de-la-steg-a-partir-de-votre-mobile/
- 2020-02-22 | media_cloud | STEG : Des coupures d’électricité prévues pour ce dimanche 23 février 2020 à Sousse | Publisher: gnet.tn | https://news.gnet.tn/steg-des-coupures-delectricite-prevues-pour-ce-dimanche-23-fevrier-2020-a-sousse/
- 2020-02-28 | google_news_rss | Le point sur la production américaine d'électricité en 2019 - Connaissance des Énergies | Publisher: Connaissance des Énergies | https://news.google.com/rss/articles/CBMiqAFBVV95cUxQNTJCNHhCdTNzREJrVFpyNjhpV0phY3VnUUYtNno3cmRiLTBXQTVZb19qRHNHSmVGc1JqN3BxLURFaWlHZWxvVjlDYk54TnZ2Z25iUE91Y1VTT0JVNGlmVnpzQ29rTVZHTjlhdnY1RmRab25icGZJbkx4bmEwUjFaOWJGRHZGMEExbmRBTzlUUG12ak5MRlBMM1kzRk5CN3d4YXdsV2xUeTI?oc=5
- 2020-02-01 | media_cloud | Le PDG de la STEG: "Pas d'augmentation du prix de l'électricité dans le proche avenir" | Publisher: realites.com.tn | https://www.realites.com.tn/2020/02/le-pdg-de-la-steg-pas-daugmentation-du-prix-de-lelectricite-dans-le-proche-avenir/
- 2020-01-13 | media_cloud | STEG: le déficit de 2000 MD est dû à l’achat de gaz naturel en devises | Publisher: lapresse.tn | https://lapresse.tn/44149/steg-le-deficit-de-2000-md-est-du-a-lachat-de-gaz-naturel-en-devises/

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

- 2021-02-01 | Tunisie : La STEG va exploiter le gazoduc "Tunis-Mabtouh-Bizerte" (realites.com.tn) [electricity_sector, fuel_gas_supply] score 0.60  https://www.realites.com.tn/2021/02/tunisie-la-steg-exploiter-le-gazoduc-tunis-mabtouh-bizerte/
- 2021-02-23 | Record historique pour la production d’électricité renouvelable en 2020 ! - Enedis (Enedis) [electricity_sector] score 0.60  https://news.google.com/rss/articles/CBMitwFBVV95cUxQRkhCUFUzYS1nS2xpb0kzTnpoV1gxUFdFZk1zQlRnVExLWWtvQkdqUGlmdnRqbWhEZkVSWmIyRmVjcElQVS1RVlpvYjRGVlVWZjJEdUN2TXhEMmJjMUJNbFJXMjRENHlKV3RvR3UwOUNXWWRWZm1NQzd0RGxrTjRlUGF3WGlxRTJNaUV1bHFzalRxSGVuVDFvdDAwU2U5ODQ1WUtxREMyMmo1czlhX0EwOW1ZbkhUdkU?oc=5
- 2021-03-15 | Production électricité : mix énergétique, modes production, tout savoir - Choisir.com (Choisir.com) [electricity_sector] score 0.60  https://news.google.com/rss/articles/CBMitwFBVV95cUxNYThOZndRT1hPOWdTMVA3M3g2a01SWTE2alNRMzd1LTUweTlmMHpKT095RkJmSTg0S2ZxMkNYZHA0SUYtS3RhbjVtVUhmMnVUUmdKbDktV0dFVUU1OVE5TjFid0Fic0p6NGFWNVJkdUp3T0U2M0ZFd3V0dXgwNFJ6TU1NekNSSkFvVXdiUFpMTEdnWUpTV2pBUWNremJsSU5SalZwcWFzd2FCcFp0N0NjYndMSkNaX1k?oc=5
- 2021-02-24 | Nouveau record pour la production d'électricité renouvelable en 2020 - Batiactu (Batiactu) [electricity_sector] score 0.59  https://news.google.com/rss/articles/CBMilgFBVV95cUxPb0FvVHc3eTJ5UE14RWs3TFNUV0V1TTVCeUZMR3BZeDR5WFFMMmc5OGRxdTFDdkRYLU1fbUZNWnA5R3hyQzNNbTBPUy1MQlc2MmhZd0lDR2o5dVktbk9QeHhlWWY2UFllaW1FSHpOR0Exd1pVWWJHRGp0V1R3cEtWM1hicy0tcGdnY1hrWUtVZ25RZkNsaHc?oc=5
- 2021-02-07 | Tunisie : La Steg obtient un prêt de 984 MDT de la Berd (kapitalis.com) [electricity_sector] score 0.59  http://kapitalis.com/tunisie/2021/02/07/tunisie-la-steg-obtient-un-pret-de-984-mdt-de-la-berd/
- 2021-01-08 | bientôt, une formation sur la production de l’électricité (leconomistemaghrebin.com) [electricity_sector] score 0.58  https://www.leconomistemaghrebin.com/2021/01/08/energies-renouvelables-bientot-formation-production-lelectricite/
- 2020-12-03 | Tunisie : Les créances de la Steg auprès de ses clients dépassent les deux milliards de dinars (kapitalis.com) [electricity_sector, law_money] score 0.58  http://kapitalis.com/tunisie/2020/12/03/tunisie-les-creances-de-la-steg-aupres-de-ses-clients-depassent-les-deux-milliards-de-dinars/
- 2021-04-08 | La sortie du charbon pour la production d’électricité en Allemagne - Connaissance des Énergies (Connaissance des Énergies) [electricity_sector] score 0.57  https://news.google.com/rss/articles/CBMisgFBVV95cUxNSFJVc0lFSWptdFU0LTdON2UtYV9mM3dqT1d6cnlFYTlWT19Ec3RHemJPYVhEZFBtRXZ0MjAtUzZjVTRJVEtNR0s2UExicm5MUlhxXzhUb2t5clpaRnZmVU53bi1TQWV4SVFLMGFTY2hNZEJudWpJS1dReFVycHdlMnBERkx4RHc1M1V3blpnTFgxV2w2d1Y1c0dxT2Ytd2JyeHpSZWxUZ3BoWUxpYl9wbXFn?oc=5
- 2021-03-03 | Dans le bilan RTE de la production d'électricité en 2020, l’éolien a le vent en poupe - L'Usine Nouvelle (L'Usine Nouvelle) [electricity_sector] score 0.54  https://news.google.com/rss/articles/CBMinAFBVV95cUxQOWhsWk5vSzJIQy1CbmN4MWR3NHp5cFRhTk5GNGkxWGZtNm9Ta1ZnVTlXclhrenYzZnV3VHF5UlpwcWd2cFhZeXJ3QktpMmhJNHpkSVc1c1FFei1xWTl2QUJITTNScnNMV0hNR1RrbFlwN0RiMUptTzFwNU0wWG1XRmZIZlE2UGwyM3VGZnlud2VGOG1mYWZnbUNkOWw?oc=5
- 2021-04-06 | La sortie du charbon pour la production d’électricité en Allemagne : un modèle pour l’Europe - l'Institut français des relations internationales (IFRI) (l'Institut français des relations internationales (IFRI)) [electricity_sector] score 0.54  https://news.google.com/rss/articles/CBMiuwFBVV95cUxQX3YzT0FWN3poaDNiU3YzTVUzQmFTa2ZPNF96T2I0OXk1dmxycFBTNjZTaVRIRWdZQWFtR2JfdnllajZLdTg3ZlNBZVhfYUNKVUVmSm9QRzJqenRYMHFHdmxFMzlMLWRoSkFSVTVGZkJoMURwQVFIZklnQUZpRUtHUUxoNElnbkZXYmJpZEp4eTdGTkNEc0dWZW5Wak1TNjd6aTdXMlpUZEdaRGN6azNleEg3SlQwMzkzOXVZ?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2021-02-03 | Tunisie-FMI | Réaliser des performances, équilibrer les finances publiques (lapresse.tn) [law_money] score 0.67  https://lapresse.tn/86492/tunisie-fmi-realiser-des-performances-equilibrer-les-finances-publiques/
- headline 2021-02-01 | Tunisie : Le gouvernement autorise l'installation d'un gazoduc reliant Tunis et Bizerte (kapitalis.com) [regime_politics] score 0.45  http://kapitalis.com/tunisie/2021/02/01/tunisie-le-gouvernement-autorise-linstallation-dun-gazoduc-reliant-tunis-et-bizerte/
- headline 2021-04-14 | Tunisie : Après "l’incursion de la police dans les locaux de la TAP, poursuite du sit-in et boycott des activités du gouvernement" (Syndicats) (gnet.tn) [regime_politics] score 0.42  https://news.gnet.tn/tunisie-apres-lincursion-de-la-police-dans-les-locaux-de-la-tap-poursuite-du-sit-in-et-boycott-des-activites-du-gouvernement-syndicats/
- headline 2021-02-05 | Transition énergétique : la Tunisie sur la bonne voie malgré le retard (kapitalis.com) [law_energy] score 0.40  http://kapitalis.com/tunisie/2021/02/05/transition-energetique-la-tunisie-sur-la-bonne-voie-malgre-le-retard/
- headline 2020-12-03 | Tunisie : Les créances de la Steg auprès de ses clients dépassent les deux milliards de dinars (kapitalis.com) [law_money] score 0.36  http://kapitalis.com/tunisie/2020/12/03/tunisie-les-creances-de-la-steg-aupres-de-ses-clients-depassent-les-deux-milliards-de-dinars/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2021-02-01 | media_cloud | Tunisie : La STEG va exploiter le gazoduc "Tunis-Mabtouh-Bizerte" | Publisher: realites.com.tn | https://www.realites.com.tn/2021/02/tunisie-la-steg-exploiter-le-gazoduc-tunis-mabtouh-bizerte/
- 2021-02-23 | google_news_rss | Record historique pour la production d’électricité renouvelable en 2020 ! - Enedis | Publisher: Enedis | https://news.google.com/rss/articles/CBMitwFBVV95cUxQRkhCUFUzYS1nS2xpb0kzTnpoV1gxUFdFZk1zQlRnVExLWWtvQkdqUGlmdnRqbWhEZkVSWmIyRmVjcElQVS1RVlpvYjRGVlVWZjJEdUN2TXhEMmJjMUJNbFJXMjRENHlKV3RvR3UwOUNXWWRWZm1NQzd0RGxrTjRlUGF3WGlxRTJNaUV1bHFzalRxSGVuVDFvdDAwU2U5ODQ1WUtxREMyMmo1czlhX0EwOW1ZbkhUdkU?oc=5
- 2021-03-15 | google_news_rss | Production électricité : mix énergétique, modes production, tout savoir - Choisir.com | Publisher: Choisir.com | https://news.google.com/rss/articles/CBMitwFBVV95cUxNYThOZndRT1hPOWdTMVA3M3g2a01SWTE2alNRMzd1LTUweTlmMHpKT095RkJmSTg0S2ZxMkNYZHA0SUYtS3RhbjVtVUhmMnVUUmdKbDktV0dFVUU1OVE5TjFid0Fic0p6NGFWNVJkdUp3T0U2M0ZFd3V0dXgwNFJ6TU1NekNSSkFvVXdiUFpMTEdnWUpTV2pBUWNremJsSU5SalZwcWFzd2FCcFp0N0NjYndMSkNaX1k?oc=5
- 2021-02-24 | google_news_rss | Nouveau record pour la production d'électricité renouvelable en 2020 - Batiactu | Publisher: Batiactu | https://news.google.com/rss/articles/CBMilgFBVV95cUxPb0FvVHc3eTJ5UE14RWs3TFNUV0V1TTVCeUZMR3BZeDR5WFFMMmc5OGRxdTFDdkRYLU1fbUZNWnA5R3hyQzNNbTBPUy1MQlc2MmhZd0lDR2o5dVktbk9QeHhlWWY2UFllaW1FSHpOR0Exd1pVWWJHRGp0V1R3cEtWM1hicy0tcGdnY1hrWUtVZ25RZkNsaHc?oc=5
- 2021-02-07 | media_cloud | Tunisie : La Steg obtient un prêt de 984 MDT de la Berd | Publisher: kapitalis.com | http://kapitalis.com/tunisie/2021/02/07/tunisie-la-steg-obtient-un-pret-de-984-mdt-de-la-berd/
- 2021-01-08 | media_cloud | bientôt, une formation sur la production de l’électricité | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2021/01/08/energies-renouvelables-bientot-formation-production-lelectricite/
- 2020-12-03 | media_cloud | Tunisie : Les créances de la Steg auprès de ses clients dépassent les deux milliards de dinars | Publisher: kapitalis.com | http://kapitalis.com/tunisie/2020/12/03/tunisie-les-creances-de-la-steg-aupres-de-ses-clients-depassent-les-deux-milliards-de-dinars/
- 2021-04-08 | google_news_rss | La sortie du charbon pour la production d’électricité en Allemagne - Connaissance des Énergies | Publisher: Connaissance des Énergies | https://news.google.com/rss/articles/CBMisgFBVV95cUxNSFJVc0lFSWptdFU0LTdON2UtYV9mM3dqT1d6cnlFYTlWT19Ec3RHemJPYVhEZFBtRXZ0MjAtUzZjVTRJVEtNR0s2UExicm5MUlhxXzhUb2t5clpaRnZmVU53bi1TQWV4SVFLMGFTY2hNZEJudWpJS1dReFVycHdlMnBERkx4RHc1M1V3blpnTFgxV2w2d1Y1c0dxT2Ytd2JyeHpSZWxUZ3BoWUxpYl9wbXFn?oc=5
- 2021-03-03 | google_news_rss | Dans le bilan RTE de la production d'électricité en 2020, l’éolien a le vent en poupe - L'Usine Nouvelle | Publisher: L'Usine Nouvelle | https://news.google.com/rss/articles/CBMinAFBVV95cUxQOWhsWk5vSzJIQy1CbmN4MWR3NHp5cFRhTk5GNGkxWGZtNm9Ta1ZnVTlXclhrenYzZnV3VHF5UlpwcWd2cFhZeXJ3QktpMmhJNHpkSVc1c1FFei1xWTl2QUJITTNScnNMV0hNR1RrbFlwN0RiMUptTzFwNU0wWG1XRmZIZlE2UGwyM3VGZnlud2VGOG1mYWZnbUNkOWw?oc=5
- 2021-04-06 | google_news_rss | La sortie du charbon pour la production d’électricité en Allemagne : un modèle pour l’Europe - l'Institut français des relations internationales (IFRI) | Publisher: l'Institut français des relations internationales (IFRI) | https://news.google.com/rss/articles/CBMiuwFBVV95cUxQX3YzT0FWN3poaDNiU3YzTVUzQmFTa2ZPNF96T2I0OXk1dmxycFBTNjZTaVRIRWdZQWFtR2JfdnllajZLdTg3ZlNBZVhfYUNKVUVmSm9QRzJqenRYMHFHdmxFMzlMLWRoSkFSVTVGZkJoMURwQVFIZklnQUZpRUtHUUxoNElnbkZXYmJpZEp4eTdGTkNEc0dWZW5Wak1TNjd6aTdXMlpUZEdaRGN6azNleEg3SlQwMzkzOXVZ?oc=5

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

- 2021-08-11 | Tunisie : La Consommation d’électricité atteint son pic, la STEG recommande la rationalisation et une climatisation à 26° (gnet.tn) [electricity_sector] score 0.70  https://news.gnet.tn/tunisie-la-consommation-delectricite-atteint-son-pic-la-steg-recommande-la-rationalisation-et-une-climatisation-a-26/
- 2021-09-19 | Steg: La production de près de 4 centrales électriques consacrée à la couverture des besoins croissants d'énergie (leconomistemaghrebin.com) [electricity_sector] score 0.69  https://www.leconomistemaghrebin.com/2021/09/19/steg-production-4-centrales-electriques-consacree-couverture-besoins-croissants-energie-lutilisation-climatiseurs/
- 2021-11-16 | STEG | La ville de Tajerouine raccordée au gaz naturel (lapresse.tn) [electricity_sector, fuel_gas_supply] score 0.62  https://lapresse.tn/115030/steg-la-ville-de-tajerouine-raccordee-au-gaz-naturel/
- 2021-11-13 | La BERD va financer en Tunisie, des projets de production d’énergies renouvelables (realites.com.tn) [law_energy] score 0.60  https://www.realites.com.tn/2021/11/la-berd-va-financer-en-tunisie-des-projets-de-production-denergies-renouvelables/
- 2021-12-21 | Allemagne : production d’électricité renouvelable en baisse en 2021 - Révolution Énergétique (Révolution Énergétique) [electricity_sector] score 0.60  https://news.google.com/rss/articles/CBMirwFBVV95cUxNNHRUY2V5aUFRNmxTa0pULVdhYkZjRWRGdXI4QXBFSXZjS0thUWNtWENiVG5SZEN5MXBYN0tEbkQ1MU5QWnZwd0JsZ3kyTW1HR2Z0YWxUaDBvUWVfRzkyME5mUVdXYXlxMlBOZ2JtSk0yWjFMdUV1WnN3NkZPV0xNelcyZWlERkZmWkh3RzhSbFczd3dzQkNET2FXV01Qd3pVRFY4Y3FiT0hsX3pQSWdr?oc=5
- 2021-12-20 | Allemagne : la production d'électricité d'origine renouvelable en baisse en 2021 - Connaissance des Énergies (Connaissance des Énergies) [electricity_sector] score 0.58  https://news.google.com/rss/articles/CBMiwAFBVV95cUxPYmw0bThWZExjSXNOemxMbXJvd3h5cTJfNXVEWG5PWlhZSFIzc0N2R2wtRnhDaVlDN1p4bEJjREI5UnVwcjVRTEdwRnh0Z2JnbjRuNHNRVkx4MVpLSUxqdjNpbE5zblhDeUVkVUF5NTRWZ3U2dFBkcE9kak1Pc2xFeGlFQWFMal8zanRUQUc3OUFUdkxxRENHekhtek9lbF9xSlJ3a1M2R2p2WkNUc2hKZHViT2FtZk42YlY4US1VWlM?oc=5
- 2021-11-24 | Décentraliser la production d’électricité, est-ce plus démocratique ? - Socialter (Socialter) [electricity_sector] score 0.57  https://news.google.com/rss/articles/CBMiigFBVV95cUxNVmplbWY5Vm9OZHplQ1RVNC1QbGJldmFzMDBxd2NCd3RwNGV0bzdHSThPQk03QzMwMlcyV3VqNEJUREQ2aGtYaEVnc0stSkdjVjhTTmtfODBJemVWWXJ6S3FONXg5M2xuTEtYQ2hydVVGRkZ3UUdMZV9UcWg3RVU2cnhkeExlZzFJYUE?oc=5
- 2021-08-10 | Tunisie - Canicule : Enregistrement d'un pic de consommation de l'électricité (kapitalis.com) [electricity_sector, heat_cold] score 0.57  http://kapitalis.com/tunisie/2021/08/10/tunisie-canicule-enregistrement-dun-pic-de-consommation-de-lelectricite/
- 2021-11-26 | Tunisie : La STEG annonce l’ouverture de ses guichets les samedis (gnet.tn) [electricity_sector] score 0.54  https://news.gnet.tn/tunisie-la-steg-annonce-louverture-de-ses-guichets-les-samedis/
- 2021-10-04 | Concepts et chiffres de l'énergie : La gestion de la production et la distribution de l'électricité - CultureSciences de l'Ingénieur - éduscol STI (éduscol STI) [electricity_sector] score 0.52  https://news.google.com/rss/articles/CBMi5AFBVV95cUxOVmJWSWlub0hQbWs2SlpkckNhdEJUQXhXYzZLYWhlRmxtMW5rZUw4WFloMjVLX1lFUndTcEFzQWxnNnBfMEFLM3ZWZFpvN1NORW9odVl5bW1GanA1LTVUMWlZQzJBNkJqdERjRVhocWVaSkE0Z2syUEVXeGZ6YUZNRDlpclJZaVBZWmotR21nSTgydElFRTF4MlBsU2dSU0RpYjMwM2M5NDJQZllaOXZybkRwN3ItU0F1NWxKb0xQNjRhT0x5cl9ucTd0NktBN3pKbkRQR3F4OXlNMkJ2YjNkcDlnRG8?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2021-10-02 | Tunisie : la flambée des prix de l’énergie, 1er test pour le gouvernement Bouden (kapitalis.com) [regime_politics] score 0.65  http://kapitalis.com/tunisie/2021/10/02/tunisie-la-flambee-des-prix-de-lenergie-1er-test-pour-le-gouvernement-bouden/
- headline 2021-11-17 | "Pas besoin de parlement pour avoir une loi de finances (leconomistemaghrebin.com) [law_money, regime_politics] score 0.62  https://www.leconomistemaghrebin.com/2021/11/17/anis-wahabi-besoin-parlement-loi-finances/
- headline 2021-11-13 | FMI-Tunisie : Les réformes de la dernière chance (realites.com.tn) [law_money] score 0.56  https://www.realites.com.tn/2021/11/fmi-tunisie-les-reformes-de-la-derniere-chance/
- headline 2021-12-03 | Yadh Elloumi : «Kais Saied pourrait bien changer le nom de la Tunisie par décret présidentiel ?» (kapitalis.com) [law_energy] score 0.46  http://kapitalis.com/tunisie/2021/12/03/yadh-elloumi-kais-saied-pourrait-bien-changer-le-nom-de-la-tunisie-par-decret-presidentiel/
- headline 2021-10-25 | Tunisie: Que doit faire le gouvernement en priorité? (leaders.com.tn) [regime_politics] score 0.45  http://www.leaders.com.tn/article/32572-tunisie-que-doit-faire-le-gouvernement-en-priorite

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2021-08-11 | media_cloud | Tunisie : La Consommation d’électricité atteint son pic, la STEG recommande la rationalisation et une climatisation à 26° | Publisher: gnet.tn | https://news.gnet.tn/tunisie-la-consommation-delectricite-atteint-son-pic-la-steg-recommande-la-rationalisation-et-une-climatisation-a-26/
- 2021-09-19 | media_cloud | Steg: La production de près de 4 centrales électriques consacrée à la couverture des besoins croissants d'énergie | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2021/09/19/steg-production-4-centrales-electriques-consacree-couverture-besoins-croissants-energie-lutilisation-climatiseurs/
- 2021-11-16 | media_cloud | STEG | La ville de Tajerouine raccordée au gaz naturel | Publisher: lapresse.tn | https://lapresse.tn/115030/steg-la-ville-de-tajerouine-raccordee-au-gaz-naturel/
- 2021-11-13 | media_cloud | La BERD va financer en Tunisie, des projets de production d’énergies renouvelables | Publisher: realites.com.tn | https://www.realites.com.tn/2021/11/la-berd-va-financer-en-tunisie-des-projets-de-production-denergies-renouvelables/
- 2021-12-21 | google_news_rss | Allemagne : production d’électricité renouvelable en baisse en 2021 - Révolution Énergétique | Publisher: Révolution Énergétique | https://news.google.com/rss/articles/CBMirwFBVV95cUxNNHRUY2V5aUFRNmxTa0pULVdhYkZjRWRGdXI4QXBFSXZjS0thUWNtWENiVG5SZEN5MXBYN0tEbkQ1MU5QWnZwd0JsZ3kyTW1HR2Z0YWxUaDBvUWVfRzkyME5mUVdXYXlxMlBOZ2JtSk0yWjFMdUV1WnN3NkZPV0xNelcyZWlERkZmWkh3RzhSbFczd3dzQkNET2FXV01Qd3pVRFY4Y3FiT0hsX3pQSWdr?oc=5
- 2021-12-20 | google_news_rss | Allemagne : la production d'électricité d'origine renouvelable en baisse en 2021 - Connaissance des Énergies | Publisher: Connaissance des Énergies | https://news.google.com/rss/articles/CBMiwAFBVV95cUxPYmw0bThWZExjSXNOemxMbXJvd3h5cTJfNXVEWG5PWlhZSFIzc0N2R2wtRnhDaVlDN1p4bEJjREI5UnVwcjVRTEdwRnh0Z2JnbjRuNHNRVkx4MVpLSUxqdjNpbE5zblhDeUVkVUF5NTRWZ3U2dFBkcE9kak1Pc2xFeGlFQWFMal8zanRUQUc3OUFUdkxxRENHekhtek9lbF9xSlJ3a1M2R2p2WkNUc2hKZHViT2FtZk42YlY4US1VWlM?oc=5
- 2021-11-24 | google_news_rss | Décentraliser la production d’électricité, est-ce plus démocratique ? - Socialter | Publisher: Socialter | https://news.google.com/rss/articles/CBMiigFBVV95cUxNVmplbWY5Vm9OZHplQ1RVNC1QbGJldmFzMDBxd2NCd3RwNGV0bzdHSThPQk03QzMwMlcyV3VqNEJUREQ2aGtYaEVnc0stSkdjVjhTTmtfODBJemVWWXJ6S3FONXg5M2xuTEtYQ2hydVVGRkZ3UUdMZV9UcWg3RVU2cnhkeExlZzFJYUE?oc=5
- 2021-08-10 | media_cloud | Tunisie - Canicule : Enregistrement d'un pic de consommation de l'électricité | Publisher: kapitalis.com | http://kapitalis.com/tunisie/2021/08/10/tunisie-canicule-enregistrement-dun-pic-de-consommation-de-lelectricite/
- 2021-11-26 | media_cloud | Tunisie : La STEG annonce l’ouverture de ses guichets les samedis | Publisher: gnet.tn | https://news.gnet.tn/tunisie-la-steg-annonce-louverture-de-ses-guichets-les-samedis/
- 2021-10-04 | google_news_rss | Concepts et chiffres de l'énergie : La gestion de la production et la distribution de l'électricité - CultureSciences de l'Ingénieur - éduscol STI | Publisher: éduscol STI | https://news.google.com/rss/articles/CBMi5AFBVV95cUxOVmJWSWlub0hQbWs2SlpkckNhdEJUQXhXYzZLYWhlRmxtMW5rZUw4WFloMjVLX1lFUndTcEFzQWxnNnBfMEFLM3ZWZFpvN1NORW9odVl5bW1GanA1LTVUMWlZQzJBNkJqdERjRVhocWVaSkE0Z2syUEVXeGZ6YUZNRDlpclJZaVBZWmotR21nSTgydElFRTF4MlBsU2dSU0RpYjMwM2M5NDJQZllaOXZybkRwN3ItU0F1NWxKb0xQNjRhT0x5cl9ucTd0NktBN3pKbkRQR3F4OXlNMkJ2YjNkcDlnRG8?oc=5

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

- 2024-07-11 | Tunisie : la production totale d’électricité baisse de 0,5% en mai 2024 (kapitalis.com) [electricity_sector] score 0.75  https://kapitalis.com/tunisie/2024/07/11/tunisie-la-production-totale-delectricite-baisse-de-05-en-mai-2024/
- 2024-07-10 | Baisse de la production tunisienne de pétrole et de gaz (kapitalis.com) [fuel_gas_supply] score 0.64  https://kapitalis.com/tunisie/2024/07/10/baisse-de-la-production-tunisienne-de-petrole-et-de-gaz/
- 2024-06-21 | La production d’électricité - Ministère de la Transition écologique (Ministère de la Transition écologique) [electricity_sector] score 0.63  https://news.google.com/rss/articles/CBMifkFVX3lxTE9tUEFvZjVxUmY1T0xMQXFUTExHNGVZcHN0b2libHlwZUEyb25QelkzSGVNZmFIemxyNXZLTEc0OGl0Z3d2Z2o0NDhhMTRQYlFpZGtycHlIMXVlLXNmYTNQWEh3cmpKTXhqV1RvbFdGVlVkTkh0RVBtNWlhUC14UQ?oc=5
- 2024-06-14 | Tunisie : la production de pétrole brut chute de 13% (4 mois 2024) (kapitalis.com) [untagged] score 0.62  https://kapitalis.com/tunisie/2024/06/14/tunisie-la-production-de-petrole-brut-chute-de-13-4-mois-2024/
- 2024-07-06 | Steg : Pas de coupures d'électricité à l'Ariana suite au report des travaux (kapitalis.com) [electricity_outage, electricity_sector] score 0.59  https://kapitalis.com/tunisie/2024/07/06/steg-pas-de-coupures-delectricite-a-lariana-suite-au-report-des-travaux/
- 2024-09-28 | Coupures d'électricité, ce dimanche, à Monastir : Les zones concernées (Steg) (kapitalis.com) [electricity_outage, electricity_sector] score 0.58  https://kapitalis.com/tunisie/2024/09/28/coupures-delectricite-ce-dimanche-a-monastir-les-zones-concernees-steg/
- 2024-06-07 | Inflation climatique en Tunisie (lapresse.tn) [prices_economy] score 0.58  https://lapresse.tn/2024/06/07/inflation-climatique-en-tunisie-defis-et-opportunites-pour-lavenir/
- 2024-07-01 | Tunisie-Séance unique : Les horaires de la Steg (kapitalis.com) [electricity_sector] score 0.58  https://kapitalis.com/tunisie/2024/07/01/tunisie-seance-unique-les-horaires-de-la-steg/
- 2024-08-17 | Guinée: une centrale flottante turque pour pallier à la pénurie d'électricité - RFI (RFI) [electricity_sector, fuel_gas_supply] score 0.57  https://news.google.com/rss/articles/CBMi1wFBVV95cUxNeGlVdjkxWTlaUTg1NU16TnFjcWk0RURGQURoNHpqZVBKZ245RzVVYW1WMEdtRHhJT0RPay16UTFiQS10X3FVUi05NDFZMGVrQTVlR2FFV1dVVkQtMjRYQWxJYXF4TFBZS0JTVjk4MThaQ3NFLVRpaklaRnhVYVBWOXJJQUhBS2o1S3ptTFBhRGx2SnN6a0FJVEUzUjFpZGcwMEpLX08xODQzRWxONmdqOF9tQlBOaC1hS3ROUkF5b0p3ZDJ0bmxCdk13dzJpYnpOV25LLVh1NA?oc=5
- 2024-09-20 | STEG: Réhabilitation des réseaux électriques à Tataouine après des intempéries (gnet.tn) [electricity_sector] score 0.57  https://news.gnet.tn/steg-rehabilitation-des-reseaux-electriques-a-tataouine-apres-des-intemperies/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2024-09-20 | Le tarif d’acheminement de l’électricité (TURPE) augmente le 1er novembre - énergie-info (énergie-info) [law_energy] score 0.60  https://news.google.com/rss/articles/CBMifEFVX3lxTFBWTVdXXzN0WlNWLUF3YXN2eTRVTWFjcDEyZDVvbERlN1ZpeGZCTDNJekgxVEJtWGZkR0JZcE9keV9vSWs1UUZiODdmbTFnUGpDZmYyMG1IVmh1QTdWSTh0ZDlWcEYxX05FcDdKZFY1SXZudm1rZWtFaHJ4WWU?oc=5
- headline 2024-07-02 | L’autorisation de fourniture d’électricité - Le décret tant attendu est paru - Bird & Bird (Bird & Bird) [law_energy] score 0.53  https://news.google.com/rss/articles/CBMixAFBVV95cUxOTW1OcGdXS0dQX3F2THE2Z0h0RUF1V01md2R5aW9ONkk3cnJUbzBQSnNKTnhGak02MjRWemxzWGN1ZGRianU1ZXhVMGxBWWxLT1BrdGlsUDVVRFhQQ0lrZk1pQncxRGdFeENIeldVRlhvdC1kc0JHYy1aMHp6VDZOb0xsbGxvTjFQUE9TRWVPYkpIc0hVeHZUZEEyS0pRZHBPeHpOclhjRkVBU2g0WnJJYlZkd2hReVpFb29wYTJjOF9kYlU0?oc=5
- headline 2024-07-15 | Prix de l’électricité : le gouvernement renonce à appliquer l’augmentation prévue au premier août - Ouest-France (Ouest-France) [regime_politics] score 0.49  https://news.google.com/rss/articles/CBMimAJBVV95cUxOLV9FMWVKVmstNXQ5TWl3eG9HVkJhU0o0YnNXTkpjdWE1b09FbURyRm9IdGQwd2VDbmw4b3ZzbjRRV0hNUm93aHhBRFJXbG1OdXpVRjRvN2hIcWlTWmhjbVBwTHR1aWRyZEpaUm1Oc3EtTFlZY1BoQTJzTmx5aElTYUFkN1NITkFva2w1UWpKSlZoaWZlelVscVQ0T1gwdXUyTVZDWGphOUJqRUp5RmZITDB3UFM1U0JhSmxpcUFzR2lSMXpTT0NnZnAyZlNhZ1F1Uk9QdDZyQ183Mkl6dnVFclNsZEllZnNyeVQyMWQ3RVpTT2c4YzU2VFFfSWtEREtIckxfVFhCaGVWQXBNV3NJeHBIbm5TN2wy?oc=5
- headline 2024-07-11 | Projet Elmed: Le gouvernement autorise la construction d'une ligne électrique haute tension Tunisie-Italie (gnet.tn) [regime_politics] score 0.47  https://news.gnet.tn/projet-elmed-le-gouvernement-autorise-la-construction-dune-ligne-electrique-haute-tension-tunisie-italie/
- headline 2024-06-27 | PPA - Vente directe d’électricité par les producteurs : publication du décret du 27 juin 2024 relatif à l'autorisation de fourniture d'électricité - Cabinet Gossement AVOCATS (Cabinet Gossement AVOCATS) [law_energy] score 0.44  https://news.google.com/rss/articles/CBMiigJBVV95cUxNdjFjVkctc3NhOGJTNDlXRHk4OTJzTW9BR0dVNXk3cF9NcXF5TGkzQVhmc3liSjdVZnd1NVFpMkNKZ2FReU1HS3J6QWdBMHJLNTV6d2tDNFk1eE1wQWdVTWJjd2JxbVJ4T2liOEZZTHVreU1TOGs1Vkt1aW1aaFlQb0pzNmpzUm5iMU5sem1aMkQtaXBtdVUxTXMxS3h1MXdZWnRJUTZUVGd0b3JIM1hKOFpqejBHdHdfMVJFT0pRSFZEVDg1ejExaUJmQXlpTUhtNGNNckV3a1lWTXBRc0VyYVJNRkpEZGtxc3VUU09mb1hoNTlhbmQyeS0xWjBZM0stbEh6aXZ1eHhDUQ?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2024-07-11 | media_cloud | Tunisie : la production totale d’électricité baisse de 0,5% en mai 2024 | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/07/11/tunisie-la-production-totale-delectricite-baisse-de-05-en-mai-2024/
- 2024-07-10 | media_cloud | Baisse de la production tunisienne de pétrole et de gaz | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/07/10/baisse-de-la-production-tunisienne-de-petrole-et-de-gaz/
- 2024-06-21 | google_news_rss | La production d’électricité - Ministère de la Transition écologique | Publisher: Ministère de la Transition écologique | https://news.google.com/rss/articles/CBMifkFVX3lxTE9tUEFvZjVxUmY1T0xMQXFUTExHNGVZcHN0b2libHlwZUEyb25QelkzSGVNZmFIemxyNXZLTEc0OGl0Z3d2Z2o0NDhhMTRQYlFpZGtycHlIMXVlLXNmYTNQWEh3cmpKTXhqV1RvbFdGVlVkTkh0RVBtNWlhUC14UQ?oc=5
- 2024-06-14 | media_cloud | Tunisie : la production de pétrole brut chute de 13% (4 mois 2024) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/06/14/tunisie-la-production-de-petrole-brut-chute-de-13-4-mois-2024/
- 2024-07-06 | media_cloud | Steg : Pas de coupures d'électricité à l'Ariana suite au report des travaux | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/07/06/steg-pas-de-coupures-delectricite-a-lariana-suite-au-report-des-travaux/
- 2024-09-28 | media_cloud | Coupures d'électricité, ce dimanche, à Monastir : Les zones concernées (Steg) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/09/28/coupures-delectricite-ce-dimanche-a-monastir-les-zones-concernees-steg/
- 2024-06-07 | media_cloud | Inflation climatique en Tunisie | Publisher: lapresse.tn | https://lapresse.tn/2024/06/07/inflation-climatique-en-tunisie-defis-et-opportunites-pour-lavenir/
- 2024-07-01 | media_cloud | Tunisie-Séance unique : Les horaires de la Steg | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/07/01/tunisie-seance-unique-les-horaires-de-la-steg/
- 2024-08-17 | google_news_rss | Guinée: une centrale flottante turque pour pallier à la pénurie d'électricité - RFI | Publisher: RFI | https://news.google.com/rss/articles/CBMi1wFBVV95cUxNeGlVdjkxWTlaUTg1NU16TnFjcWk0RURGQURoNHpqZVBKZ245RzVVYW1WMEdtRHhJT0RPay16UTFiQS10X3FVUi05NDFZMGVrQTVlR2FFV1dVVkQtMjRYQWxJYXF4TFBZS0JTVjk4MThaQ3NFLVRpaklaRnhVYVBWOXJJQUhBS2o1S3ptTFBhRGx2SnN6a0FJVEUzUjFpZGcwMEpLX08xODQzRWxONmdqOF9tQlBOaC1hS3ROUkF5b0p3ZDJ0bmxCdk13dzJpYnpOV25LLVh1NA?oc=5
- 2024-09-20 | media_cloud | STEG: Réhabilitation des réseaux électriques à Tataouine après des intempéries | Publisher: gnet.tn | https://news.gnet.tn/steg-rehabilitation-des-reseaux-electriques-a-tataouine-apres-des-intemperies/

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

- 2024-07-11 | Tunisie : la production totale d’électricité baisse de 0,5% en mai 2024 (kapitalis.com) [electricity_sector] score 0.75  https://kapitalis.com/tunisie/2024/07/11/tunisie-la-production-totale-delectricite-baisse-de-05-en-mai-2024/
- 2024-11-19 | Une baisse lÃ©gÃ¨re de la production dâ€™Ã©lectricitÃ© en Tunisie Ã fin septembre 2024 (gnet.tn) [untagged] score 0.64  https://news.gnet.tn/une-baisse-legere-de-la-production-delectricite-en-tunisie-a-fin-septembre-2024/
- 2024-07-10 | Baisse de la production tunisienne de pétrole et de gaz (kapitalis.com) [fuel_gas_supply] score 0.64  https://kapitalis.com/tunisie/2024/07/10/baisse-de-la-production-tunisienne-de-petrole-et-de-gaz/
- 2024-07-06 | Steg : Pas de coupures d'électricité à l'Ariana suite au report des travaux (kapitalis.com) [electricity_outage, electricity_sector] score 0.59  https://kapitalis.com/tunisie/2024/07/06/steg-pas-de-coupures-delectricite-a-lariana-suite-au-report-des-travaux/
- 2024-11-22 | Tunisie: Le gouvernement adopte des mesures urgentes pour moderniser la STEG (lapresse.tn) [electricity_sector, regime_politics] score 0.59  https://lapresse.tn/2024/11/22/tunisie-le-gouvernement-adopte-des-mesures-urgentes-pour-moderniser-la-steg/
- 2024-09-28 | Coupures d'électricité, ce dimanche, à Monastir : Les zones concernées (Steg) (kapitalis.com) [electricity_outage, electricity_sector] score 0.58  https://kapitalis.com/tunisie/2024/09/28/coupures-delectricite-ce-dimanche-a-monastir-les-zones-concernees-steg/
- 2024-07-01 | Tunisie-Séance unique : Les horaires de la Steg (kapitalis.com) [electricity_sector] score 0.58  https://kapitalis.com/tunisie/2024/07/01/tunisie-seance-unique-les-horaires-de-la-steg/
- 2024-08-17 | Guinée: une centrale flottante turque pour pallier à la pénurie d'électricité - RFI (RFI) [electricity_sector, fuel_gas_supply] score 0.57  https://news.google.com/rss/articles/CBMi1wFBVV95cUxNeGlVdjkxWTlaUTg1NU16TnFjcWk0RURGQURoNHpqZVBKZ245RzVVYW1WMEdtRHhJT0RPay16UTFiQS10X3FVUi05NDFZMGVrQTVlR2FFV1dVVkQtMjRYQWxJYXF4TFBZS0JTVjk4MThaQ3NFLVRpaklaRnhVYVBWOXJJQUhBS2o1S3ptTFBhRGx2SnN6a0FJVEUzUjFpZGcwMEpLX08xODQzRWxONmdqOF9tQlBOaC1hS3ROUkF5b0p3ZDJ0bmxCdk13dzJpYnpOV25LLVh1NA?oc=5
- 2024-09-20 | STEG: Réhabilitation des réseaux électriques à Tataouine après des intempéries (gnet.tn) [electricity_sector] score 0.57  https://news.gnet.tn/steg-rehabilitation-des-reseaux-electriques-a-tataouine-apres-des-intemperies/
- 2024-11-21 | La Tunisie mise sur les énergies renouvelables pour sécuriser son approvisionnement électrique à travers un investissement de plus 7 milliards de dinars (realites.com.tn) [law_money, law_energy] score 0.54  https://realites.com.tn/fr/la-tunisie-mise-sur-les-energies-renouvelables-pour-securiser-son-approvisionnement-electrique-a-travers-un-investissement-de-plus-7-milliards-de-dinars/

**Policy, law and regime**
- 2024-10-06 [regime] Presidential election (reference list, UNVERIFIED)
- headline 2024-11-15 | Loi de finances 2025 (realites.com.tn) [law_money] score 0.70  https://realites.com.tn/fr/loi-de-finances-2025-un-budget-ambitieux-pour-relancer-lindustrie-nationale/
- headline 2024-09-20 | Le tarif d’acheminement de l’électricité (TURPE) augmente le 1er novembre - énergie-info (énergie-info) [law_energy] score 0.60  https://news.google.com/rss/articles/CBMifEFVX3lxTFBWTVdXXzN0WlNWLUF3YXN2eTRVTWFjcDEyZDVvbERlN1ZpeGZCTDNJekgxVEJtWGZkR0JZcE9keV9vSWs1UUZiODdmbTFnUGpDZmYyMG1IVmh1QTdWSTh0ZDlWcEYxX05FcDdKZFY1SXZudm1rZWtFaHJ4WWU?oc=5
- headline 2024-07-02 | L’autorisation de fourniture d’électricité - Le décret tant attendu est paru - Bird & Bird (Bird & Bird) [law_energy] score 0.53  https://news.google.com/rss/articles/CBMixAFBVV95cUxOTW1OcGdXS0dQX3F2THE2Z0h0RUF1V01md2R5aW9ONkk3cnJUbzBQSnNKTnhGak02MjRWemxzWGN1ZGRianU1ZXhVMGxBWWxLT1BrdGlsUDVVRFhQQ0lrZk1pQncxRGdFeENIeldVRlhvdC1kc0JHYy1aMHp6VDZOb0xsbGxvTjFQUE9TRWVPYkpIc0hVeHZUZEEyS0pRZHBPeHpOclhjRkVBU2g0WnJJYlZkd2hReVpFb29wYTJjOF9kYlU0?oc=5
- headline 2024-10-17 | La CRE consulte sur le futur tarif d’utilisation des réseaux publics d’électricité (TURPE 7) – transport et distribution – pour la période 2025-2028 - Commission de régulation de l'énergie | CRE (Commission de régulation de l'énergie | CRE) [law_energy] score 0.52  https://news.google.com/rss/articles/CBMinAJBVV95cUxQZWtYdGVvM3dRWEpXMGRzWDVaWDdOMVdVZ3FlbTZZX1phaDN2REZ0djQwbUVVZVNUYXJORHkyVkhwd3BGcklscmRFMW13VlZoRlUwUFdLUm82bXNDajl0ODdyd19qRHVfWjJZZldsbWxIWHZuc2s2Nnhla2oxMjVIckdEUTZHbTZTRHlTbWF2YXRhTXlLb01IWHZjQVNsUU5ITWlGak9PR1ZTcVB0MUptUWcyOGJuVjdZUEk4TkRoZ2pmamFJSFpMSHFBWF9HdkoyeUo5QUxCUkl6azNVT3UzeDJpWmlibXVNTXdybGtpVmU4amY4QUdEN1V5enlCNTR5TG9sN1o1elJudzdja2ZMdEM2T2l4VmNab1JOWg?oc=5
- headline 2024-10-23 | Bouclier tarifaire sur l'électricité et le gaz lors de la crise 2021 - 2025 - Connaissance des Énergies (Connaissance des Énergies) [law_energy] score 0.49  https://news.google.com/rss/articles/CBMihgFBVV95cUxPYUstQ0UtSHZRZWJjbFV2UG5FUDV5OGU2MXc5UDVMTi0yXy1ONndKVnVRR2Nwejc0dV93UnRjUEtDc3dLLXU0d2FNck5QX3ZNdzFhV25YZGU4MzVIX3p0ejVTVHp1eWxHcEZGQWVFMGFERjk4eUdETGlYbkhNemhkMXYwZW11UQ?oc=5

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2024-07-11 | media_cloud | Tunisie : la production totale d’électricité baisse de 0,5% en mai 2024 | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/07/11/tunisie-la-production-totale-delectricite-baisse-de-05-en-mai-2024/
- 2024-11-19 | media_cloud | Une baisse lÃ©gÃ¨re de la production dâ€™Ã©lectricitÃ© en Tunisie Ã fin septembre 2024 | Publisher: gnet.tn | https://news.gnet.tn/une-baisse-legere-de-la-production-delectricite-en-tunisie-a-fin-septembre-2024/
- 2024-07-10 | media_cloud | Baisse de la production tunisienne de pétrole et de gaz | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/07/10/baisse-de-la-production-tunisienne-de-petrole-et-de-gaz/
- 2024-07-06 | media_cloud | Steg : Pas de coupures d'électricité à l'Ariana suite au report des travaux | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/07/06/steg-pas-de-coupures-delectricite-a-lariana-suite-au-report-des-travaux/
- 2024-11-22 | media_cloud | Tunisie: Le gouvernement adopte des mesures urgentes pour moderniser la STEG | Publisher: lapresse.tn | https://lapresse.tn/2024/11/22/tunisie-le-gouvernement-adopte-des-mesures-urgentes-pour-moderniser-la-steg/
- 2024-09-28 | media_cloud | Coupures d'électricité, ce dimanche, à Monastir : Les zones concernées (Steg) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/09/28/coupures-delectricite-ce-dimanche-a-monastir-les-zones-concernees-steg/
- 2024-07-01 | media_cloud | Tunisie-Séance unique : Les horaires de la Steg | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2024/07/01/tunisie-seance-unique-les-horaires-de-la-steg/
- 2024-08-17 | google_news_rss | Guinée: une centrale flottante turque pour pallier à la pénurie d'électricité - RFI | Publisher: RFI | https://news.google.com/rss/articles/CBMi1wFBVV95cUxNeGlVdjkxWTlaUTg1NU16TnFjcWk0RURGQURoNHpqZVBKZ245RzVVYW1WMEdtRHhJT0RPay16UTFiQS10X3FVUi05NDFZMGVrQTVlR2FFV1dVVkQtMjRYQWxJYXF4TFBZS0JTVjk4MThaQ3NFLVRpaklaRnhVYVBWOXJJQUhBS2o1S3ptTFBhRGx2SnN6a0FJVEUzUjFpZGcwMEpLX08xODQzRWxONmdqOF9tQlBOaC1hS3ROUkF5b0p3ZDJ0bmxCdk13dzJpYnpOV25LLVh1NA?oc=5
- 2024-09-20 | media_cloud | STEG: Réhabilitation des réseaux électriques à Tataouine après des intempéries | Publisher: gnet.tn | https://news.gnet.tn/steg-rehabilitation-des-reseaux-electriques-a-tataouine-apres-des-intemperies/
- 2024-11-21 | media_cloud | La Tunisie mise sur les énergies renouvelables pour sécuriser son approvisionnement électrique à travers un investissement de plus 7 milliards de dinars | Publisher: realites.com.tn | https://realites.com.tn/fr/la-tunisie-mise-sur-les-energies-renouvelables-pour-securiser-son-approvisionnement-electrique-a-travers-un-investissement-de-plus-7-milliards-de-dinars/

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

- 2025-04-20 | la production d’électricité en Tunisie augmente de 2 % à fin février 2025 (lapresse.tn) [electricity_sector] score 0.74  https://lapresse.tn/2025/04/20/energie-la-production-delectricite-en-tunisie-augmente-de-2-a-fin-fevrier-2025/
- 2025-06-14 | Coupures d’électricité le 15 juin : Les zones concernées (Steg) (kapitalis.com) [electricity_outage, electricity_sector] score 0.56  https://kapitalis.com/tunisie/2025/06/14/coupures-delectricite-le-15-juin-les-zones-concernees-steg/
- 2025-05-23 | Tunisie │ Décès de Mokhtar Dakhlia, premier DG de la Steg (kapitalis.com) [electricity_sector] score 0.55  https://kapitalis.com/tunisie/2025/05/23/tunisie-%E2%94%82-deces-de-mokhtar-dakhlia-premier-dg-de-la-steg/
- 2025-04-30 | La STEG prévient d’interruptions de courant dans cette ville (realites.com.tn) [electricity_sector] score 0.52  https://realites.com.tn/fr/la-steg-previent-dinterruptions-de-courant-dans-cette-ville/
- 2025-04-29 | Panne d'électricité géante: l'électricité presque entièrement rétablie en Espagne et au Portugal - BFM (BFM) [electricity_outage, electricity_sector] score 0.51  https://news.google.com/rss/articles/CBMi9wFBVV95cUxNUUQzUmowcEZqSF9CUDVjUHdKRGFYRkstd2RlbW9fZjBxRFh1VUlVRHJrSVNUb2JrMUtXV3NqYnNqQS0tMmZGT1FvcUc2QVJIeGFSRFAtRFNnRDA3ZE5DWkEyX2hma3ZWNTBmYjluOE5CbUYzaTdtdUxaajZKMVdIM29vM0hWdDFPek5ya19sRTV2X09UQmZNdUtRWjVCeHhMRi0wdVlxRHhUbW44TDJYa1JiZ1JLZ1g0Q2FXeThrb0hSTGZTN1A4VlVKcmxCLUtIWS16UWlyZU82djJ4M2oxVTBCWVF2Wk9Hcl9PWUFqWllOOTJEWjdz?oc=5
- 2025-04-28 | l’état d’urgence déclaré après une vaste panne d’électricité (lapresse.tn) [electricity_outage, electricity_sector] score 0.50  https://lapresse.tn/2025/04/28/espagne-letat-durgence-declare-apres-une-vaste-panne-delectricite/
- 2025-04-10 | La CRE publie son 1er observatoire relatif aux contrats d’achat d’électricité portant sur des actifs de production d’électricité renouvelable (« PPA ») en France métropolitaine continentale et formule des recommandations en faveur de leur développement - Commission de régulation de l'énergie | CRE (Commission de régulation de l'énergie | CRE) [electricity_sector] score 0.50  https://news.google.com/rss/articles/CBMitANBVV95cUxOTkdMUy1vMXI4eFlWbTNGemRpczNJU3RQWEREUUthdGdtZTFlTlNMcDRsRWRuVVIyS2tmMlZ3dDhqUlFlb2h0VHotQnU2VGdBZDNGaE12QUl6RDFCZHVlUGlBRnk0UFhEbmMtWTRLeGZLendVZDF4N215Z2NRV09YS05oR2pmbG1scmNxRlo5SG1nbWVtbFlkNUYxZU9UOElSRktpa3c2bHk3NjROaHE5WGJPbk5FZE9scWVSQk9HbGk0eTBIQzVzMVNYVFBMdXVjTkNqR2NJRmM4S25jZWhYeWg2emstSGhTYV8tWENmejg0NGpvVERSYmxaRVFFYnNPbkpvWWZLNGZIdTUwYV9fTXVPeDVlNEFtY0FhSEZhR29uTUIwcEQ2X2tNUEc3eFlESGUxaVpNMXlJQlJnWkw5dEFtZXRFeHdUb21UNHhvbWNKY1hEN3hWYXBTT0RCeUFYOVEydzNxSk94WVhFMTQwa3NNdzJlYTVzdjhLU09GSF9TSUtXaDBQX2JELUNxX25pSlJ5eE1fa2tiTUo5TnloclBSUDByTkMxNXcwTGdkQzQyYXRa?oc=5
- 2025-07-01 | Le prix du kWh en Tunisie s’établit à environ 472 millimes, dont 70 % liés au gaz naturel (lapresse.tn) [fuel_gas_supply, prices_economy] score 0.49  https://lapresse.tn/2025/07/01/le-prix-du-kwh-en-tunisie-setablit-a-environ-472-millimes-dont-70-lies-au-gaz-naturel/
- 2025-05-27 | Endettement massif de la STEG (realites.com.tn) [electricity_sector, law_money] score 0.48  https://realites.com.tn/fr/endettement-de-la-steg-appel-a-la-moderation-energetique/
- 2025-05-15 | Suivi de l’avancement des projets d’électricité et de gaz : l’État veut accélérer le rythme (gnet.tn) [electricity_sector, fuel_gas_supply] score 0.48  https://news.gnet.tn/suivi-de-lavancement-des-projets-delectricite-et-de-gaz-letat-veut-accelerer-le-rythme/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2025-04-22 | FMI: Perspectives économiques contrastées pour la Tunisie et ses voisins en 2025 (realites.com.tn) [law_money] score 0.47  https://realites.com.tn/fr/fmi-perspectives-economiques-contrastees-pour-la-tunisie-et-ses-voisins-en-2025/
- headline 2025-05-31 | Déficit énergétique: 10,8 milliards de dinars en 2024 en Tunisie (lapresse.tn) [law_money] score 0.45  https://lapresse.tn/2025/05/31/deficit-energetique-108-milliards-de-dinars-en-2024-en-tunisie/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2025-04-20 | media_cloud | la production d’électricité en Tunisie augmente de 2 % à fin février 2025 | Publisher: lapresse.tn | https://lapresse.tn/2025/04/20/energie-la-production-delectricite-en-tunisie-augmente-de-2-a-fin-fevrier-2025/
- 2025-06-14 | media_cloud | Coupures d’électricité le 15 juin : Les zones concernées (Steg) | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2025/06/14/coupures-delectricite-le-15-juin-les-zones-concernees-steg/
- 2025-05-23 | media_cloud | Tunisie │ Décès de Mokhtar Dakhlia, premier DG de la Steg | Publisher: kapitalis.com | https://kapitalis.com/tunisie/2025/05/23/tunisie-%E2%94%82-deces-de-mokhtar-dakhlia-premier-dg-de-la-steg/
- 2025-04-30 | media_cloud | La STEG prévient d’interruptions de courant dans cette ville | Publisher: realites.com.tn | https://realites.com.tn/fr/la-steg-previent-dinterruptions-de-courant-dans-cette-ville/
- 2025-04-29 | google_news_rss | Panne d'électricité géante: l'électricité presque entièrement rétablie en Espagne et au Portugal - BFM | Publisher: BFM | https://news.google.com/rss/articles/CBMi9wFBVV95cUxNUUQzUmowcEZqSF9CUDVjUHdKRGFYRkstd2RlbW9fZjBxRFh1VUlVRHJrSVNUb2JrMUtXV3NqYnNqQS0tMmZGT1FvcUc2QVJIeGFSRFAtRFNnRDA3ZE5DWkEyX2hma3ZWNTBmYjluOE5CbUYzaTdtdUxaajZKMVdIM29vM0hWdDFPek5ya19sRTV2X09UQmZNdUtRWjVCeHhMRi0wdVlxRHhUbW44TDJYa1JiZ1JLZ1g0Q2FXeThrb0hSTGZTN1A4VlVKcmxCLUtIWS16UWlyZU82djJ4M2oxVTBCWVF2Wk9Hcl9PWUFqWllOOTJEWjdz?oc=5
- 2025-04-28 | media_cloud | l’état d’urgence déclaré après une vaste panne d’électricité | Publisher: lapresse.tn | https://lapresse.tn/2025/04/28/espagne-letat-durgence-declare-apres-une-vaste-panne-delectricite/
- 2025-04-10 | google_news_rss | La CRE publie son 1er observatoire relatif aux contrats d’achat d’électricité portant sur des actifs de production d’électricité renouvelable (« PPA ») en France métropolitaine continentale et formule des recommandations en faveur de leur développement - Commission de régulation de l'énergie | CRE | Publisher: Commission de régulation de l'énergie | CRE | https://news.google.com/rss/articles/CBMitANBVV95cUxOTkdMUy1vMXI4eFlWbTNGemRpczNJU3RQWEREUUthdGdtZTFlTlNMcDRsRWRuVVIyS2tmMlZ3dDhqUlFlb2h0VHotQnU2VGdBZDNGaE12QUl6RDFCZHVlUGlBRnk0UFhEbmMtWTRLeGZLendVZDF4N215Z2NRV09YS05oR2pmbG1scmNxRlo5SG1nbWVtbFlkNUYxZU9UOElSRktpa3c2bHk3NjROaHE5WGJPbk5FZE9scWVSQk9HbGk0eTBIQzVzMVNYVFBMdXVjTkNqR2NJRmM4S25jZWhYeWg2emstSGhTYV8tWENmejg0NGpvVERSYmxaRVFFYnNPbkpvWWZLNGZIdTUwYV9fTXVPeDVlNEFtY0FhSEZhR29uTUIwcEQ2X2tNUEc3eFlESGUxaVpNMXlJQlJnWkw5dEFtZXRFeHdUb21UNHhvbWNKY1hEN3hWYXBTT0RCeUFYOVEydzNxSk94WVhFMTQwa3NNdzJlYTVzdjhLU09GSF9TSUtXaDBQX2JELUNxX25pSlJ5eE1fa2tiTUo5TnloclBSUDByTkMxNXcwTGdkQzQyYXRa?oc=5
- 2025-07-01 | media_cloud | Le prix du kWh en Tunisie s’établit à environ 472 millimes, dont 70 % liés au gaz naturel | Publisher: lapresse.tn | https://lapresse.tn/2025/07/01/le-prix-du-kwh-en-tunisie-setablit-a-environ-472-millimes-dont-70-lies-au-gaz-naturel/
- 2025-05-27 | media_cloud | Endettement massif de la STEG | Publisher: realites.com.tn | https://realites.com.tn/fr/endettement-de-la-steg-appel-a-la-moderation-energetique/
- 2025-05-15 | media_cloud | Suivi de l’avancement des projets d’électricité et de gaz : l’État veut accélérer le rythme | Publisher: gnet.tn | https://news.gnet.tn/suivi-de-lavancement-des-projets-delectricite-et-de-gaz-letat-veut-accelerer-le-rythme/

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

- 2016-12-03 | STEG: Kasserine privée d’électricité, demain (realites.com.tn) [electricity_sector] score 0.63  http://www.realites.com.tn/2016/12/steg-kasserine-privee-delectricite-demain/?pk_campaign=feed&pk_kwd=steg-kasserine-privee-delectricite-demain
- 2016-11-03 | La STEG sous le poids d’une dette astronomique (realites.com.tn) [electricity_sector, law_money] score 0.52  http://www.realites.com.tn/2016/11/la-steg-sous-le-poids-dune-dette-astronomique/?pk_campaign=feed&pk_kwd=la-steg-sous-le-poids-dune-dette-astronomique
- 2016-09-01 | Fiabiliser l'approvisionnement en électricité dans l'ensemble du pays | AFD - AFD - Agence Française de Développement (AFD - Agence Française de Développement) [electricity_sector] score 0.50  https://news.google.com/rss/articles/CBMingFBVV95cUxQQUZzUzV1cWVLSmRNUXp4RGVMZFBkbDBPbzdtd0MzdlpKMmFWblk5MDlsT2s3a1JrU1VvTHkxVU1vRDc1OTVzNXVVTnNFUmJJQ2F1Q1lTZEhfdHRBV05mdkdFQ1JUV0NTU21LSHNLTC0tc3JqOERMQ1NkWFR2QUdEWUQzblJJYmY2N1BDYV95bDhmSVIyTC1PTkdfck9HUQ?oc=5
- 2016-12-20 | Exercice national de sûreté nucléaire au Centre nucléaire de production d’électricité (CNPE) de Cruas-Meysse - www.ardeche.gouv.fr (www.ardeche.gouv.fr) [electricity_sector] score 0.50  https://news.google.com/rss/articles/CBMiwAJBVV95cUxNd1pWLWVMUHFpUnVhdnh4alVyZlBoNlJobWRoZkg4Mnl4aE9Zam5XTVlOSENMc1kxaWhUd1g5eHBITWxIdW9NUm1HX3hkbW5zSFpnVk9YUmpOSmhQMkZueW5DU0tiX0RORGFLUERMWjB3WUNlcTZ5VzIxTnRmQ183ZVlTYXpVX3pBSklXM0VQVkEwcHNBU1JHTlNBU3NCd3pnTm9pWkpFRnl1RF82alhiX1RNMGM0VGFaSXI4OXJFdzJZSkdKYVFGMHN5VGtuVzMyYWVXRklLbk9tbU9uRmQwVllkZE9iUEJIR0ZYcGVpN2wzZURqN0g3WUxQclJBcjdoYS1NYnpaNnR5QlNsc0ZrVEhIMDRXN3Z0cFB3SUNENUI0X3lqRjFjN3RNYUpPTEg0RFdUdjZiN0VqX1pLcHhTZA?oc=5
- 2016-11-22 | Un ingénieur tunisien invente un dos d’âne générateur d’électricité (realites.com.tn) [electricity_sector] score 0.48  http://www.realites.com.tn/2016/11/un-ingenieur-tunisien-invente-un-dos-dane-generateur-delectricite/?pk_campaign=feed&pk_kwd=un-ingenieur-tunisien-invente-un-dos-dane-generateur-delectricite
- 2016-11-29 | Tunisia 2020 (leconomistemaghrebin.com) [untagged] score 0.45  http://www.leconomistemaghrebin.com/2016/11/29/tunisia-2020-programme-officiel/
- 2016-12-25 | Nouveau PDG pour la STEG (realites.com.tn) [electricity_sector] score 0.45  http://www.realites.com.tn/2016/12/la-steg-a-son-nouveau-pdg/?pk_campaign=feed&pk_kwd=la-steg-a-son-nouveau-pdg
- 2016-11-28 | Tunisia 2020: la BEI signera de nouveaux financements de 502 millions d'euros (leconomistemaghrebin.com) [untagged] score 0.45  http://www.leconomistemaghrebin.com/2016/11/28/tunisia-2020-bei-signera-de-nouveaux-financements-de-502-millions-deuros/
- 2016-08-29 | Le Grand Tunis sans électricité la nuit du 29 août (realites.com.tn) [electricity_sector] score 0.44  http://www.realites.com.tn/2016/08/le-grand-tunis-sans-electricite-la-nuit-du-29-aout/
- 2016-11-22 | la Tunisie à l’épreuve de la transition économique (leconomistemaghrebin.com) [untagged] score 0.43  http://www.leconomistemaghrebin.com/2016/11/22/tunisia-2020-regards-croises-conference-internationale-investissement/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2016-12-03 | Loi de finances 2017 (realites.com.tn) [law_money] score 0.70  http://www.realites.com.tn/2016/12/loi-de-finances-2017-les-avocats-encore-en-rogne/?pk_campaign=feed&pk_kwd=loi-de-finances-2017-les-avocats-encore-en-rogne
- headline 2016-12-13 | Adoption de la loi de Finances 2017 … Et après ! (realites.com.tn) [law_money] score 0.64  http://www.realites.com.tn/2016/12/adoption-de-la-loi-de-finances-2017-et-apres/?pk_campaign=feed&pk_kwd=adoption-de-la-loi-de-finances-2017-et-apres
- headline 2016-11-04 | des factures « électrisantes » faute de subvention de l’Etat (realites.com.tn) [law_money] score 0.51  http://www.realites.com.tn/2017/07/steg-des-factures-electrisantes-faute-de-subvention-de-letat/
- headline 2016-12-03 | Accord gouvernement-UGTT: le FMI serait-il contre? (realites.com.tn) [law_money, regime_politics] score 0.45  http://www.realites.com.tn/2016/12/accord-gouvernement-ugtt-le-fmi-serait-il-contre/?pk_campaign=feed&pk_kwd=accord-gouvernement-ugtt-le-fmi-serait-il-contre
- headline 2016-12-21 | Le spectre de la grève hante le gouvernement (realites.com.tn) [regime_politics] score 0.33  http://www.realites.com.tn/2016/12/un-spectre-hante-le-gouvernement-le-spectre-de-la-greve/?pk_campaign=feed&pk_kwd=un-spectre-hante-le-gouvernement-le-spectre-de-la-greve

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2016-12-03 | media_cloud | STEG: Kasserine privée d’électricité, demain | Publisher: realites.com.tn | http://www.realites.com.tn/2016/12/steg-kasserine-privee-delectricite-demain/?pk_campaign=feed&pk_kwd=steg-kasserine-privee-delectricite-demain
- 2016-11-03 | media_cloud | La STEG sous le poids d’une dette astronomique | Publisher: realites.com.tn | http://www.realites.com.tn/2016/11/la-steg-sous-le-poids-dune-dette-astronomique/?pk_campaign=feed&pk_kwd=la-steg-sous-le-poids-dune-dette-astronomique
- 2016-09-01 | google_news_rss | Fiabiliser l'approvisionnement en électricité dans l'ensemble du pays | AFD - AFD - Agence Française de Développement | Publisher: AFD - Agence Française de Développement | https://news.google.com/rss/articles/CBMingFBVV95cUxQQUZzUzV1cWVLSmRNUXp4RGVMZFBkbDBPbzdtd0MzdlpKMmFWblk5MDlsT2s3a1JrU1VvTHkxVU1vRDc1OTVzNXVVTnNFUmJJQ2F1Q1lTZEhfdHRBV05mdkdFQ1JUV0NTU21LSHNLTC0tc3JqOERMQ1NkWFR2QUdEWUQzblJJYmY2N1BDYV95bDhmSVIyTC1PTkdfck9HUQ?oc=5
- 2016-12-20 | google_news_rss | Exercice national de sûreté nucléaire au Centre nucléaire de production d’électricité (CNPE) de Cruas-Meysse - www.ardeche.gouv.fr | Publisher: www.ardeche.gouv.fr | https://news.google.com/rss/articles/CBMiwAJBVV95cUxNd1pWLWVMUHFpUnVhdnh4alVyZlBoNlJobWRoZkg4Mnl4aE9Zam5XTVlOSENMc1kxaWhUd1g5eHBITWxIdW9NUm1HX3hkbW5zSFpnVk9YUmpOSmhQMkZueW5DU0tiX0RORGFLUERMWjB3WUNlcTZ5VzIxTnRmQ183ZVlTYXpVX3pBSklXM0VQVkEwcHNBU1JHTlNBU3NCd3pnTm9pWkpFRnl1RF82alhiX1RNMGM0VGFaSXI4OXJFdzJZSkdKYVFGMHN5VGtuVzMyYWVXRklLbk9tbU9uRmQwVllkZE9iUEJIR0ZYcGVpN2wzZURqN0g3WUxQclJBcjdoYS1NYnpaNnR5QlNsc0ZrVEhIMDRXN3Z0cFB3SUNENUI0X3lqRjFjN3RNYUpPTEg0RFdUdjZiN0VqX1pLcHhTZA?oc=5
- 2016-11-22 | media_cloud | Un ingénieur tunisien invente un dos d’âne générateur d’électricité | Publisher: realites.com.tn | http://www.realites.com.tn/2016/11/un-ingenieur-tunisien-invente-un-dos-dane-generateur-delectricite/?pk_campaign=feed&pk_kwd=un-ingenieur-tunisien-invente-un-dos-dane-generateur-delectricite
- 2016-11-29 | media_cloud | Tunisia 2020 | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2016/11/29/tunisia-2020-programme-officiel/
- 2016-12-25 | media_cloud | Nouveau PDG pour la STEG | Publisher: realites.com.tn | http://www.realites.com.tn/2016/12/la-steg-a-son-nouveau-pdg/?pk_campaign=feed&pk_kwd=la-steg-a-son-nouveau-pdg
- 2016-11-28 | media_cloud | Tunisia 2020: la BEI signera de nouveaux financements de 502 millions d'euros | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2016/11/28/tunisia-2020-bei-signera-de-nouveaux-financements-de-502-millions-deuros/
- 2016-08-29 | media_cloud | Le Grand Tunis sans électricité la nuit du 29 août | Publisher: realites.com.tn | http://www.realites.com.tn/2016/08/le-grand-tunis-sans-electricite-la-nuit-du-29-aout/
- 2016-11-22 | media_cloud | la Tunisie à l’épreuve de la transition économique | Publisher: leconomistemaghrebin.com | http://www.leconomistemaghrebin.com/2016/11/22/tunisia-2020-regards-croises-conference-internationale-investissement/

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

- 2019-06-25 | Gaz et électricité : la STEG aurait augmenté ses tarifs (realites.com.tn) [electricity_sector, fuel_gas_supply, law_energy] score 0.68  https://www.realites.com.tn/2019/06/gaz-et-electricite-la-steg-aurait-augmente-ses-tarifs/
- 2019-06-25 | La STEG revoit à la hausse les tarifs de l’électricité et du gaz de 12 à 15 % (gnet.tn) [electricity_sector, fuel_gas_supply, law_energy] score 0.61  https://news.gnet.tn/la-steg-revoit-a-la-hausse-les-tarifs-de-lelectricite-et-du-gaz-de-12-a-15/
- 2019-06-08 | Tunisie: Annulation de la grève des agents de la STEG (realites.com.tn) [electricity_sector, unrest_strike] score 0.56  https://www.realites.com.tn/2019/06/tunisie-annulation-de-la-greve-des-agents-de-la-steg/
- 2019-07-10 | Pic de chaleur : après la SONEDE, la STEG appelle à éviter la sur-consommation d'électricité (realites.com.tn) [electricity_sector, heat_cold] score 0.56  https://www.realites.com.tn/2019/07/pic-de-chaleur-apres-la-sonede-la-steg-appelle-a-eviter-la-sur-consommation-delectricite/
- 2019-08-07 | Youssef Chahed inaugure à Tozeur la production d’électricité photovoltaïque de la Station Tozeur 1 et le démarrage de la réalisation de Tozeur 2 (tunivisions.net) [electricity_sector] score 0.55  https://tunivisions.net/28015/youssef-chahed-a-tozeur-inaugure-la-production-delectricite-photovoltaique-de-la-station-tozeur-1-et-le-demarrage-de-la-realisation-de-tozeur-2/
- 2019-09-03 | Kairouan: 2 établissements scolaires privés de l’électricité pour non paiement des factures de la STEG (realites.com.tn) [electricity_sector] score 0.53  https://www.realites.com.tn/2019/09/kairouan-2-etablissements-scolaires-prives-de-lelectricite-pour-non-paiement-des-factures-de-la-steg/
- 2019-08-12 | Coupures d'électricité au jour de l'Aïd Al Idha : tout sera rétabli ce lundi selon la STEG (realites.com.tn) [electricity_outage, electricity_sector] score 0.52  https://www.realites.com.tn/2019/08/coupures-delectricite-au-jour-de-laid-al-idha-tout-sera-retabli-ce-lundi-selon-la-steg/
- 2019-09-18 | Gestion des déchets et production d’électricité en Afrique : l’incinération au service de la ville durable - l'Institut français des relations internationales (IFRI) (l'Institut français des relations internationales (IFRI)) [electricity_sector] score 0.51  https://news.google.com/rss/articles/CBMiuwFBVV95cUxPT1dNWG9vdHdycVVlUm8yelBHVUdxUEk2cHF2d0ZhVnpSMmJjVnhXZWhoLThuOU44TzlCdzA1ZnRoWW1YczhNMTE4MnhQdGN3T3lGaHhjRzVSU0hxdUx2RTlaVzd3S0ZSMHcxcEtrWG1USTBkU3pQYUpOTXN2Z1IxRUhLSDF2U2RJZ1hvcDRyeUtBQkVxRUhmazFmWGlxU2g0RjYwaUl6ZVgwT1NySG85TFdmNEFRRWttbHZn?oc=5
- 2019-07-14 | New York : panne d'électricité géante, Times Square plongé dans le noir - Actu.fr (Actu.fr) [electricity_outage, electricity_sector] score 0.51  https://news.google.com/rss/articles/CBMiogFBVV95cUxQVS1ORUdWR0MxZ2pIdWJodU9MNWVFejlpdC1ERW85OTdxc2F6NkJ0bzJuZDRndDhzUU5UUFlaTWlSZUhDVzRIbmc0cFllYUY1LV9ackF1TWRnOTFQUWNzcTBMZXBNSU5EYUduRzlxYzZXcERzcWs5ZmZMSE5vZU95SGVKZE9KWXdDc3RSeWhhX0VEN0NXN3p6VndUWWxhNnFGcVE?oc=5
- 2019-07-14 | New York : panne d'électricité géante, Times Square plongé dans le noir - Le Point (Le Point) [electricity_outage, electricity_sector] score 0.51  https://news.google.com/rss/articles/CBMiwAFBVV95cUxQMkFKNlNVT1huV09aWUZYOUsxWGNQREtEbERrYVpiekgwanpFbWd3YnBlQTBXRTUyZkk1OFIzeDctTmNPQ1VJUm80UmlrcnlYa2s0NkoycWlvOTFiX2syMDEyaG5wby1FNmNOaXE4emdMbVVwMkZzV3FtdVVHZ2tOdDBHWUhkOTZBaGZmRTYyTlJYUTVfV3B5SW13NkVCeTFTeWpUbElIS0M0dlhVa2J4bWZRa1B2WTN3R3FRc3lYZUU?oc=5

**Policy, law and regime**
- 2019-10-13 [regime] Presidential runoff (Saied elected) (reference list, UNVERIFIED)
- headline 2019-07-31 | Évolution des tarifs réglementés de vente d’électricité et de gaz naturel au 1er août 2019 - énergie-info (énergie-info) [law_energy] score 0.45  https://news.google.com/rss/articles/CBMiugFBVV95cUxPSVRBRnpfYURub1l6Ty15Tl9VcW12WXV4RHRZWlVNZll3cjlrTzVzVlRORHVQYlNiUGFCLVozS0dQdXVQYUNHWEgzNDdrV1NOUVhPOE41dzZJMTI4MjJOTDhjZVNJbHd2ZGJRbGhIUHhRVlJETEpocHp4WjU1elJOc0JCQ2cwNGxkVjltYzdDaDBZT3Z5ZXFHVTV2ODY0NFF5cVMwdnV1Q2YtNGJ4QVJ3a1UtTXNnajFST1E?oc=5
- headline 2019-10-03 | Tunisie: les communes s'allient pour la transition énergétique (realites.com.tn) [law_energy] score 0.39  https://www.realites.com.tn/2019/10/tunisie-les-communes-sallient-pour-la-transition-energetique/
- headline 2019-06-07 | Forum en juin sur les énergies renouvelables en Tunisie (gnet.tn) [law_energy] score 0.38  https://news.gnet.tn/forum-en-juin-a-tunis-sur-les-energies-renouvelables-en-tunisie/
- headline 2019-06-26 | Hausse des tarifs d'électricité : le ministère de l'Industrie s'explique (realites.com.tn) [law_energy] score 0.38  https://www.realites.com.tn/2019/06/hausse-des-tarifs-delectricite-le-ministere-de-lindustrie-sexplique/
- headline 2019-06-26 | Seule la consommation excessive est concernée par l'augmentation de la tarification de l’électricité (gnet.tn) [law_energy] score 0.38  https://news.gnet.tn/seule-la-consommation-excessive-est-concernee-par-laugmentation-de-la-tarification-de-lelectricite/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2019-06-25 | media_cloud | Gaz et électricité : la STEG aurait augmenté ses tarifs | Publisher: realites.com.tn | https://www.realites.com.tn/2019/06/gaz-et-electricite-la-steg-aurait-augmente-ses-tarifs/
- 2019-06-25 | media_cloud | La STEG revoit à la hausse les tarifs de l’électricité et du gaz de 12 à 15 % | Publisher: gnet.tn | https://news.gnet.tn/la-steg-revoit-a-la-hausse-les-tarifs-de-lelectricite-et-du-gaz-de-12-a-15/
- 2019-06-08 | media_cloud | Tunisie: Annulation de la grève des agents de la STEG | Publisher: realites.com.tn | https://www.realites.com.tn/2019/06/tunisie-annulation-de-la-greve-des-agents-de-la-steg/
- 2019-07-10 | media_cloud | Pic de chaleur : après la SONEDE, la STEG appelle à éviter la sur-consommation d'électricité | Publisher: realites.com.tn | https://www.realites.com.tn/2019/07/pic-de-chaleur-apres-la-sonede-la-steg-appelle-a-eviter-la-sur-consommation-delectricite/
- 2019-08-07 | media_cloud | Youssef Chahed inaugure à Tozeur la production d’électricité photovoltaïque de la Station Tozeur 1 et le démarrage de la réalisation de Tozeur 2 | Publisher: tunivisions.net | https://tunivisions.net/28015/youssef-chahed-a-tozeur-inaugure-la-production-delectricite-photovoltaique-de-la-station-tozeur-1-et-le-demarrage-de-la-realisation-de-tozeur-2/
- 2019-09-03 | media_cloud | Kairouan: 2 établissements scolaires privés de l’électricité pour non paiement des factures de la STEG | Publisher: realites.com.tn | https://www.realites.com.tn/2019/09/kairouan-2-etablissements-scolaires-prives-de-lelectricite-pour-non-paiement-des-factures-de-la-steg/
- 2019-08-12 | media_cloud | Coupures d'électricité au jour de l'Aïd Al Idha : tout sera rétabli ce lundi selon la STEG | Publisher: realites.com.tn | https://www.realites.com.tn/2019/08/coupures-delectricite-au-jour-de-laid-al-idha-tout-sera-retabli-ce-lundi-selon-la-steg/
- 2019-09-18 | google_news_rss | Gestion des déchets et production d’électricité en Afrique : l’incinération au service de la ville durable - l'Institut français des relations internationales (IFRI) | Publisher: l'Institut français des relations internationales (IFRI) | https://news.google.com/rss/articles/CBMiuwFBVV95cUxPT1dNWG9vdHdycVVlUm8yelBHVUdxUEk2cHF2d0ZhVnpSMmJjVnhXZWhoLThuOU44TzlCdzA1ZnRoWW1YczhNMTE4MnhQdGN3T3lGaHhjRzVSU0hxdUx2RTlaVzd3S0ZSMHcxcEtrWG1USTBkU3pQYUpOTXN2Z1IxRUhLSDF2U2RJZ1hvcDRyeUtBQkVxRUhmazFmWGlxU2g0RjYwaUl6ZVgwT1NySG85TFdmNEFRRWttbHZn?oc=5
- 2019-07-14 | google_news_rss | New York : panne d'électricité géante, Times Square plongé dans le noir - Actu.fr | Publisher: Actu.fr | https://news.google.com/rss/articles/CBMiogFBVV95cUxQVS1ORUdWR0MxZ2pIdWJodU9MNWVFejlpdC1ERW85OTdxc2F6NkJ0bzJuZDRndDhzUU5UUFlaTWlSZUhDVzRIbmc0cFllYUY1LV9ackF1TWRnOTFQUWNzcTBMZXBNSU5EYUduRzlxYzZXcERzcWs5ZmZMSE5vZU95SGVKZE9KWXdDc3RSeWhhX0VEN0NXN3p6VndUWWxhNnFGcVE?oc=5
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

- 2022-02-05 | Tunisie-Steg : Coupures d’électricité, dimanche 6 février, dans 3 gouvernorats (kapitalis.com) [electricity_outage, electricity_sector] score 0.71  http://kapitalis.com/tunisie/2022/02/05/tunisie-steg-coupures-delectricite-dimanche-6-fevrier-dans-3-gouvernorats/
- 2021-09-19 | Steg: La production de près de 4 centrales électriques consacrée à la couverture des besoins croissants d'énergie (leconomistemaghrebin.com) [electricity_sector] score 0.69  https://www.leconomistemaghrebin.com/2021/09/19/steg-production-4-centrales-electriques-consacree-couverture-besoins-croissants-energie-lutilisation-climatiseurs/
- 2022-02-25 | Bilan électrique 2021 - Une production d’électricité assurée à plus de 92% par des sources n’émettant pas de gaz à effet de serre - RTE France (RTE France) [electricity_sector, fuel_gas_supply] score 0.63  https://news.google.com/rss/articles/CBMia0FVX3lxTFBNWXFJc0FlbVRKUENaUU05NWRCMi1obV9jLU83T3JySzZLNEgtWUQ0ZzVRN1JZcVVqWXR2em1pSl9DamhWMnRxRjd4Ymd4dV9qM1haekZaWVdFZ19OODBIRV8zZklvdVVHUlc4?oc=5
- 2021-11-16 | STEG | La ville de Tajerouine raccordée au gaz naturel (lapresse.tn) [electricity_sector, fuel_gas_supply] score 0.62  https://lapresse.tn/115030/steg-la-ville-de-tajerouine-raccordee-au-gaz-naturel/
- 2022-01-22 | Tunisie : Le déficit net de la Steg en 2019 s'est élevé à 544 MDT (kapitalis.com) [electricity_sector] score 0.61  http://kapitalis.com/tunisie/2022/01/22/tunisie-le-deficit-net-de-la-steg-en-2019-sest-eleve-a-544-mdt/
- 2022-02-15 | STEG : Coupure d'électricité à Gabès les 15 et 18 février (realites.com.tn) [electricity_outage, electricity_sector] score 0.61  https://www.realites.com.tn/2022/02/steg-coupure-delectricite-a-gabes-les-15-et-18-fevrier/
- 2021-11-13 | La BERD va financer en Tunisie, des projets de production d’énergies renouvelables (realites.com.tn) [law_energy] score 0.60  https://www.realites.com.tn/2021/11/la-berd-va-financer-en-tunisie-des-projets-de-production-denergies-renouvelables/
- 2022-02-20 | Grand barrage sur le Nil : l'Éthiopie lance la production d'électricité - France 24 (France 24) [electricity_sector] score 0.60  https://news.google.com/rss/articles/CBMiyAFBVV95cUxPaGV3LXNHOTJ6R2p6YnVZN3I3Z0NWc1B4OXc0UzR6SDEtbXRCS2RRM1ZCUWhYcVhIMzF1TVc3cmczeHZLNXJDNDlHOWppTzM2VG41V2pfaGhPVFlfOEl6dGQ1VFhmNTQ3UU1NbEd6bGZRRnhEYzIteDZNbFN4VzI2TU9uS0ZRY3pudjlObXhuNndxSFEzVEdGam1pR183RlR1N1Vadld6UmR3ejJqdGMtbXZoMnYzSmVTUzVsTndJOXl5TGdrTjdMWA?oc=5
- 2021-12-21 | Allemagne : production d’électricité renouvelable en baisse en 2021 - Révolution Énergétique (Révolution Énergétique) [electricity_sector] score 0.60  https://news.google.com/rss/articles/CBMirwFBVV95cUxNNHRUY2V5aUFRNmxTa0pULVdhYkZjRWRGdXI4QXBFSXZjS0thUWNtWENiVG5SZEN5MXBYN0tEbkQ1MU5QWnZwd0JsZ3kyTW1HR2Z0YWxUaDBvUWVfRzkyME5mUVdXYXlxMlBOZ2JtSk0yWjFMdUV1WnN3NkZPV0xNelcyZWlERkZmWkh3RzhSbFczd3dzQkNET2FXV01Qd3pVRFY4Y3FiT0hsX3pQSWdr?oc=5
- 2022-02-19 | L'Éthiopie lance la production d'électricité du barrage de la Renaissance - RFI (RFI) [electricity_sector] score 0.60  https://news.google.com/rss/articles/CBMizgFBVV95cUxQNFc2X1RLY0EzLVF6dnVCbVBybkVvZmpoNWU2Y3IxdVZSSnVDWUYtbWY0OFlaaVhzOWhNVWZTTko3cGN6SFJzZW5la05UNzlXYTJhdnl1ZjNzWGhHcXA1SkYtY2Z3d0lvM0drZ0pzbktfVFlhUkNCV3dzWnAxRVdwbUhuQV80bk5oVGktenlHNUNUbFlQQVFJWDcyNDFtLTdHZ1V4N05qTUg0ZUJIQndKdC1CU1JTeS1ycmlidV9fZ3ptN3FieU1ONkxFVFlWZw?oc=5

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2021-10-02 | Tunisie : la flambée des prix de l’énergie, 1er test pour le gouvernement Bouden (kapitalis.com) [regime_politics] score 0.65  http://kapitalis.com/tunisie/2021/10/02/tunisie-la-flambee-des-prix-de-lenergie-1er-test-pour-le-gouvernement-bouden/
- headline 2021-11-17 | "Pas besoin de parlement pour avoir une loi de finances (leconomistemaghrebin.com) [law_money, regime_politics] score 0.62  https://www.leconomistemaghrebin.com/2021/11/17/anis-wahabi-besoin-parlement-loi-finances/
- headline 2022-01-14 | Le Gouvernement veut limiter la hausse du tarif de l'électricité à 4% - info.gouv.fr (info.gouv.fr) [law_energy, regime_politics] score 0.60  https://news.google.com/rss/articles/CBMipgFBVV95cUxNNHNaTmE2Y0VlNjFzSDliZ3owNnhkMzZLZjNiYURBY2YxMlM4OVMwWGNtUm1KTnJiT2w4aGxLam9iZjVyTVMtWER4Mnl6a1JZanIyLWwyekhPQ1d5eFFaQ1gyV0x5cGpSX2F0WjR2eGI2NFlONFhuTTFUZHRxTno2dlRxRXlVTlNKVkc4ZUc3YW9mQ1RYTmpHTHdoZEo1V3lpX2RnelhB?oc=5
- headline 2022-01-31 | Tunisie : La subvention des prix sera remplacée par la subvention des revenus (Rabhi) (gnet.tn) [law_money] score 0.60  https://news.gnet.tn/tunisie-la-subvention-des-prix-sera-remplacee-par-la-subvention-des-revenus-rabhi/
- headline 2021-11-13 | FMI-Tunisie : Les réformes de la dernière chance (realites.com.tn) [law_money] score 0.56  https://www.realites.com.tn/2021/11/fmi-tunisie-les-reformes-de-la-derniere-chance/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2022-02-05 | media_cloud | Tunisie-Steg : Coupures d’électricité, dimanche 6 février, dans 3 gouvernorats | Publisher: kapitalis.com | http://kapitalis.com/tunisie/2022/02/05/tunisie-steg-coupures-delectricite-dimanche-6-fevrier-dans-3-gouvernorats/
- 2021-09-19 | media_cloud | Steg: La production de près de 4 centrales électriques consacrée à la couverture des besoins croissants d'énergie | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2021/09/19/steg-production-4-centrales-electriques-consacree-couverture-besoins-croissants-energie-lutilisation-climatiseurs/
- 2022-02-25 | google_news_rss | Bilan électrique 2021 - Une production d’électricité assurée à plus de 92% par des sources n’émettant pas de gaz à effet de serre - RTE France | Publisher: RTE France | https://news.google.com/rss/articles/CBMia0FVX3lxTFBNWXFJc0FlbVRKUENaUU05NWRCMi1obV9jLU83T3JySzZLNEgtWUQ0ZzVRN1JZcVVqWXR2em1pSl9DamhWMnRxRjd4Ymd4dV9qM1haekZaWVdFZ19OODBIRV8zZklvdVVHUlc4?oc=5
- 2021-11-16 | media_cloud | STEG | La ville de Tajerouine raccordée au gaz naturel | Publisher: lapresse.tn | https://lapresse.tn/115030/steg-la-ville-de-tajerouine-raccordee-au-gaz-naturel/
- 2022-01-22 | media_cloud | Tunisie : Le déficit net de la Steg en 2019 s'est élevé à 544 MDT | Publisher: kapitalis.com | http://kapitalis.com/tunisie/2022/01/22/tunisie-le-deficit-net-de-la-steg-en-2019-sest-eleve-a-544-mdt/
- 2022-02-15 | media_cloud | STEG : Coupure d'électricité à Gabès les 15 et 18 février | Publisher: realites.com.tn | https://www.realites.com.tn/2022/02/steg-coupure-delectricite-a-gabes-les-15-et-18-fevrier/
- 2021-11-13 | media_cloud | La BERD va financer en Tunisie, des projets de production d’énergies renouvelables | Publisher: realites.com.tn | https://www.realites.com.tn/2021/11/la-berd-va-financer-en-tunisie-des-projets-de-production-denergies-renouvelables/
- 2022-02-20 | google_news_rss | Grand barrage sur le Nil : l'Éthiopie lance la production d'électricité - France 24 | Publisher: France 24 | https://news.google.com/rss/articles/CBMiyAFBVV95cUxPaGV3LXNHOTJ6R2p6YnVZN3I3Z0NWc1B4OXc0UzR6SDEtbXRCS2RRM1ZCUWhYcVhIMzF1TVc3cmczeHZLNXJDNDlHOWppTzM2VG41V2pfaGhPVFlfOEl6dGQ1VFhmNTQ3UU1NbEd6bGZRRnhEYzIteDZNbFN4VzI2TU9uS0ZRY3pudjlObXhuNndxSFEzVEdGam1pR183RlR1N1Vadld6UmR3ejJqdGMtbXZoMnYzSmVTUzVsTndJOXl5TGdrTjdMWA?oc=5
- 2021-12-21 | google_news_rss | Allemagne : production d’électricité renouvelable en baisse en 2021 - Révolution Énergétique | Publisher: Révolution Énergétique | https://news.google.com/rss/articles/CBMirwFBVV95cUxNNHRUY2V5aUFRNmxTa0pULVdhYkZjRWRGdXI4QXBFSXZjS0thUWNtWENiVG5SZEN5MXBYN0tEbkQ1MU5QWnZwd0JsZ3kyTW1HR2Z0YWxUaDBvUWVfRzkyME5mUVdXYXlxMlBOZ2JtSk0yWjFMdUV1WnN3NkZPV0xNelcyZWlERkZmWkh3RzhSbFczd3dzQkNET2FXV01Qd3pVRFY4Y3FiT0hsX3pQSWdr?oc=5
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

- 2025-09-12 | Kairouan-production d’électricité propre (lapresse.tn) [electricity_sector] score 0.66  https://lapresse.tn/2025/09/12/kairouan-production-delectricite-propre-la-centrale-solaire-bientot-operationnelle/
- 2025-11-16 | La STEG maintient sa domination avec 94% de la production nationale (leconomistemaghrebin.com) [electricity_sector] score 0.64  https://www.leconomistemaghrebin.com/2025/11/16/steg-production-nationale-delectricite/
- 2025-09-13 | Production nationale d’électricité: hausse de 4%, fin juillet 2025 (lapresse.tn) [electricity_sector] score 0.61  https://lapresse.tn/2025/09/13/production-nationale-delectricite-hausse-de-4-fin-juillet-2025/
- 2025-10-18 | Hausse de 4 % de la production d’électricité (lapresse.tn) [electricity_sector] score 0.59  https://lapresse.tn/2025/10/18/hausse-de-4-de-la-production-delectricite/
- 2025-12-16 | Hausse de 4 % de la production d’électricité, à 17 499 GWh (leconomistemaghrebin.com) [electricity_sector] score 0.56  https://www.leconomistemaghrebin.com/2025/12/16/tunisie-hausse-de-4-de-la-production-electricite-a-17-499-gwh/
- 2025-11-16 | Hausse de 4% de la production nationale d’électricité à fin septembre 2025 (lapresse.tn) [electricity_sector] score 0.56  https://www.lapresse.tn/2025/11/16/hausse-de-4-de-la-production-nationale-delectricite-a-fin-septembre-2025/
- 2025-10-02 | Prix de l’électricité - Les conséquences du coût de production de l’électricité nucléaire - Que Choisir (Que Choisir) [electricity_sector, prices_economy] score 0.55  https://news.google.com/rss/articles/CBMizgFBVV95cUxNM2tZNDcxNHA3Qk9KVVdaakNRX3NkQTNnZ0dQU2c5Sm90ak9uYmpSLXdMNFI1SzdqeTZFNzVnNXlRc0VHb2RzNllzM1VGZ1ZBUXlMWjF3YUZJLUxETDdJMmU2S1I4S0ZESDIyMUdlQlZkeFNnQ0FqRHJkUGRhRmU4OFZwMWFwZ3ZKV3FFVGxaLXlTZnJ2MUpTWEpoWGZlYXBSN21zdUlOTUpJWktvcHdLLUxMa2pEeUt0M25LME5tMzV4YzhZaWVIRDdpdGNCQQ?oc=5
- 2025-09-14 | +4 % de production électrique (realites.com.tn) [untagged] score 0.54  https://realites.com.tn/fr/juillet-2025-4-de-production-electrique/
- 2025-11-30 | Explosion de gaz à El Mourouj1, la Steg écarte sa responsabilité ! (leconomistemaghrebin.com) [electricity_sector, fuel_gas_supply] score 0.53  https://www.leconomistemaghrebin.com/2025/11/30/explosion-de-gaz-a-el-mourouj1-la-steg-ecarte-sa-responsabilite/
- 2025-11-27 | Production d’emballage (lapresse.tn) [untagged] score 0.52  https://www.lapresse.tn/2025/11/27/production-demballage-la-tunisie-peut-devenir-un-hub-regional/

**Policy, law and regime**
- no dated event from the reference list falls in this window.
- headline 2025-12-22 | La France va profiter des prix bas de son énergie décarbonée: le gouvernement prévoit une "stabilité" des factures d'électricité pour la majorité des ménages en 2026 et 2027 - BFM (BFM) [regime_politics] score 0.52  https://news.google.com/rss/articles/CBMi3wJBVV95cUxOUWZnT1FPSU1lUU5lVXFVZ1FsbUV3Y2c4cURBejBxeFhHUUQwclhCYkl6OUFUMEJWalNXTnVrZkRwVzZ0QWpSV2FCTWw5a2JxM2VaaWt1eWU4b214U09NV21adzlZeW8teHg3MXRCSU5BQXRCS2ZvUjJKdVRMVnR1UUc1NF9XMElOU1l5T1d0MS1oOGxqaEUyWUxMZ1ZPQjRLVkFmMURUZGVuOElBY19XYzFLYkpiY1FSTjBDSmNlUmZzeGRmS2hGLUhSYzN2RnJHS2QzNHBjSnZneXRiVWRGcnB5emMxeTk0V2hNTmNMM3pFUWg0cDhTUzUxUUdSZ1psVjJmbExjTXNUSkwxVXhHR1hnbkViOUxWWUdEY2lCLUIzR2ZLRXloZW5IRnpSTEVMNUdhOE42RUhiX3Fza1p2a0dibUV5eFUzZWIzWnJUekZoZ3lBcC1jTnI2SVdodHc?oc=5
- headline 2025-11-17 | Tunisie : Les taxis individuels réclament un tarif minimum à 1,600 millime (lapresse.tn) [law_energy] score 0.51  https://www.lapresse.tn/2025/11/17/tunisie-les-taxis-individuels-reclament-un-tarif-minimum-a-1600-millime/
- headline 2025-11-26 | Prix de l’électricité : le gouvernement étudie une baisse des taxes en 2026 et un «grand plan d’investissement» - L'Usine Nouvelle (L'Usine Nouvelle) [regime_politics] score 0.47  https://news.google.com/rss/articles/CBMihgJBVV95cUxPdE1EaHh0ZmRmWi1MS29MMTdPMVpFUVVNeUJ1ejhIckxPQXRGVE1NREJCamJUcmZJYjM0MEN4RVVjZ0NCYXI2emQyMEU3WEhDNFZ5bW1uWWVXSENWcFNtTnR2dVNlcExOQlg1OXRabGZROFI0dE9PYTl2LUFONHVXZjZNTnZXS2l2RVV5eGc1OV8xSU5fNnNfZjVFZWRKWVlNcjRjeGE0Tm02bm5mYWh3cUlwQzdhbXJYMS0zQnNMSURoOENHVVc5akFsa0QyWUFlTElrdnRpZlZDem1YTWgtamRKVkFmZjI3VkdPbm5Ncnd3U1FsaDlOV1BUVDJCTDdLM3pYLW9n?oc=5
- headline 2025-11-26 | Réduire le prix de l’électricité ? Les trois pistes possibles du gouvernement analysées par cet expert - Ouest-France (Ouest-France) [regime_politics] score 0.45  https://news.google.com/rss/articles/CBMingJBVV95cUxNa01FV1dLZURkRzdWTV9QMFVPbnNOTFA4U3NlRW9VblRGY2kycXBlc1NwTS11ZElCdjBBYnBkcUNCRTBVRnNIMUhTR0gycExpSDlYTGE4Z0dGcS1yVGs3ZWo4ZUxFTUVWaTdmVkR1UFFlTFhKN0ZPMGZsanp4a0lNR1h2NGFFbERySGZIUmJ0el9XUXVfUmw5bmRkbmItdHZpSGJmT2RqSlhnYlZpZlNoVmk4SzZIcDc5Z3ZQSnVNVVhwRzdZNUpSYXY1ZGgyMWtZTXlSQWxZT01abENfbTVnYW1MbXFRcDJwQnFNbDZfeFg2VTJ0YlQ4MEpGWTJWRHBhcllLSnZfZ2QyMjRzUUtDZ3c2NGxxV1pEaFlpM2xn?oc=5
- headline 2025-11-18 | La Tunisie organise le Salon international de la transition énergétique fin novembre (realites.com.tn) [law_energy] score 0.39  https://realites.com.tn/fr/la-tunisie-organise-le-salon-international-de-la-transition-energetique-fin-novembre/

**Operational events (plant, grid, fuel supply, tariffs)**
- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).

**Reading** Across all production anomalies, weather_stress_z, gas_yoy_abs_z is statistically associated with anomaly months (Holm-adjusted p < 0.05). This is an association, not proof of causality.


**Retrieved source records**

- 2025-09-12 | media_cloud | Kairouan-production d’électricité propre | Publisher: lapresse.tn | https://lapresse.tn/2025/09/12/kairouan-production-delectricite-propre-la-centrale-solaire-bientot-operationnelle/
- 2025-11-16 | media_cloud | La STEG maintient sa domination avec 94% de la production nationale | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2025/11/16/steg-production-nationale-delectricite/
- 2025-09-13 | media_cloud | Production nationale d’électricité: hausse de 4%, fin juillet 2025 | Publisher: lapresse.tn | https://lapresse.tn/2025/09/13/production-nationale-delectricite-hausse-de-4-fin-juillet-2025/
- 2025-10-18 | media_cloud | Hausse de 4 % de la production d’électricité | Publisher: lapresse.tn | https://lapresse.tn/2025/10/18/hausse-de-4-de-la-production-delectricite/
- 2025-12-16 | media_cloud | Hausse de 4 % de la production d’électricité, à 17 499 GWh | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2025/12/16/tunisie-hausse-de-4-de-la-production-electricite-a-17-499-gwh/
- 2025-11-16 | media_cloud | Hausse de 4% de la production nationale d’électricité à fin septembre 2025 | Publisher: lapresse.tn | https://www.lapresse.tn/2025/11/16/hausse-de-4-de-la-production-nationale-delectricite-a-fin-septembre-2025/
- 2025-10-02 | google_news_rss | Prix de l’électricité - Les conséquences du coût de production de l’électricité nucléaire - Que Choisir | Publisher: Que Choisir | https://news.google.com/rss/articles/CBMizgFBVV95cUxNM2tZNDcxNHA3Qk9KVVdaakNRX3NkQTNnZ0dQU2c5Sm90ak9uYmpSLXdMNFI1SzdqeTZFNzVnNXlRc0VHb2RzNllzM1VGZ1ZBUXlMWjF3YUZJLUxETDdJMmU2S1I4S0ZESDIyMUdlQlZkeFNnQ0FqRHJkUGRhRmU4OFZwMWFwZ3ZKV3FFVGxaLXlTZnJ2MUpTWEpoWGZlYXBSN21zdUlOTUpJWktvcHdLLUxMa2pEeUt0M25LME5tMzV4YzhZaWVIRDdpdGNCQQ?oc=5
- 2025-09-14 | media_cloud | +4 % de production électrique | Publisher: realites.com.tn | https://realites.com.tn/fr/juillet-2025-4-de-production-electrique/
- 2025-11-30 | media_cloud | Explosion de gaz à El Mourouj1, la Steg écarte sa responsabilité ! | Publisher: leconomistemaghrebin.com | https://www.leconomistemaghrebin.com/2025/11/30/explosion-de-gaz-a-el-mourouj1-la-steg-ecarte-sa-responsabilite/
- 2025-11-27 | media_cloud | Production d’emballage | Publisher: lapresse.tn | https://www.lapresse.tn/2025/11/27/production-demballage-la-tunisie-peut-devenir-un-hub-regional/
