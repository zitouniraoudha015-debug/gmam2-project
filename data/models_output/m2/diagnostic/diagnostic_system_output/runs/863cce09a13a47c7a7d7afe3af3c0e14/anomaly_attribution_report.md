# Anomaly attribution report (TEI)

Evidence aggregation only. 'Consistent with' means a driver was unusual in the same months; it is not proof of cause.

## 1. Do the drivers explain the anomalies as a group?

Flagged months vs ordinary months of the same calendar month (permutation test, Holm-corrected within each series).

Two sets are shown: all anomalies, and only the M2-confirmed or strong ones. The second is a post-hoc subset, so its p-values are not corrected across the two sets.

| Series | Subset | Driver | Flagged months | Observed mean | Null mean | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| consommation | all | weather_stress_z | 44 | 0.16 | 0.01 | 0.12 | 0.48 |
| consommation | all | oil_yoy_abs_z | 44 | 0.82 | 0.75 | 0.21 | 0.48 |
| consommation | all | gas_yoy_abs_z | 44 | 1.44 | 0.72 | 0.00 | 0.00 |
| consommation | all | conflict_surge_z | 37 | 0.00 | -0.20 | 0.13 | 0.48 |
| consommation | all | ramadan_eid_share | 44 | 0.11 | 0.12 | 0.56 | 0.56 |
| production | all | weather_stress_z | 35 | 0.67 | 0.01 | 0.00 | 0.00 |
| production | all | oil_yoy_abs_z | 35 | 0.88 | 0.74 | 0.08 | 0.24 |
| production | all | gas_yoy_abs_z | 35 | 1.46 | 0.81 | 0.01 | 0.04 |
| production | all | conflict_surge_z | 33 | -0.27 | -0.14 | 0.75 | 1.00 |
| production | all | ramadan_eid_share | 35 | 0.11 | 0.13 | 0.68 | 1.00 |
| consommation | confirmed_or_strong | weather_stress_z | 19 | 0.04 | -0.07 | 0.27 | 0.55 |
| consommation | confirmed_or_strong | oil_yoy_abs_z | 19 | 1.04 | 0.72 | 0.01 | 0.03 |
| consommation | confirmed_or_strong | gas_yoy_abs_z | 19 | 2.10 | 0.71 | 0.00 | 0.00 |
| consommation | confirmed_or_strong | conflict_surge_z | 17 | 0.10 | -0.24 | 0.09 | 0.26 |
| consommation | confirmed_or_strong | ramadan_eid_share | 19 | 0.11 | 0.14 | 0.71 | 0.71 |
| production | confirmed_or_strong | weather_stress_z | 18 | 0.89 | 0.04 | 0.00 | 0.00 |
| production | confirmed_or_strong | oil_yoy_abs_z | 18 | 0.95 | 0.73 | 0.07 | 0.22 |
| production | confirmed_or_strong | gas_yoy_abs_z | 18 | 1.60 | 0.80 | 0.02 | 0.08 |
| production | confirmed_or_strong | conflict_surge_z | 18 | -0.25 | -0.16 | 0.63 | 1.00 |
| production | confirmed_or_strong | ramadan_eid_share | 18 | 0.10 | 0.19 | 0.90 | 1.00 |

Episodes by M2 severity and evidence:

```
evidence_level              CONFOUNDED_COVID  CONSISTENT_WITH_GAS_PRICE  CONSISTENT_WITH_OIL_PRICE  CONSISTENT_WITH_OIL_PRICE+GAS_PRICE  CONSISTENT_WITH_OIL_PRICE+RAMADAN_EID  CONSISTENT_WITH_RAMADAN_EID  CONSISTENT_WITH_UNREST  CONSISTENT_WITH_WEATHER  CONSISTENT_WITH_WEATHER+GAS_PRICE+UNREST  CONSISTENT_WITH_WEATHER+OIL_PRICE+GAS_PRICE  UNEXPLAINED_BY_AVAILABLE_DRIVERS
series       severity_tier                                                                                                                                                                                                                                                                                                                                                           
consommation confirmed                     0                          0                          0                                    0                                      0                            0                       0                        0                                         0                                            0                                 1
             moderate                      1                          2                          0                                    2                                      0                            2                       0                        1                                         1                                            0                                 6
             strong                        2                          0                          0                                    1                                      0                            0                       1                        0                                         0                                            2                                 2
             weak                          0                          0                          0                                    0                                      1                            0                       0                        1                                         0                                            0                                 3
production   confirmed                     2                          0                          1                                    2                                      0                            0                       0                        1                                         1                                            1                                 1
             moderate                      0                          0                          0                                    2                                      0                            2                       0                        2                                         0                                            0                                 4
             weak                          0                          0                          0                                    1                                      0                            0                       0                        1                                         0                                            0                                 2
```

