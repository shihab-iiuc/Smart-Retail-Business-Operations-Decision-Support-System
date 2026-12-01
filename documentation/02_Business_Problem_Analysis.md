# Business Problem Analysis: Smart Retail Business Operations & Decision Support System (SROB-DSS)

> **Document Notice (Portfolio Simulation):**  
> All business problems, operational pain points, and proposed solutions in this document are **Proposed / Assumed Business Problem Scenarios** grounded in the structure and real data characteristics of the **UCI Online Retail II** dataset. They do not represent internal or confidential problems of iBOS Limited or any other organization.

---

## Document Control

| Field | Details |
| :--- | :--- |
| **Document Title** | Comprehensive Business Problem & Root-Cause Analysis |
| **Project Name** | Smart Retail Business Operations & Decision Support System (SROB-DSS) |
| **Document ID** | DOC-SROB-002 |
| **Version** | 1.0 |
| **Phase** | Phase 2 — Business Problem Analysis |
| **Author** | Trainee Business Analyst Candidate |
| **Target Audience** | Executive Management, Department Heads (Sales, Product, Marketing, Operations, Finance), BI & Engineering Teams |

---

## 1. Executive Summary of the Problem Landscape

A business does not buy or build a software system simply to "have charts." Management invests in a Decision Support System because **unanswered business questions and hidden operational defects cost the company money, time, and customers**.

In our retail enterprise scenario (based on the **UCI Online Retail II** transaction logs across 2009–2011), transaction data is captured at the invoice line-item level (`Invoice`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `Customer ID`, `Country`). However, raw transactional capture without structured validation and business intelligence creates **22 specific business problems** across four primary domains:

1. **Sales Performance & Revenue Visibility Problems (`BP-SAL-01` to `BP-SAL-05`)**
2. **Product Portfolio & Merchandising Problems (`BP-PRD-01` to `BP-PRD-06`)**
3. **Customer Retention & Lifecycle Problems (`BP-CUS-01` to `BP-CUS-05`)**
4. **Operational & Data Quality Leakage Problems (`BP-OPS-01` to `BP-OPS-06`)**

For every single problem below, we apply the structured Business Analyst problem decomposition chain:

```text
Business Problem  ──►  Business Impact  ──►  Required Analysis  ──►  Potential Solution
```

---

## 2. Domain 1 — Sales Problems

Management needs accurate visibility into top-line revenue performance across time and geography. Currently, mixing gross orders with cancelled invoices and lacking time-series comparisons prevents accurate revenue tracking.

### BP-SAL-01: Lack of Clear Revenue Trends (Gross vs. Net Revenue Distortion)
* **Business Problem:**  
  Management cannot clearly see true underlying revenue trends over the 24-month operating period because raw spreadsheet totals mix completed sales, cancelled orders (`C`-prefixed invoices), and non-merchandise fee codes (`POST`, `M`, `BANK CHARGES`).
* **Business Impact:**  
  *Why a manager cares:* Overstated or erratic revenue figures mislead the Business Owner and Finance Manager during cash-flow planning, budget allocation, and annual performance evaluations.
* **Required Analysis:**  
  Time-series decomposition of **Gross Invoiced Revenue**, **Cancelled/Returned Revenue**, and **Net Realized Revenue** aggregated daily, weekly, and monthly across valid merchandise transactions.
* **Potential Solution:**  
  Automate `Gross Revenue`, `Cancellation Loss`, and `Net Revenue` separation in the Python ETL pipeline and display a continuous dual-line trend chart on the Power BI Executive and Sales Dashboards.

---

### BP-SAL-02: Blindness to Monthly Growth (Month-over-Month / MoM Volatility)
* **Business Problem:**  
  The Sales Manager lacks an automated Month-over-Month (MoM) growth calculation to measure whether sales momentum is accelerating or slowing down from one month to the next.
* **Business Impact:**  
  *Why a manager cares:* Without MoM growth tracking, a sudden loss of sales momentum in mid-year goes unnoticed for weeks, delaying promotional campaigns or sales team interventions.
