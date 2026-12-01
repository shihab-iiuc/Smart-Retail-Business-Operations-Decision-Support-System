"""
generate_powerbi_model_png.py — High-Resolution Power BI Star Schema Data Model Diagram PNG Generator
Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)
Phase 20: Power BI Data Model (Star Schema)

Uses Windows .NET System.Drawing (via PowerShell bridge) to render a crisp 2400x1500
Power BI Model View diagram showing:
  - Central Fact Table: FactSales (1,033,036 rows x 17 cols)
  - 4 Surrounding Dimension Tables:
      1. DimDate     (739 rows x 19 cols)
      2. DimCustomer (5,944 rows x 31 cols)
      3. DimProduct  (5,131 rows x 28 cols)
      4. DimCountry  (43 rows x 26 cols)
  - Dedicated DAX Measure Group Table: _Measures (24 DAX Measures in 5 Display Folders)
  - 1:* Cardinalities, Single-Direction Filter Arrows (1 --> *), PK/FK Badges, and
    VertiPaq Engine Design Rules.

Outputs:
  - documentation/PowerBI_Star_Schema_Model.png
  - screenshots/PowerBI_Star_Schema_Model.png
"""

import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DOC_PBI_MODEL_PNG = BASE_DIR / "documentation" / "PowerBI_Star_Schema_Model.png"
SCREENSHOT_PBI_MODEL_PNG = BASE_DIR / "screenshots" / "PowerBI_Star_Schema_Model.png"

