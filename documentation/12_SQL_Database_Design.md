# Phase 12 — SQL Relational Database Design & ERD Specification (SROB-DSS)

> **Database Architecture Notice:**  
> This relational database design is built for **MySQL 8.0+** (using `InnoDB` storage engine and `utf8mb4` character set) and is directly grounded in the empirical cardinalities verified in Phases 9–11 (`1,033,036` deduplicated transaction lines, `53,628` unique invoices, `5,131` canonical products, `5,942` registered customers + `1` guest surrogate record, `43` countries, and `739` calendar dates).

---

## Document Control

| Field | Details |
| :--- | :--- |
| **Document Title** | Relational Database Design, Normalization & Entity-Relationship Diagram (ERD) |
| **Project Name** | Smart Retail Business Operations & Decision Support System (SROB-DSS) |
| **Document ID** | DOC-SROB-012 |
| **Version** | 1.0 |
| **Phase** | Phase 12 — SQL Database Design |
| **Target RDBMS** | MySQL 8.0+ (`InnoDB`, `utf8mb4_unicode_ci`) |
| **DDL Blueprint File** | `sql/database_schema.sql` |

---

## 1. Why MySQL Was Selected for SROB-DSS

Per project guidelines (*"Use MySQL unless there is a strong reason to use PostgreSQL"*), **MySQL 8.0+** is selected as our relational database engine for four practical reasons:
1. **Enterprise & ERP Alignment (iBOS Limited Context):** MySQL is one of the most widely deployed relational databases for web-based ERP, e-commerce, and retail operational platforms.
2. **Full Modern Analytical SQL Support:** MySQL 8.0+ natively supports Common Table Expressions (`WITH` CTEs), Window Functions (`LAG()`, `LEAD()`, `RANK()`, `DENSE_RANK()`, `NTILE()`, `SUM() OVER()`), and strict `InnoDB` Foreign Key constraints required for Phases 13–14.
3. **Native Power BI & Excel Connectivity:** Microsoft Power BI Desktop and Excel Power Query connect seamlessly to MySQL schemas.
4. **High Read/Insert Performance at 1M+ Row Scale:** With proper composite indexing on `Sales` (`date_key`, `customer_id`, `stock_code`, `country_id`, `invoice_status`), 1.03M-row aggregations execute in under 1–2 seconds.

---

## 2. Entity-Relationship Diagram (ERD)

### 2.1 Mermaid Entity-Relationship Diagram

