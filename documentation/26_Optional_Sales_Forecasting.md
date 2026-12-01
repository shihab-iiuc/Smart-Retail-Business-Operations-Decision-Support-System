# Phase 26: Optional Statistical Sales Forecasting (Moving Average & Exponential Smoothing)

## Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)
**Phase:** 26 — Optional Sales Forecasting (`FR-020` / `US-015` — Lightweight Statistical Add-On)  
**Target Role Alignment:** Trainee Business Analyst — iBOS Limited, Bangladesh  
**Architectural Boundary (Quality Rule 5):** This module is an **optional, lightweight statistical forecasting add-on**, strictly separated from our core deterministic Business Analyst reporting, KPI framework, and SQL/Excel/Power BI architecture. It uses transparent classical statistical methods (**Moving Average** and **Exponential Smoothing**) rather than black-box machine learning.

---

## 1. Executive Summary & Architectural Boundary

In enterprise ERP and Business Intelligence projects (such as **iBOS Limited** retail and distribution deployments), stakeholders often ask: *"Can the system project next quarter's revenue so procurement doesn't over-order or under-order?"*

However, a disciplined Business Analyst knows two critical rules before building a forecast:
1. **Never Mix Historical Actuals with Statistical Projections:** Historical actuals (`£19,643,861.62` Gross / `£18,927,435.65` Net across `1,021,254` Layer 3 rows) are **auditable accounting facts**. Forecasts are **probabilistic planning estimates** and must live in a separate, optional module (`sales_forecast_monthly.csv`).
2. **Match Model Complexity to Sample Size ($N = 24$ Complete Months):** Our dataset spans `2009-12-01` to `2011-12-09`, yielding **`24` complete calendar months** (`2009-12` through `2011-11`) plus **`1` partial 9-day month** (`2011-12`). Complex machine learning models (XGBoost, LSTM, Prophet) overfit severely on 24 monthly observations and cannot be audited in Excel by a Finance Director. Classical **Moving Average** and **Exponential Smoothing** models are mathematically transparent, zero-dependency, and spreadsheet-verifiable.

---

## 2. Methodological Safeguard: Handling the Partial December 2011 Cutoff (`2011-12-09`)

A fatal mistake many junior analysts make on the **UCI Online Retail II** dataset is feeding `2011-12` (`£440,399.56` Net Revenue across only 9 calendar days: Dec 1–9, 2011) directly into a Moving Average or Exponential Smoothing formula as if it were a full 31-day month.
- If `2011-12` (`£440,399.56`) is treated as a full month, the model falsely interprets December 2011 as a **$-69.14\%$ collapse** from November 2011 (`£1,427,124.54`), dragging down all `2012-Q1` projections.
- **Our BA Safeguard:**
  1. We fit and backtest all four statistical models strictly on the **`24` complete calendar months** (`2009-12` through `2011-11`, mean monthly net revenue = **`£770,293.17`**).
  2. We generate a **Full-Month Statistical Projection for `2011-12`** (**`£786,025.41`** under Seasonal-Adjusted Exponential Smoothing) to compare against the 9-day partial actual (`£440,399.56`, which had already achieved **`56.03%`** of the full-month projection in just 9 days!).
  3. We project the 3-month out-of-sample horizon for **`2012-Q1`** (`2012-01`, `2012-02`, `2012-03`).

---

## 3. Mathematical Specifications of the 4 Classical Statistical Models

### Model 1: 3-Month Simple Moving Average (`SMA-3`)
Assigns equal weight ($1/3$ each) to the three most recent complete months:
$$\hat{Y}_t^{\text{SMA-3}} = \frac{Y_{t-1} + Y_{t-2} + Y_{t-3}}{3}$$
- **Strength:** Simple baseline smoothing of short-term noise.
- **Weakness in Retail:** Lags behind sharp seasonal turning points. Coming out of the `2011-Q4` peak (`Sep £1.01M`, `Oct £1.06M`, `Nov £1.43M`), unadjusted `SMA-3` projects **`£1,166,721.83/month`** into `2012-Q1`, over-forecasting the post-holiday January/February trough.

### Model 2: 3-Month Weighted Moving Average (`WMA-3`: Weights $0.50, 0.30, 0.20$)
Assigns higher weight to the most recent month ($0.50$ on $t-1$, $0.30$ on $t-2$, $0.20$ on $t-3$):
$$\hat{Y}_t^{\text{WMA-3}} = 0.50 \cdot Y_{t-1} + 0.30 \cdot Y_{t-2} + 0.20 \cdot Y_{t-3}$$
- **Strength:** Reacts faster to momentum shifts during the Q3-to-Q4 ramp-up.
- **Weakness in Retail:** Because November ($t-1$) is the annual peak (`£1,427,124.54`), weighting November at $50\%$ inflates the unadjusted flat projection to **`£1,234,340.58/month`**.

