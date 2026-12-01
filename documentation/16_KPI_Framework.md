# Phase 16 — Enterprise KPI Framework & Governance Specification (SROB-DSS)

> **Benchmark & Empirical Calculation Notice:**  
> 1. All **Empirical Values** reported in this KPI Framework are **calculated directly from the actual UCI Online Retail II dataset** via [python/kpi_calculation.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/kpi_calculation.py) and reconciled 100% across MySQL (`Phase 13–14`) and Excel (`Phase 15`).  
> 2. Because the UCI public dataset does not include internal corporate budget targets, all **Target / Benchmark** values are explicitly labeled as **Proposed / Assumed Business Benchmarks** based on retail/wholesale e-commerce domain standards.

---

## Document Control

| Field | Details |
| :--- | :--- |
| **Document Title** | Enterprise Key Performance Indicator (KPI) Dictionary & Reconciliation Framework |
| **Project Name** | Smart Retail Business Operations & Decision Support System (SROB-DSS) |
| **Document ID** | DOC-SROB-016 |
| **Version** | 1.0 |
| **Phase** | Phase 16 — KPI Framework |
| **Python Module** | `python/kpi_calculation.py` |
| **Generated Outputs** | `data/processed/kpi_summary.csv`, `kpi_monthly_series.csv`, `kpi_quarterly_series.csv`, `kpi_framework.json` |

---

## 1. Executive Summary of the KPI Framework

In many organizations, Sales, Finance, Marketing, and Operations report different numbers for the same metric because there is no formal **KPI Dictionary**. For example:
- Does **"Total Revenue"** mean Gross Invoiced Sales (`£19.64M`), Net Realized Merchandise Sales after `'C'` cancellations (`£18.93M`), or Full Ledger Net including Postage and Bad Debt (`£18.86M`)?
- Does **"Average Revenue per Customer"** divide total company revenue (including `£2.57M` of anonymous Guest sales) by registered customer count, or does it strictly divide **Registered Customer Revenue (`£16.36M`) by Active Registered Customers (`5,852`)**?

Our **Phase 16 KPI Framework** eliminates all ambiguity by defining the exact **KPI Name**, **Mathematical Formula**, **Empirical Dataset Value**, **Business Meaning**, **Proposed / Assumed Target Benchmark**, and **Data Source** for all 11 mandatory KPIs (plus key Gross vs. Net operational sub-metrics).

---

## 2. Master KPI Summary Matrix

