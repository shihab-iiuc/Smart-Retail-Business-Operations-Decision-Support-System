"""
generate_powerbi_dashboards_png.py — Phase 21: 4-Page Power BI Dashboard High-Resolution PNG Renderer
Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)

Renders 4 publication-grade 2400x1440 Power BI Desktop Dashboard Page PNGs using
Windows .NET System.Drawing (via PowerShell bridge) and our exact empirical dataset metrics:
  1. Page 1 — Executive Dashboard:
     - 6 KPI Cards (Total Net Revenue £18.93M, Total Orders 39,516, Active Reg Customers 5,852,
       Gross AOV £497.11, YoY Q4 Peak & Repeat Share 83.57%, Cancellation Loss Rate 3.65%)
     - Monthly Revenue Trend (25 Months: Dec 2009 - Dec 2011)
     - Top 10 Products by Net Revenue
     - Top Countries (UK 85.43% + Top Export Markets)
     - Customer Revenue Split (Repeat 83.57% vs Guest 13.57% vs One-Time 2.87%)
  2. Page 2 — Sales Dashboard:
     - Interactive Slicer Bar: Year | Month | Country | Product
     - Monthly Gross vs Net vs Cancelled Sales Trend
     - Quarterly Sales & QoQ Growth % (2009-Q4 to 2011-Q4)
     - Country & Regional Export Sales Performance Matrix
     - Day-of-Week (Mon-Sun) & Hour-of-Day (06:00-21:00) Operational Sales Distribution
  3. Page 3 — Customer Dashboard:
     - 6-Tier RFM Segmentation (% of Buyers vs % of Net Revenue)
     - Top 12 VIP Customers Leaderboard
     - Repeat vs New / One-Time Customers & YoY Cohort Retention (63.16%)
     - High-Value At-Risk Customers Watchlist (>90 Days Inactive, >=£10k Spend)
  4. Page 4 — Product & Operations Dashboard:
     - Top Products & 4-Quadrant Performance Matrix (Core Stars 89.98% Rev)
     - Low-Performing Dead Stock & Declining Flagships (85123A -37.9%, 22423 -21.9%)
     - High-Cancellation Products (Whale Anomalies vs Chronic Defect SKUs + Ops Write-Offs)
     - Consolidated Action-Required Operational Exception Table

Outputs saved to both screenshots/ and documentation/:
  - PowerBI_Page1_Executive_Dashboard.png
  - PowerBI_Page2_Sales_Dashboard.png
  - PowerBI_Page3_Customer_Dashboard.png
  - PowerBI_Page4_Product_Operations_Dashboard.png
"""

import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DOC_DIR = BASE_DIR / "documentation"
SHOT_DIR = BASE_DIR / "screenshots"
DOC_DIR.mkdir(parents=True, exist_ok=True)
SHOT_DIR.mkdir(parents=True, exist_ok=True)

POWERSHELL_COMMON_HEADER = r"""
Add-Type -AssemblyName System.Drawing

$width = 2400
$height = 1440
$bmp = New-Object System.Drawing.Bitmap($width, $height)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::ClearTypeGridFit

# Canvas Background
$bgBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(241, 245, 249))
$g.FillRectangle($bgBrush, 0, 0, $width, $height)

# Top Power BI App Header Bar
$navBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(15, 23, 42))
$g.FillRectangle($navBrush, 0, 0, $width, 108)

$titleFont = New-Object System.Drawing.Font("Segoe UI", 22, [System.Drawing.FontStyle]::Bold)
$subFont = New-Object System.Drawing.Font("Segoe UI", 11.5, [System.Drawing.FontStyle]::Regular)
$whiteBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::White)
$mutedNavBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(148, 163, 184))

$cardBg = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::White)
$shadowBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(18, 15, 23, 42))
$borderPen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(203, 213, 225), 1.5)
$gridPen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(226, 232, 240), 1)
$darkBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(15, 23, 42))
$mutedBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(100, 116, 139))

$blueBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(30, 64, 175))
$midBlueBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(37, 99, 235))
$tealBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(15, 118, 110))
$greenBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(21, 128, 61))
$amberBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(217, 119, 6))
$redBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(225, 29, 72))
$purpleBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(109, 40, 217))
$slateBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(148, 163, 184))
$tblHeaderBg = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(241, 245, 249))

$kpiTitleFont = New-Object System.Drawing.Font("Segoe UI", 10, [System.Drawing.FontStyle]::Bold)
$kpiValFont = New-Object System.Drawing.Font("Segoe UI", 20, [System.Drawing.FontStyle]::Bold)
$kpiSubFont = New-Object System.Drawing.Font("Segoe UI", 9.2, [System.Drawing.FontStyle]::Regular)
$secTitleFont = New-Object System.Drawing.Font("Segoe UI", 13, [System.Drawing.FontStyle]::Bold)
$lblBoldFont = New-Object System.Drawing.Font("Segoe UI", 9.8, [System.Drawing.FontStyle]::Bold)
$lblRegFont = New-Object System.Drawing.Font("Segoe UI", 9.2, [System.Drawing.FontStyle]::Regular)
$monoFont = New-Object System.Drawing.Font("Consolas", 9.2, [System.Drawing.FontStyle]::Bold)

function Draw-SlicerBar {
    param([int]$activePage)
    $sY = 120; $sH = 54
    # Page Navigation Pills on Left
    $pages = @("Page 1: Executive", "Page 2: Sales", "Page 3: Customers (RFM)", "Page 4: Products & Ops")
    $px = 40
    for ($i = 0; $i -lt $pages.Count; $i++) {
        $pw = 235
        $isAct = (($i + 1) -eq $activePage)
        $pBrush = if ($isAct) { $blueBrush } else { $cardBg }
        $tBrush = if ($isAct) { $whiteBrush } else { $darkBrush }
        $g.FillRectangle($pBrush, $px, $sY, $pw, 44)
        $g.DrawRectangle($borderPen, $px, $sY, $pw, 44)
        $g.DrawString($pages[$i], $lblBoldFont, $tBrush, $px + 16, $sY + 11)
        $px += ($pw + 12)
    }

    # Global Slicers on Right: Year | Month | Country | Product
    $slicers = @(
        @("Year Slicer:", "All (2009-2011)"),
        @("Month Slicer:", "All (Jan-Dec)"),
        @("Country Slicer:", "All (43 Markets)"),
        @("Product Slicer:", "Merchandise (4,738)")
    )
    $sx = 1060
    foreach ($sl in $slicers) {
        $sw = 315
        $g.FillRectangle($cardBg, $sx, $sY, $sw, 44)
        $g.FillRectangle($tealBrush, $sx, $sY, 6, 44)
        $g.DrawRectangle($borderPen, $sx, $sY, $sw, 44)
        $g.DrawString($sl[0], $lblRegFont, $mutedBrush, $sx + 14, $sY + 12)
        $g.DrawString($sl[1] + "  ▼", $lblBoldFont, $darkBrush, $sx + 135, $sY + 12)
        $sx += ($sw + 16)
    }
}

function Draw-KpiRibbon {
    param([array]$kpis)
    $cardW = 372; $cardH = 116; $startX = 40; $cy = 184
    for ($i = 0; $i -lt $kpis.Count; $i++) {
        $cx = $startX + ($i * ($cardW + 17))
        $accBrush = $kpis[$i][3]
        $g.FillRectangle($shadowBrush, $cx + 4, $cy + 4, $cardW, $cardH)
        $g.FillRectangle($cardBg, $cx, $cy, $cardW, $cardH)
        $g.FillRectangle($accBrush, $cx, $cy, 8, $cardH)
        $g.DrawRectangle($borderPen, $cx, $cy, $cardW, $cardH)

        $g.DrawString($kpis[$i][0], $kpiTitleFont, $mutedBrush, $cx + 18, $cy + 12)
        $g.DrawString($kpis[$i][1], $kpiValFont, $accBrush, $cx + 16, $cy + 36)
        $g.DrawString($kpis[$i][2], $kpiSubFont, $darkBrush, $cx + 18, $cy + 84)
    }
}

function Draw-CardFrame {
    param([int]$x, [int]$y, [int]$w, [int]$h, [string]$title, [System.Drawing.SolidBrush]$hBrush)
    $g.FillRectangle($shadowBrush, $x + 5, $y + 5, $w, $h)
    $g.FillRectangle($cardBg, $x, $y, $w, $h)
    $g.FillRectangle($hBrush, $x, $y, $w, 48)
    $g.DrawRectangle($borderPen, $x, $y, $w, $h)
    $g.DrawString($title, $secTitleFont, $whiteBrush, $x + 18, $y + 11)
}
"""