```mermaid
erDiagram
    COUNTRIES ||--o{ CUSTOMERS : "resides_in (primary_country_id)"
    COUNTRIES ||--o{ INVOICES : "billed_in (country_id)"
    COUNTRIES ||--o{ SALES : "sold_in (country_id)"
    CUSTOMERS ||--o{ INVOICES : "places (customer_id)"
    CUSTOMERS ||--o{ SALES : "purchases (customer_id)"
    DATE ||--o{ INVOICES : "dated_on (invoice_date_key)"
    DATE ||--o{ SALES : "transacted_on (date_key)"
    INVOICES ||--|{ SALES : "contains_lines (invoice_no)"
    PRODUCTS ||--o{ SALES : "item_sold (stock_code)"

    COUNTRIES {
        int country_id PK "1..43 Surrogate Key"
        varchar country_name UK "United Kingdom, EIRE, Germany..."
        tinyint is_domestic_uk "1=UK, 0=International Export"
        varchar region_group "UK Domestic, Europe, APAC, etc."
    }

    CUSTOMERS {
        int customer_id PK "0=Guest, 12346..18287=Registered"
        int primary_country_id FK "References Countries(country_id)"
        varchar customer_type "Registered vs Guest vs N/A"
        varchar customer_loyalty_type "Repeat, One-Time, Guest, Return-Only"
        date first_purchase_date "Earliest completed order date"
        date last_purchase_date "Latest completed order date"
        int total_completed_orders "Distinct completed invoices"
        decimal total_net_revenue "Lifetime Net Merch Revenue (GBP)"
    }

    PRODUCTS {
        varchar stock_code PK "Canonical uppercase SKU (5,131 rows)"
        varchar canonical_description "Single master product name (BR-07)"
        varchar stock_code_category "Product, Postage, Marketplace_Fee..."
        tinyint is_merchandise "1=Physical Product, 0=Fee/Adj (BR-06)"
        decimal min_unit_price "Minimum observed positive price"
        decimal max_unit_price "Maximum observed positive price"
    }

    DATE {
        date date_key PK "YYYY-MM-DD (2009-12-01..2011-12-09)"
        int year "2009, 2010, 2011"
        int quarter "1..4"
        char quarter_label "Q1..Q4"
        char year_quarter "2010-Q1..2011-Q4"
        int month "1..12"
        varchar month_name "Jan..Dec"
        char year_month "2009-12..2011-12"
        int week_of_year "ISO Week 1..52"
        int day_of_month "1..31"
        int day_of_week "1=Monday..7=Sunday"
        varchar day_name "Monday..Sunday"
        tinyint is_weekend "1=Sat/Sun, 0=Weekday"
    }

    INVOICES {
        varchar invoice_no PK "489434, C489449, A506401 (53,628 rows)"
        int customer_id FK "References Customers(customer_id)"
        int country_id FK "References Countries(country_id)"
        date invoice_date_key FK "References Date(date_key)"
        datetime invoice_datetime "Full timestamp YYYY-MM-DD HH:MM:SS"
        tinyint invoice_hour "6..21"
        varchar time_of_day_slot "Morning, Afternoon, Evening"
        varchar invoice_status "Completed, Cancelled, Inventory_Adj..."
        int total_line_items "Number of SKU lines on invoice"
        int invoice_total_quantity "Sum of quantities on invoice"
        decimal invoice_total_revenue "Net value of invoice (GBP)"
    }

    SALES {
        bigint sale_id PK "Auto-increment surrogate line ID"
        varchar invoice_no FK "References Invoices(invoice_no)"
        varchar stock_code FK "References Products(stock_code)"
        int customer_id FK "References Customers(customer_id)"
        int country_id FK "References Countries(country_id)"
        date date_key FK "References Date(date_key)"
        int quantity "Signed integer quantity"
        decimal unit_price "Unit price in GBP"
        decimal revenue "Quantity * UnitPrice (Signed Net)"
        decimal gross_revenue "Positive revenue if Completed else 0"
        decimal cancelled_revenue "Absolute revenue if Cancelled else 0"
        varchar invoice_status "Completed, Cancelled, Inventory_Adj..."
        varchar transaction_type "Normal_Sale, Guest_Sale, Customer_Return..."
        varchar analytics_scope "Sales, Returns, Operations, Finance"
        tinyint is_merchandise "1=Merchandise, 0=Fee/Adjustment"
    }
```

### 2.2 ASCII Relational Schema Architecture

```text
       ┌─────────────────────┐                ┌─────────────────────┐
       │      COUNTRIES      │                │        DATE         │
       │      (43 rows)      │                │     (739 rows)      │
       ├─────────────────────┤                ├─────────────────────┤
       │ PK country_id       │───┐        ┌───│ PK date_key         │
       │ UK country_name     │   │        │   │    year, quarter    │
       │    is_domestic_uk   │   │        │   │    month, year_month│
       │    region_group     │   │        │   │    day_of_week      │
       └──────────┬──────────┘   │        │   └──────────┬──────────┘
                  │ 1            │ 1      │ 1            │ 1
                  │              │        │              │
                  ▼ N            │        │              │
       ┌─────────────────────┐   │        │              │
       │      CUSTOMERS      │   │        │              │
       │    (5,943 rows)     │   │        │              │
       ├─────────────────────┤   │        │              │
       │ PK customer_id      │───┼───┐    │              │
       │ FK primary_country  │   │   │    │              │
       │    customer_type    │   │   │    │              │
       │    loyalty_type     │   │   │    │              │
       └──────────┬──────────┘   │   │    │              │
                  │ 1            │   │    │              │
                  │              ▼ N │    ▼ N            │
                  │       ┌──────────────────────┐       │
                  └──────►│       INVOICES       │       │
                     N    │    (53,628 rows)     │       │
                          ├──────────────────────┤       │
                          │ PK invoice_no        │       │
                          │ FK customer_id       │       │
                          │ FK country_id        │       │
                          │ FK invoice_date_key  │       │
                          │    invoice_datetime  │       │
                          │    invoice_status    │       │
                          └──────────┬───────────┘       │
                                     │ 1                 │
                                     │                   │
       ┌─────────────────────┐       │                   │
       │      PRODUCTS       │       │                   │
       │    (5,131 rows)     │       │                   │
       ├─────────────────────┤       ▼ N                 ▼ N
       │ PK stock_code       │    ┌──────────────────────────────┐
       │    canonical_desc   │    │            SALES             │
       │    stock_category   │ 1  │   (Fact Table: 1.03M rows)   │
       │    is_merchandise   ├───►├──────────────────────────────┤
       │    min/max_price    │  N │ PK sale_id                   │
       └─────────────────────┘    │ FK invoice_no                │
                                  │ FK stock_code                │
                                  │ FK customer_id  ◄────────────┼── (Direct Star Join)
                                  │ FK country_id   ◄────────────┼── (Direct Star Join)
                                  │ FK date_key     ◄────────────┘   (Direct Star Join)
                                  │    quantity, unit_price      │
                                  │    revenue, gross_revenue    │
                                  │    cancelled_revenue         │
                                  │    invoice_status            │
                                  │    transaction_type          │
                                  │    analytics_scope           │
                                  └──────────────────────────────┘
```

