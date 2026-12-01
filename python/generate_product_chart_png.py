"""
generate_product_chart_png.py — High-Resolution Product Portfolio & 4-Quadrant Matrix PNG Generator
Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)
Phase 18: Product & Merchandising Analysis

Uses Windows .NET System.Drawing (via PowerShell bridge) to render a crisp 2400x1480
visual dashboard chart summarizing:
  1. Product Catalog & Merchandising Headline KPI Cards
  2. 4-Quadrant Product Performance Matrix (High/Low Revenue x High/Low Volume)
  3. ABC Pareto 80/15/5 Concentration & Empirical NTILE(2) Median Cutoffs
  4. Top Revenue Drivers vs. High-Cancellation Defect Watchlist
  5. Quadrant-by-Quadrant Merchandising & Supply Chain Action Playbook

Outputs:
  - documentation/Product_Portfolio_Matrix_Chart.png
  - screenshots/Product_Portfolio_Matrix_Chart.png
"""

import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DOC_PROD_PNG = BASE_DIR / "documentation" / "Product_Portfolio_Matrix_Chart.png"
SCREENSHOT_PROD_PNG = BASE_DIR / "screenshots" / "Product_Portfolio_Matrix_Chart.png"

POWERSHELL_DRAW_SCRIPT = r"""
Add-Type -AssemblyName System.Drawing

$width = 2400
$height = 1480
$bmp = New-Object System.Drawing.Bitmap($width, $height)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::ClearTypeGridFit

# Background
$bgBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(241, 245, 249))
$g.FillRectangle($bgBrush, 0, 0, $width, $height)

# Top Header Banner
$bannerBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(15, 23, 42))
$g.FillRectangle($bannerBrush, 0, 0, $width, 115)

$titleFont = New-Object System.Drawing.Font("Segoe UI", 23, [System.Drawing.FontStyle]::Bold)
$subFont = New-Object System.Drawing.Font("Segoe UI", 12.5, [System.Drawing.FontStyle]::Regular)
$whiteBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::White)
$mutedBannerBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(148, 163, 184))

$g.DrawString("PHASE 18: PRODUCT PORTFOLIO & 4-QUADRANT PERFORMANCE MATRIX DASHBOARD", $titleFont, $whiteBrush, 40, 20)
$g.DrawString("5,131 Canonical StockCodes | 4,738 Layer 3 Active Merchandise SKUs (4,705 Positive-Net Scored) | 28 Non-Merchandise Codes Separated per BR-04", $subFont, $mutedBannerBrush, 42, 68)

# Common Brushes & Fonts
$cardBg = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::White)
$shadowBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(20, 15, 23, 42))
$borderPen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(203, 213, 225), 1.5)
$gridPen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(226, 232, 240), 1)
$darkBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(15, 23, 42))
$mutedBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(100, 116, 139))

$kpiTitleFont = New-Object System.Drawing.Font("Segoe UI", 10.5, [System.Drawing.FontStyle]::Bold)
$kpiValFont = New-Object System.Drawing.Font("Segoe UI", 21, [System.Drawing.FontStyle]::Bold)
$kpiSubFont = New-Object System.Drawing.Font("Segoe UI", 9.5, [System.Drawing.FontStyle]::Regular)
$secTitleFont = New-Object System.Drawing.Font("Segoe UI", 14, [System.Drawing.FontStyle]::Bold)
$lblBoldFont = New-Object System.Drawing.Font("Segoe UI", 10.5, [System.Drawing.FontStyle]::Bold)
$lblRegFont = New-Object System.Drawing.Font("Segoe UI", 10, [System.Drawing.FontStyle]::Regular)
$monoFont = New-Object System.Drawing.Font("Consolas", 10, [System.Drawing.FontStyle]::Bold)

# ==============================================================================
# 1. TOP KPI CARDS (6 Cards across Y=135, H=122)
# ==============================================================================
$kpis = @(
    @("ACTIVE MERCHANDISE SKUS", "4,738", "4,705 Positive-Net + 33 Non-Positive", [System.Drawing.Color]::FromArgb(30, 64, 175)),
    @("CORE STARS REVENUE SHARE", "89.98%", "1,953 SKUs (41.51%) drive £17.03M Net", [System.Drawing.Color]::FromArgb(15, 118, 110)),
    @("CLASS A PARETO (TOP 80% REV)", "1,037 SKUs", "22.04% of SKUs drive £15,140,029 Net", [System.Drawing.Color]::FromArgb(21, 128, 61)),
    @("DEAD STOCK RATIONALIZE POOL", "1,954 SKUs", "41.53% of SKUs drive only 3.21% (£607k)", [System.Drawing.Color]::FromArgb(225, 29, 72)),
    @("#1 REVENUE CHAMPION SKU", "£314,045", "22423 REGENCY CAKESTAND 3 TIER", [System.Drawing.Color]::FromArgb(109, 40, 217)),
    @("WEIGHTED MERCHANDISE ASP", "£1.76 / unit", "11,188,044 Gross Units (£19.64M Gross)", [System.Drawing.Color]::FromArgb(180, 83, 9))
)

$cardW = 372
$cardH = 122
$startX = 40
for ($i = 0; $i -lt $kpis.Count; $i++) {
    $cx = $startX + ($i * ($cardW + 17))
    $cy = 135
    $accentColor = $kpis[$i][3]
    $accentBrush = New-Object System.Drawing.SolidBrush($accentColor)

    $g.FillRectangle($shadowBrush, $cx + 4, $cy + 4, $cardW, $cardH)
    $g.FillRectangle($cardBg, $cx, $cy, $cardW, $cardH)
    $g.FillRectangle($accentBrush, $cx, $cy, 8, $cardH)
    $g.DrawRectangle($borderPen, $cx, $cy, $cardW, $cardH)

    $g.DrawString($kpis[$i][0], $kpiTitleFont, $mutedBrush, $cx + 20, $cy + 14)
    $g.DrawString($kpis[$i][1], $kpiValFont, $accentBrush, $cx + 18, $cy + 40)
    $g.DrawString($kpis[$i][2], $kpiSubFont, $darkBrush, $cx + 20, $cy + 90)
}

# ==============================================================================
# 2. LEFT PANEL: 4-QUADRANT PRODUCT PERFORMANCE MATRIX (X=40, Y=278, W=1360, H=630)
# ==============================================================================
$p1X = 40; $p1Y = 278; $p1W = 1360; $p1H = 630
$g.FillRectangle($shadowBrush, $p1X + 5, $p1Y + 5, $p1W, $p1H)
$g.FillRectangle($cardBg, $p1X, $p1Y, $p1W, $p1H)
$g.DrawRectangle($borderPen, $p1X, $p1Y, $p1W, $p1H)

$pHeaderBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(30, 64, 175))
$g.FillRectangle($pHeaderBrush, $p1X, $p1Y, $p1W, 56)
$g.DrawString("1. 4-QUADRANT PRODUCT PERFORMANCE MATRIX: % OF ACTIVE SKUS VS. % OF NET REVENUE", $secTitleFont, $whiteBrush, $p1X + 20, $p1Y + 14)

$skuBarBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(148, 163, 184))
$q1Brush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(15, 118, 110))
$q2Brush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(37, 99, 235))
$q3Brush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(217, 119, 6))
$q4Brush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(225, 29, 72))

$g.FillRectangle($skuBarBrush, $p1X + 25, $p1Y + 72, 22, 14)
$g.DrawString("Top Bar: % Share of Scored Positive-Net SKUs (N = 4,705)", $lblBoldFont, $darkBrush, $p1X + 55, $p1Y + 69)
$g.FillRectangle($q1Brush, $p1X + 530, $p1Y + 72, 22, 14)
$g.DrawString("Bottom Bar: % Share of Positive Net Revenue (£18,927,963.33)", $lblBoldFont, $darkBrush, $p1X + 560, $p1Y + 69)

$quads = @(
    @("Q1: High Rev / High Vol", "Core Stars (1,953 SKUs)", 41.51, 89.98, "£17,031,323.00", "9,962,089 Gross Units (89.70% Vol) | ASP: £1.76", $q1Brush),
    @("Q2: High Rev / Low Vol", "Premium Anchors (399 SKUs)", 8.48, 5.36, "£1,014,922.62", "151,193 Gross Units (1.36% Vol)   | ASP: £6.94", $q2Brush),
    @("Q3: Low Rev / High Vol", "Traffic Builders (399 SKUs)", 8.48, 1.45, "£274,441.95", "694,917 Gross Units (6.26% Vol)   | ASP: £0.42", $q3Brush),
    @("Q4: Low Rev / Low Vol", "Dead Stock (1,954 SKUs)", 41.53, 3.21, "£607,275.76", "298,214 Gross Units (2.69% Vol)   | ASP: £2.11", $q4Brush)
)

$chartLeft = $p1X + 265
$maxBarW = 630.0 # corresponds to 95%
$rowStart = $p1Y + 115
$rowHeight = 122

for ($i = 0; $i -lt $quads.Count; $i++) {
    $ry = $rowStart + ($i * $rowHeight)
    $qTitle = $quads[$i][0]
    $qSub = $quads[$i][1]
    $sPct = [double]$quads[$i][2]
    $rPct = [double]$quads[$i][3]
    $revStr = $quads[$i][4]
    $metaStr = $quads[$i][5]
    $qBrush = $quads[$i][6]

    $g.DrawLine($gridPen, $p1X + 20, $ry + $rowHeight - 10, $p1X + $p1W - 20, $ry + $rowHeight - 10)

    $g.DrawString($qTitle, $lblBoldFont, $darkBrush, $p1X + 22, $ry + 12)
    $g.DrawString($qSub, $lblRegFont, $mutedBrush, $p1X + 22, $ry + 38)

    # SKU % Bar
    $sW = [int]([Math]::Max(8, ($sPct / 95.0) * $maxBarW))
    $g.FillRectangle($skuBarBrush, $chartLeft, $ry + 10, $sW, 24)
    $g.DrawString("$sPct% of SKUs", $lblRegFont, $darkBrush, $chartLeft + $sW + 10, $ry + 12)

    # Revenue % Bar
    $rW = [int]([Math]::Max(8, ($rPct / 95.0) * $maxBarW))
    $g.FillRectangle($qBrush, $chartLeft, $ry + 42, $rW, 28)
    $g.DrawString("$rPct% of Net Rev ($revStr)", $lblBoldFont, $darkBrush, $chartLeft + $rW + 10, $ry + 46)

    # Sub-metrics line
    $g.DrawString($metaStr, $monoFont, $mutedBrush, $chartLeft, $ry + 78)
}

# ==============================================================================
# 3. RIGHT PANEL: ABC PARETO, MEDIAN THRESHOLDS & TOP SKUS (X=1420, Y=278, W=940, H=630)
# ==============================================================================
$p2X = 1420; $p2Y = 278; $p2W = 940; $p2H = 630
$g.FillRectangle($shadowBrush, $p2X + 5, $p2Y + 5, $p2W, $p2H)
$g.FillRectangle($cardBg, $p2X, $p2Y, $p2W, $p2H)
$g.DrawRectangle($borderPen, $p2X, $p2Y, $p2W, $p2H)

$p2HeaderBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(15, 118, 110))
$g.FillRectangle($p2HeaderBrush, $p2X, $p2Y, $p2W, 56)
$g.DrawString("2. ABC PARETO CONCENTRATION, NTILE(2) CUTOFFS & TOP SKUS", $secTitleFont, $whiteBrush, $p2X + 20, $p2Y + 14)

$g.DrawString("A. ABC Catalog Pareto Classification & Empirical NTILE(2) Median Cutoffs (4,705 SKUs)", $lblBoldFont, $darkBrush, $p2X + 20, $p2Y + 70)

$tblHeaderBg = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(241, 245, 249))
$g.FillRectangle($tblHeaderBg, $p2X + 20, $p2Y + 98, $p2W - 40, 30)
$aCols = @($p2X + 25, $p2X + 355, $p2X + 490, $p2X + 635, $p2X + 790)
$aHeaders = @("Catalog Tier / Threshold", "SKU Count", "% of SKUs", "Net Revenue (£)", "% of Net Rev")
for ($c = 0; $c -lt $aHeaders.Count; $c++) {
    $g.DrawString($aHeaders[$c], $lblBoldFont, $darkBrush, $aCols[$c], $p2Y + 104)
}

$aRows = @(
    @("Class A (Top 80% Pareto Drivers)", "1,037", "22.04%", "£15,140,029.08", "79.99%"),
    @("Class B (Middle 15% Contributors)", "1,257", "26.72%", "£2,841,199.22", "15.01%"),
    @("Class C (Bottom 5% Long-Tail)", "2,411", "51.24%", "£946,735.03", "5.00%"),
    @("NTILE(2) High-Revenue Half (H2)", "2,352", "49.99%", ">= £1,092.71 Net", "95.34%"),
    @("NTILE(2) High-Volume Half (H2)", "2,352", "49.99%", ">= 659 Gross Units", "91.43%")
)

for ($r = 0; $r -lt $aRows.Count; $r++) {
    $ay = $p2Y + 135 + ($r * 34)
    for ($c = 0; $c -lt $aRows[$r].Count; $c++) {
        $fUse = if ($c -eq 0) { $lblBoldFont } else { $monoFont }
        $g.DrawString($aRows[$r][$c], $fUse, $darkBrush, $aCols[$c], $ay)
    }
    $g.DrawLine($gridPen, $p2X + 20, $ay + 26, $p2X + $p2W - 20, $ay + 26)
}

$g.DrawString("B. Top 6 Revenue Champions vs. High-Cancellation Whale & Defect Watchlist", $lblBoldFont, $darkBrush, $p2X + 20, $p2Y + 318)
$g.FillRectangle($tblHeaderBg, $p2X + 20, $p2Y + 346, $p2W - 40, 30)
$tCols = @($p2X + 25, $p2X + 125, $p2X + 490, $p2X + 635, $p2X + 785)
$tHeaders = @("SKU", "Canonical Product Description", "Net Units", "Net Revenue (£)", "Cancel Loss %")
for ($c = 0; $c -lt $tHeaders.Count; $c++) {
    $g.DrawString($tHeaders[$c], $lblBoldFont, $darkBrush, $tCols[$c], $p2Y + 352)
}

$tRows = @(
    @("22423", "REGENCY CAKESTAND 3 TIER (#1 Rev)", "25,028", "£314,045.02", "5.00%"),
    @("85123A", "WHITE HANGING HEART T-LIGHT HOLDER (#2)", "91,082", "£251,781.63", "3.59%"),
    @("85099B", "JUMBO BAG RED RETROSPOT (#3 Rev/#2 Vol)", "95,963", "£180,512.16", "1.19%"),
    @("47566", "PARTY BUNTING (#4 Rev)", "27,915", "£147,079.73", "0.84%"),
    @("84077", "WW2 GLIDERS ASSTD DESIGNS (#1 Vol)", "104,435", "£24,083.93", "1.59%"),
    @("23843", "PAPER CRAFT LITTLE BIRDIE (Whale Cancel)", "0", "£0.00", "100.00% (£168k)"),
    @("23166", "MEDIUM CERAMIC STORAGE JAR (Whale Cancel)", "3,767", "£4,221.28", "94.83% (£77k)"),
    @("79323W", "WHITE CHERRY LIGHTS (Chronic Defect)", "2,324", "£11,627.62", "35.58% (124 ord)")
)

for ($r = 0; $r -lt $tRows.Count; $r++) {
    $ty = $p2Y + 382 + ($r * 30)
    for ($c = 0; $c -lt $tRows[$r].Count; $c++) {
        $fUse = if ($c -le 1) { $lblBoldFont } else { $monoFont }
        $g.DrawString($tRows[$r][$c], $fUse, $darkBrush, $tCols[$c], $ty)
    }
    $g.DrawLine($gridPen, $p2X + 20, $ty + 24, $p2X + $p2W - 20, $ty + 24)
}

# ==============================================================================
# 4. BOTTOM PANEL: MERCHANDISING, PRICING & SUPPLY CHAIN ACTION PLAYBOOK (X=40, Y=930, W=2320, H=510)
# ==============================================================================
$p3X = 40; $p3Y = 930; $p3W = 2320; $p3H = 510
$g.FillRectangle($shadowBrush, $p3X + 5, $p3Y + 5, $p3W, $p3H)
$g.FillRectangle($cardBg, $p3X, $p3Y, $p3W, $p3H)
$g.DrawRectangle($borderPen, $p3X, $p3Y, $p3W, $p3H)

$p3HeaderBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(15, 23, 42))
$g.FillRectangle($p3HeaderBrush, $p3X, $p3Y, $p3W, 56)
$g.DrawString("3. QUADRANT-BY-QUADRANT MERCHANDISING, INVENTORY & QUALITY ACTION PLAYBOOK", $secTitleFont, $whiteBrush, $p3X + 20, $p3Y + 14)

$playbooks = @(
    @("Q1: Core Stars (1,953 SKUs | £17.03M | 89.98% Rev)", "Rule: Net Rev >= £1,092.71 AND Gross Units >= 659", "Profile: Drives 89.98% of revenue and 89.70% of unit volume (9.96M units, weighted ASP £1.76). Anchored by 22423 (£314k), 85123A (£252k), 85099B (£181k).", "Action: Ring-fence Q4 buffer stock (Sep-Nov), automate ERP safety-stock reorder triggers, and investigate YoY drop on 85123A (-37.9%) and 22423 (-21.9%).", $q1Brush),
    @("Q2: Premium Anchors (399 SKUs | £1.01M | 5.36% Rev)", "Rule: Net Rev >= £1,092.71 AND Gross Units <= 657", "Profile: High-ticket items (weighted ASP £6.94 vs catalog £1.76) generating £2,543.67 avg net revenue per SKU on just 378.9 avg units (e.g., Cabinets, Doormats).", "Action: Maintain selective inventory depth to avoid capital tie-up, bundle with Core Stars for VIP/Loyal B2B buyers, and enforce reinforced transit packaging.", $q2Brush),
    @("Q3: Low Revenue / High Volume (399 SKUs | £274.4k | 1.45%)", "Rule: Net Rev <= £1,089.73 AND Gross Units >= 659", "Profile: Ultra-low-price consumables (weighted ASP £0.42) moving 694,917 gross units across thousands of picks but generating only £687.82 avg net revenue per SKU.", "Action: Enforce Minimum Order Quantities (case-pack MOQs of 12-24 units) or pre-pack into multi-item party/baking bundles so warehouse picking labor is profitable.", $q3Brush),
    @("Q4: Dead Stock / Rationalize (1,954 SKUs | £607.3k | 3.21%)", "Rule: Net Rev <= £1,089.73 AND Gross Units <= 657", "Profile: 41.53% of active catalog generates only 3.21% of revenue (£310.79 avg net rev, 152.6 avg units). Includes 1,000+ SKUs with < £100 two-year sales.", "Action: Freeze reorders on bottom 1,500 Class-C SKUs, liquidate remaining stock via clearance mystery boxes, and reallocate warehouse bins to Q1 Core Stars.", $q4Brush),
    @("Defect & Whale Return Control (£716.4k Cancelled Loss)", "Two Distinct Return Drivers Identified in Q19", "1. Whale Single-Order Cancellations: 23843 (£168.47k) & 23166 (£77.48k) = £245.95k (34.3% of all returns!). 2. Chronic Defect SKUs: 79323W (35.6% across 124 cancels) & 79323P (29.2%).", "Action: Require mandatory 24h B2B pre-shipment confirmation on orders > £5,000, and run immediate supplier QA inspection on electrical Cherry Lights & ceramic jars.", $pHeaderBrush),
    @("Co-Purchase Cross-Sell Bundling (Q23 Market Basket)", "Top Empirical Co-Purchased Product Pairs", "1. 22386 Pink Polkadot + 85099B Red Retrospot Jumbo Bag (1,428 shared orders). 2. 21733 Red + 85123A White Heart T-Light Holder (1,242 orders). 3. Lunch Bag sets (1,202 orders).", "Action: Create 1-click 'Complete the Collection' B2B case packs (Jumbo Bag Trio, Dual Heart T-Light Pack, 72+60 Cake Case Bundle) to lift Loyal AOV from £379 to £480+.", $p2HeaderBrush)
)

$pbColW = 746
$pbRowH = 205
for ($i = 0; $i -lt $playbooks.Count; $i++) {
    $colIdx = $i % 3
    $rowIdx = [Math]::Floor($i / 3)
    $bx = $p3X + 22 + ($colIdx * ($pbColW + 19))
    $by = $p3Y + 74 + ($rowIdx * ($pbRowH + 16))
    $bBrush = $playbooks[$i][4]

    $g.FillRectangle($tblHeaderBg, $bx, $by, $pbColW, $pbRowH)
    $g.FillRectangle($bBrush, $bx, $by, $pbColW, 36)
    $g.DrawRectangle($borderPen, $bx, $by, $pbColW, $pbRowH)

    $g.DrawString($playbooks[$i][0], $lblBoldFont, $whiteBrush, $bx + 12, $by + 7)
    $g.DrawString($playbooks[$i][1], $monoFont, $darkBrush, $bx + 12, $by + 46)

    $rectProf = New-Object System.Drawing.RectangleF(($bx + 12), ($by + 72), ($pbColW - 24), 60)
    $g.DrawString($playbooks[$i][2], $lblRegFont, $darkBrush, $rectProf)

    $rectAct = New-Object System.Drawing.RectangleF(($bx + 12), ($by + 136), ($pbColW - 24), 62)
    $g.DrawString($playbooks[$i][3], $lblBoldFont, $darkBrush, $rectAct)
}

$bmp.Save("__OUT_DOC__", [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Save("__OUT_SHOT__", [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose()
$bmp.Dispose()
Write-Output "Successfully rendered Product Portfolio Matrix Chart PNGs."
"""


def generate_product_png() -> None:
    DOC_PROD_PNG.parent.mkdir(parents=True, exist_ok=True)
    SCREENSHOT_PROD_PNG.parent.mkdir(parents=True, exist_ok=True)

    script = POWERSHELL_DRAW_SCRIPT.replace("__OUT_DOC__", str(DOC_PROD_PNG)).replace(
        "__OUT_SHOT__", str(SCREENSHOT_PROD_PNG)
    )
    res = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
        capture_output=True,
        text=True,
        check=True,
    )
    print(res.stdout.strip())
    print(f"[PNG] Saved -> {DOC_PROD_PNG} ({DOC_PROD_PNG.stat().st_size:,} bytes)")
    print(f"[PNG] Saved -> {SCREENSHOT_PROD_PNG} ({SCREENSHOT_PROD_PNG.stat().st_size:,} bytes)")


if __name__ == "__main__":
    generate_product_png()