### Model 3: Single Exponential Smoothing (`SES`, $\alpha = 0.35$)
Updates the smoothed level $L_t$ recursively as a weighted average of the latest observation $Y_t$ and the previous smoothed level $L_{t-1}$:
$$L_t = \alpha \cdot Y_t + (1 - \alpha) \cdot L_{t-1}, \quad \hat{Y}_{t+1}^{\text{SES}} = L_t \quad (\alpha = 0.35, \; L_0 = Y_{\text{2009-12}} = £778,343.08)$$
- **Final Unadjusted SES Level ($L_{\text{2011-11}}$):** **`£1,079,364.31`**
- **Strength:** Incorporates all 24 months of history with exponentially decaying weights.
- **Weakness in Retail:** Still lacks explicit seasonality adjustment during Q1/Q4 transitions.

### Model 4: Seasonal-Adjusted Exponential Smoothing (`SA-ES`, $\alpha = 0.35$ — Recommended Primary Model)
Combines classical **Ratio-to-Mean Seasonal Decomposition** with **Single Exponential Smoothing**:
1. **Empirical Monthly Seasonal Index ($S_m$ for month $m \in \{1..12\}$):**
   $$S_m = \frac{\text{Mean Complete-Month Net Revenue in Calendar Month } m}{\text{Overall 24-Month Mean Net Revenue (£770,293.17)}}$$
2. **Deseasonalized Series & Level Update:**
   $$Y_t^{\text{deseas}} = \frac{Y_t}{S_{m(t)}}, \quad L_t^{\text{deseas}} = \alpha \cdot Y_t^{\text{deseas}} + (1 - \alpha) \cdot L_{t-1}^{\text{deseas}} \quad (\alpha = 0.35)$$
   - **Final Deseasonalized Baseline Level ($L_{\text{2011-11}}^{\text{deseas}}$):** **`£788,153.42 / month`** (up $+2.32\%$ above the 24-month historical average of `£770,293.17`, reflecting underlying organic business growth).
3. **Reseasonalized Forecast:**
   $$\hat{Y}_{t+h}^{\text{SA-ES}} = L_t^{\text{deseas}} \times S_{m(t+h)}$$

---

## 4. Empirical Monthly Seasonal Indices (`2009-12` to `2011-11`, 24 Complete Months)

| Calendar Month | Monthly Mean Net Revenue (£) | 24-Month Overall Mean (£) | Empirical Seasonal Index ($S_m$) | Commercial Seasonality Regime |
| :--- | :---: | :---: | :---: | :--- |
| **January (`01`)** | `£591,843.49` | `£770,293.17` | **`0.7683`** | Post-Holiday Wholesale Restocking Lull (`-23.17%` below mean) |
| **February (`02`)** | `£512,399.29` | `£770,293.17` | **`0.6652`** | Annual Revenue Trough (`-33.48%` below mean) |
| **March (`03`)** | `£715,715.67` | `£770,293.17` | **`0.9291`** | Spring / Easter B2B Trade Recovery (`-7.09%` below mean) |
| **April (`04`)** | `£559,188.80` | `£770,293.17` | **`0.7259`** | Spring Bank Holiday Dip (`-27.41%` below mean) |
| **May (`05`)** | `£668,651.96` | `£770,293.17` | **`0.8680`** | Mid-Spring Steady Replenishment (`-13.20%` below mean) |
| **June (`06`)** | `£697,045.74` | `£770,293.17` | **`0.9049`** | Mid-Year Summer Giftware Stocking (`-9.51%` below mean) |
| **July (`07`)** | `£646,336.84` | `£770,293.17` | **`0.8391`** | Summer Holiday Slowdown (`-16.09%` below mean) |
| **August (`08`)** | `£681,465.03` | `£770,293.17` | **`0.8847`** | Late-Summer Early Autumn Ordering (`-11.53%` below mean) |
| **September (`09`)** | `£926,448.22` | `£770,293.17` | **`1.2027`** | Q4 Wholesale Pre-Season Kickoff (`+20.27%` above mean) |
| **October (`10`)** | `£1,065,343.07` | `£770,293.17` | **`1.3830`** | Peak B2B Holiday Stocking Surge (`+38.30%` above mean) |
| **November (`11`)** | `£1,410,863.17` | `£770,293.17` | **`1.8316`** | Annual Wholesale Peak (`+83.16%` above mean) |
| **December (`12`, full 2009 & 2010)** | `£768,216.79` | `£770,293.17` | **`0.9973`** | Early-December Last-Call Dispatch (`~1.00x` average month) |

---

## 5. Backtest Accuracy Comparison (`2009-12` to `2011-11`)