* **Required Analysis:**  
  Calculate monthly net revenue, order volume, and active buyer counts, and use SQL window functions (`LAG()`) and Power BI DAX time-intelligence measures to compute `MoM Revenue Change (£)` and `MoM Growth %`.
* **Potential Solution:**  
  Build automated monthly KPI tables in SQL/Excel and a MoM Growth % indicator with conditional formatting (green for positive growth, red for contraction) in Power BI.

---

### BP-SAL-03: Lack of Quarterly Growth & Strategic Pacing Visibility
* **Business Problem:**  
  Executive leadership lacks a consolidated Quarter-over-Quarter (QoQ) and Year-over-Year (YoY) quarterly comparison (e.g., Q1–Q4 2010 vs. Q1–Q4 2011) to evaluate medium-term strategic trajectory.
* **Business Impact:**  
  *Why a manager cares:* Monthly figures can fluctuate due to short holiday shifts or billing timing; without quarterly aggregation, executives cannot distinguish temporary weekly noise from structural business growth or contraction.
* **Required Analysis:**  
  Aggregate net revenue, total orders, and Average Order Value (AOV) by calendar quarter (`Year-Quarter`) and compute QoQ and YoY quarterly growth rates.
* **Potential Solution:**  
  Engineer `Year` and `Quarter` attributes in the Date Dimension (`DimDate`) and deliver a dedicated Quarterly Performance matrix in Excel (`Sales_Analysis`) and Power BI (`Sales Dashboard`).

---

### BP-SAL-04: Undiagnosed Sales Decline Episodes
* **Business Problem:**  
  When total revenue drops significantly in a given month or country, management cannot quickly diagnose *why* it dropped—whether due to fewer orders, smaller basket sizes (lower AOV), fewer active customers, or a spike in order cancellations.
* **Business Impact:**  
  *Why a manager cares:* Treating every sales decline the same leads to the wrong response (e.g., offering price discounts when the real issue was a spike in cancelled wholesale orders or stockouts of top items).
* **Required Analysis:**  
  Decompose revenue shifts into their fundamental drivers:  
  $$\text{Net Revenue} = \text{Active Customers} \times \text{Orders per Customer} \times \text{Average Order Value (AOV)} - \text{Cancellations}$$  
  Compare declining periods against prior periods across country, customer segment, and product category.
* **Potential Solution:**  
  Implement an automated **Sales Decline Alert** in Python (`business_alerts.py`) that triggers whenever monthly revenue drops beyond a defined threshold and pair it with a driver-breakdown recommendation in the Business Recommendation Engine.

---

### BP-SAL-05: Inability to Identify Best and Worst Performing Periods
* **Business Problem:**  
  Operations and Sales lack empirical benchmarks showing peak seasonal months, best days of the week, and peak ordering hours versus trough (worst-performing) periods.
* **Business Impact:**  
  *Why a manager cares:* In retail and wholesale giftware, seasonality (such as Q4 pre-Christmas stocking in September–November vs. post-holiday slowdowns) dictates warehouse staffing, inventory purchasing, and server/support scheduling.
* **Required Analysis:**  
  Rank all months, quarters, days of the week (`DayOfWeek`), and hours of the day (`Hour`) by Net Revenue and Order Volume to establish peak vs. off-peak operational calendars.
* **Potential Solution:**  
  Engineer granular time features (`Month`, `Week`, `DayOfWeek`, `Hour`) during Phase 11 Feature Engineering and create best/worst period visual rankings in Excel and Power BI.

---

## 3. Domain 2 — Product Problems

A giftware retailer manages thousands of distinct SKUs (`StockCode`). Without structured product portfolio analytics, warehouse space and working capital get tied up in dead stock while best-sellers suffer stockouts or quality issues.

### BP-PRD-01: Unidentified Best-Selling Products (Core Revenue & Demand Drivers)
* **Business Problem:**  
  Management lacks an objective, real-time ranking of top-performing products based on true net sales (after subtracting cancelled orders).