| KPI ID | KPI Name | Empirical Verified Value | Mathematical Formula | Proposed / Assumed Benchmark | Status vs. Assumed Target | Primary Data Source |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| **KPI-01** | **Total Revenue (Net Realized Merchandise)** | **`£18,927,435.65`** | $\text{Gross Merch Revenue} - |\text{Cancelled Merch Revenue}|$ | `£18,000,000.00` *(Assumed 2-Yr Target)* | **ON TARGET** (`+5.15%`) | `Sales` (`is_merchandise=1`, `Sales`+`Returns`) |
| **KPI-01B** | **Total Gross Merchandise Revenue** | **`£19,643,861.62`** | $\sum(\text{Quantity} \times \text{UnitPrice})$ for `Completed` Merch | `£19,000,000.00` *(Assumed Demand Target)* | **ON TARGET** (`+3.39%`) | `Sales` (`InvoiceStatus='Completed'`) |
| **KPI-02** | **Total Orders (Completed Orders)** | **`39,516` orders** *(46,921 total invoices)* | $\text{COUNT(DISTINCT Invoice)}$ where `Completed` & `Merch` | `38,000` Orders *(Assumed 2-Yr Target)* | **ON TARGET** (`+3.99%`) | `Invoices` / `Sales` (`Completed`) |
| **KPI-03** | **Total Customers (Active Registered Buyers)** | **`5,852` active buyers** *(5,875 in Layer 3; 5,942 in raw DB)* | $\text{COUNT(DISTINCT Customer\_ID)}$ where $\text{ID}>0$ & `Completed` | `5,500` Buyers *(Assumed Target)* | **ON TARGET** (`+6.40%`) | `Customers` (`customer_id > 0`) |
| **KPI-04** | **Total Products (Active Merchandise SKUs)** | **`4,738` active SKUs** *(4,705 positive-net; 5,131 canonical)* | $\text{COUNT(DISTINCT CanonicalStockCode)}$ where `is_merchandise=1` | `4,500` Active SKUs *(Assumed Target)* | **ACTIVE CATALOG** | `Products` (`is_merchandise=1`) |
| **KPI-05** | **Total Units Sold (Net & Gross Units)** | **`10,720,305` net units** *(11,188,044 gross; 467,739 cancelled)* | $\sum(\text{Quantity})$ where `is_merchandise=1` | `10,000,000` Net Units *(Assumed Target)* | **ON TARGET** (`+7.20%`) | `Sales` (`is_merchandise=1`) |
| **KPI-06** | **Average Order Value (AOV — Gross & Net)** | **`£497.11` Gross AOV** \| **`£478.98` Net AOV** *(283.1 units/order)* | $\text{Gross (or Net) Merch Revenue} / \text{Completed Orders}$ | `£480.00` Gross / `£465.00` Net *(Assumed)* | **ON TARGET** (`+8.82%` YoY AOV lift in 2011) | `Sales` & `Invoices` (`KPI-01 / KPI-02`) |
| **KPI-07** | **Revenue Growth % (MoM, QoQ & Comparable YoY)** | **`+2.33%` Comparable Jan–Nov YoY Net** \| **`+1.04%` Full-Yr Gross YoY** \| **`+12.76%` Q3 YoY** | $\frac{\text{Revenue}_t - \text{Revenue}_{t-1}}{\text{Revenue}_{t-1}} \times 100$ | `+5.00%` Annual YoY *(Assumed Target)* | **MODERATE / WATCH** *(Cancellations dragged 2011 Net)* | `Sales` + `Date` (`kpi_monthly_series.csv`) |
| **KPI-08** | **Customer Retention % (2010 → 2011 Cohort)** | **`63.16%`** *(2,656 of 4,205 buyers retained)* | $\frac{\text{Customers Active in Both 2010 \& 2011}}{\text{Total Active Customers in 2010}} \times 100$ | `60.00%` Annual Cohort Retention *(Assumed)* | **ON TARGET** *(Target 70% via RFM outreach)* | `Sales` + `Date` Cohort Query (SQL Q17) |
| **KPI-09** | **Repeat Customer % (Count & Revenue Share)** | **`72.35%` of buyers** *(4,234 / 5,852)* driving **`83.57%` of Company Net Rev** | $\frac{\text{Registered Buyers with } \ge 2 \text{ Completed Orders}}{\text{Total Active Registered Buyers}} \times 100$ | `65.00%` Repeat Buyer Share *(Assumed)* | **STRONG LOYALTY** (`+7.35 pts` above benchmark) | `Customers` (`customer_loyalty_type='Repeat'`) |
| **KPI-10** | **Cancellation Rate (Revenue Loss % & Invoice %)** | **`3.65%` Revenue Loss** *(-£716.43k)* \| **`15.78%` Invoice Rate** *(7,405 / 46,921)* | $\text{Rev Rate} = \frac{|\text{Cancelled Rev}|}{\text{Gross Rev}} \times 100$ \| $\text{Inv Rate} = \frac{\text{Canc Inv}}{\text{Total Inv}} \times 100$ | $\le 3.00\%$ Revenue Loss / $\le 15.00\%$ Inv Rate *(Assumed)* | **ACTION REQUIRED** *(Spiked to `4.84%` in 2011; `7.59%` in Q4)* | `Sales` & `Invoices` (`InvoiceStatus='Cancelled'`) |
| **KPI-11** | **Average Revenue per Customer (Registered LTV)** | **`£2,795.39` Net / Buyer** \| **`£2,916.71` Gross / Buyer** *(excl. £2.57M Guest)* | $\frac{\text{Registered Customer Net Revenue (£16,358,629.29)}}{\text{Active Registered Buyers (5,852)}}$ | `£2,500.00` Net per Buyer *(Assumed 2-Yr LTV)* | **ON TARGET** (`+11.82%`; VIPs average `£8,597.69`) | `Customers` & `Sales` (`customer_id > 0`) |

---

## 3. Detailed Specification for Every KPI

### 3.1 KPI-01: Total Revenue (Gross, Cancelled & Net Realized Merchandise Revenue)
* **KPI Name:** Total Revenue (`Net Realized Merchandise Revenue` & `Gross Merchandise Revenue`)
* **Formula:**
  $$\text{Gross Merchandise Revenue} = \sum_{\text{Completed, Merch}} (\text{Quantity} \times \text{UnitPrice}) = £19,643,861.62$$
  $$\text{Cancelled Merchandise Loss} = \sum_{\text{Cancelled 'C', Merch}} |\text{Quantity} \times \text{UnitPrice}| = £716,425.97$$
  $$\text{Net Realized Merchandise Revenue} = \text{Gross Merchandise Revenue} - \text{Cancelled Merchandise Loss} = £18,927,435.65$$