## 2. Episode evidence

### consommation (29 episodes)

evidence_level
UNEXPLAINED_BY_AVAILABLE_DRIVERS                                   12
CONSISTENT_WITH_OIL_PRICE+GAS_PRICE                                 3
CONSISTENT_WITH_WEATHER                                             2
CONSISTENT_WITH_RAMADAN_EID                                         2
CONSISTENT_WITH_WEATHER+OIL_PRICE+GAS_PRICE                         2
CONSISTENT_WITH_GAS_PRICE                                           2
CONSISTENT_WITH_OIL_PRICE+RAMADAN_EID                               1
CONSISTENT_WITH_UNREST                                              1
CONFOUNDED_COVID;weather;oil_price;gas_price;unrest;ramadan_eid     1
CONFOUNDED_COVID;oil_price                                          1
CONFOUNDED_COVID                                                    1
CONSISTENT_WITH_WEATHER+GAS_PRICE+UNREST                            1

Chance rate: ordinary months also reach the 'consistent' threshold in weather 13%, oil 35%, gas 10%, conflict 15%, ramadan 10% of cases, so a single-driver label on one episode is weak evidence (oil especially).

### production (23 episodes)

evidence_level
UNEXPLAINED_BY_AVAILABLE_DRIVERS               7
CONSISTENT_WITH_OIL_PRICE+GAS_PRICE            5
CONSISTENT_WITH_WEATHER                        4
CONSISTENT_WITH_RAMADAN_EID                    2
CONSISTENT_WITH_OIL_PRICE                      1
CONFOUNDED_COVID;oil_price;gas_price           1
CONFOUNDED_COVID                               1
CONSISTENT_WITH_WEATHER+OIL_PRICE+GAS_PRICE    1
CONSISTENT_WITH_WEATHER+GAS_PRICE+UNREST       1

Chance rate: ordinary months also reach the 'consistent' threshold in weather 11%, oil 35%, gas 11%, conflict 15%, ramadan 12% of cases, so a single-driver label on one episode is weak evidence (oil especially).

### Consumption episodes