* **Business Impact:**  
  *Why a manager cares:* In retail, the Pareto Principle (80/20 rule) often applies—a small fraction of hero products drives the majority of revenue. If a best-selling product runs out of stock, company revenue drops immediately.
* **Required Analysis:**  
  Rank all valid products (`StockCode` + standardized `Description`) by Net Revenue, Net Units Sold, Unique Orders (basket penetration), and Unique Customers buying them.
* **Potential Solution:**  
  Create top-N product leaderboards in SQL (`product_analysis.sql`), Excel (`Product_Analysis`), and the Power BI Executive & Product Dashboards to protect inventory availability for hero SKUs.

---

### BP-PRD-02: Unmonitored Low-Performing Products ("Dead Stock" & Long-Tail Drag)
* **Business Problem:**  
  Hundreds of catalog items sit at the bottom of the sales distribution with near-zero order frequency, yet continue to occupy catalog space and warehouse shelves.
* **Business Impact:**  
  *Why a manager cares:* Low-performing products tie up working capital, increase warehouse storage and picking complexity, and clutter the online storefront.
* **Required Analysis:**  
  Identify active products in the bottom decile/quartile of both revenue and unit volume over multi-month windows, as well as items with high cancellation-to-sale ratios.
* **Potential Solution:**  
  Classify low-revenue/low-volume items into an **"Action Required / Rationalize Catalog"** quadrant in Phase 18 Product Analysis and display them in an actionable review table in Power BI.

---

### BP-PRD-03: Visibility Gaps Around High-Revenue Products (Premium / Bulk Anchor Items)
* **Business Problem:**  
  Management does not distinguish between products that generate high revenue because of high unit price (premium items) versus products that generate high revenue through massive wholesale bulk orders.
* **Business Impact:**  
  *Why a manager cares:* Losing a single bulk order or having quality defects on a high-revenue anchor product causes an immediate, disproportionate hit to monthly cash flow.
* **Required Analysis:**  
  Cross-analyze total product revenue against **Average Selling Price (ASP)**, order count, and cancellation rate to distinguish `High Revenue / High Volume` stars from `High Revenue / Low Volume` premium/specialty items.
* **Potential Solution:**  
  Build a 4-quadrant **Product Performance Matrix** (`High/Low Revenue` × `High/Low Volume`) in Python, Excel, and Power BI with tailored management strategies for each quadrant.

---

### BP-PRD-04: Mismanagement of Low-Revenue Products
* **Business Problem:**  
  Management treats all low-revenue products as failures without checking whether an item is low-revenue simply because it is an inexpensive traffic-builder (low price, high order count) or genuinely unwanted (low price, low volume).
* **Business Impact:**  
  *Why a manager cares:* Discontinuing a low-revenue item that customers frequently add to their baskets as an impulse or complementary item can accidentally hurt overall customer order frequency.
* **Required Analysis:**  
  Segment low-revenue products by **Unit Volume** and **Order Attach Rate** (how many distinct invoices include the item) to separate `Low Revenue / High Volume` basket-builders from `Low Revenue / Low Volume` dead stock.
* **Potential Solution:**  
  Recommend bundling or cross-selling for `Low Revenue / High Volume` products while flagging `Low Revenue / Low Volume` items for clearance or delisting.

---

### BP-PRD-05: Operational Strain from High-Volume Products
* **Business Problem:**  
  Certain products sell in massive unit quantities (`Quantity` in thousands per month) at very low unit prices, consuming heavy warehouse picking, packing, and shipping effort with slim revenue contribution per unit.
* **Business Impact:**  
  *Why a manager cares:* If Operations does not forecast and pack high-volume SKUs efficiently—or if minimum order quantities (MOQs) aren't enforced—fulfillment costs can erode commercial margins.
* **Required Analysis:**  
  Analyze total units sold, average units per order, average selling price, and cancellation volume for top unit-velocity SKUs.
* **Potential Solution:**  
  Provide a dedicated **High-Volume SKU Tracker** on the Power BI Product & Operations Dashboard and recommend bulk packaging or minimum order thresholds for `Low Revenue / High Volume` items.