* **Business Meaning:**  
  *Why a manager cares:* Gross Revenue shows total market demand generated by Sales and Marketing, whereas **Net Realized Revenue (`£18,927,435.65`)** represents the true cash-generating commercial top line after subtracting cancelled orders and returns. *(Note: Including the `5,768` non-merchandise Finance rows—Postage, Amazon fees, Manual adjustments, and Bad Debt `'B'`—yields the Full Ledger Net total of `£18,855,533.70`)*.
* **Target / Benchmark *(Proposed / Assumed)*:**  
  `£18,000,000.00` Net Merchandise Revenue (`£19,000,000.00` Gross) over the 24-month operating cycle. *(Explicit assumption for portfolio simulation; actual performance exceeds assumed target by `+5.15%`)*.
* **Data Source:**  
  `Sales` Fact Table (`WHERE is_merchandise = 1 AND analytics_scope IN ('Sales', 'Returns')`), `clean_retail_transactions.csv`, `Excel KPI!C5:C7`, Power BI `[Total Net Revenue]`.

---

### 3.2 KPI-02: Total Orders
* **KPI Name:** Total Orders (`Completed Merchandise Orders` & `Total Commercial Invoices`)
* **Formula:**
  $$\text{Total Completed Orders} = \text{COUNT(DISTINCT Invoice)} \text{ where } \text{InvoiceStatus} = \text{'Completed' and } \text{Is\_Merchandise} = 1 = 39,516$$
  $$\text{Total Cancelled Credit-Note Invoices} = \text{COUNT(DISTINCT Invoice)} \text{ where } \text{InvoiceStatus} = \text{'Cancelled' and } \text{Is\_Merchandise} = 1 = 7,405$$
* **Business Meaning:**  
  *Why a manager cares:* Measures commercial transaction throughput and order fulfillment workload. Distinguishing `39,516` completed orders from `7,405` cancelled credit notes prevents inflating order counts and protects Average Order Value accuracy.
* **Target / Benchmark *(Proposed / Assumed)*:**  
  `38,000` Completed Orders over 24 months (~`1,580` completed orders/month average; peaks at `2,751` orders in Nov 2011).
* **Data Source:**  
  `Invoices` & `Sales` Tables (`WHERE is_merchandise = 1`), `Excel KPI!C8`, Power BI `[Total Orders]`.

---

### 3.3 KPI-03: Total Customers
* **KPI Name:** Total Customers (`Active Registered Purchasing Customers`)
* **Formula:**
  $$\text{Total Active Registered Customers} = \text{COUNT(DISTINCT Customer\_ID)} \text{ where } \text{Customer\_ID} > 0 \text{ and } \text{InvoiceStatus} = \text{'Completed'} = 5,852$$
  *(Note: Across the entire commercial layer including `23` return-only accounts, there are `5,875` registered customers; across the full database including non-merchandise/zero-price rows, there are `5,942` registered customer IDs)*.
* **Business Meaning:**  
  *Why a manager cares:* Tracks the size of the identifiable account base for CRM and B2B wholesale account management while strictly excluding `Customer_ID = 0` (`Guest`) per our Two-Tier Rule (`BR-05`).
* **Target / Benchmark *(Proposed / Assumed)*:**  
  `5,500` Active Registered Purchasing Customers over the 2-year window.
* **Data Source:**  
  `Customers` Dimension Table (`WHERE customer_id > 0 AND total_completed_orders >= 1`), `Excel KPI!C9`, Power BI `[Total Customers]`.

---

### 3.4 KPI-04: Total Products
* **KPI Name:** Total Products (`Active Canonical Merchandise SKUs`)
* **Formula:**
  $$\text{Total Active Merchandise Products} = \text{COUNT(DISTINCT CanonicalStockCode)} \text{ where } \text{Is\_Merchandise} = 1 \text{ and } \text{Scope} \in \{\text{Sales, Returns}\} = 4,738 \text{ SKUs}$$
  *(Of these `4,738` commercial merchandise SKUs, `4,705` generated positive net revenue, while `26` non-merchandise fee/postage/test codes are isolated with `Is_Merchandise = 0` inside the `5,131` total canonical codes)*.