POWERSHELL_DRAW_SCRIPT = r"""
Add-Type -AssemblyName System.Drawing

$width = 2400
$height = 1520
$bmp = New-Object System.Drawing.Bitmap($width, $height)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::ClearTypeGridFit

# Background (Power BI Model Canvas Light Slate)
$bgBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(241, 245, 249))
$g.FillRectangle($bgBrush, 0, 0, $width, $height)

# Top Banner
$bannerBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(15, 23, 42))
$g.FillRectangle($bannerBrush, 0, 0, $width, 115)

$titleFont = New-Object System.Drawing.Font("Segoe UI", 23, [System.Drawing.FontStyle]::Bold)
$subFont = New-Object System.Drawing.Font("Segoe UI", 12.5, [System.Drawing.FontStyle]::Regular)
$whiteBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::White)
$mutedBannerBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(148, 163, 184))

$g.DrawString("PHASE 20: POWER BI STAR SCHEMA DATA MODEL (MODEL VIEW ARCHITECTURE)", $titleFont, $whiteBrush, 40, 20)
$g.DrawString("1 Central Fact Table (FactSales: 1,033,036 rows) | 4 Enriched Dimensions (DimDate, DimCustomer, DimProduct, DimCountry) | 1:* Single-Direction Filter Propagation | 0 Orphan FKs", $subFont, $mutedBannerBrush, 42, 68)

# Fonts & Brushes
$tblHeaderFont = New-Object System.Drawing.Font("Segoe UI", 13.5, [System.Drawing.FontStyle]::Bold)
$tblSubFont = New-Object System.Drawing.Font("Segoe UI", 9.5, [System.Drawing.FontStyle]::Italic)
$colKeyFont = New-Object System.Drawing.Font("Consolas", 9.5, [System.Drawing.FontStyle]::Bold)
$colNameFont = New-Object System.Drawing.Font("Consolas", 10, [System.Drawing.FontStyle]::Bold)
$colTypeFont = New-Object System.Drawing.Font("Consolas", 9, [System.Drawing.FontStyle]::Regular)
$relFont = New-Object System.Drawing.Font("Segoe UI", 10, [System.Drawing.FontStyle]::Bold)

$cardBg = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::White)
$shadowBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(22, 15, 23, 42))
$borderPen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(203, 213, 225), 2)
$rowLinePen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(241, 245, 249), 1)

$dimHeaderBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(30, 64, 175))     # Royal Blue for Dimensions
$factHeaderBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(180, 83, 9))     # Amber Gold for FactSales
$measHeaderBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(15, 118, 110))   # Teal for _Measures Table

$pkBadgeBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(254, 243, 199))
$pkTextBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(180, 83, 9))
$fkBadgeBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(219, 234, 254))
$fkTextBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(29, 78, 216))
$daxBadgeBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(204, 251, 241))
$daxTextBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(15, 118, 110))
$colBadgeBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(241, 245, 249))
$colTextBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(71, 85, 105))

$textDarkBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(15, 23, 42))
$textMutedBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(100, 116, 139))

function Draw-ModelCard {
    param(
        [int]$x, [int]$y, [int]$w,
        [string]$title, [string]$subtitle,
        [System.Drawing.SolidBrush]$headerBrush,
        [array]$columns
    )
    $headerH = 58
    $rowH = 27
    $h = $headerH + ($columns.Count * $rowH) + 10

    $g.FillRectangle($shadowBrush, $x + 6, $y + 6, $w, $h)
    $g.FillRectangle($cardBg, $x, $y, $w, $h)
    $g.FillRectangle($headerBrush, $x, $y, $w, $headerH)
    $g.DrawString($title, $tblHeaderFont, $whiteBrush, $x + 14, $y + 7)
    $g.DrawString($subtitle, $tblSubFont, $whiteBrush, $x + 14, $y + 33)

    $currY = $y + $headerH + 5
    foreach ($col in $columns) {
        $badge = $col[0]
        $cName = $col[1]
        $cType = $col[2]

        if ($badge -eq "PK") {
            $g.FillRectangle($pkBadgeBrush, $x + 10, $currY + 2, 38, 20)
            $g.DrawString("PK", $colKeyFont, $pkTextBrush, $x + 17, $currY + 4)
        } elseif ($badge -eq "FK") {
            $g.FillRectangle($fkBadgeBrush, $x + 10, $currY + 2, 38, 20)
            $g.DrawString("FK", $colKeyFont, $fkTextBrush, $x + 17, $currY + 4)
        } elseif ($badge -eq "FX") {
            $g.FillRectangle($daxBadgeBrush, $x + 10, $currY + 2, 38, 20)
            $g.DrawString("fx", $colKeyFont, $daxTextBrush, $x + 17, $currY + 4)
        } else {
            $g.FillRectangle($colBadgeBrush, $x + 10, $currY + 2, 38, 20)
            $g.DrawString($badge, $colKeyFont, $colTextBrush, $x + 14, $currY + 4)
        }

        $g.DrawString($cName, $colNameFont, $textDarkBrush, $x + 56, $currY + 4)
        $g.DrawString($cType, $colTypeFont, $textMutedBrush, $x + $w - 205, $currY + 5)
        $g.DrawLine($rowLinePen, $x + 8, $currY + $rowH - 1, $x + $w - 8, $currY + $rowH - 1)
        $currY += $rowH
    }

    $g.DrawRectangle($borderPen, $x, $y, $w, $h)
    return @{ X=$x; Y=$y; W=$w; H=$h }
}

# 1. Draw Left Dimensions: DimDate (Top-Left) & DimCustomer (Bottom-Left)
$dimDateCols = @(
    @("PK", "DateKey", "DATE (YYYY-MM-DD)"),
    @("AT", "DateKeyInt", "INT (YYYYMMDD)"),
    @("AT", "Year", "INT (2009..2011)"),
    @("AT", "Quarter / QuarterLabel", "INT / VARCHAR ('Q1'..'Q4')"),
    @("AT", "YearQuarter", "VARCHAR ('2011-Q4')"),
    @("AT", "MonthNumber / MonthShort", "INT / VARCHAR ('Jan'..'Dec')"),
    @("AT", "YearMonth / YearMonthSort", "VARCHAR / INT (201112)"),
    @("AT", "WeekOfYear", "INT (1..52)"),
    @("AT", "DayOfWeekNumber / DayName", "INT (1..7) / VARCHAR"),
    @("AT", "IsWeekend / IsHolidayQ4", "BIT (0/1)")
)
$cDate = Draw-ModelCard -x 45 -y 145 -w 590 -title "DimDate (Official Calendar Dimension)" -subtitle "739 Continuous Calendar Days (2009-12-01 to 2011-12-09) | 19 Columns" -headerBrush $dimHeaderBrush -columns $dimDateCols

$dimCustCols = @(
    @("PK", "CustomerID", "INT (1..18287, 0=Guest, -1=Ops)"),
    @("AT", "CustomerType", "VARCHAR (Registered/Guest/N/A)"),
    @("AT", "CustomerLoyaltyType", "VARCHAR (Repeat/One-Time/Guest)"),
    @("AT", "PrimaryCountryID", "INT (No Active Join - Attribute)"),
    @("AT", "FirstOrderDate / LastOrderDate", "DATE (Lifecycle Span)"),
    @("AT", "Recency_Days", "INT (Days vs 2011-12-10)"),
    @("AT", "Frequency_Orders", "INT (Completed Orders)"),
    @("AT", "Monetary_Net_GBP", "DECIMAL(14,2) (Net Spend £)"),
    @("AT", "Customer_Gross_AOV_GBP", "DECIMAL(12,2) (Gross AOV £)"),
    @("AT", "R_Score / F_Score / M_Score", "TINYINT (NTILE(5) 1..5)"),
    @("AT", "RFM_Cell_Code / Total_Score", "CHAR(3) / TINYINT (3..15)"),
    @("AT", "RFM_Segment", "VARCHAR (6 Core RFM Tiers)"),
    @("AT", "Prescribed_Business_Action", "VARCHAR (CRM Playbook)")
)
$cCust = Draw-ModelCard -x 45 -y 575 -w 590 -title "DimCustomer (Customer & RFM Dimension)" -subtitle "5,944 Rows (5,875 Layer 3 Reg + 67 Finance + Guest 0 + Ops -1) | 31 Columns" -headerBrush $dimHeaderBrush -columns $dimCustCols

# 2. Draw Center Tables: _Measures (Top-Center) & FactSales (Center)
$measCols = @(
    @("FX", "[Total Net Revenue]", "SUM(FactSales[NetRevenue]) (£18.93M)"),
    @("FX", "[Gross Merchandise Revenue]", "SUM(FactSales[GrossRevenue]) (£19.64M)"),
    @("FX", "[Cancelled Revenue]", "SUM(FactSales[CancelledRevenue]) (£716.4k)"),
    @("FX", "[Completed Orders]", "DISTINCTCOUNT(InvoiceNo) (39,516)"),
    @("FX", "[Gross AOV] / [Net AOV]", "DIVIDE([Gross Rev],[Orders]) (£497.11)"),
    @("FX", "[Revenue Growth % (MoM/YoY)]", "DATEADD Time Intelligence (%)"),
    @("FX", "[Active Registered Customers]", "DISTINCTCOUNT(CustomerID>0) (5,852)"),
    @("FX", "[Repeat Customer %]", "DIVIDE(4234, 5852) (72.35%)"),
    @("FX", "[Cancellation Loss Rate %]", "DIVIDE([Cancelled],[Gross]) (3.65%)")
)
$cMeas = Draw-ModelCard -x 875 -y 145 -w 650 -title "_Measures (Dedicated DAX Measure Group Table)" -subtitle "24 Explicit DAX Measures in 5 Display Folders | 0 Calculated Fact Columns" -headerBrush $measHeaderBrush -columns $measCols

$factCols = @(
    @("PK", "SaleID", "BIGINT (Surrogate Line Key 1..1033036)"),
    @("FK", "DateKey", "DATE -> DimDate[DateKey] (1:*)"),
    @("FK", "CustomerID", "INT  -> DimCustomer[CustomerID] (1:*)"),
    @("FK", "StockCode", "VARCHAR -> DimProduct[StockCode] (1:*)"),
    @("FK", "CountryID", "INT  -> DimCountry[CountryID] (1:*)"),
    @("DD", "InvoiceNo", "VARCHAR(20) (Degenerate Order Header)"),
    @("DD", "InvoiceHour / TimeOfDaySlot", "TINYINT (6..21) / VARCHAR"),
    @("DD", "InvoiceStatus", "VARCHAR (Completed/Cancelled/Adj)"),
    @("DD", "TransactionType", "VARCHAR (8 Granular Classifications)"),
    @("DD", "AnalyticsScope", "VARCHAR (Sales/Returns/Ops/Finance)"),
    @("DD", "IsMerchandise", "BIT (1=Merchandise, 0=Fee/Postage)"),
    @("M#", "Quantity", "INT (Signed Units: +11.19M / -467.7k)"),
    @("M#", "UnitPrice", "DECIMAL(10,2) (Unit Price £)"),
    @("M#", "GrossRevenue", "DECIMAL(12,2) (Completed Sales £)"),
    @("M#", "CancelledRevenue", "DECIMAL(12,2) (Positive Return Loss £)"),
    @("M#", "NetRevenue", "DECIMAL(12,2) (Signed Realized Net £)")
)
$cFact = Draw-ModelCard -x 875 -y 525 -w 650 -title "FactSales (Central Transaction Line Fact Table)" -subtitle "1,033,036 Rows (1,021,254 Layer 3 Commercial + 11,782 Layer 2 Audit) | 17 Columns" -headerBrush $factHeaderBrush -columns $factCols

# 3. Draw Right Dimensions: DimProduct (Top-Right) & DimCountry (Bottom-Right)
$dimProdCols = @(
    @("PK", "StockCode", "VARCHAR(20) (5,131 Canonical Codes)"),
    @("AT", "CanonicalDescription", "VARCHAR(255) (Standardized Master Name)"),
    @("AT", "StockCodeCategory", "VARCHAR (Product/Postage/Fee/Bad_Debt)"),
    @("AT", "IsMerchandise", "BIT (1=Physical SKU, 0=Non-Merch)"),
    @("AT", "ASP_GBP / Price_Tier", "DECIMAL(10,2) / VARCHAR (4 Price Tiers)"),
    @("AT", "Gross_Units_Sold / Net_Units", "INT (SKU Lifetime Unit Volume)"),
    @("AT", "Net_Revenue_GBP / Rev_Rank", "DECIMAL(14,2) / INT (1..4738)"),
    @("AT", "Cancellation_Loss_Rate_Pct", "DECIMAL(6,2) (SKU Return Loss %)"),
    @("AT", "YoY_2010_to_2011_Rev_Growth", "DECIMAL(8,2) / Lifecycle_Stage"),
    @("AT", "Product_Quadrant", "VARCHAR (4-Quadrant Matrix NTILE(2))"),
    @("AT", "ABC_Pareto_Class", "VARCHAR (Class A 80% / B 15% / C 5%)"),
    @("AT", "Prescribed_Management_Action", "VARCHAR (Merchandising Playbook)")
)
$cProd = Draw-ModelCard -x 1765 -y 145 -w 590 -title "DimProduct (Canonical Product & Matrix Dimension)" -subtitle "5,131 Rows (4,738 Commercial + 368 Ops + 25 Non-Merch) | 28 Columns" -headerBrush $dimHeaderBrush -columns $dimProdCols

$dimCountryCols = @(
    @("PK", "CountryID", "INT (1..43 Surrogate Key)"),
    @("AT", "CountryName", "VARCHAR(60) (ISO Country Name)"),
    @("AT", "MacroRegion", "VARCHAR (UK/Europe/APAC/MEA/Americas)"),
    @("AT", "IsDomesticUK", "BIT (1=UK Domestic, 0=Export)"),
    @("AT", "Global_Net_Rev_Rank", "INT (1=UK .. 43=Nigeria)"),
    @("AT", "Gross_AOV_GBP", "DECIMAL(12,2) (Country Gross AOV £)"),
    @("AT", "YoY_2010_to_2011_Rev_Growth", "DECIMAL(8,2) (Country YoY %)"),
    @("AT", "Top_Customer_Share_Pct", "DECIMAL(6,2) (Single-Buyer Risk %)"),
    @("AT", "Excel_Market_Classification", "VARCHAR (4-Tier Excel Formula Match)"),
    @("AT", "Granular_Market_Tier", "VARCHAR (5-Tier Empirical Market Class)"),
    @("AT", "Prescribed_Market_Strategy", "VARCHAR (Anti-Speculation Playbook)")
)
$cCountry = Draw-ModelCard -x 1765 -y 605 -w 590 -title "DimCountry (Geographic Market Tier Dimension)" -subtitle "43 Countries (1 Domestic UK Anchor + 42 Export Markets) | 26 Columns" -headerBrush $dimHeaderBrush -columns $dimCountryCols

# ==============================================================================
# 4. DRAW STAR SCHEMA RELATIONSHIP CONNECTORS (1 --> * Single-Direction)
# ==============================================================================
$relPen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(30, 64, 175), 3)
$badgeBg = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(219, 234, 254))
$badgeBorder = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(37, 99, 235), 1.5)

function Draw-StarJoin {
    param(
        [int]$x1, [int]$y1,
        [int]$x2, [int]$y2,
        [int]$midX,
        [string]$label
    )
    $g.DrawLine($relPen, $x1, $y1, $midX, $y1)
    $g.DrawLine($relPen, $midX, $y1, $midX, $y2)
    $g.DrawLine($relPen, $midX, $y2, $x2, $y2)

    $midY = [int](($y1 + $y2) / 2)
    $bw = 188; $bh = 28
    $bx = $midX - [int]($bw / 2)
    $by = $midY - [int]($bh / 2)
    $g.FillRectangle($badgeBg, $bx, $by, $bw, $bh)
    $g.DrawRectangle($badgeBorder, $bx, $by, $bw, $bh)
    $g.DrawString($label, $relFont, $fkTextBrush, $bx + 10, $by + 4)
}

# DimDate (Right=635, Y=220) -> FactSales (Left=875, Y=620)
Draw-StarJoin -x1 635 -y1 230 -x2 875 -y2 620 -midX 755 -label "1 ──▶ * (DateKey)"

# DimCustomer (Right=635, Y=660) -> FactSales (Left=875, Y=650)
Draw-StarJoin -x1 635 -y1 760 -x2 875 -y2 648 -midX 755 -label "1 ──▶ * (CustomerID)"

# DimProduct (Left=1765, Y=230) -> FactSales (Right=1525, Y=675)
Draw-StarJoin -x1 1765 -y1 230 -x2 1525 -y2 675 -midX 1645 -label "* ◀── 1 (StockCode)"

# DimCountry (Left=1765, Y=760) -> FactSales (Right=1525, Y=702)
Draw-StarJoin -x1 1765 -y1 760 -x2 1525 -y2 702 -midX 1645 -label "* ◀── 1 (CountryID)"

# ==============================================================================
# 5. BOTTOM ARCHITECTURE GOVERNANCE FOOTER BANNER (X=45, Y=1075, W=2310, H=405)
# ==============================================================================
$fX = 45; $fY = 1075; $fW = 2310; $fH = 405
$g.FillRectangle($shadowBrush, $fX + 5, $fY + 5, $fW, $fH)
$g.FillRectangle($cardBg, $fX, $fY, $fW, $fH)
$g.DrawRectangle($borderPen, $fX, $fY, $fW, $fH)

$g.FillRectangle($bannerBrush, $fX, $fY, $fW, 52)
$g.DrawString("POWER BI STAR SCHEMA ARCHITECTURE & VERTIPAQ ENGINE DESIGN PRINCIPLES", $tblHeaderFont, $whiteBrush, $fX + 20, $fY + 13)

$rules = @(
    @("1. True Star Schema vs. Flat Table", "Splitting 1.03M rows into FactSales + 4 Dimensions eliminates repeating strings (Product Name, Country, RFM Segment) from the 1M-row fact table, shrinking VertiPaq RAM footprint by >65%."),
    @("2. 1:* Cardinality & Single-Direction Filters", "All 4 relationships are strict One-to-Many (1:*) with Single-Direction cross-filtering (Dim ──▶ FactSales). Bi-directional (<->) filtering is forbidden to avoid ambiguous filter paths."),
    @("3. Why DimCustomer -> DimCountry Is Omitted", "In 3NF SQL (Phase 12), Customers had primary_country_id -> Countries. In Power BI Star Schema, FactSales links directly to DimCountry[CountryID] so multi-country buyers never create circular joins."),
    @("4. Surrogate Keys Prevent Blank Slicer Rows", "Every FactSales row maps to a valid Dimension PK (CustomerID = 0 for Guests, -1 for Internal Adjustments). Result: 0 orphan FKs and NEVER an ugly '(Blank)' row in Power BI slicers!"),
    @("5. Explicit DAX Measures vs. Calc Columns", "Aggregations & ratios (AOV, YoY Growth %, Repeat Customer %, Cancel Rate %) are authored as explicit DAX Measures in _Measures so they recalculate dynamically under any slicer context."),
    @("6. Official Date Table & Sort-By-Column", "DimDate is marked as the Official Date Table on DimDate[Date] (continuous 739 days) with integer sort columns (YearMonthSort, DayOfWeekNumber) so charts sort chronologically, never alphabetically.")
)

$rColW = 740
$rRowH = 148
$tblHeaderBg = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(241, 245, 249))
$lblBold = New-Object System.Drawing.Font("Segoe UI", 10.5, [System.Drawing.FontStyle]::Bold)
$lblReg = New-Object System.Drawing.Font("Segoe UI", 9.8, [System.Drawing.FontStyle]::Regular)

for ($i = 0; $i -lt $rules.Count; $i++) {
    $cIdx = $i % 3
    $rIdx = [Math]::Floor($i / 3)
    $bx = $fX + 22 + ($cIdx * ($rColW + 22))
    $by = $fY + 70 + ($rIdx * ($rRowH + 16))

    $g.FillRectangle($tblHeaderBg, $bx, $by, $rColW, $rRowH)
    $g.FillRectangle($dimHeaderBrush, $bx, $by, 7, $rRowH)
    $g.DrawRectangle($borderPen, $bx, $by, $rColW, $rRowH)

    $g.DrawString($rules[$i][0], $lblBold, $textDarkBrush, $bx + 18, $by + 12)
    $rectDesc = New-Object System.Drawing.RectangleF(($bx + 18), ($by + 42), ($rColW - 30), 96)
    $g.DrawString($rules[$i][1], $lblReg, $textDarkBrush, $rectDesc)
}

$bmp.Save("__OUT_DOC__", [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Save("__OUT_SHOT__", [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose()
$bmp.Dispose()
Write-Output "Successfully rendered Power BI Star Schema Data Model PNGs."
"""


def generate_pbi_model_png() -> None:
    DOC_PBI_MODEL_PNG.parent.mkdir(parents=True, exist_ok=True)
    SCREENSHOT_PBI_MODEL_PNG.parent.mkdir(parents=True, exist_ok=True)

    script = POWERSHELL_DRAW_SCRIPT.replace("__OUT_DOC__", str(DOC_PBI_MODEL_PNG)).replace(
        "__OUT_SHOT__", str(SCREENSHOT_PBI_MODEL_PNG)
    )
    res = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
        capture_output=True,
        text=True,
        check=True,
    )
    print(res.stdout.strip())
    print(f"[PNG] Saved -> {DOC_PBI_MODEL_PNG} ({DOC_PBI_MODEL_PNG.stat().st_size:,} bytes)")
    print(f"[PNG] Saved -> {SCREENSHOT_PBI_MODEL_PNG} ({SCREENSHOT_PBI_MODEL_PNG.stat().st_size:,} bytes)")


if __name__ == "__main__":
    generate_pbi_model_png()