PAGE1_SCRIPT = POWERSHELL_COMMON_HEADER + r"""
$g.DrawString("POWER BI PAGE 1 — EXECUTIVE OVERVIEW & DECISION SUPPORT DASHBOARD", $titleFont, $whiteBrush, 40, 18)
$g.DrawString("SROB-DSS Star Schema Model | Layer 3 Commercial Merchandise (1,021,254 Lines | 46,921 Invoices) | Net Realized Revenue £18,927,435.65", $subFont, $mutedNavBrush, 42, 62)

Draw-SlicerBar -activePage 1

$p1Kpis = @(
    @("TOTAL NET REVENUE (£)", "£18,927,436", "Gross: £19,643,862 | Cancelled: -£716,426", $blueBrush),
    @("TOTAL COMPLETED ORDERS", "39,516", "36,594 Registered + 2,922 Guest Orders", $tealBrush),
    @("ACTIVE REG CUSTOMERS", "5,852", "4,234 Repeat (72.35%) | 1,618 One-Time", $greenBrush),
    @("AVERAGE ORDER VALUE (AOV)", "£497.11 Gross", "Net Realized AOV: £478.98 (+8.82% YoY)", $purpleBrush),
    @("REVENUE GROWTH (Q4 PEAK)", "+22.59% QoQ", "Nov 2011 Record Peak: £1,427,125 Net", $midBlueBrush),
    @("CANCELLATION LOSS RATE", "3.65% Rev Loss", "15.78% Invoice Rate (7,405 / 46,921)", $redBrush)
)
Draw-KpiRibbon -kpis $p1Kpis

# Visual 1A: Monthly Net Revenue Trend (25 Months: 2009-12 to 2011-12) (X=40, Y=318, W=1380, H=530)
Draw-CardFrame -x 40 -y 318 -w 1380 -h 530 -title "1. MONTHLY NET MERCHANDISE REVENUE TREND (25 MONTHS: DEC 2009 – DEC 2011)" -hBrush $blueBrush

$months = @(
    @("09-12", 778343), @("10-01", 597831), @("10-02", 522546), @("10-03", 761892), @("10-04", 609035),
    @("10-05", 614667), @("10-06", 689159), @("10-07", 590866), @("10-08", 632842), @("10-09", 895350),
    @("10-10", 1074285), @("10-11", 1351637), @("10-12", 795756), @("11-01", 573640), @("11-02", 498602),
    @("11-03", 685407), @("11-04", 482062), @("11-05", 731005), @("11-06", 723845), @("11-07", 676812),
    @("11-08", 701290), @("11-09", 1011340), @("11-10", 1061701), @("11-11", 1427125), @("11-12", 440400)
)
$cBaseY = 785; $cMaxH = 360.0; $cStartX = 78; $bWidth = 38; $bGap = 14
$g.DrawLine($borderPen, 70, $cBaseY, 1390, $cBaseY)

for ($m = 0; $m -lt $months.Count; $m++) {
    $mx = $cStartX + ($m * ($bWidth + $bGap))
    $mVal = [double]$months[$m][1]
    $bh = [int](($mVal / 1500000.0) * $cMaxH)
    $by = $cBaseY - $bh
    $bCol = if ($mVal -ge 1000000) { $tealBrush } elseif ($m -eq 24) { $amberBrush } else { $midBlueBrush }
    $g.FillRectangle($bCol, $mx, $by, $bWidth, $bh)
    $valK = [int]([Math]::Round($mVal / 1000.0))
    $g.DrawString("£$($valK)k", $lblRegFont, $darkBrush, $mx - 2, $by - 18)
    $g.DrawString($months[$m][0], $monoFont, $mutedBrush, $mx - 2, $cBaseY + 8)
}
$g.DrawString("Key Trend Insight: Q4 Pre-Holiday Wholesale Surge (Sep–Nov) drives 37.9% of annual sales. Nov 2011 (£1,427k) & Nov 2010 (£1,352k) are twin all-time peaks. (Dec 2011 has 9 trading days).", $lblBoldFont, $darkBrush, 72, 815)

# Visual 1B: Customer Revenue Split (Repeat vs Guest vs One-Time) (X=1440, Y=318, W=920, H=530)
Draw-CardFrame -x 1440 -y 318 -w 920 -h 530 -title "2. CUSTOMER REVENUE SPLIT (TWO-TIER RULE BR-05 & BR-09)" -hBrush $tealBrush

$cSplits = @(
    @("1. Repeat Registered Buyers (>= 2 Orders)", "4,234 Buyers (72.35% of active) | 34,976 Orders", 83.57, "£15,817,407.62 Net (96.69% of Reg Rev)", $tealBrush),
    @("2. Unregistered Guest Checkout Pool (ID = 0)", "Surrogate ID = 0 (BR-05) | 2,922 Completed Orders", 13.57, "£2,568,806.36 Net (Preserved in Sales)", $amberBrush),
    @("3. One-Time Registered Buyers (1 Order)", "1,618 Buyers (27.65% of active) | 1,618 Orders", 2.87, "£542,627.80 Net (Onboarding Target)", $midBlueBrush),
    @("4. Return-Only Pre-Window Accounts (0 Orders)", "23 Accounts (Pre-Dec 2009 Origin) | 37 Cancels", 0.01, "-£1,406.13 Net (-0.01% Audit Offset)", $redBrush)
)
for ($i = 0; $i -lt $cSplits.Count; $i++) {
    $sy = 390 + ($i * 110)
    $g.DrawString($cSplits[$i][0], $lblBoldFont, $darkBrush, 1465, $sy)
    $g.DrawString($cSplits[$i][1], $lblRegFont, $mutedBrush, 1465, $sy + 22)
    $bw = [int]([Math]::Max(10, ([double]$cSplits[$i][2] / 90.0) * 520.0))
    $g.FillRectangle($cSplits[$i][4], 1465, $sy + 46, $bw, 26)
    $g.DrawString("$($cSplits[$i][2])% — $($cSplits[$i][3])", $lblBoldFont, $darkBrush, 1475 + $bw, $sy + 49)
    $g.DrawLine($gridPen, 1460, $sy + 86, 2340, $sy + 86)
}

# Visual 1C: Top 10 Products by Net Revenue (X=40, Y=868, W=1380, H=535)
Draw-CardFrame -x 40 -y 868 -w 1380 -h 535 -title "3. TOP 10 REVENUE-DRIVING MERCHANDISE PRODUCTS (EXCLUDING POSTAGE/FEES PER BR-04)" -hBrush $blueBrush

$topProds = @(
    @("#1  22423", "REGENCY CAKESTAND 3 TIER", 314045.02, "3,918 ord | 25,028 net units | ASP £12.49"),
    @("#2  85123A", "WHITE HANGING HEART T-LIGHT HOLDER", 251781.63, "5,464 ord | 91,082 net units | ASP  £2.76"),
    @("#3  85099B", "JUMBO BAG RED RETROSPOT", 180512.16, "4,013 ord | 95,963 net units | ASP  £1.88"),
    @("#4  47566", "PARTY BUNTING (+96.2% YoY Surge)", 147079.73, "2,674 ord | 27,915 net units | ASP  £5.26"),
    @("#5  84879", "ASSORTED COLOUR BIRD ORNAMENT", 128550.42, "2,807 ord | 79,571 net units | ASP  £1.61"),
    @("#6  22086", "PAPER CHAIN KIT 50'S CHRISTMAS", 116298.59, "2,018 ord | 34,494 net units | ASP  £3.36"),
    @("#7  79321", "CHILLI LIGHTS (+46.8% YoY)", 79905.13, "1,135 ord | 15,696 net units | ASP  £5.08"),
    @("#8  22197", "SMALL POPCORN HOLDER (+64.6% YoY)", 78903.62, "2,322 ord | 87,695 net units | ASP  £0.90"),
    @("#9  22386", "JUMBO BAG PINK POLKADOT", 75457.64, "2,245 ord | 38,955 net units | ASP  £1.94"),
    @("#10 84347", "ROTATING SILVER ANGELS T-LIGHT HLDR", 70969.95, "  756 ord | 22,028 net units | ASP  £2.27")
)
for ($p = 0; $p -lt $topProds.Count; $p++) {
    $py = 932 + ($p * 45)
    $g.DrawString($topProds[$p][0], $monoFont, $darkBrush, 60, $py + 4)
    $g.DrawString($topProds[$p][1], $lblBoldFont, $darkBrush, 165, $py + 4)
    $pVal = [double]$topProds[$p][2]
    $pw = [int](($pVal / 330000.0) * 390.0)
    $g.FillRectangle($tealBrush, 520, $py + 3, $pw, 22)
    $g.DrawString("£" + $pVal.ToString("N2"), $lblBoldFont, $darkBrush, 528 + $pw, $py + 4)
    $g.DrawString($topProds[$p][3], $monoFont, $mutedBrush, 1045, $py + 4)
    $g.DrawLine($gridPen, 55, $py + 35, 1395, $py + 35)
}

# Visual 1D: Top Geographic Markets (X=1440, Y=868, W=920, H=535)
Draw-CardFrame -x 1440 -y 868 -w 920 -h 535 -title "4. TOP GEOGRAPHIC MARKETS (DOMESTIC UK VS. TOP 9 EXPORTS)" -hBrush $purpleBrush

$topMkts = @(
    @("#1  United Kingdom (Domestic)", "£16,168,942.53", "85.43% Global", "36,184 ord | AOV £464.32"),
    @("#2  EIRE (Strong Export)", "£603,116.61", " 3.19% Global", "   581 ord | AOV £1,073.00"),
    @("#3  Netherlands (Strong Export)", "£546,095.43", " 2.89% Global", "   216 ord | AOV £2,545.25"),
    @("#4  Germany (Broad B2B Export)", "£374,573.51", " 1.98% Global", "   753 ord | AOV £509.02"),
    @("#5  France (+51.2% YoY Export)", "£293,431.20", " 1.55% Global", "   598 ord | AOV £520.22"),
    @("#6  Australia (+349.6% YoY)", "£166,282.15", " 0.88% Global", "    89 ord | AOV £1,885.39"),
    @("#7  Switzerland (Growing 3A)", "£92,918.06", " 0.49% Global", "    85 ord | AOV £1,106.17"),
    @("#8  Spain (+85.2% YoY 3A)", "£84,811.56", " 0.45% Global", "   144 ord | AOV £678.94"),
    @("#9  Sweden (Nordic B2B 3B)", "£84,345.17", " 0.45% Global", "    99 ord | AOV £871.91"),
    @("#10 Denmark (Nordic B2B 3B)", "£63,355.59", " 0.33% Global", "    42 ord | AOV £1,605.30")
)
for ($c = 0; $c -lt $topMkts.Count; $c++) {
    $cy2 = 932 + ($c * 45)
    $g.DrawString($topMkts[$c][0], $lblBoldFont, $darkBrush, 1460, $cy2 + 4)
    $g.DrawString($topMkts[$c][1], $monoFont, $tealBrush, 1765, $cy2 + 4)
    $g.DrawString($topMkts[$c][2], $lblBoldFont, $darkBrush, 1930, $cy2 + 4)
    $g.DrawString($topMkts[$c][3], $monoFont, $mutedBrush, 2075, $cy2 + 4)
    $g.DrawLine($gridPen, 1455, $cy2 + 35, 2340, $cy2 + 35)
}

$bmp.Save("__OUT_DOC__", [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Save("__OUT_SHOT__", [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
"""