* **Business Meaning:**  
  *Why a manager cares:* Measures catalog breadth and inventory complexity. Cross-referencing this KPI with our Pareto analysis (`Q21`) shows that `1,037` Class A SKUs (`22.04%`) generate `79.99%` of net revenue, while `2,411` Class C SKUs (`51.24%`) contribute only `5.00%`.
* **Target / Benchmark *(Proposed / Assumed)*:**  
  Maintain `4,500–5,000` active SKUs while rationalizing bottom dead-stock items with $\le 3$ orders/year.
* **Data Source:**  
  `Products` Dimension Table & `canonical_products_master.csv` (`WHERE is_merchandise = 1`).

---

### 3.5 KPI-05: Total Units Sold
* **KPI Name:** Total Units Sold (`Net Merchandise Units` & `Gross Completed Units`)
* **Formula:**
  $$\text{Gross Units Sold} = \sum_{\text{Completed, Merch}} \text{Quantity} = 11,188,044 \text{ units}$$
  $$\text{Cancelled / Returned Units} = \sum_{\text{Cancelled, Merch}} |\text{Quantity}| = 467,739 \text{ units}$$
  $$\text{Net Units Sold} = 11,188,044 - 467,739 = 10,720,305 \text{ units}$$
* **Business Meaning:**  
  *Why a manager cares:* Directly drives warehouse picking, packing, carton usage, and carrier freight capacity planning for the Operations Manager (`STK-03`).
* **Target / Benchmark *(Proposed / Assumed)*:**  
  `10,000,000` Net Merchandise Units over 24 months (~`415,000` units/month average; peaks at `746,952` gross units in Nov 2011).
* **Data Source:**  
  `Sales` Fact Table (`WHERE is_merchandise = 1`), `Excel KPI!C11`, Power BI `[Total Units Sold]`.

---

### 3.6 KPI-06: Average Order Value (AOV)
* **KPI Name:** Average Order Value (`Gross AOV` & `Net Realized AOV`)
* **Formula:**
  $$\text{Gross AOV} = \frac{\text{Gross Merchandise Revenue (£19,643,861.62)}}{\text{Total Completed Orders (39,516)}} = £497.11$$
  $$\text{Net Realized AOV} = \frac{\text{Net Merchandise Revenue (£18,927,435.65)}}{\text{Total Completed Orders (39,516)}} = £478.98$$
* **Business Meaning:**  
  *Why a manager cares:* Reflects wholesale/retail basket size (`283.1` average units per order). Higher AOV reduces fixed warehouse handling and billing overhead per pound of revenue. Notably, Gross AOV expanded **+8.82% YoY** from `£477.63` in 2010 to `£519.76` in 2011!
* **Target / Benchmark *(Proposed / Assumed)*:**  
  `£480.00` Gross AOV (`£465.00` Net Realized AOV) for a blended B2B wholesale + B2C retail giftware catalog.
* **Data Source:**  
  `Sales` & `Invoices` Tables (`KPI-01 / KPI-02`), `Excel KPI!C12:C13`, Power BI `[Average Order Value]`.

---

### 3.7 KPI-07: Revenue Growth %
* **KPI Name:** Revenue Growth % (`MoM Growth %`, `QoQ Growth %`, and `Comparable YoY Growth %`)
* **Formula:**
  $$\text{Revenue Growth \%} = \left( \frac{\text{Revenue}_{\text{Current Period}} - \text{Revenue}_{\text{Previous Period}}}{\text{Revenue}_{\text{Previous Period}}} \right) \times 100$$
* **Empirical Values across Time Horizons:**
  - **Comparable 11 Full Months (Jan–Nov 2011 vs. Jan–Nov 2010) Net Revenue Growth:** **`+2.36%`** (`£8,572,828.10` in Jan–Nov 2011 vs. `£8,377,774.41` in Jan–Nov 2010, because Dec 2011 ends on Dec 9).
  - **Full-Year Gross Merchandise Revenue Growth (2011 vs. 2010):** **`+1.04%`** (`£9,471,580.96` in 2011 vs. `£9,374,379.50` in 2010).
  - **Q3 YoY Net Revenue Growth (2011-Q3 vs. 2010-Q3):** **`+12.76%`** (`£2,389,441.75` vs. `£2,119,058.41`).
  - **Full-Calendar-Year Net Revenue Change (2011 vs. 2010, including truncated Dec 1–9, 2011 and Dec 9 `£168.5k` cancellation):** **`-1.34%`** (`£9,013,227.66` vs. `£9,135,864.91`).