---

## 3. Detailed Table Specifications (Primary Keys, Foreign Keys & Relationships)

### 3.1 Table 1: `Countries` (Geographic Dimension Table)
- **Purpose:** Stores unique country master records (`43` distinct countries) and groups them into macro regions (`UK Domestic` vs. `Europe`, `Asia-Pacific`, `Americas`, `Middle East & Africa`, `Unspecified`).
- **Primary Key (`PK`):** `country_id` (`INT`, `1..43`)
- **Natural Unique Key (`UK`):** `country_name` (`VARCHAR(100)`)
- **Relationships:**  
  - `1:N` with `Customers` (one country has many customers)  
  - `1:N` with `Invoices` (one country has many invoices)  
  - `1:N` with `Sales` (one country has many sales lines)

### 3.2 Table 2: `Customers` (Customer Master Dimension Table)
- **Purpose:** Stores one row per unique registered customer (`5,942` customers) plus **one explicit Surrogate Guest Customer record (`customer_id = 0`, `'Guest'`)** and **one Internal Adjustment surrogate (`customer_id = -1`, `'N/A'`)** so that 100% of invoices and sales lines satisfy strict Foreign Key referential integrity without `NULL` foreign keys!
- **Primary Key (`PK`):** `customer_id` (`INT` — `0` for Guest, `-1` for N/A Internal Adjustments, `12346..18287` for Registered Customers).
- **Foreign Key (`FK`):** `primary_country_id` → references `Countries(country_id)`.
- **Relationships:**  
  - `N:1` with `Countries`  
  - `1:N` with `Invoices`  
  - `1:N` with `Sales`

### 3.3 Table 3: `Products` (Canonical Product Master Dimension Table)
- **Purpose:** Stores the `5,131` case-normalized unique `StockCode`s from `canonical_products_master.csv`, ensuring every SKU has **one canonical master description** (`BR-07`) and an explicit `is_merchandise` flag (`BR-06`).
- **Primary Key (`PK`):** `stock_code` (`VARCHAR(30)`, uppercase normalized).
- **Relationships:**  
  - `1:N` with `Sales` (one product SKU appears on many transaction line items).

### 3.4 Table 4: `Date` (Calendar Dimension Table)
- **Purpose:** Stores one row per calendar day across the operating window (`2009-12-01` to `2011-12-09`, `739` calendar dates) with pre-computed time-intelligence attributes (`year`, `quarter`, `year_quarter`, `month`, `month_name`, `year_month`, `week_of_year`, `day_of_week`, `day_name`, `is_weekend`).
- **Primary Key (`PK`):** `date_key` (`DATE`, `'YYYY-MM-DD'`).
- **Relationships:**  
  - `1:N` with `Invoices` (`invoice_date_key`)  
  - `1:N` with `Sales` (`date_key`)

### 3.5 Table 5: `Invoices` (Order Header Table)
- **Purpose:** Normalizes order-level attributes (`53,628` unique invoices) so that header information (`invoice_datetime`, `customer_id`, `country_id`, `invoice_status`, `invoice_total_revenue`) is stored once per order rather than repeated on every line item. Also enables ultra-fast **Average Order Value (AOV)** and **Order Count** queries.
- **Primary Key (`PK`):** `invoice_no` (`VARCHAR(20)`).
- **Foreign Keys (`FK`):**
  - `customer_id` → references `Customers(customer_id)`
  - `country_id` → references `Countries(country_id)`
  - `invoice_date_key` → references `Date(date_key)`
- **Relationships:**  
  - `1:N` with `Sales` (one invoice header contains 1 or more product line items; average basket size is ~20 items per invoice).