PAGE2_SCRIPT = POWERSHELL_COMMON_HEADER + r"""
$g.DrawString("POWER BI PAGE 2 — SALES PERFORMANCE, SEASONALITY & OPERATIONAL TIMING DASHBOARD", $titleFont, $whiteBrush, 40, 18)
$g.DrawString("Interactive Slicers: Year, Month, Country, Product | Monthly, Quarterly, Regional & Day/Hour Sales Analysis", $subFont, $mutedNavBrush, 42, 62)

Draw-SlicerBar -activePage 2

$p2Kpis = @(
    @("GROSS MERCHANDISE SALES", "£19,643,862", "11,188,044 Gross Units Sold", $blueBrush),
    @("NET REALIZED SALES", "£18,927,436", "10,720,305 Net Realized Units", $tealBrush),
    @("PEAK QUARTER (2010-Q4)", "£3,221,677 Net", "2011-Q4: £2,929,225 (+22.59% QoQ)", $greenBrush),
    @("PEAK ORDERING DAY", "Thursday (20.6%)", "£3,905,502 Net | 8,167 Orders", $purpleBrush),
    @("PEAK ORDERING SHIFT", "Afternoon (57.8%)", "12:00-16:59 (£10.93M) | Peak Hr 12:00", $midBlueBrush),
    @("EXPORT WHOLESALE SHARE", "14.57% (£2.76M)", "Export Gross AOV: £853.19 vs UK £464.32", $amberBrush)
)
Draw-KpiRibbon -kpis $p2Kpis

# Visual 2A: Quarterly Sales & QoQ Growth % (X=40, Y=318, W=1160, H=530)
Draw-CardFrame -x 40 -y 318 -w 1160 -h 530 -title "1. QUARTERLY SALES PERFORMANCE & QOQ REVENUE GROWTH % (2009-Q4 TO 2011-Q4)" -hBrush $blueBrush

$qtrs = @(
    @("2009-Q4 (Dec)", "1,682", "£799,988", "£21,645", "£778,343", "Baseline", $slateBrush),
    @("2010-Q1", "4,142", "£1,938,448", "£56,180", "£1,882,268", "+141.83%", $tealBrush),
    @("2010-Q2", "4,531", "£1,986,416", "£73,555", "£1,912,861", " +1.63%", $midBlueBrush),
    @("2010-Q3", "4,698", "£2,176,275", "£57,217", "£2,119,058", " +10.78%", $midBlueBrush),
    @("2010-Q4 (Peak)", "6,513", "£3,299,775", "£78,098", "£3,221,677", " +52.03%", $greenBrush),
    @("2011-Q1", "3,614", "£1,868,014", "£110,365", "£1,757,649", " -45.44%", $redBrush),
    @("2011-Q2", "4,428", "£1,992,890", "£55,978", "£1,936,912", " +10.20%", $midBlueBrush),
    @("2011-Q3", "4,609", "£2,440,756", "£51,314", "£2,389,442", " +23.36%", $tealBrush),
    @("2011-Q4 (Peak)", "5,572", "£3,169,921", "£240,696", "£2,929,225", " +22.59%", $greenBrush)
)
$g.FillRectangle($tblHeaderBg, 60, 380, 1120, 30)
$qCols = @(70, 250, 375, 535, 690, 860)
$qHdrs = @("Year-Quarter", "Orders", "Gross Sales (£)", "Cancelled (£)", "Net Sales (£)", "QoQ Growth %")
for ($c = 0; $c -lt $qHdrs.Count; $c++) { $g.DrawString($qHdrs[$c], $lblBoldFont, $darkBrush, $qCols[$c], 385) }

for ($r = 0; $r -lt $qtrs.Count; $r++) {
    $qy = 420 + ($r * 45)
    for ($c = 0; $c -lt 6; $c++) {
        $fUse = if ($c -eq 0 -or $c -ge 4) { $lblBoldFont } else { $monoFont }
        $bUse = if ($c -eq 5) { $qtrs[$r][6] } else { $darkBrush }
        $g.DrawString($qtrs[$r][$c], $fUse, $bUse, $qCols[$c], $qy)
    }
    $g.DrawLine($gridPen, 60, $qy + 34, 1180, $qy + 34)
}

# Visual 2B: Country & Regional Sales Matrix (X=1220, Y=318, W=1140, H=530)
Draw-CardFrame -x 1220 -y 318 -w 1140 -h 530 -title "2. COUNTRY & MACRO-REGIONAL SALES BREAKDOWN (WITH GROSS AOV & YOY GROWTH)" -hBrush $tealBrush

$cSales = @(
    @("UK Domestic (1 Country)", "36,184", "5,334", "£16,801,019", "£16,168,943", "85.43%", "£464.32", "-3.54%"),
    @("Europe Ex-UK (23 Countries)", "3,099", "464", "£2,544,379", "£2,468,389", "13.04%", "£821.03", "+5.82%"),
    @("Asia-Pacific (6 Countries)", "143", "29", "£241,838", "£236,863", " 1.25%", "£1,691.17", "+231.4%"),
    @("Middle East & Africa (7)", "39", "15", "£30,245", "£28,962", " 0.15%", "£775.51", "-18.9%"),
    @("Americas (5 Countries)", "27", "16", "£15,454", "£13,373", " 0.07%", "£572.35", "-19.5%"),
    @("Unspecified Origin (1)", "24", "6", "£10,927", "£10,905", " 0.06%", "£455.30", "-23.1%"),
    @("Top Export #1: EIRE", "581", "3", "£623,414", "£603,117", " 3.19%", "£1,073.00", "-24.9%"),
    @("Top Export #2: Netherlands", "216", "22", "£549,773", "£546,095", " 2.89%", "£2,545.25", " +7.2%"),
    @("Top Export #3: Germany", "753", "107", "£383,289", "£374,574", " 1.98%", "£509.02", " +5.6%")
)
$g.FillRectangle($tblHeaderBg, 1240, 380, 1100, 30)
$csCols = @(1248, 1525, 1625, 1720, 1880, 2040, 2145, 2255)
$csHdrs = @("Region / Top Country", "Orders", "Buyers", "Gross (£)", "Net Sales (£)", "Share", "Gross AOV", "YoY %")
for ($c = 0; $c -lt $csHdrs.Count; $c++) { $g.DrawString($csHdrs[$c], $lblBoldFont, $darkBrush, $csCols[$c], 385) }

for ($r = 0; $r -lt $cSales.Count; $r++) {
    $cy3 = 420 + ($r * 45)
    for ($c = 0; $c -lt 8; $c++) {
        $fUse = if ($c -eq 0 -or $c -eq 4) { $lblBoldFont } else { $monoFont }
        $g.DrawString($cSales[$r][$c], $fUse, $darkBrush, $csCols[$c], $cy3)
    }
    $g.DrawLine($gridPen, 1240, $cy3 + 34, 2340, $cy3 + 34)
}

# Visual 2C: Day-of-Week Sales Distribution (X=40, Y=868, W=1160, H=535)
Draw-CardFrame -x 40 -y 868 -w 1160 -h 535 -title "3. DAY-OF-WEEK SALES DISTRIBUTION (MONDAY – SUNDAY WAREHOUSE CADENCE)" -hBrush $purpleBrush

$dows = @(
    @("1. Monday", 6245, 3316715.84, 17.52, "2,027,549 gross units | Full B2B Restock Shift", $midBlueBrush),
    @("2. Tuesday (#2 Peak)", 7147, 3694296.51, 19.52, "2,138,778 gross units | High Wholesale Dispatch", $tealBrush),
    @("3. Wednesday", 7115, 3301275.30, 17.44, "1,996,391 gross units | Mid-Week Steady Flow", $midBlueBrush),
    @("4. Thursday (#1 Peak)", 8167, 3905502.39, 20.63, "2,317,322 gross units | Peak Weekly Revenue Day", $greenBrush),
    @("5. Friday", 5988, 2932095.02, 15.49, "1,676,617 gross units | Pre-Weekend Cutoff", $midBlueBrush),
    @("6. Saturday (Closed)", 30, 9803.05, 0.05, "    5,119 gross units | Scheduled Maintenance Window", $slateBrush),
    @("7. Sunday", 4824, 1767747.54, 9.34, "1,026,268 gross units | Weekend Order Intake", $amberBrush)
)
for ($d = 0; $d -lt $dows.Count; $d++) {
    $dy = 935 + ($d * 63)
    $g.DrawString($dows[$d][0], $lblBoldFont, $darkBrush, 60, $dy + 6)
    $g.DrawString("$($dows[$d][1].ToString('N0')) orders", $monoFont, $mutedBrush, 60, $dy + 28)
    $pct = [double]$dows[$d][3]
    $dw = [int]([Math]::Max(6, ($pct / 22.0) * 410.0))
    $g.FillRectangle($dows[$d][5], 280, $dy + 12, $dw, 26)
    $g.DrawString("£$($dows[$d][2].ToString('N2')) ($pct%)", $lblBoldFont, $darkBrush, 290 + $dw, $dy + 15)
    $g.DrawString($dows[$d][4], $lblRegFont, $mutedBrush, 825, $dy + 16)
    $g.DrawLine($gridPen, 55, $dy + 52, 1180, $dy + 52)
}

# Visual 2D: Hour-of-Day & Shift Slot Sales Distribution (X=1220, Y=868, W=1140, H=535)
Draw-CardFrame -x 1220 -y 868 -w 1140 -h 535 -title "4. HOUR-OF-DAY & SHIFT SLOT SALES DISTRIBUTION (06:00 TO 21:00)" -hBrush $amberBrush

$hours = @(
    @("08:00 Morning", 995, 513902.73, 2.72, $midBlueBrush),
    @("09:00 Morning", 2720, 1506859.16, 7.96, $midBlueBrush),
    @("10:00 Peak AM", 4563, 2361908.68, 12.48, $tealBrush),
    @("11:00 Peak AM", 4837, 2353216.81, 12.43, $tealBrush),
    @("12:00 #1 Peak Hour", 6368, 2742017.18, 14.49, $greenBrush),
    @("13:00 Peak PM", 5638, 2410573.28, 12.74, $tealBrush),
    @("14:00 Peak PM", 4974, 2175220.64, 11.49, $tealBrush),
    @("15:00 Peak PM", 4487, 2186729.49, 11.55, $tealBrush),
    @("16:00 Late PM", 2628, 1419269.16, 7.50, $midBlueBrush),
    @("17:00-20:00 Eve", 2229, 1185286.60, 6.26, $amberBrush)
)
for ($h = 0; $h -lt $hours.Count; $h++) {
    $hy = 932 + ($h * 45)
    $g.DrawString($hours[$h][0], $lblBoldFont, $darkBrush, 1245, $hy + 4)
    $g.DrawString("$($hours[$h][1].ToString('N0')) ord", $monoFont, $mutedBrush, 1435, $hy + 4)
    $hpct = [double]$hours[$h][3]
    $hw = [int](($hpct / 16.0) * 420.0)
    $g.FillRectangle($hours[$h][4], 1555, $hy + 3, $hw, 22)
    $g.DrawString("£$($hours[$h][2].ToString('N2')) ($hpct%)", $lblBoldFont, $darkBrush, 1565 + $hw, $hy + 4)
    $g.DrawLine($gridPen, 1240, $hy + 35, 2340, $hy + 35)
}

$bmp.Save("__OUT_DOC__", [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Save("__OUT_SHOT__", [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
"""

