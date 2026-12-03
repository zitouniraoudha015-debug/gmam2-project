Rows: 207

======================================================================
1. COLUMNS
======================================================================
Found:    ['date', 'conso_gwh_clean', 'data_flag', 'provenance_flag', 'data_note', 'source', 'raw_row']
Missing:  none
Extra:    none

======================================================================
2. DATES
======================================================================
Unparseable dates: 0
First month: 2005-01 | Last month: 2022-03
Duplicate months: 0
Expected months: 207 | Present: 207
Missing months: none
Sorted by date: True
Day of month values: [1]

======================================================================
3. VALUES (conso_gwh_clean)
======================================================================
Non-numeric or empty: 0
Zero or negative: 0
count     207.00
mean     1169.29
std       238.32
min       564.00
25%      1009.35
50%      1180.80
75%      1289.72
max      2366.19
Months far outside the 1st-99th percentile (769 to 2048):
  month   value
2005-02  767.50
2005-04  763.10
2012-02  564.00
2012-03 2057.10
2016-02 2366.19
2020-05 2306.58

======================================================================
4. FLAGS, SOURCE AND NOTES
======================================================================

data_flag:
data_flag
ok               197
suspect_value      6
imputed_value      4

provenance_flag:
provenance_flag
ok                   192
non_raw_precision     12
provisional_ins        3

source:
source
data.gov.tn – Open data : consommation électrique mensuelle (HT, MT, BT)                     204
INS, Bulletin Mensuel de Statistiques (août 2022), §6.3 Électricité – Consommation, p. 19      3

Source changes at months: ['2022-01']

Rows with a data_note: 10
  month                                                                                            data_note
2012-02 adjacent_flagged_months (unverified hypothesis: reporting misallocation between neighbouring months)
2012-03 adjacent_flagged_months (unverified hypothesis: reporting misallocation between neighbouring months)
2016-01 adjacent_flagged_months (unverified hypothesis: reporting misallocation between neighbouring months)
2016-02 adjacent_flagged_months (unverified hypothesis: reporting misallocation between neighbouring months)
2016-08 adjacent_flagged_months (unverified hypothesis: reporting misallocation between neighbouring months)
2016-09 adjacent_flagged_months (unverified hypothesis: reporting misallocation between neighbouring months)
2018-11 adjacent_flagged_months (unverified hypothesis: reporting misallocation between neighbouring months)
2018-12 adjacent_flagged_months (unverified hypothesis: reporting misallocation between neighbouring months)
2020-04 adjacent_flagged_months (unverified hypothesis: reporting misallocation between neighbouring months)
2020-05 adjacent_flagged_months (unverified hypothesis: reporting misallocation between neighbouring months)

======================================================================
5. REFERENCE MONTHS (compare with the team's revised workbook)
======================================================================
2016-01: file=1211.57  team=1218.5  -> DIFFERENT
2016-02: file=2366.19  team=1185.3  -> DIFFERENT
2016-08: file=1465.84  team=1359.1  -> DIFFERENT
2016-09: file=1330.57  team=1316.6  -> DIFFERENT
2020-04: file=1249.38  team=1013.19  -> DIFFERENT

======================================================================
6. COMPLETE YEARS
======================================================================
Complete 12-month years: [2005, 2006, 2007, 2008, 2009, 2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021]
Partial years: {2022: 3}