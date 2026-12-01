# Phase 15 — Excel Business Analysis Workbook Specification (SROB-DSS)

> **Workbook Verification Notice:**  
> The 9-sheet analytical workbook [excel/Business_Analysis.xlsx](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/excel/Business_Analysis.xlsx) is generated automatically from our verified relational database (`srob_dss.sqlite`) and cleaned datasets via [python/build_excel_workbook.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/build_excel_workbook.py). It uses live Excel formulas (`SUMIFS`, `COUNTIFS`, `INDEX/MATCH` & `XLOOKUP`, `IF`/`IFS`, `IFERROR`), Data Validation dropdowns, Conditional Formatting (Color Scales & Data Bars), Cross-Tabulated Pivot Tables, and embedded Excel Charts.

---

## Document Control

| Field | Details |
| :--- | :--- |
| **Document Title** | Phase 15 Excel Operational & Financial Business Analysis Specification |
| **Project Name** | Smart Retail Business Operations & Decision Support System (SROB-DSS) |
| **Document ID** | DOC-SROB-015 |
| **Version** | 1.0 |
| **Phase** | Phase 15 — Excel Analysis |
| **Excel Deliverable** | `excel/Business_Analysis.xlsx` (9 Structured Worksheets) |
| **Generator Script** | `python/build_excel_workbook.py` |

---

## 1. Why Excel Is Used for Operational & Financial Analysis (Not Just Data Storage)

In real enterprises (and in ERP implementations at companies like **iBOS Limited**), Finance Managers and Operations Managers rely on **Microsoft Excel** for interactive spreadsheet modeling, formula auditing, lookup tools, and management scorecards.

However, as we proved in **Phase 7 & Phase 9**, the raw UCI Online Retail II dataset contains **1,067,371 rows**, which exceeds a single Excel worksheet's hard limit of **1,048,576 rows**.  
Therefore, **SROB-DSS** follows enterprise BI best practice:
- **Heavy 1M+ Row ETL & Deduplication** happens in **Python & MySQL** (or via **Excel Power Query / Data Model** connection).
- **`Business_Analysis.xlsx`** is architected as a **9-sheet Decision Support & Analytical Workbook** packed with live Excel formulas, interactive lookup tools, conditional formatting, multi-dimensional pivot tables, and embedded charts.

---

## 2. Complete 9-Sheet Architecture of `Business_Analysis.xlsx`

| Tab # | Worksheet Name | Primary Business Purpose | Excel Features & Formulas Implemented |
| :---: | :--- | :--- | :--- |
| **1** | **`Raw_Data`** | Preserves raw audit lineage: displays the 4-row **1,067,371-Row Raw Audit Summary**, the exact **Power Query (M-Code) Connection Script** to stream all 1M+ rows into Excel's Data Model, and a 1,000-row unmodified raw transaction sample. | Number formatting, Audit Summary Table, Power Query M-code block |
| **2** | **`Clean_Data`** | Displays the Layer 3 Business-Ready Commercial sample (`1,000` rows representing the `1,021,254` commercial merchandise transactions) with **live Excel formula columns** demonstrating row-level feature engineering. | `=D6*F6` (`Revenue`), `=IF(LEFT(A6,1)="C","Cancelled","Completed")` (`InvoiceStatus`), `=IF(G6=0,"Guest","Registered")` (`CustomerType`), `=SUM(...)` header reconciliation |
| **3** | **`KPI`** | Central **15-KPI Enterprise Scorecard** dynamically calculating company-wide financial, order, customer, product, and operational KPIs from the analytical tabs and comparing each against explicit **Proposed / Assumed Benchmarks**. | Cross-sheet references (`=Sales_Analysis!I31`), `=IFERROR(C6/C8,0)`, `=IF(C5>=18000000,"ON TARGET","BELOW TARGET")`, Conditional Formatting |
| **4** | **`Sales_Analysis`** | Tracks **Table 4A: 25 Operating Months (`2009-12` to `2011-12`)** and **Table 4B: Annual Summary (`2009`, `2010`, `2011`)** with dynamic growth, running total, and performance classification formulas plus a **Monthly Net Revenue Trend Line Chart**. | `=G6-H6` (`Net Revenue`), `=IFERROR(G6/D6,0)` (`Gross AOV`), `=IFERROR((I7-I6)/I6,0)` (`MoM Growth %`), `=SUM($I$6:I6)` (`Running Total`), `=SUMIFS(...)` annual rollup, `ColorScaleRule` heatmap, `LineChart` |
| **5** | **`Product_Analysis`** | Features an **Interactive SKU Lookup Tool** (Yellow cell `A6` with **Data Validation Dropdown** across Top 100 SKUs), **Table 5A: 4-Quadrant Product Performance Matrix** (`4,705` active SKUs), and **Table 5B: Top 100 Merchandise Products Leaderboard**. | Data Validation Dropdown (`=$B$17:$B$116`), `=INDEX(...,MATCH(...))` / `XLOOKUP`, `=SUMIFS(...)`, `=IF(...)` strategic action rules, `DataBarRule` visual bars |
| **6** | **`Customer_Analysis`** | Features an **Interactive VIP Customer Lookup Tool** (Yellow cell `A6` with **Data Validation Dropdown**), **Table 6A: 6-Tier RFM Customer Segmentation Summary** (`5,832` positive-net buyers), and **Table 6B: Top 100 Registered VIP Buyers Leaderboard**. | Data Validation Dropdown (`=$B$19:$B$118`), `=INDEX(...,MATCH(...))`, `=SUMIFS(...)`, `=IF(G19>90,"AT RISK (>90d Inactive)",...)` churn warning rule |
| **7** | **`Country_Analysis`** | Contains **Table 7A: Macro-Regional Summary** (`UK Domestic`, `Europe`, `Asia-Pacific`, `Middle East & Africa`, `Americas`, `Unspecified`) powered by `COUNTIFS` & `SUMIFS`, **Table 7B: All 43 Countries** with 2010 vs. 2011 YoY Growth %, and a **Top 10 Export Markets Column Chart**. | `=COUNTIFS($C$15:$C$57,A6)`, `=SUMIFS($G$15:$G$57,$C$15:$C$57,A6)`, `=IF(AND(I15>=100000,D15>=80),"2. Strong Export Market",...)`, `BarChart` |
| **8** | **`Pivot_Analysis`** | Houses **3 Multi-Dimensional Cross-Tabulated Pivot Tables** (`Pivot 8A: Year × Quarter Net Revenue Matrix`, `Pivot 8B: Day-of-Week Operational Throughput Pivot`, `Pivot 8C: Customer Loyalty Tier Pivot`) plus a **Weekly Revenue by Day-of-Week Pivot Bar Chart**. | Cross-tabulated `=SUM(...)` row/column grand totals, `% of Grand Total` share formulas, `BarChart` |
| **9** | **`Management_Report`** | Executive 1-Page Decision Support Brief combining a **Live-Linked Executive Scorecard** (`=KPI!C5`, `=KPI!G5`) with the **5-Domain Management Decision Matrix** (*What happened? Where is the problem? Recommended Management Action & Owner*). | Cross-sheet live KPI links (`=KPI!C5`), wrapped executive decision matrix |