PAGE3_SCRIPT = POWERSHELL_COMMON_HEADER + r"""
$g.DrawString("POWER BI PAGE 3 — CUSTOMER INTELLIGENCE & RFM SEGMENTATION DASHBOARD", $titleFont, $whiteBrush, 40, 18)
$g.DrawString("5,832 Scored Positive-Net Registered Buyers (£16,361,584.88 Net) | 6 RFM Tiers | Repeat vs New Analysis | High-Value At-Risk Watchlist", $subFont, $mutedNavBrush, 42, 62)

Draw-SlicerBar -activePage 3

$p3Kpis = @(
    @("SCORED REGISTERED BUYERS", "5,832", "5,875 Layer 3 Reg IDs (43 Non-Positive)", $blueBrush),
    @("VIP SEGMENT REVENUE SHARE", "69.73%", "1,327 VIPs (22.75%) drive £11,409,139", $tealBrush),
    @("REPEAT CUSTOMER RATE %", "72.35%", "4,234 Repeat vs 1,618 One-Time Buyers", $greenBrush),
    @("ANNUAL RETENTION (10->11)", "63.16%", "2,656 of 4,205 2010 Buyers Retained", $purpleBrush),
    @("AT-RISK SEGMENT EXPOSURE", "£1,327,833", "476 High-Value Accounts (Avg R: 358.7d)", $amberBrush),
    @("REPEAT LTV MULTIPLIER", "11.1x Higher", "Repeat Avg £3,735.81 vs 1-Time £335.37", $midBlueBrush)
)
Draw-KpiRibbon -kpis $p3Kpis

# Visual 3A: RFM Segmentation (X=40, Y=318, W=1220, H=530)
Draw-CardFrame -x 40 -y 318 -w 1220 -h 530 -title "1. RFM CUSTOMER SEGMENTATION: % OF BUYERS VS. % OF REGISTERED NET REVENUE" -hBrush $blueBrush

$rfms = @(
    @("1. VIP (R>=4, F>=4, M>=4)", "1,327 buyers", 22.75, 69.73, "£11,409,138.60", "Avg R: 20.1d | F: 16.56 | M: £8,598", $tealBrush),
    @("2. Loyal (R>=3, F>=3, M>=3)", "1,157 buyers", 19.84, 15.22, "£2,490,944.06", "Avg R: 73.8d | F:  5.78 | M: £2,153", $midBlueBrush),
    @("3. At Risk (R<=2, F/M>=4)", "476 buyers", 8.16, 8.12, "£1,327,832.69", "Avg R: 358.7d| F:  6.31 | M: £2,790", $amberBrush),
    @("4. New (R>=4, F=1)", "165 buyers", 2.83, 0.19, "£31,689.06", "Avg R: 29.5d | F:  1.00 | M:   £192", $greenBrush),
    @("5. Potential Loyal (R>=3)", "724 buyers", 12.41, 2.21, "£360,936.10", "Avg R: 64.4d | F:  2.19 | M:   £499", $purpleBrush),
    @("6. Lost (R<=2, Low F & M)", "1,983 buyers", 34.00, 4.53, "£741,044.37", "Avg R: 420.8d| F:  1.59 | M:   £374", $redBrush)
)
for ($i = 0; $i -lt $rfms.Count; $i++) {
    $ry = 385 + ($i * 74)
    $g.DrawString($rfms[$i][0], $lblBoldFont, $darkBrush, 60, $ry + 4)
    $g.DrawString($rfms[$i][1], $lblRegFont, $mutedBrush, 60, $ry + 26)
    $cW = [int]([Math]::Max(8, ([double]$rfms[$i][2] / 75.0) * 440.0))
    $rW = [int]([Math]::Max(8, ([double]$rfms[$i][3] / 75.0) * 440.0))
    $g.FillRectangle($slateBrush, 300, $ry + 4, $cW, 18)
    $g.DrawString("$($rfms[$i][2])% buyers", $lblRegFont, $darkBrush, 308 + $cW, $ry + 4)
    $g.FillRectangle($rfms[$i][6], 300, $ry + 26, $rW, 22)
    $g.DrawString("$($rfms[$i][3])% Rev ($($rfms[$i][4]))", $lblBoldFont, $darkBrush, 308 + $rW, $ry + 28)
    $g.DrawString($rfms[$i][5], $monoFont, $mutedBrush, 955, $ry + 16)
    $g.DrawLine($gridPen, 55, $ry + 62, 1240, $ry + 62)
}

# Visual 3B: Repeat vs New / One-Time Customers & Cohort Retention (X=1280, Y=318, W=1080, H=530)
Draw-CardFrame -x 1280 -y 318 -w 1080 -h 530 -title "2. REPEAT VS. NEW / ONE-TIME CUSTOMERS & COHORT RETENTION METRICS" -hBrush $tealBrush

$repRows = @(
    @("Repeat Registered Customers (>= 2 Orders)", "4,234 Buyers (72.35%)", "34,976 Orders", "£15,817,407.62 Net", "£3,735.81 LTV / Buyer"),
    @("One-Time Registered Customers (1 Order)", "1,618 Buyers (27.65%)", " 1,618 Orders", "£542,627.80 Net", "  £335.37 LTV / Buyer"),
    @("Unregistered Guest Checkout Pool (ID = 0)", "Surrogate Pool (BR-05)", " 2,922 Orders", "£2,568,806.36 Net", "  £879.13 Net / Order"),
    @("2010 -> 2011 Retained Customer Cohort", "2,656 of 4,205 Buyers", "63.16% Retained", "Core Recurring Base", "1,549 Churned in 2010"),
    @("2011 Newly Acquired Registered Cohort", "1,537 New 2011 Buyers", "36.47% of 2011", "Onboarding Pipeline", "Target 35% 2nd-Order"),
    @("Top 1% Pareto Customer Concentration", "58 B2B Whale Accounts", "31.05% of Reg", "£5,080,970.98 Net", "£87,602.95 Avg Spend"),
    @("Top 20% Pareto Customer Concentration", "1,166 Top Quintile", "76.70% of Reg", "£12,548,577.16 Net", "£10,762.07 Avg Spend")
)
for ($r = 0; $r -lt $repRows.Count; $r++) {
    $ry2 = 388 + ($r * 62)
    $g.DrawString($repRows[$r][0], $lblBoldFont, $darkBrush, 1300, $ry2)
    $g.DrawString("$($repRows[$r][1])   |   $($repRows[$r][2])   |   $($repRows[$r][3])   |   $($repRows[$r][4])", $monoFont, $tealBrush, 1300, $ry2 + 24)
    $g.DrawLine($gridPen, 1295, $ry2 + 52, 2340, $ry2 + 52)
}

# Visual 3C: Top 10 VIP Customers Leaderboard (X=40, Y=868, W=1220, H=535)
Draw-CardFrame -x 40 -y 868 -w 1220 -h 535 -title "3. TOP 10 REGISTERED VIP CUSTOMERS LEADERBOARD (LIFETIME NET SPEND)" -hBrush $greenBrush

$vips = @(
    @("#1  18102", "United Kingdom", "145 ord", "1d rec", "£580,987", "£578,408.64", "£4,006.81", "RFM 555 (VIP)"),
    @("#2  14646", "Netherlands", "145 ord", "2d rec", "£526,752", "£523,202.74", "£3,632.77", "RFM 555 (VIP)"),
    @("#3  14156", "EIRE", "144 ord", "10d rec", "£303,070", "£297,775.01", "£2,104.65", "RFM 555 (VIP)"),
    @("#4  14911", "EIRE", "373 ord", "2d rec", "£272,253", "£258,522.43", "  £729.90", "RFM 555 (VIP)"),
    @("#5  17450", "United Kingdom", " 51 ord", "9d rec", "£244,784", "£233,643.91", "£4,799.69", "RFM 555 (VIP)"),
    @("#6  13694", "United Kingdom", "143 ord", "4d rec", "£195,641", "£190,391.50", "£1,368.12", "RFM 555 (VIP)"),
    @("#7  17511", "United Kingdom", " 60 ord", "3d rec", "£172,133", "£168,504.44", "£2,868.88", "RFM 555 (VIP)"),
    @("#8  12415", "Australia", " 24 ord", "25d rec", "£144,033", "£143,107.02", "£6,001.39", "RFM 455 (VIP)"),
    @("#9  16684", "United Kingdom", " 55 ord", "5d rec", "£147,143", "£141,530.29", "£2,675.32", "RFM 555 (VIP)"),
    @("#10 15061", "United Kingdom", "127 ord", "4d rec", "£126,388", "£124,982.13", "  £995.18", "RFM 555 (VIP)")
)
for ($v = 0; $v -lt $vips.Count; $v++) {
    $vy = 932 + ($v * 45)
    $g.DrawString($vips[$v][0], $lblBoldFont, $darkBrush, 60, $vy + 4)
    $g.DrawString($vips[$v][1], $lblRegFont, $darkBrush, 185, $vy + 4)
    $g.DrawString("$($vips[$v][2]) | $($vips[$v][3]) | Gross $($vips[$v][4]) | Net $($vips[$v][5]) | AOV $($vips[$v][6]) | $($vips[$v][7])", $monoFont, $darkBrush, 355, $vy + 4)
    $g.DrawLine($gridPen, 55, $vy + 35, 1240, $vy + 35)
}

# Visual 3D: High-Value At-Risk Customers Watchlist (X=1280, Y=868, W=1080, H=535)
Draw-CardFrame -x 1280 -y 868 -w 1080 -h 535 -title "4. HIGH-VALUE AT-RISK CUSTOMERS WATCHLIST (>90 DAYS INACTIVE, >=£13K SPEND)" -hBrush $redBrush

$risks = @(
    @("16754", "United Kingdom", "29 ord", "373d inactive", "£54,692.82 Net", "RFM 255 | Urgent Call + Return Audit"),
    @("13093", "United Kingdom", "55 ord", "276d inactive", "£53,283.30 Net", "RFM 255 | Executive Win-Back Sprint"),
    @("17850", "United Kingdom", "155 ord", "373d inactive", "£50,407.77 Net", "RFM 255 | Priority Account Recovery"),
    @("13902", "Denmark (Nordic)", " 5 ord", "633d inactive", "£30,375.26 Net", "RFM 145 | 47.9% of Denmark Sales!"),
    @("13802", "United Kingdom", "19 ord", "139d inactive", "£25,491.56 Net", "RFM 355 | Early-Warning Slipping VIP"),
    @("12482", "Sweden (Nordic)", "27 ord", "577d inactive", "£21,941.72 Net", "RFM 155 | Nordic Trade Reactivation"),
    @("13027", "United Kingdom", "19 ord", "114d inactive", "£17,143.20 Net", "RFM 355 | Missed Q4 Peak — Call Now"),
    @("15808", "United Kingdom", "21 ord", "307d inactive", "£17,038.95 Net", "RFM 255 | 10% Restocking Credit Offer"),
    @("16553", "United Kingdom", "33 ord", "164d inactive", "£16,500.12 Net", "RFM 355 | Early-Warning Slipping VIP"),
    @("16180", "United Kingdom", "13 ord", "101d inactive", "£16,170.27 Net", "RFM 355 | Early-Warning Slipping VIP")
)
for ($k = 0; $k -lt $risks.Count; $k++) {
    $ky = 932 + ($k * 45)
    $g.DrawString("ID #" + $risks[$k][0], $lblBoldFont, $redBrush, 1300, $ky + 4)
    $g.DrawString($risks[$k][1], $lblRegFont, $darkBrush, 1415, $ky + 4)
    $g.DrawString("$($risks[$k][2]) | $($risks[$k][3]) | $($risks[$k][4]) | $($risks[$k][5])", $monoFont, $darkBrush, 1585, $ky + 4)
    $g.DrawLine($gridPen, 1295, $ky + 35, 2340, $ky + 35)
}

$bmp.Save("__OUT_DOC__", [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Save("__OUT_SHOT__", [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
"""