---

### BP-PRD-06: Delayed Detection of Products with Declining Sales
* **Business Problem:**  
  Previously popular products gradually lose customer demand over consecutive quarters or months, but procurement continues re-ordering them based on outdated historical totals.
* **Business Impact:**  
  *Why a manager cares:* Buying inventory based on lifetime totals rather than recent trend velocity results in overstocking fading products right as demand collapses.
* **Required Analysis:**  
  Compare product revenue and unit volume across sequential periods (e.g., H1 vs. H2, or current 3-month rolling window vs. prior 3-month window) using SQL CTEs/window functions and Python trend checks.
* **Potential Solution:**  
  Trigger an automated **Product Sales Decline Alert** in `business_alerts.py` for top-tier products showing steep period-over-period drops, alerting merchandising and procurement teams immediately.

---

## 4. Domain 3 — Customer Problems

In wholesale and repeat-retail e-commerce, customer retention is the lifeblood of profitability. However, raw transaction tables only list `Customer ID` on individual invoices without summarizing customer health.

### BP-CUS-01: Unidentified High-Value (VIP) Customers
* **Business Problem:**  
  Sales and account managers do not have an automated ranking or profile of the top revenue-generating and high-frequency wholesale/retail buyers (`VIP` segment).
* **Business Impact:**  
  *Why a manager cares:* If a top 1% customer experiences a shipping delay or invoice dispute and receives standard slow service because staff don't know their lifetime value, the company risks losing tens of thousands of pounds in annual revenue.
* **Required Analysis:**  
  Compute per-customer **Monetary Value (total net spend)**, **Frequency (distinct completed orders)**, and **Average Order Value**, and calculate the revenue concentration share of the top 5%, 10%, and 20% of customers.
* **Potential Solution:**  
  Implement formal **RFM (Recency, Frequency, Monetary) Segmentation** in Python and SQL to isolate `VIP` customers and display a VIP Customer Watchlist on the Power BI Customer Dashboard.

---

### BP-CUS-02: Lack of Visibility into Repeat vs. One-Time Customers
* **Business Problem:**  
  Management cannot easily track what percentage of the customer base consists of loyal repeat buyers (`Frequency > 1`) versus single-purchase buyers (`Frequency = 1`).
* **Business Impact:**  
  *Why a manager cares:* Acquiring a new customer is expensive; long-term business stability depends on converting first-time buyers into repeat customers.
* **Required Analysis:**  
  Classify every identifiable `Customer ID` into `Repeat Customer` vs. `One-Time Customer` based on distinct completed invoice count, and calculate **Repeat Customer %** and **Repeat Customer Revenue Share %**.
* **Potential Solution:**  
  Engineer the `CustomerType` attribute (`Repeat` vs. `One-Time` / `Guest`) in the ETL pipeline and track **Repeat Customer %** as a primary KPI across SQL, Excel, and Power BI.

---

### BP-CUS-03: Growing Pool of Inactive Customers Going Unnoticed
* **Business Problem:**  
  Customers who used to buy regularly stop placing orders for several months, slipping into inactivity without triggering any follow-up from Marketing or Sales.
* **Business Impact:**  
  *Why a manager cares:* The longer a customer remains inactive, the lower the probability of ever winning them back—meaning silent revenue erosion month after month.
* **Required Analysis:**  
  Calculate **Recency (days since last completed purchase relative to the dataset reference date)** for every registered customer and analyze the distribution of inactivity gaps.
* **Potential Solution:**  
  Use RFM Recency scoring to flag inactive buyers and export automated segment lists for targeted re-engagement outreach.

---

### BP-CUS-04: High-Value Customers Becoming "At-Risk" Without Warning
* **Business Problem:**  
  Customers who historically ordered frequently and spent significant amounts (high `F` and `M` scores) haven't purchased recently (low `R` score), placing them in immediate danger of permanent churn.