| Rank | Model Name | Method Type | Evaluated Complete Months | MAE (£) | RMSE (£) | MAPE (%) | Recommended Business Use |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **1** | **Seasonal-Adjusted Exponential Smoothing (`SA-ES`, $\alpha=0.35$)** | Deseasonalized SES Level $\times$ Seasonal Index | `23` | **`£35,706.09`** | **`£46,943.20`** | **`4.85%`** | **Primary Seasonal Budget & Q1/Q4 Inventory Planning Model** |
| **2** | **3-Month Weighted Moving Average (`WMA-3`: $0.50/0.30/0.20$)** | Weighted Rolling Mean (Recent Month $50\%$) | `21` | `£186,579.84` | `£245,832.55` | `22.91%` | Short-Term 30-Day Rolling Trend Tracker |
| **3** | **Single Exponential Smoothing (`SES`, $\alpha=0.35$)** | Exponentially Weighted Level Smoothing | `23` | `£185,546.23` | `£244,968.45` | `23.30%` | Baseline Unadjusted Trend Smoothing Benchmark |
| **4** | **3-Month Simple Moving Average (`SMA-3`)** | Equal-Weight 3-Month Rolling Average | `21` | `£196,018.33` | `£265,549.72` | `24.04%` | Simple Executive Rolling 3-Month Baseline |

> [!TIP]
> **Why `SA-ES` Achieves a `4.85%` MAPE vs. `23.30%–24.04%` for Unadjusted Models:**  
> Unadjusted Moving Average (`SMA-3`) and Single Exponential Smoothing (`SES`) have an average monthly error (`MAE`) of `£185k–£196k` because they cannot anticipate the $+83.16\%$ November peak or the $-33.48\%$ February trough. Simply multiplying the deseasonalized Exponential Smoothing level (`£788,153.42`) by our 12 empirical monthly seasonal indices reduces `MAPE` from **`23.30%` down to `4.85%`** (`MAE = £35,706.09`), while keeping the entire formula 100% transparent in Excel and Python.

---

## 6. Full-Month December 2011 Projection & `2012-Q1` Forecast Horizon

| Horizon Period | Period Type | Seasonal Index ($S_m$) | Actual Net Revenue (£) | `SMA-3` Unadjusted (£) | `WMA-3` Unadjusted (£) | `SES` ($\alpha=0.35$) Unadjusted (£) | **`SA-ES` Recommended Forecast (£)** | Commercial Planning Interpretation |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`2011-12`** | Partial Cutoff Month (9 Days Actual vs Full-Month Proj) | `0.9973` | `£440,399.56` *(9 days)* | `£1,166,721.83` | `£1,234,340.58` | `£1,079,364.31` | **`£786,025.41`** | First 9 days (`£440.4k`) already achieved **`56.03%`** of full-month projection (`£786.0k`, $+3.68\%$ YoY vs Dec 2010 `£758.1k`). |
| **`2012-01`** | Out-of-Sample Forecast (Jan 2012) | `0.7683` | — | `£1,166,721.83` | `£1,234,340.58` | `£1,079,364.31` | **`£605,538.28`** | Post-holiday seasonal pullback (`+4.61%` YoY vs Jan 2011 `£578,855.19`). |
| **`2012-02`** | Out-of-Sample Forecast (Feb 2012) | `0.6652` | — | `£1,166,721.83` | `£1,234,340.58` | `£1,079,364.31` | **`£524,279.66`** | Annual February trough (`+4.97%` YoY vs Feb 2011 `£499,464.35`). |
| **`2012-03`** | Out-of-Sample Forecast (Mar 2012) | `0.9291` | — | `£1,166,721.83` | `£1,234,340.58` | `£1,079,364.31` | **`£732,273.35`** | Spring / Easter trade rebound (`+7.79%` YoY vs Mar 2011 `£679,329.21`). |
| **`2012-Q1 Total`** | **3-Month Quarterly Horizon (`Jan–Mar 2012`)** | **`0.7875` avg** | — | **`£3,500,165.49`** | **`£3,703,021.74`** | **`£3,238,092.93`** | **`£1,862,091.29`** | **`+5.94%` YoY organic growth** over `2011-Q1` actual (`£1,757,648.75`). Prevents `£1.64M` in excess Q1 purchasing! |

---

## 7. Decision Support Impact for Procurement & Working Capital

1. **Preventing `£1.64M` in Q1 Over-Stocking:** If procurement used an unadjusted 3-month rolling average (`SMA-3 = £3,500,165.49` for `2012-Q1`) coming off the Q4 peak, they would over-forecast `2012-Q1` demand by **`£1,638,074.20`** (`+88.0%` too high). By applying `SA-ES` (**`£1,862,091.29`**), procurement scales down January and February purchase orders in alignment with `S_1 = 0.7683` and `S_2 = 0.6652`.
2. **Quantifying Underlying Organic Growth (`+5.94%` YoY in `2012-Q1`):** Despite macroeconomic softness during early 2011, strong late-2011 momentum (`Sep 2011 £1.01M`, `Oct 2011 £1.06M`, `Nov 2011 £1.43M`) lifted the deseasonalized baseline level to **`£788,153.42/month`**, projecting **`+5.94%` YoY growth** for `2012-Q1` (`£1,862,091.29` vs. `2011-Q1` actual `£1,757,648.75`).
3. **Visual Comparison Artifact:**
   - [Sales_Forecasting_Comparison_Chart.png](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/screenshots/Sales_Forecasting_Comparison_Chart.png)