| Episode | M2 severity | Direction | max abs STL z | Weather | Oil | Unrest | Evidence | News check |
|---|---|---|---|---|---|---|---|---|
| CONS-2019-10 | confirmed | above_expected | 3.38 | 0.10 | 0.89 | -0.22 | UNEXPLAINED_BY_AVAILABLE_DRIVERS | yes |
| CONS-2012-02 | strong | mixed | 17.65 | -0.72 | 0.07 |  | UNEXPLAINED_BY_AVAILABLE_DRIVERS | no |
| CONS-2016-07 | strong | below_expected | 3.52 | 0.31 | 0.75 | 0.17 | UNEXPLAINED_BY_AVAILABLE_DRIVERS | yes |
| CONS-2018-09 | strong | mixed | 13.06 | -0.17 | 0.55 | 1.25 | CONSISTENT_WITH_UNREST | yes |
| CONS-2020-05 | strong | above_expected | 19.25 | 1.53 | 1.69 | 1.77 | CONFOUNDED_COVID;weather;oil_price;gas_price;unrest;ramadan_eid | yes |
| CONS-2020-07 | strong | below_expected | 6.92 | -0.22 | 0.94 | 0.11 | CONFOUNDED_COVID | yes |
| CONS-2021-05 | strong | below_expected | 9.95 | -1.14 | 1.89 | -0.37 | CONSISTENT_WITH_OIL_PRICE+GAS_PRICE | yes |
| CONS-2022-06 | strong | above_expected | 5.01 | 2.37 | 1.42 | -1.30 | CONSISTENT_WITH_WEATHER+OIL_PRICE+GAS_PRICE | yes |
| CONS-2023-05 | strong | mixed | 5.67 | 1.20 | 1.07 | -0.82 | CONSISTENT_WITH_WEATHER+OIL_PRICE+GAS_PRICE | yes |
| CONS-2011-08 | moderate | mixed | 2.04 | 0.62 | 0.84 |  | CONSISTENT_WITH_RAMADAN_EID | no |
| CONS-2013-11 | moderate | below_expected | 2.24 | -0.49 | 0.27 |  | UNEXPLAINED_BY_AVAILABLE_DRIVERS | yes |
| CONS-2016-11 | moderate | mixed | 2.13 | 0.09 | 0.48 | 0.38 | UNEXPLAINED_BY_AVAILABLE_DRIVERS | yes |
| CONS-2017-08 | moderate | above_expected | 2.79 | 0.46 | 0.07 | -0.93 | UNEXPLAINED_BY_AVAILABLE_DRIVERS | yes |
| CONS-2017-11 | moderate | mixed | 2.61 | 0.02 | 0.51 | -0.40 | UNEXPLAINED_BY_AVAILABLE_DRIVERS | yes |
| CONS-2019-05 | moderate | below_expected | 2.84 | 0.08 | 0.50 | -0.14 | CONSISTENT_WITH_RAMADAN_EID | yes |
| CONS-2019-08 | moderate | below_expected | 2.87 | -0.69 | 0.70 | 0.53 | CONSISTENT_WITH_GAS_PRICE | yes |
| CONS-2020-03 | moderate | below_expected | 2.17 | -0.03 | 1.51 | -0.89 | CONFOUNDED_COVID;oil_price | yes |
| CONS-2021-11 | moderate | above_expected | 2.51 | 0.64 | 1.96 | -0.47 | CONSISTENT_WITH_OIL_PRICE+GAS_PRICE | yes |
| CONS-2022-01 | moderate | below_expected | 2.56 | -1.19 | 1.18 | -0.63 | CONSISTENT_WITH_OIL_PRICE+GAS_PRICE | yes |
| CONS-2022-08 | moderate | above_expected | 2.82 | 0.96 | 0.79 | -1.14 | CONSISTENT_WITH_GAS_PRICE | yes |
| CONS-2022-10 | moderate | below_expected | 2.13 | 0.04 | 0.06 | -0.52 | UNEXPLAINED_BY_AVAILABLE_DRIVERS | yes |
| CONS-2023-10 | moderate | above_expected | 2.06 | 1.66 | 0.32 | 4.60 | CONSISTENT_WITH_WEATHER+GAS_PRICE+UNREST | yes |
| CONS-2024-08 | moderate | above_expected | 2.23 | 0.74 | 0.41 | -0.52 | UNEXPLAINED_BY_AVAILABLE_DRIVERS | yes |
| CONS-2025-06 | moderate | above_expected | 2.20 | 1.62 | 0.57 | -0.44 | CONSISTENT_WITH_WEATHER | yes |
| CONS-2011-03 | weak | above_expected | 0.55 | 0.88 | 0.87 |  | UNEXPLAINED_BY_AVAILABLE_DRIVERS | no |
| CONS-2013-03 | weak | below_expected | 0.99 | 1.26 | 0.58 |  | CONSISTENT_WITH_WEATHER | yes |
| CONS-2014-03 | weak | below_expected | 0.98 | -0.94 | 0.27 | 0.24 | UNEXPLAINED_BY_AVAILABLE_DRIVERS | yes |
| CONS-2018-05 | weak | above_expected | 0.87 | -0.66 | 1.06 | -1.34 | CONSISTENT_WITH_OIL_PRICE+RAMADAN_EID | yes |
| CONS-2020-12 | weak | above_expected | 0.48 | 0.29 | 0.87 | 0.72 | UNEXPLAINED_BY_AVAILABLE_DRIVERS | yes |

## 3. News check queue

47 episodes (94 language queries, French and Arabic) are queued in `scraped_data/news_check_queue.csv`.

## 4. Limits

- Drivers: weather (temperature, seasonally matched), oil (Brent YoY), gas (Pink Sheet, when run), unrest (ACLED events vs trailing 24 months), Ramadan/Eid (share of days, tabular calendar). Tariffs, outages, exchange rate and industrial activity are NOT yet covered; gas price appears only after the Pink Sheet run.
- Seasonal statistics use the full sample (retrospective characterisation, not forecasting).
- ACLED starts in 2013 and Media Cloud coverage is thin before 2013, so earlier episodes have fewer drivers.
- Policy, law and regime events come from a short hand-maintained reference list (data/models_input/m2/diagnostic/policy_events.csv, all rows unverified) and from tagged headlines. They are shown in the dossiers but not tested statistically; a fuller dated list (e.g. from JORT) is needed for that.
- News is a ranked sample: Google News returns at most 100 headlines per query and month (almost every query hit that cap) and Media Cloud at most 100 stories. A missing headline does not mean nothing happened.
- COVID months (2020-03 to 2020-06) are flagged as confounded, never attributed.