* **Business Meaning:**  
  *Why a manager cares:* Distinguishes true demand growth (`+2.36%` Jan–Nov Net, `+12.76%` Q3 YoY) from calendar truncation (Dec 2011 having only 9 days) and cancellation drag (`2011` cancellations nearly doubled).
* **Target / Benchmark *(Proposed / Assumed)*:**  
  `+5.00%` Annual Comparable YoY Net Revenue Growth.
* **Data Source:**  
  `kpi_monthly_series.csv`, `kpi_quarterly_series.csv`, SQL `Q02/Q09/Q11`, Power BI `[Revenue Growth %]`.

---

### 3.8 KPI-08: Customer Retention %
* **KPI Name:** Customer Retention % (`2010 → 2011 Annual Cohort Retention Rate`)
* **Formula:**
  $$\text{Customer Retention \%} = \left( \frac{\text{Registered Customers Active in BOTH 2010 and 2011 (2,656)}}{\text{Total Registered Customers Active in 2010 (4,205)}} \right) \times 100 = 63.16\%$$
* **Business Meaning:**  
  *Why a manager cares:* Measures what percentage of existing customers stay with the company from one year to the next. Retaining `63.16%` (`2,656` buyers) means `36.84%` (`1,549` buyers) lapsed after 2010—highlighting the exact opportunity for our RFM `At Risk` and `Lost` win-back campaigns.
* **Target / Benchmark *(Proposed / Assumed)*:**  
  `60.00%` baseline B2B/B2C annual retention benchmark, with a strategic improvement target of `70.00%`.
* **Data Source:**  
  `Sales` & `Date` Cohort Set Intersection (`sql/customer_analysis.sql` Q17), `Excel KPI!C17`.

---

### 3.9 KPI-09: Repeat Customer %
* **KPI Name:** Repeat Customer % (`Repeat Buyer Share %` & `Repeat Buyer Revenue Share %`)
* **Formula:**
  $$\text{Repeat Customer Count \%} = \left( \frac{\text{Registered Buyers with } \ge 2 \text{ Completed Orders (4,234)}}{\text{Total Active Registered Buyers (5,852)}} \right) \times 100 = 72.35\%$$
  $$\text{Repeat Customer Share of Total Company Net Revenue \%} = \left( \frac{£15,817,407.62}{£18,927,435.65} \right) \times 100 = 83.57\%$$
  $$\text{Repeat Customer Share of Registered Net Revenue \%} = \left( \frac{£15,817,407.62}{£16,358,629.29} \right) \times 100 = 96.69\%$$
* **Business Meaning:**  
  *Why a manager cares:* Proves that repeat accounts are the lifeblood of the business: **`72.35%` of registered buyers are Repeat Customers, and they generate `83.57%` of total company net revenue (`96.69%` of all registered customer net revenue)**, whereas the `1,618` One-Time Customers (`27.65%` of buyers) generate only `2.87%` (`£542,627.80`).
* **Target / Benchmark *(Proposed / Assumed)*:**  
  $\ge 65.00\%$ Repeat Customer Ratio across active registered accounts.
* **Data Source:**  
  `Customers` Dimension Table (`customer_loyalty_type = 'Repeat'`), `Excel KPI!C15:C16`, Power BI `[Repeat Customer %]`.

---

### 3.10 KPI-10: Cancellation Rate
* **KPI Name:** Cancellation Rate (`Revenue Cancellation Loss Rate %` & `Invoice Cancellation Rate %`)
* **Formula:**
  $$\text{Revenue Cancellation Loss Rate \%} = \left( \frac{\text{Cancelled Merchandise Revenue (£716,425.97)}}{\text{Gross Merchandise Revenue (£19,643,861.62)}} \right) \times 100 = 3.65\%$$
  $$\text{Invoice Cancellation Rate \%} = \left( \frac{\text{Cancelled Merchandise Invoices (7,405)}}{\text{Total Merchandise Invoices (46,921)}} \right) \times 100 = 15.78\%$$
* **Business Meaning:**  
  *Why a manager cares:* Tracks order fulfillment friction, customer returns, and bulk order reversals. While the 2-year average Revenue Cancellation Loss Rate is `3.65%`, it **nearly doubled from `2.54%` in 2010 (`£238,514.59`) to `4.84%` in 2011 (`£458,353.30`)**, spiking to **`7.59%` in 2011-Q4** (`£240,695.83`) and **`28.33%` in December 2011** due to the `£168,469.60` `23843` (`PAPER CRAFT , LITTLE BIRDIE`) cancellation!