PAGE4_SCRIPT = POWERSHELL_COMMON_HEADER + r"""
$g.DrawString("POWER BI PAGE 4 — PRODUCT PORTFOLIO, CANCELLATION FORENSICS & OPERATIONS DASHBOARD", $titleFont, $whiteBrush, 40, 18)
$g.DrawString("4,738 Commercial Merchandise SKUs | 4-Quadrant Matrix | Low-Performing & High-Cancellation SKUs | Action-Required Exception Table", $subFont, $mutedNavBrush, 42, 62)

Draw-SlicerBar -activePage 4

$p4Kpis = @(
    @("CORE STARS (Q1) REV SHARE", "89.98%", "1,953 SKUs (41.51%) drive £17,031,323", $tealBrush),
    @("CLASS A PARETO (TOP 80%)", "1,037 SKUs", "22.04% of Catalog = £15,140,029 Net", $blueBrush),
    @("DEAD STOCK RATIONALIZE (Q4)", "1,954 SKUs", "41.53% of Catalog = Only 3.21% (£607k)", $redBrush),
    @("WHALE ORDER CANCELLATIONS", "£245,949", "2 Orders (23843 & 23166) = 34.3% of Returns", $amberBrush),
    @("WAREHOUSE DAMAGE WRITE-OFFS", "-569,314 Units", "3,393 Layer 2 Ops Adjustment Lines (£0)", $purpleBrush),
    @("NON-MERCH FEES SEPARATED", "-£71,902 Net", "5,768 Layer 2 Finance Lines (BR-04)", $midBlueBrush)
)
Draw-KpiRibbon -kpis $p4Kpis

# Visual 4A: 4-Quadrant Matrix & Top Products (X=40, Y=318, W=1160, H=500)
Draw-CardFrame -x 40 -y 318 -w 1160 -h 500 -title "1. TOP PRODUCTS & 4-QUADRANT PORTFOLIO MATRIX (NTILE(2) MEDIAN SPLIT)" -hBrush $blueBrush

$qMatrix = @(
    @("Q1: High Rev / High Vol (Core Stars)", "1,953 SKUs (41.51%)", "9,962,089 units (89.7%)", "£17,031,323.00 (89.98%)", "ASP £1.76 | Ring-fence Q4 stock"),
    @("Q2: High Rev / Low Vol (Premium Anchors)", "  399 SKUs ( 8.48%)", "  151,193 units ( 1.4%)", "£1,014,922.62 ( 5.36%)", "ASP £6.94 | Selective VIP depth"),
    @("Q3: Low Rev / High Vol (Traffic Builders)", "  399 SKUs ( 8.48%)", "  694,917 units ( 6.3%)", "  £274,441.95 ( 1.45%)", "ASP £0.42 | Enforce 12-24x MOQ"),
    @("Q4: Low Rev / Low Vol (Dead Stock Pool)", "1,954 SKUs (41.53%)", "  298,214 units ( 2.7%)", "  £607,275.76 ( 3.21%)", "ASP £2.11 | Prune bottom 1,500"),
    @("Top Star #1: 22423 REGENCY CAKESTAND", "3,918 orders", "25,028 net units", "  £314,045.02 Net Rev", "ASP £12.49 | 5.00% Cancel Rate"),
    @("Top Star #2: 85123A WHITE HEART T-LIGHT", "5,464 orders", "91,082 net units", "  £251,781.63 Net Rev", "ASP  £2.76 | 3.59% Cancel Rate"),
    @("Top Star #3: 85099B JUMBO BAG RETROSPOT", "4,013 orders", "95,963 net units", "  £180,512.16 Net Rev", "ASP  £1.88 | +2.26% YoY Growth"),
    @("Top Star #4: 47566 PARTY BUNTING", "2,674 orders", "27,915 net units", "  £147,079.73 Net Rev", "ASP  £5.26 | +96.21% YoY Surge")
)
for ($q = 0; $q -lt $qMatrix.Count; $q++) {
    $qy2 = 380 + ($q * 52)
    $g.DrawString($qMatrix[$q][0], $lblBoldFont, $darkBrush, 60, $qy2 + 4)
    $g.DrawString("$($qMatrix[$q][1]) | $($qMatrix[$q][2]) | $($qMatrix[$q][3]) | $($qMatrix[$q][4])", $monoFont, $darkBrush, 455, $qy2 + 4)
    $g.DrawLine($gridPen, 55, $qy2 + 40, 1180, $qy2 + 40)
}

# Visual 4B: Low-Performing Dead Stock & Declining Flagships (X=1220, Y=318, W=1140, H=500)
Draw-CardFrame -x 1220 -y 318 -w 1140 -h 500 -title "2. LOW-PERFORMING DEAD STOCK & DECLINING FLAGSHIP SKUS (2010 -> 2011 DROP)" -hBrush $amberBrush

$lowProds = @(
    @("85123A WHITE HANGING HEART T-LIGHT", "2010: £144,723 -> 2011: £89,913", "-£54,810 (-37.87%)", "Flagship Erosion — Bundle with 21733 Red Heart"),
    @("22423  REGENCY CAKESTAND 3 TIER", "2010: £176,308 -> 2011: £137,737", "-£38,570 (-21.88%)", "Flagship Erosion — Bundle with 22699 Teacup"),
    @("84347  ROTATING SILVER ANGELS HLDR", "2010:  £46,945 -> 2011:  £19,676", "-£27,269 (-58.09%)", "Steep Decline — Cut safety stock by 50%"),
    @("21843  RED RETROSPOT CAKE STAND", "2010:  £38,424 -> 2011:  £16,995", "-£21,430 (-55.77%)", "Cannibalized by 22423 — Reduce reorder qty"),
    @("37503  TEA TIME CAKE STAND GIFT BOX", "2010:  £20,654 -> 2011:      £0", "-£20,654 (-100.0%)", "Discontinued in 2011 — Purge inactive ERP code"),
    @("48138  DOORMAT UNION FLAG", "2010:  £42,842 -> 2011:  £23,795", "-£19,047 (-44.46%)", "Aging Motif — Refresh seasonal doormat line"),
    @("Dead Stock: 35930 PINK HEART DECO", "1 order | 1 unit over 24 months", "£0.38 Net Revenue", "Class C Bottom Tail — Immediate Delist"),
    @("Dead Stock: 84205C GINGER CAT CARD", "1 order | 2 units over 24 months", "£0.38 Net Revenue", "Class C Bottom Tail — Immediate Delist")
)
for ($l = 0; $l -lt $lowProds.Count; $l++) {
    $ly = 380 + ($l * 52)
    $g.DrawString($lowProds[$l][0], $lblBoldFont, $darkBrush, 1240, $ly + 4)
    $g.DrawString("$($lowProds[$l][1]) | $($lowProds[$l][2]) | $($lowProds[$l][3])", $monoFont, $redBrush, 1605, $ly + 4)
    $g.DrawLine($gridPen, 1235, $ly + 40, 2340, $ly + 40)
}

# Visual 4C: High-Cancellation Products (X=40, Y=838, W=1160, H=565)
Draw-CardFrame -x 40 -y 838 -w 1160 -h 565 -title "3. HIGH-CANCELLATION PRODUCTS (WHALE ANOMALIES VS. CHRONIC DEFECT SKUS)" -hBrush $redBrush

$cancProds = @(
    @("23843  PAPER CRAFT , LITTLE BIRDIE", "1 comp / 1 canc", "Gross: £168,470 | Canc: £168,470", "100.00%", "Whale Order Cancel (Cust #16446)"),
    @("23166  MEDIUM CERAMIC STORAGE JAR", "247 comp / 10 canc", "Gross:  £81,701 | Canc:  £77,480", " 94.83%", "Whale Order Cancel (Cust #12346)"),
    @("79323W WHITE CHERRY LIGHTS", "349 comp / 124 canc", "Gross:  £18,049 | Canc:   £6,421", " 35.58%", "Chronic Electrical Defect — QA Hold"),
    @("79323P PINK CHERRY LIGHTS", "265 comp / 86 canc", "Gross:  £13,788 | Canc:   £4,021", " 29.17%", "Chronic Electrical Defect — QA Hold"),
    @("21108  FAIRY CAKE FLANNEL ASSORTED", "613 comp / 4 canc", "Gross:  £25,407 | Canc:   £6,614", " 26.03%", "B2B Batch Return — Check Dye Lot"),
    @("21735  TWO DOOR CURIO CABINET", "262 comp / 37 canc", "Gross:  £11,113 | Canc:   £2,536", " 22.82%", "Fragile Wood/Glass Transit Breakage"),
    @("22655  VINTAGE RED KITCHEN CABINET", " 53 comp / 10 canc", "Gross:  £12,845 | Canc:   £2,321", " 18.07%", "Fragile Cabinet Transit Breakage"),
    @("22273  FELTCRAFT DOLL MOLLY", "810 comp / 8 canc", "Gross:  £20,151 | Canc:   £3,563", " 17.68%", "Batch Order Cancellation Review"),
    @("22191  IVORY DINER WALL CLOCK", "620 comp / 22 canc", "Gross:  £16,216 | Canc:   £2,704", " 16.67%", "Clock Mechanism / Glass Damage"),
    @("71477  COLOUR GLASS STAR T-LIGHT", "809 comp / 67 canc", "Gross:  £44,681 | Canc:   £7,164", " 16.03%", "Fragile Glass — Upgrade Foam Insert")
)
for ($cp = 0; $cp -lt $cancProds.Count; $cp++) {
    $cpy = 900 + ($cp * 49)
    $g.DrawString($cancProds[$cp][0], $lblBoldFont, $darkBrush, 58, $cpy + 4)
    $g.DrawString("$($cancProds[$cp][1]) | $($cancProds[$cp][2]) | Loss: $($cancProds[$cp][3]) | $($cancProds[$cp][4])", $monoFont, $darkBrush, 390, $cpy + 4)
    $g.DrawLine($gridPen, 55, $cpy + 39, 1180, $cpy + 39)
}

# Visual 4D: Action-Required Operational Exception Table (X=1220, Y=838, W=1140, H=565)
Draw-CardFrame -x 1220 -y 838 -w 1140 -h 565 -title "4. CONSOLIDATED ACTION-REQUIRED OPERATIONAL EXCEPTION TABLE" -hBrush $tealBrush

$actions = @(
    @("ACT-01 [CRITICAL]", "SKU 23843 & 23166 (£245.9k Returns)", "Sales Ops / ERP", "Enforce 24h B2B pre-dispatch verification hold on single orders > £5,000."),
    @("ACT-02 [CRITICAL]", "SKU 79323W & 79323P (35.6% / 29.2%)", "Supplier QA Team", "Quarantine Cherry Lights batch & require vendor electrical defect credit."),
    @("ACT-03 [HIGH]", "SKU 85123A (-37.9%) & 22423 (-21.9%)", "Merchandising", "Launch 'Complete the Collection' co-purchase bundles to arrest flagship drop."),
    @("ACT-04 [HIGH]", "1,954 Dead Stock SKUs (3.21% Rev)", "Inventory / Buyers", "Freeze reorders on bottom 1,500 Class-C SKUs & liquidate via clearance boxes."),
    @("ACT-05 [HIGH]", "399 Traffic Builders (ASP £0.42)", "B2B Pricing / Web", "Enforce case-pack Minimum Order Quantities (MOQ 12-24 units) on sub-£1 SKUs."),
    @("ACT-06 [CRITICAL]", "476 At-Risk Buyers (£1.33M Exposure)", "Key Account Mgrs", "Execute 14-day win-back calls starting with #16754 (£54.7k) & #13093 (£53.3k)."),
    @("ACT-07 [MEDIUM]", "SKU 71477 & 21735 (Fragile Breakage)", "Warehouse Packing", "Upgrade double-wall corrugated cartons & foam inserts on glass/cabinet SKUs."),
    @("ACT-08 [MEDIUM]", "3,393 Unpriced Write-Offs (-569k u)", "Warehouse Ops", "Replace free-text damage notes ('?', 'wet', 'smashed') with ERP reason codes."),
    @("ACT-09 [HIGH]", "£2.57M Guest Checkout Pool (ID=0)", "Digital / CRM", "Add 5% B2B trade registration discount prompt at checkout to capture IDs."),
    @("ACT-10 [HIGH]", "NL (95.8% 1 Buyer) & AU (86.1% 1 Buyer)", "Export Director", "Lock in multi-year master distributor contracts with #14646 (NL) & #12415 (AU).")
)
for ($a = 0; $a -lt $actions.Count; $a++) {
    $ay = 900 + ($a * 49)
    $bCol = if ($actions[$a][0].Contains("CRITICAL")) { $redBrush } elseif ($actions[$a][0].Contains("HIGH")) { $amberBrush } else { $tealBrush }
    $g.DrawString($actions[$a][0], $lblBoldFont, $bCol, 1238, $ay + 4)
    $g.DrawString($actions[$a][1], $lblBoldFont, $darkBrush, 1410, $ay + 4)
    $g.DrawString("[" + $actions[$a][2] + "] " + $actions[$a][3], $lblRegFont, $darkBrush, 1745, $ay + 4)
    $g.DrawLine($gridPen, 1235, $ay + 39, 2340, $ay + 39)
}

$bmp.Save("__OUT_DOC__", [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Save("__OUT_SHOT__", [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
"""