* **Business Impact:**  
  *Why a manager cares:* Losing an **At-Risk** former heavy buyer hurts revenue far more than losing a casual one-time shopper—yet without cross-referencing past value against recent inactivity, managers miss the warning window.
* **Required Analysis:**  
  Cross-tabulate high historical Frequency/Monetary scores against deteriorating Recency scores (`R <= 2` combined with high `F`/`M`) to isolate the **`At Risk`** segment.
* **Potential Solution:**  
  Generate an automated **High-Value Customer Inactivity Alert** (`business_alerts.py`) and prescribe a high-priority account manager check-in or personalized retention incentive via the Business Recommendation Engine.

---

### BP-CUS-05: Unquantified "Lost" Customers and Churn Leakage
* **Business Problem:**  
  The business has no quantification of how many customers have completely lapsed (`Lost` segment) and how much historical revenue those churned accounts represented.
* **Business Impact:**  
  *Why a manager cares:* Without knowing the size and value of the `Lost` customer segment, Marketing cannot budget appropriately for win-back campaigns or diagnose whether customer churn is outpacing new customer acquisition.
* **Required Analysis:**  
  Identify customers in the lowest Recency and Frequency tiers (`Lost` segment), compute their historical spend and last purchased product categories, and measure overall **Customer Retention %**.
* **Potential Solution:**  
  Build an RFM Segment Breakdown visual on the Power BI Customer Dashboard and generate low-cost automated win-back campaign recommendations for the `Lost` segment.

---

## 5. Domain 4 — Operational & Data Quality Problems

In real enterprise software systems (like ERP and retail databases at companies such as **iBOS Limited**), raw database tables contain operational exceptions, human entry errors, and system artifacts. If a Business Analyst fails to specify rules for these anomalies, every downstream report is corrupted.

### BP-OPS-01: High Volume of Cancelled Invoices (`C`-Prefixed Invoices)
* **Business Problem:**  
  Thousands of transaction rows carry invoice numbers starting with `'C'` (e.g., `C489449`), representing order cancellations or returns with negative quantities.
* **Business Impact:**  
  *Why a manager cares:* High cancellations signal operational friction—such as stockouts after order placement, damaged goods, billing errors, or wholesale buyer remorse—while also distorting gross vs. net sales figures if not isolated.
* **Required Analysis:**  
  Flag all `C`-prefixed invoices as `Cancelled`, measure **Cancellation Rate %** (by invoice count and by monetary value), and rank which products, countries, and months experience the highest cancellation rates.
* **Potential Solution:**  
  Create an explicit `InvoiceStatus` field, monitor **Cancellation Rate** as a headline KPI on the Executive and Operations Dashboards, and trigger an automated **Cancellation Spike Alert** when rates exceed normal thresholds.

---

### BP-OPS-02: Negative Quantities Not Linked to Standard Customer Cancellations
* **Business Problem:**  
  In addition to standard `'C'` cancelled invoices, the raw dataset contains rows with negative `Quantity` values that do *not* start with `'C'` (often accompanied by zero unit price, missing descriptions, or warehouse inventory write-off notes like `"damages"`, `"lost"`, `"thrown away"`, or `"check"`).
* **Business Impact:**  
  *Why a manager cares:* Mixing internal warehouse stock adjustments/write-offs with customer order cancellations corrupts both inventory loss tracking and customer return rate metrics.
* **Required Analysis:**  
  Profile all `Quantity <= 0` records by examining whether `Invoice` starts with `'C'`, whether `UnitPrice == 0`, and whether `Customer ID` is present.
* **Potential Solution:**  
  In Phase 9 & 10 (`data_validation.py` / `data_cleaning.py`), separate customer cancellations (`Invoice` starts with `'C'`) from internal inventory adjustments/write-offs (non-`C` negative quantities), logging every category in the Data Quality Report.

---

### BP-OPS-03: Invalid Unit Prices (Zero or Negative Unit Prices)
* **Business Problem:**  
  The raw dataset contains records where `UnitPrice == 0.0` (free items, promotional replacements, or unpriced stock adjustment entries) as well as negative `UnitPrice` records (such as bad-debt accounting adjustments under StockCode `'B'`).