* **Target / Benchmark *(Proposed / Assumed)*:**  
  $\le 3.00\%$ Revenue Cancellation Loss Rate ($\le 15.00\%$ Invoice Cancellation Rate).
* **Data Source:**  
  `Sales` & `Invoices` Tables (`InvoiceStatus = 'Cancelled'`, `is_merchandise = 1`), `Excel KPI!C18`, Power BI `[Cancellation Rate]`.

---

### 3.11 KPI-11: Average Revenue per Customer
* **KPI Name:** Average Revenue per Customer (`Average Registered Customer Lifetime Value`)
* **Formula:**
  $$\text{Avg Net Revenue per Active Registered Customer} = \frac{\text{Registered Customer Net Revenue (£16,358,629.29)}}{\text{Active Purchasing Registered Customers (5,852)}} = £2,795.39$$
  $$\text{Avg Gross Revenue per Active Registered Customer} = \frac{\text{Registered Customer Gross Revenue (£17,068,582.72)}}{\text{Active Purchasing Registered Customers (5,852)}} = £2,916.71$$
  *(Note: If divided across all `5,875` registered customers in Layer 3 including the `23` return-only accounts, Net Revenue per Customer is `£2,784.45`)*.
* **Business Meaning:**  
  *Why a manager cares:* Guides Marketing on Customer Acquisition Cost (CAC) ceilings and retention budgets. Notice why our **Two-Tier Rule (`BR-05`)** is crucial here: we exclude the `£2,568,806.36` of anonymous `Guest` (`Customer_ID = 0`) revenue from the numerator so we do not artificially inflate registered customer lifetime value by `£439/customer`!
* **Target / Benchmark *(Proposed / Assumed)*:**  
  `£2,500.00` Net Revenue per Active Registered Customer over a 24-month window.
* **Data Source:**  
  `Customers` & `Sales` Tables (`WHERE customer_id > 0 AND is_merchandise = 1`), `Excel KPI!C19`.

---

## 4. Cross-Tool Formula Alignment Matrix (Python ↔ SQL ↔ Excel ↔ Power BI DAX)

To guarantee **$< 0.01\%$ variance (`NFR-009`)**, every tool uses the exact same mathematical logic:

| KPI Name | Python (`kpi_calculation.py`) | MySQL (`views.sql` / `sales_analysis.sql`) | Excel (`Business_Analysis.xlsx`) | Power BI DAX (`Phase 22`) |
| :--- | :--- | :--- | :--- | :--- |
| **Total Net Revenue** | `df["Revenue"].sum()` | `ROUND(SUM(revenue), 2)` | `=Sales_Analysis!I31` | `SUM(FactSales[Revenue])` |
| **Total Gross Revenue** | `df["Gross_Revenue"].sum()` | `ROUND(SUM(gross_revenue), 2)` | `=Sales_Analysis!G31` | `SUM(FactSales[Gross_Revenue])` |
| **Total Orders** | `df[comp]["Invoice"].nunique()` | `COUNT(DISTINCT CASE WHEN invoice_status='Completed' THEN invoice_no END)` | `=Sales_Analysis!D31` | `CALCULATE(DISTINCTCOUNT(FactSales[Invoice]), FactSales[InvoiceStatus]="Completed")` |
| **Total Customers** | `df[comp & reg]["Customer_ID"].nunique()` | `COUNT(DISTINCT CASE WHEN invoice_status='Completed' AND customer_id>0 THEN customer_id END)` | `=SUM(Customer_Analysis!B10:B15)` | `CALCULATE(DISTINCTCOUNT(FactSales[Customer_ID]), FactSales[Customer_ID]>0, FactSales[InvoiceStatus]="Completed")` |
| **Gross AOV** | `gross_rev / comp_orders` | `ROUND(SUM(gross_revenue) / NULLIF(COUNT(DISTINCT ...), 0), 2)` | `=IFERROR(C6/C8, 0)` | `DIVIDE([Total Gross Revenue], [Total Orders], 0)` |
| **Cancellation Rate %** | `canc_rev * 100 / gross_rev` | `ROUND(SUM(cancelled_revenue) * 100.0 / NULLIF(SUM(gross_revenue), 0), 2)` | `=IFERROR(C7/C6, 0)` | `DIVIDE([Cancelled Revenue], [Total Gross Revenue], 0)` |