def render_page(page_num: int, ps_template: str, filename: str) -> None:
    doc_path = DOC_DIR / filename
    shot_path = SHOT_DIR / filename
    script = ps_template.replace("__OUT_DOC__", str(doc_path)).replace(
        "__OUT_SHOT__", str(shot_path)
    )
    subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
        capture_output=True,
        text=True,
        check=True,
    )
    print(f"[PBI-PNG] Rendered Page {page_num} -> {shot_path.name} ({shot_path.stat().st_size:,} bytes)")


def generate_all_dashboard_pages() -> None:
    print("=" * 88)
    print("STARTING PHASE 21 — RENDERING 4 POWER BI DASHBOARD PAGE PREVIEWS (2400x1440 PNG)")
    print("=" * 88)
    render_page(1, PAGE1_SCRIPT, "PowerBI_Page1_Executive_Dashboard.png")
    render_page(2, PAGE2_SCRIPT, "PowerBI_Page2_Sales_Dashboard.png")
    render_page(3, PAGE3_SCRIPT, "PowerBI_Page3_Customer_Dashboard.png")
    render_page(4, PAGE4_SCRIPT, "PowerBI_Page4_Product_Operations_Dashboard.png")
    print("[PBI-PNG] Successfully rendered all 4 Power BI Dashboard pages to screenshots/ and documentation/.")


if __name__ == "__main__":
    generate_all_dashboard_pages()