---

## 3. Explanation of Key Excel Functions & Features Used

To prepare you for technical Excel questions during your **iBOS Limited** interview, here is how each required Excel feature works in `Business_Analysis.xlsx`:

1. **`SUMIFS(sum_range, criteria_range1, criteria1, ...)`:**  
   - *Simple meaning:* Adds up numbers only for rows that match one or more conditions.  
   - *Where used:* On `Sales_Analysis` (Table 4B) to sum monthly orders, units, gross revenue, and cancelled revenue by `Year` (`=SUMIFS($G$6:$G$30, $B$6:$B$30, A36)`), and on `Country_Analysis` (Table 7A) to sum country revenue by `Macro Region` (`=SUMIFS($G$15:$G$57, $C$15:$C$57, A6)`).
2. **`COUNTIFS(criteria_range1, criteria1, ...)`:**  
   - *Simple meaning:* Counts how many rows match one or more conditions.  
   - *Where used:* On `Country_Analysis` (Table 7A) to count how many distinct countries belong to each macro geographic region (`=COUNTIFS($C$15:$C$57, A6)` → e.g., `23` European countries, `6` Asia-Pacific countries).
3. **`XLOOKUP` & `INDEX / MATCH` Dynamic Lookups:**  
   - *Simple meaning:* Searches for an ID (like a `StockCode` or `Customer_ID`) in a column and returns the matching name, revenue, or order count from another column. *(Note: Combining `INDEX/MATCH` and `SUMIFS` alongside `XLOOKUP` syntax guarantees 100% compatibility across both Excel 365/2021 and older Excel 2016/2019 installations without `_xlfn.XLOOKUP` errors!)*.  
   - *Where used:* On `Product_Analysis` (Row 6 Interactive SKU Lookup) and `Customer_Analysis` (Row 6 Interactive VIP Customer Lookup).
4. **`IF` / Nested `IF` (`IFS` logic) & `IFERROR`:**  
   - *Simple meaning:* Evaluates business rules dynamically inside a cell and prevents `#DIV/0!` errors.  
   - *Where used:*  
     - On `Clean_Data`: `=IF(LEFT(A6,1)="C","Cancelled","Completed")` and `=IF(G6=0,"Guest","Registered")`  
     - On `KPI`: `=IF(C5>=18000000,"ON TARGET","BELOW TARGET")`  
     - On `Customer_Analysis`: `=IF(G19>90,"AT RISK (>90d Inactive)",IF(G19>30,"Monitor (31-90d)","Active VIP (<=30d)"))`  
     - On `Country_Analysis`: Classifying all 43 countries into `1. Core Domestic Anchor`, `2. Strong Export Market`, `3. Growing Potential Market`, or `4. Small / Opportunistic Market`.
5. **Data Validation (Interactive Dropdown Lists):**  
   - *Simple meaning:* Restricts a cell (like `Product_Analysis!A6` or `Customer_Analysis!A6`) to a clickable dropdown menu of valid IDs (`=$B$17:$B$116`) so managers can pick any product or customer without typing mistakes.
6. **Conditional Formatting (`ColorScaleRule` & `DataBarRule`):**  
   - *Simple meaning:* Automatically colors cells based on their numeric value (green-yellow-red heatmap on monthly revenue `Sales_Analysis!I6:I30`, and blue in-cell data bars on product net revenue `Product_Analysis!I17:I116`) so trends jump out visually.
7. **Pivot Tables & Pivot Charts:**  
   - *Simple meaning:* Summarizes large datasets into compact cross-tabulated grids (such as `Year × Quarter` or `Day of Week × Revenue`) paired with visual charts (`Monthly Revenue Line Chart`, `Top 10 Export Markets Bar Chart`, `Day-of-Week Revenue Bar Chart`).
