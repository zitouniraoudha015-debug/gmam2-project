## 1. What this is

how many **non-resident foreign visitors entered Tunisia** (in thousands) per month from **2007-09 to 2026-07**. 
we use it as a candidate feature for monthly electricity demand.


## 2. Where it comes from (INS), *Bulletin Mensuel de la Statistique* 
collected from pdfs

## 3. Why it is useful for our project

**Idea.** Hotels, restaurants, airports and transport use electricity, and arrivals peak in summer, exactly when the grid peaks. The number of visitors can therefore explain part of the monthly demand that weather and calendar variables do not.

**Evidence from INS (annual).** 

**How we can use it**
1. **Feature in the monthly forecasting model** 
2. **Explaining anomalies:**
3. **International comparison:** compare tourism-driven summer peaks with other countries.

## 4. Limits (please read before using)

- **Tourism is small part of national consumption**  The effect on national monthly demand may be modest in tunisia (but in other countries it differs). We must test it, not assume it.

- **Covid values are real:** Apr 2020 = 0.1, May 2020 = 0.3, Jun 2020 = 2.1 (borders closed). Do not delete them as outliers.

**Missing months (32 empty values)** 

| Year | Empty months |
|---|---|
| 2011 | Jun, Aug, Sep |
| 2012 | Jan, Mar to Oct, Dec  |
| 2013 | Apr to Oct |
| 2014 | Apr to Jun |
| 2016 | Aug, Oct |
| 2017 | Aug, Sep |
| 2018 | Sep |
| 2020 | Feb |
| 2021 | Mar |
| 2022 | Oct |
| 2026 | May, august, september, october |