* **Business Impact:**  
  *Why a manager cares:* Negative prices distort product pricing averages and revenue calculations, while zero-price rows artificially inflate unit sales volume without generating revenue.
* **Required Analysis:**  
  Audit all rows where `UnitPrice <= 0`, cross-checking their `StockCode`, `Description`, and `Quantity` to understand their exact operational origin.
* **Potential Solution:**  
  Enforce a strict validation rule in Python ETL: exclude `UnitPrice <= 0` rows from commercial sales analytics while archiving and quantifying them in the formal Data Quality Report for Finance/Operations audit.

---

### BP-OPS-04: Missing Customer Information (`Customer ID` Nulls)
* **Business Problem:**  
  Approximately 22–25% of all raw transaction rows in the UCI Online Retail II dataset have a missing (`NULL` / `NaN`) `Customer ID`, even though many of them have valid positive quantities and valid unit prices.
* **Business Impact:**  
  *Why a manager cares:*  
  - If analysts **blindly delete** all rows with missing `Customer ID`, total company revenue and product sales volume are **severely under-reported**.  
  - Conversely, if analysts dump all missing `Customer ID` rows into a single fake customer ID (e.g., `"Unknown_Customer"`) during RFM analysis, that single fake ID looks like the company's biggest "VIP customer," ruining customer segmentation!
* **Required Analysis:**  
  Quantify the exact row count, invoice count, and total £ revenue associated with missing `Customer ID` transactions across both years.
* **Potential Solution:**  
  Implement a **Two-Tier Business Rule**:
  1. Assign missing `Customer ID` rows a marker (`Guest / Unregistered`, e.g., `Customer_ID = 0` or `Guest` in the relational database) so their revenue **is included** in Company Sales, Product, and Country KPIs.
  2. **Exclude** `Guest / Unregistered` rows strictly from individual Customer RFM Segmentation and Repeat Customer % metrics.

---

### BP-OPS-05: Duplicate Transaction Records
* **Business Problem:**  
  The raw Excel export files (`Year 2009-2010` and `Year 2010-2011`) contain thousands of exact duplicate rows (identical `Invoice`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `Customer ID`, and `Country`), especially including any overlapping dates at the boundary between the two yearly sheets.
* **Business Impact:**  
  *Why a manager cares:* Double-counting identical transaction lines artificially inflates company revenue, unit sales, and customer spend, leading to inaccurate financial reporting.
* **Required Analysis:**  
  Detect and count exact full-row duplicates across the combined dataset and verify boundary dates between Sheet 1 (`Year 2009-2010`) and Sheet 2 (`Year 2010-2011`).
* **Potential Solution:**  
  Deduplicate exact duplicate rows in `data_cleaning.py` while recording the exact count and revenue value of removed duplicates in the Data Quality Report.

---

### BP-OPS-06: Broader Data-Quality & Non-Merchandise Code Anomalies
* **Business Problem:**  
  Beyond duplicates and nulls, the raw dataset contains:
  - Inconsistent product descriptions for the exact same `StockCode` (e.g., extra whitespace, casing changes, or renamed items).
  - Non-merchandise accounting/service `StockCode` entries such as `POST` (Postage), `DOT` (Dotcom Postage), `M` (Manual adjustment), `BANK CHARGES`, `AMAZONFEE`, `S` (Samples), `D` (Discount), `CRUK` (Charity commission), and `TEST001`/`TEST002` (system test records).
* **Business Impact:**  
  *Why a manager cares:*
  - If one `StockCode` has three slightly different text descriptions, SQL `GROUP BY StockCode, Description` or Power BI visuals will split one product into three separate bars!
  - If `POST` (postage fees) or `M` (manual adjustments) are left inside product rankings, "Postage" falsely appears as one of the company's "best-selling giftware products."
* **Required Analysis:**  
  Catalog all non-standard alphanumeric `StockCode` patterns and measure description multiplicity per `StockCode`.
