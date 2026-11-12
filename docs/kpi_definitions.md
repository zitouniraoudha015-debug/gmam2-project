# KPI definitions

Six indicators, computed for every year 2000–2025 in `src/compute_kpis.py` (`KPI_META` holds the definitions used everywhere).

| # | KPI | Formula | Unit | Better when | 2000 | 2025 | Change | Chart |
|---|---|---|---|---|---|---|---|---|
| 1 | Import dependence | (demand − generation) ÷ demand | % | lower | 0.0 | 10.4 | +10.4 pts | Diverging bars |
| 2 | Gas fleet utilisation | gas generation ÷ (gas capacity × 8,760 h) | % | higher | 74.6 | 44.4 | −30.2 pts | Stacked area (used vs idle) |
| 3 | System load factor | demand ÷ (peak × 8,760 h) | % | higher | 75.6 | 58.8 | −16.8 pts | Heatmap by decade |
| 4 | Electricity intensity | demand ÷ GDP (constant 2015 US$) | kWh per $1,000 | lower | 379 | 494 | +30.5 % | Connected scatter, GDP vs demand |
| 5 | Carbon intensity of power | power-sector CO2 ÷ generation | g CO2/kWh | lower | 586 | 560 | −4.5 % | Ranking bars vs 12 peer countries |
| 6 | Renewables share | (wind + solar + hydro + bio + other renewables) ÷ generation | % | higher | 0.8 | 4.0 | +3.3 pts | Stacked columns by source |

"Better when" is a judgement about system health, used only to colour the change chips in the dashboard.
Each KPI uses the chart type that fits its question (last column). Changes in percentage KPIs are in percentage points; the others are relative changes.

## 1. Import dependence
- **Question:** how much of the electricity used has to be imported?
- **Reading:** exactly zero in 2000, between −0.7% and +0.3% from 2001 to 2019, −2.9% in 2020 (net exporter), then 10.4% in 2025. Generation has been flat since 2019 while demand kept rising.
- **Check:** equals Ember's published net imports in every year (tested).

## 2. Gas fleet utilisation
- **Question:** how much of the gas fleet's theoretical yearly output is produced?
- **Reading:** capacity rose from 1,420 MW to 5,450 MW while gas output rose far less, so utilisation fell from 75% to 44%.
- **Limit:** a real fleet never reaches 100% (maintenance, fuel, dispatch). The KPI shows the trend and the gap, not an availability factor. The data does not explain the cause.

## 3. System load factor
- **Question:** how evenly is the grid used?
- **Reading:** 76% in 2000, 56–59% in recent years. The peak grows faster than average demand, so the grid is sized for fewer, higher hours.
- **Limit:** demand comes from Ember and the peak from STEG, two different sources.

## 4. Electricity intensity
- **Question:** how much electricity does each unit of output need?
- **Reading:** flat to about 2010, then rising: electricity use has grown faster than GDP.
- **Limit:** GDP is in constant 2015 US$, so exchange-rate and structural changes also move the ratio.

## 5. Carbon intensity of power
- **Question:** how much CO2 per kWh generated?
- **Reading:** between 558 and 586 g/kWh in every year, because gas supplies 88–99% of generation. Against 12 comparator countries (latest year, 2024 or 2025) Tunisia ranks 8th lowest of 13, well above Spain (154) and Italy (285).
- **Peers:** Algeria, Azerbaijan, Egypt, Italy, Jordan, Libya, Mexico, Moldova, Morocco, Spain, Thailand, Türkiye (Ember). Years differ for Jordan, Algeria and Libya (2024).

## 6. Renewables share
- **Question:** how much of domestic generation is renewable?
- **Reading:** 0.8% in 2000, 4.0% in 2025. Hydro was most of the 2000 share; solar (2.5%) and wind (1.5%) supply almost all of the 2025 share.
- **Note:** share of domestic generation, so imported electricity is not counted.
