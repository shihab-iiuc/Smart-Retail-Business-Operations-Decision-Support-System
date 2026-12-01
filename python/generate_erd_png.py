"""
generate_erd_png.py — High-Resolution Entity-Relationship Diagram (ERD) PNG Generator
Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)

Uses Windows .NET System.Drawing (via PowerShell bridge) to render a crisp,
publication-quality 2400x1500 PNG image of the 6-table MySQL Relational Database Schema
(Countries, Customers, Products, Date, Invoices, Sales) with PK/FK badges, data types,
cardinalities (1:N), and empirical row counts.

Outputs:
    - documentation/ERD_Database_Schema.png
    - screenshots/ERD_Database_Schema.png
"""

import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DOC_ERD_PNG = BASE_DIR / "documentation" / "ERD_Database_Schema.png"
SCREENSHOT_ERD_PNG = BASE_DIR / "screenshots" / "ERD_Database_Schema.png"

POWERSHELL_DRAW_SCRIPT = r"""
Add-Type -AssemblyName System.Drawing

$width = 2400
$height = 1520
$bmp = New-Object System.Drawing.Bitmap($width, $height)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::ClearTypeGridFit

# Background
$bgBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(248, 250, 252))
$g.FillRectangle($bgBrush, 0, 0, $width, $height)

# Top Banner
$bannerBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(15, 23, 42))
$g.FillRectangle($bannerBrush, 0, 0, $width, 115)

$titleFont = New-Object System.Drawing.Font("Segoe UI", 24, [System.Drawing.FontStyle]::Bold)
$subFont = New-Object System.Drawing.Font("Segoe UI", 13, [System.Drawing.FontStyle]::Regular)
$whiteBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::White)
$mutedBannerBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(148, 163, 184))

$g.DrawString("ENTITY-RELATIONSHIP DIAGRAM (ERD) — SROB-DSS RELATIONAL DATABASE (MySQL 8.0+)", $titleFont, $whiteBrush, 40, 20)
$g.DrawString("Hybrid 3NF Normalized & Star-Schema Architecture | 6 Core Tables | 1,033,036 Deduplicated Sales Lines | 100% Referential Integrity", $subFont, $mutedBannerBrush, 42, 68)

# Fonts for Tables
$tblHeaderFont = New-Object System.Drawing.Font("Segoe UI", 14, [System.Drawing.FontStyle]::Bold)
$tblSubFont = New-Object System.Drawing.Font("Segoe UI", 10, [System.Drawing.FontStyle]::Italic)
$colKeyFont = New-Object System.Drawing.Font("Consolas", 10, [System.Drawing.FontStyle]::Bold)
$colNameFont = New-Object System.Drawing.Font("Consolas", 10.5, [System.Drawing.FontStyle]::Bold)
$colTypeFont = New-Object System.Drawing.Font("Consolas", 9.5, [System.Drawing.FontStyle]::Regular)
$relFont = New-Object System.Drawing.Font("Segoe UI", 10, [System.Drawing.FontStyle]::Bold)

# Colors
$cardBg = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::White)
$shadowBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(25, 15, 23, 42))
$borderPen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(203, 213, 225), 2)
$rowLinePen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(241, 245, 249), 1)

$dimHeaderBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(30, 64, 175))      # Royal Blue for Dimensions
$bridgeHeaderBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(15, 118, 110))  # Teal for Order Header
$factHeaderBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(180, 83, 9))      # Amber/Gold for Central Fact Table

$pkBadgeBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(254, 243, 199))
$pkTextBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(180, 83, 9))
$fkBadgeBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(219, 234, 254))
$fkTextBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(29, 78, 216))
$ukBadgeBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(220, 252, 231))
$ukTextBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(21, 128, 61))

$textDarkBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(15, 23, 42))
$textMutedBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(100, 116, 139))

function Draw-TableCard {
    param(
        [int]$x, [int]$y, [int]$w,
        [string]$title, [string]$subtitle,
        [System.Drawing.SolidBrush]$headerBrush,
        [array]$columns
    )
    $headerH = 62
    $rowH = 30
    $h = $headerH + ($columns.Count * $rowH) + 12

    # Drop shadow
    $g.FillRectangle($shadowBrush, $x + 6, $y + 6, $w, $h)
    # Card Body
    $g.FillRectangle($cardBg, $x, $y, $w, $h)
    # Header
    $g.FillRectangle($headerBrush, $x, $y, $w, $headerH)
    $g.DrawString($title, $tblHeaderFont, $whiteBrush, $x + 16, $y + 8)
    $g.DrawString($subtitle, $tblSubFont, $whiteBrush, $x + 16, $y + 36)

    $currY = $y + $headerH + 6
    foreach ($col in $columns) {
        $badge = $col[0]
        $cName = $col[1]
        $cType = $col[2]

        if ($badge -eq "PK") {
            $g.FillRectangle($pkBadgeBrush, $x + 12, $currY + 3, 38, 22)
            $g.DrawString("PK", $colKeyFont, $pkTextBrush, $x + 19, $currY + 5)
        } elseif ($badge -eq "FK") {
            $g.FillRectangle($fkBadgeBrush, $x + 12, $currY + 3, 38, 22)
            $g.DrawString("FK", $colKeyFont, $fkTextBrush, $x + 19, $currY + 5)
        } elseif ($badge -eq "UK") {
            $g.FillRectangle($ukBadgeBrush, $x + 12, $currY + 3, 38, 22)
            $g.DrawString("UK", $colKeyFont, $ukTextBrush, $x + 19, $currY + 5)
        }

        $g.DrawString($cName, $colNameFont, $textDarkBrush, $x + 60, $currY + 5)
        $g.DrawString($cType, $colTypeFont, $textMutedBrush, $x + $w - 195, $currY + 6)
        $g.DrawLine($rowLinePen, $x + 8, $currY + $rowH - 1, $x + $w - 8, $currY + $rowH - 1)
        $currY += $rowH
    }

    $g.DrawRectangle($borderPen, $x, $y, $w, $h)
    return @{ X=$x; Y=$y; W=$w; H=$h }
}

function Draw-Relationship {
    param(
        [int]$x1, [int]$y1, [int]$x2, [int]$y2,
        [string]$label1, [string]$label2, [string]$relText,
        [System.Drawing.Color]$lineColor,
        [bool]$dashed = $false
    )
    $pen = New-Object System.Drawing.Pen($lineColor, 2.5)
    if ($dashed) {
        $pen.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dash
    }
    $midX = [int](($x1 + $x2) / 2)
    $g.DrawLine($pen, $x1, $y1, $midX, $y1)
    $g.DrawLine($pen, $midX, $y1, $midX, $y2)
    $g.DrawLine($pen, $midX, $y2, $x2, $y2)

    $badgeBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(241, 245, 249))
    $txtBrush = New-Object System.Drawing.SolidBrush($lineColor)

    # Cardinality markers (1 and N)
    $g.DrawString($label1, $relFont, $txtBrush, $x1 + ($(if ($x2 -gt $x1) { 8 } else { -24 })), $y1 - 22)
    $g.DrawString($label2, $relFont, $txtBrush, $x2 + ($(if ($x2 -gt $x1) { -26 } else { 10 })), $y2 - 22)

    if ($relText -ne "") {
        $midY = [int](($y1 + $y2) / 2)
        $g.FillRectangle($badgeBrush, $midX - 75, $midY - 12, 150, 24)
        $g.DrawRectangle($borderPen, $midX - 75, $midY - 12, 150, 24)
        $g.DrawString($relText, $colTypeFont, $txtBrush, $midX - 68, $midY - 8)
    }
}

# 1. COUNTRIES (Top-Left)
$countriesCols = @(
    @("PK", "country_id", "INT NOT NULL"),
    @("UK", "country_name", "VARCHAR(100)"),
    @("",   "is_domestic_uk", "TINYINT(1)"),
    @("",   "region_group", "VARCHAR(50)")
)
$cCard = Draw-TableCard -x 60 -y 160 -w 520 -title "Countries (Dimension)" -subtitle "43 Unique Geographic Markets (UK + 42 Export)" -headerBrush $dimHeaderBrush -columns $countriesCols

# 2. CUSTOMERS (Middle-Left)
$customersCols = @(
    @("PK", "customer_id", "INT NOT NULL"),
    @("FK", "primary_country_id", "INT -> Countries"),
    @("",   "customer_type", "VARCHAR(20)"),
    @("",   "customer_loyalty_type", "VARCHAR(20)"),
    @("",   "first_purchase_date", "DATE NULL"),
    @("",   "last_purchase_date", "DATE NULL"),
    @("",   "total_completed_orders", "INT DEFAULT 0"),
    @("",   "total_gross_revenue", "DECIMAL(14,2)"),
    @("",   "total_cancelled_revenue", "DECIMAL(14,2)"),
    @("",   "total_net_revenue", "DECIMAL(14,2)")
)
$custCard = Draw-TableCard -x 60 -y 470 -w 520 -title "Customers (Dimension)" -subtitle "5,942 Registered + ID 0 (Guest) + ID -1 (N/A)" -headerBrush $dimHeaderBrush -columns $customersCols

# 3. PRODUCTS (Bottom-Left)
$productsCols = @(
    @("PK", "stock_code", "VARCHAR(30)"),
    @("",   "canonical_description", "VARCHAR(255)"),
    @("",   "stock_code_category", "VARCHAR(50)"),
    @("",   "is_merchandise", "TINYINT(1)"),
    @("",   "min_unit_price", "DECIMAL(12,4)"),
    @("",   "max_unit_price", "DECIMAL(12,4)")
)
$prodCard = Draw-TableCard -x 60 -y 960 -w 520 -title "Products (Dimension)" -subtitle "5,131 Case-Normalized Canonical SKUs (BR-06/07)" -headerBrush $dimHeaderBrush -columns $productsCols

# 4. INVOICES (Top-Center Order Header)
$invoicesCols = @(
    @("PK", "invoice_no", "VARCHAR(20)"),
    @("FK", "customer_id", "INT -> Customers"),
    @("FK", "country_id", "INT -> Countries"),
    @("FK", "invoice_date_key", "DATE -> Date"),
    @("",   "invoice_datetime", "DATETIME"),
    @("",   "invoice_hour", "TINYINT (6..21)"),
    @("",   "time_of_day_slot", "VARCHAR(30)"),
    @("",   "invoice_status", "VARCHAR(30)"),
    @("",   "is_merchandise_invoice", "TINYINT(1)"),
    @("",   "total_line_items", "INT"),
    @("",   "invoice_total_quantity", "INT"),
    @("",   "invoice_total_revenue", "DECIMAL(14,2)")
)
$invCard = Draw-TableCard -x 890 -y 160 -w 560 -title "Invoices (Order Header / Bridge)" -subtitle "53,628 Unique Invoices (45,336 Normal | 8,292 'C' Cancelled)" -headerBrush $bridgeHeaderBrush -columns $invoicesCols

# 5. SALES (Bottom-Center Central Fact Table)
$salesCols = @(
    @("PK", "sale_id", "BIGINT AUTO_INC"),
    @("FK", "invoice_no", "VARCHAR(20) -> Invoices"),
    @("FK", "stock_code", "VARCHAR(30) -> Products"),
    @("FK", "customer_id", "INT -> Customers"),
    @("FK", "country_id", "INT -> Countries"),
    @("FK", "date_key", "DATE -> Date"),
    @("",   "quantity", "INT NOT NULL"),
    @("",   "unit_price", "DECIMAL(12,4)"),
    @("",   "revenue", "DECIMAL(14,4)"),
    @("",   "gross_revenue", "DECIMAL(14,4)"),
    @("",   "cancelled_revenue", "DECIMAL(14,4)"),
    @("",   "invoice_status", "VARCHAR(30)"),
    @("",   "transaction_type", "VARCHAR(40)"),
    @("",   "analytics_scope", "VARCHAR(20)"),
    @("",   "is_merchandise", "TINYINT(1)")
)
$salesCard = Draw-TableCard -x 890 -y 760 -w 560 -title "Sales (Central Line-Item Fact Table)" -subtitle "1,033,036 Deduplicated Lines (1,021,254 Commercial Merch)" -headerBrush $factHeaderBrush -columns $salesCols

# 6. DATE (Right Column Calendar Dimension)
$dateCols = @(
    @("PK", "date_key", "DATE (YYYY-MM-DD)"),
    @("",   "year", "INT (2009..2011)"),
    @("",   "quarter", "INT (1..4)"),
    @("",   "quarter_label", "CHAR(2) (Q1..Q4)"),
    @("",   "year_quarter", "CHAR(7) (YYYY-Q#)"),
    @("",   "month", "INT (1..12)"),
    @("",   "month_name", "VARCHAR(10)"),
    @("",   "year_month", "CHAR(7) (YYYY-MM)"),
    @("",   "week_of_year", "INT (1..52)"),
    @("",   "day_of_month", "INT (1..31)"),
    @("",   "day_of_week", "INT (1=Mon..7=Sun)"),
    @("",   "day_name", "VARCHAR(15)"),
    @("",   "is_weekend", "TINYINT(1)")
)
$dateCard = Draw-TableCard -x 1780 -y 320 -w 550 -title "Date (Calendar Dimension / DimDate)" -subtitle "739 Operating Calendar Dates (2009-12-01 to 2011-12-09)" -headerBrush $dimHeaderBrush -columns $dateCols

# Draw Relationships (1:N)
$blueLine = [System.Drawing.Color]::FromArgb(30, 64, 175)
$tealLine = [System.Drawing.Color]::FromArgb(15, 118, 110)
$amberLine = [System.Drawing.Color]::FromArgb(180, 83, 9)

# Countries (1) -> (N) Customers (vertical on left)
$penC = New-Object System.Drawing.Pen($blueLine, 3)
$g.DrawLine($penC, 320, 354, 320, 470)
$g.DrawString("1", $relFont, $fkTextBrush, 330, 360)
$g.DrawString("N", $relFont, $fkTextBrush, 330, 442)

# Countries (1) -> (N) Invoices
Draw-Relationship -x1 580 -y1 240 -x2 890 -y2 290 -label1 "1" -label2 "N" -relText "country_id (1:N)" -lineColor $blueLine

# Customers (1) -> (N) Invoices
Draw-Relationship -x1 580 -y1 550 -x2 890 -y2 260 -label1 "1" -label2 "N" -relText "customer_id (1:N)" -lineColor $tealLine

# Customers (1) -> (N) Sales (Star Schema Direct FK)
Draw-Relationship -x1 580 -y1 680 -x2 890 -y2 925 -label1 "1" -label2 "N" -relText "Star FK: customer_id" -lineColor $amberLine -dashed $true

# Countries (1) -> (N) Sales (Star Schema Direct FK)
Draw-Relationship -x1 580 -y1 310 -x2 890 -y2 955 -label1 "1" -label2 "N" -relText "Star FK: country_id" -lineColor $blueLine -dashed $true

# Products (1) -> (N) Sales
Draw-Relationship -x1 580 -y1 1060 -x2 890 -y2 895 -label1 "1" -label2 "N" -relText "stock_code (1:N)" -lineColor $amberLine

# Invoices (1) -> (N) Sales (vertical in center)
$penInv = New-Object System.Drawing.Pen($tealLine, 3.5)
$g.DrawLine($penInv, 1170, 594, 1170, 760)
$g.DrawString("1 (Order Header)", $relFont, $ukTextBrush, 1182, 605)
$g.DrawString("N (Order Lines)", $relFont, $pkTextBrush, 1182, 730)

# Date (1) -> (N) Invoices
Draw-Relationship -x1 1780 -y1 440 -x2 1450 -y2 320 -label1 "1" -label2 "N" -relText "invoice_date_key" -lineColor $tealLine

# Date (1) -> (N) Sales (Star Schema Direct FK)
Draw-Relationship -x1 1780 -y1 640 -x2 1450 -y2 985 -label1 "1" -label2 "N" -relText "Star FK: date_key" -lineColor $amberLine

# Legend Footer Box
$g.FillRectangle($cardBg, 60, 1340, 2270, 130)
$g.DrawRectangle($borderPen, 60, 1340, 2270, 130)
$g.DrawString("ARCHITECTURAL LEGEND & NORMALIZATION SUMMARY:", $tblHeaderFont, $textDarkBrush, 85, 1355)
$g.DrawString("• Solid Lines: Strict 3NF Relational Hierarchy (Countries -> Customers -> Invoices -> Sales <- Products, Date) enforcing ON UPDATE CASCADE ON DELETE RESTRICT.", $subFont, $textDarkBrush, 85, 1392)
$g.DrawString("• Dashed Lines: Denormalized Star-Schema Foreign Keys on FactSales (customer_id, country_id, date_key, stock_code) enabling 1-hop OLAP joins in Power BI & SQL.", $subFont, $textDarkBrush, 85, 1424)

$bmp.Save("__DOC_ERD_PATH__", [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Save("__SCREENSHOT_ERD_PATH__", [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose()
$bmp.Dispose()
Write-Output "[ERD] Successfully rendered high-resolution ERD PNG files."
"""


def generate_erd_images() -> None:
    DOC_ERD_PNG.parent.mkdir(parents=True, exist_ok=True)
    SCREENSHOT_ERD_PNG.parent.mkdir(parents=True, exist_ok=True)

    ps_code = POWERSHELL_DRAW_SCRIPT.replace("__DOC_ERD_PATH__", str(DOC_ERD_PNG)).replace(
        "__SCREENSHOT_ERD_PATH__", str(SCREENSHOT_ERD_PNG)
    )
    res = subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps_code],
        capture_output=True,
        text=True,
        check=True,
    )
    print(res.stdout.strip())
    print(f"   1. {DOC_ERD_PNG}")
    print(f"   2. {SCREENSHOT_ERD_PNG}")


if __name__ == "__main__":
    generate_erd_images()