* **Potential Solution:**  
  1. Standardize product descriptions (trim whitespace, normalize casing, and assign one canonical master `Description` per `StockCode` in the `Products` dimension table).
  2. Flag or separate non-merchandise/test codes (`POST`, `M`, `BANK CHARGES`, `TEST`, etc.) so product performance rankings reflect true retail merchandise.

---

## 6. Consolidated Business Problem Traceability Summary

| Problem ID | Domain | Specific Problem Area | Primary Business Impact | Target System Module |
| :--- | :--- | :--- | :--- | :--- |
| **BP-SAL-01** | Sales | Revenue Trends (Gross vs. Net) | Distorted financial tracking | Python ETL, SQL, Power BI Exec/Sales |
| **BP-SAL-02** | Sales | Monthly Growth (MoM %) | Delayed reaction to sales slowdowns | SQL Window Functions, Excel, DAX |
| **BP-SAL-03** | Sales | Quarterly Growth (QoQ / YoY %) | Lack of medium-term strategic pacing | `DimDate`, SQL, Excel, Power BI |
| **BP-SAL-04** | Sales | Undiagnosed Sales Decline | Wrong management intervention | Business Alerts & Recommendations |
| **BP-SAL-05** | Sales | Best / Worst Performing Periods | Suboptimal staffing & seasonal inventory | Feature Engineering, Excel, Power BI |
| **BP-PRD-01** | Product | Best-Selling Products | Stockout risk on top 20% revenue drivers | SQL Product Analysis, Power BI |
| **BP-PRD-02** | Product | Low-Performing Products | Working capital tied up in dead stock | 4-Quadrant Product Matrix, Power BI |
| **BP-PRD-03** | Product | High-Revenue Products | High vulnerability to anchor SKU issues | Product Matrix, SQL, Excel |
| **BP-PRD-04** | Product | Low-Revenue Products | Accidental removal of basket-builders | Basket/Volume cross-analysis |
| **BP-PRD-05** | Product | High-Volume Products | Warehouse fulfillment & picking strain | Power BI Operations Dashboard |
| **BP-PRD-06** | Product | Products with Declining Sales | Over-purchasing fading inventory | Product Decline Alert (`business_alerts.py`) |
| **BP-CUS-01** | Customer | High-Value (VIP) Customers | Failure to protect top wholesale accounts | RFM Segmentation (`VIP`), Power BI |
| **BP-CUS-02** | Customer | Repeat vs. One-Time Customers | Unmeasured customer loyalty rate | `CustomerType` Feature, KPI Framework |
| **BP-CUS-03** | Customer | Inactive Customers | Silent month-over-month buyer erosion | RFM Recency Tracking, SQL, Excel |
| **BP-CUS-04** | Customer | At-Risk Customers | Imminent loss of previously loyal buyers | RFM (`At Risk`), Customer Alert & Action |
| **BP-CUS-05** | Customer | Lost Customers | Unquantified historical churn leakage | RFM (`Lost`), Retention KPI, Win-Back Plan |
| **BP-OPS-01** | Operations | Cancelled Invoices (`C` prefix) | Operational leakage & inflated gross sales | `InvoiceStatus`, Cancellation KPI & Alert |
| **BP-OPS-02** | Operations | Non-`C` Negative Quantities | Stock write-offs mixed with customer returns | Data Validation & Cleaning Pipeline |
| **BP-OPS-03** | Operations | Invalid Prices (`<= 0`) | Corrupted price averages & bad-debt noise | Data Validation & Quality Report |
| **BP-OPS-04** | Operations | Missing Customer IDs | Revenue loss (if dropped) or fake VIP (if grouped) | Two-Tier Guest vs. Registered Rule |
| **BP-OPS-05** | Operations | Duplicate Records | Double-counted revenue across yearly sheets | Deduplication Engine & Quality Audit |
| **BP-OPS-06** | Operations | Data Quality & Non-Product Codes | Split product bars & postage ranked as product | Canonical SKU Lookup & Non-Product Flag |