### 3.6 Table 6: `Sales` (Central Line-Item Fact Table)
- **Purpose:** The central **Fact Table** recording every atomic deduplicated transaction line item (`1,021,254` commercial merchandise rows + `11,782` Finance/Operations audit rows = `1,033,036` total deduplicated rows differentiated by `analytics_scope` and `is_merchandise`).
- **Primary Key (`PK`):** `sale_id` (`BIGINT AUTO_INCREMENT`).
- **Foreign Keys (`FK`):**
  - `invoice_no` → references `Invoices(invoice_no)`
  - `stock_code` → references `Products(stock_code)`
  - `customer_id` → references `Customers(customer_id)`
  - `country_id` → references `Countries(country_id)`
  - `date_key` → references `Date(date_key)`

---

## 4. Database Normalization Analysis (1NF → 2NF → 3NF)

In our raw Excel file (`online_retail_II.xlsx`), all 8 columns lived in one flat unnormalized table, causing **data redundancy** and **update anomalies**:
- Product `85123A` appeared thousands of times with conflicting descriptions (`"WHITE HANGING HEART T-LIGHT HOLDER"` vs `"CREAM HANGING HEART T-LIGHT HOLDER"`).
- Country name `"United Kingdom"` was repeated as a string `981,330` times.
- Invoice header timestamps and customer IDs were repeated across 20–100 rows per invoice.

Our relational design resolves these anomalies through **Third Normal Form (3NF)**:

1. **First Normal Form (1NF — Atomic Values & Unique Rows):**  
   - Removed all `34,335` exact duplicate rows (`BR-01`).  
   - Every column holds a single atomic value (no comma-separated lists), and every table has an enforced Primary Key (`sale_id`, `invoice_no`, `stock_code`, `customer_id`, `country_id`, `date_key`).
2. **Second Normal Form (2NF — Elimination of Partial Dependencies):**  
   - In a line-item table keyed by `(invoice_no, stock_code)`, attributes like `Description` depend *only* on `stock_code`, while `InvoiceDate` and `Customer ID` depend *only* on `invoice_no`.  
   - We moved product attributes (`canonical_description`, `stock_code_category`, `is_merchandise`) into the **`Products`** table (keyed solely by `stock_code`), and moved order header attributes (`invoice_datetime`, `invoice_hour`) into the **`Invoices`** table (keyed solely by `invoice_no`).
3. **Third Normal Form (3NF — Elimination of Transitive Dependencies):**  
   - Calendar attributes (`year_quarter`, `month_name`, `day_name`, `is_weekend`) depend transitively on `date_key`, so they are stored once per day in the **`Date`** table (`739` rows instead of `1.03M` rows).  
   - Geographic attributes (`country_name`, `is_domestic_uk`, `region_group`) depend on `country_id`, so they are stored once per country in the **`Countries`** table (`43` rows).  
   - Customer summary attributes (`customer_type`, `customer_loyalty_type`) depend on `customer_id`, so they live in the **`Customers`** table (`5,943` rows).

---

## 5. Fact Table vs. Dimension Tables (Hybrid 3NF + Star Schema Design)

In Business Intelligence and Data Warehousing, tables are divided into two functional roles:

| Table Role | Tables in SROB-DSS | Characteristics | Purpose in Analytics |
| :--- | :--- | :--- | :--- |
| **Fact Table** | **`Sales`** *(and order-level header aggregations in `Invoices`)* | • Contains **quantitative numeric measurements (Facts)** that can be summed or averaged (`quantity`, `unit_price`, `revenue`, `gross_revenue`, `cancelled_revenue`).<br>• Contains **Foreign Keys** pointing to Dimension tables.<br>• Very tall (`1,033,036` rows) and narrow. | Answers **"HOW MUCH?"** and **"HOW MANY?"** (e.g., `SUM(revenue)`, `SUM(quantity)`, `COUNT(DISTINCT invoice_no)`). |
| **Dimension Tables** | **`Customers`**<br>**`Products`**<br>**`Countries`**<br>**`Date`**<br>**`Invoices`** | • Contains **descriptive textual and categorical attributes** (`canonical_description`, `country_name`, `customer_loyalty_type`, `year_quarter`, `day_name`).<br>• Comparatively small row counts (`43` to `53,628` rows). | Answers **"WHO, WHAT, WHERE, and WHEN?"** Used in SQL `GROUP BY` and `WHERE` clauses and Power BI slicers. |

> **Architectural Bonus (Hybrid 3NF + Star Schema):**  
> By keeping `Invoices` linked between `Customers` and `Sales` (pure 3NF relational hierarchy) **while also storing indexed Foreign Keys (`customer_id`, `country_id`, `date_key`, `stock_code`) directly on `Sales`**, our database supports both normalized order-header SQL queries *and* direct 1-hop Star Schema joins (`Sales` → `DimCustomer`, `DimProduct`, `DimCountry`, `DimDate`) for Power BI!
