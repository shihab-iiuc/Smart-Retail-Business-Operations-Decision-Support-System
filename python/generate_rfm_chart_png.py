"""
generate_rfm_chart_png.py — High-Resolution RFM Customer Segmentation Visual Dashboard PNG Generator
Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)
Phase 17: Customer Analysis (RFM Segmentation)

Uses Windows .NET System.Drawing (via PowerShell bridge) to render a crisp 2400x1480
visual dashboard chart summarizing:
  1. Executive Customer & RFM KPI Cards
  2. 6-Tier RFM Segment Comparison: % Share of Customers vs % Share of Net Revenue
  3. NTILE(5) Empirical Quintile Threshold Table (Scores 1..5 for Recency, Frequency, Monetary)
  4. Customer Pareto Concentration Curve (Top 1%, 5%, 10%, 20% Revenue Share)
  5. Segment-Specific CRM & Account Management Action Playbook

Outputs:
  - documentation/RFM_Customer_Segmentation_Chart.png
  - screenshots/RFM_Customer_Segmentation_Chart.png
"""

import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DOC_RFM_PNG = BASE_DIR / "documentation" / "RFM_Customer_Segmentation_Chart.png"
SCREENSHOT_RFM_PNG = BASE_DIR / "screenshots" / "RFM_Customer_Segmentation_Chart.png"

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

$g.DrawString("PHASE 17: CUSTOMER RFM (RECENCY, FREQUENCY, MONETARY) SEGMENTATION DASHBOARD", $titleFont, $whiteBrush, 40, 20)
$g.DrawString("5,832 Scored Positive-Net Registered Buyers (£16,361,584.88 Net) | 43 Non-Positive/Return-Only Tracked | Guest Pool (ID=0, £2,568,806.36) Separated per BR-05", $subFont, $mutedBannerBrush, 42, 68)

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
$secSubFont = New-Object System.Drawing.Font("Segoe UI", 10, [System.Drawing.FontStyle]::Italic)
$lblBoldFont = New-Object System.Drawing.Font("Segoe UI", 10.5, [System.Drawing.FontStyle]::Bold)
$lblRegFont = New-Object System.Drawing.Font("Segoe UI", 10, [System.Drawing.FontStyle]::Regular)
$monoFont = New-Object System.Drawing.Font("Consolas", 10, [System.Drawing.FontStyle]::Bold)

# ==============================================================================
# 1. TOP KPI CARDS (6 Cards across Y=135, H=120)
# ==============================================================================
$kpis = @(
    @("SCORED REGISTERED BUYERS", "5,832", "Out of 5,875 Layer 3 Registered IDs", [System.Drawing.Color]::FromArgb(30, 64, 175)),
    @("REGISTERED NET REVENUE", "£16,358,629", "£16,361,585 from Positive-Net Buyers", [System.Drawing.Color]::FromArgb(15, 118, 110)),
    @("VIP SEGMENT REVENUE SHARE", "69.73%", "1,327 VIPs (22.75%) drive £11.41M Net", [System.Drawing.Color]::FromArgb(21, 128, 61)),
    @("AT-RISK SEGMENT EXPOSURE", "£1,327,833", "476 High-Value Buyers (Avg Recency 359d)", [System.Drawing.Color]::FromArgb(180, 83, 9)),
    @("REPEAT BUYER REVENUE SHARE", "96.68%", "4,234 Repeat Buyers (72.35% of active)", [System.Drawing.Color]::FromArgb(109, 40, 217)),
    @("GUEST CHECKOUT POOL (BR-05)", "£2,568,806", "2,922 Orders (13.57% of Co. Net Rev)", [System.Drawing.Color]::FromArgb(71, 85, 105))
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
# 2. LEFT PANEL: 6-TIER RFM SEGMENT COMPARISON BAR CHART (X=40, Y=278, W=1360, H=630)
# ==============================================================================
$p1X = 40; $p1Y = 278; $p1W = 1360; $p1H = 630
$g.FillRectangle($shadowBrush, $p1X + 5, $p1Y + 5, $p1W, $p1H)
$g.FillRectangle($cardBg, $p1X, $p1Y, $p1W, $p1H)
$g.DrawRectangle($borderPen, $p1X, $p1Y, $p1W, $p1H)

$pHeaderBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(30, 64, 175))
$g.FillRectangle($pHeaderBrush, $p1X, $p1Y, $p1W, 56)
$g.DrawString("1. RFM SEGMENT DISTRIBUTION: % OF REGISTERED CUSTOMERS VS. % OF REGISTERED NET REVENUE", $secTitleFont, $whiteBrush, $p1X + 20, $p1Y + 14)

# Legend
$custBarBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(148, 163, 184))
$revBarBrushVip = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(15, 118, 110))
$revBarBrushLoyal = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(37, 99, 235))
$revBarBrushRisk = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(217, 119, 6))
$revBarBrushNew = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(16, 185, 129))
$revBarBrushPot = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(99, 102, 241))
$revBarBrushLost = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(225, 29, 72))

$g.FillRectangle($custBarBrush, $p1X + 25, $p1Y + 72, 22, 14)
$g.DrawString("Top Bar: % Share of Scored Customers (N = 5,832)", $lblBoldFont, $darkBrush, $p1X + 55, $p1Y + 69)
$g.FillRectangle($revBarBrushVip, $p1X + 490, $p1Y + 72, 22, 14)
$g.DrawString("Bottom Bar: % Share of Registered Net Revenue (£16,361,584.88)", $lblBoldFont, $darkBrush, $p1X + 520, $p1Y + 69)

$segments = @(
    @("1. VIP", "1,327 buyers", 22.75, 69.73, "£11,409,138.60", "Avg R: 20.1d | Avg F: 16.56 | Avg M: £8,598", $revBarBrushVip),
    @("2. Loyal", "1,157 buyers", 19.84, 15.22, "£2,490,944.06", "Avg R: 73.8d | Avg F: 5.78  | Avg M: £2,153", $revBarBrushLoyal),
    @("3. At Risk", "476 buyers", 8.16, 8.12, "£1,327,832.69", "Avg R: 358.7d| Avg F: 6.31  | Avg M: £2,790", $revBarBrushRisk),
    @("4. New", "165 buyers", 2.83, 0.19, "£31,689.06", "Avg R: 29.5d | Avg F: 1.00  | Avg M: £192", $revBarBrushNew),
    @("5. Potential Loyal", "724 buyers", 12.41, 2.21, "£360,936.10", "Avg R: 64.4d | Avg F: 2.19  | Avg M: £499", $revBarBrushPot),
    @("6. Lost", "1,983 buyers", 34.00, 4.53, "£741,044.37", "Avg R: 420.8d| Avg F: 1.59  | Avg M: £374", $revBarBrushLost)
)

$chartLeft = $p1X + 230
$maxBarW = 680.0 # corresponds to 75%
$rowStart = $p1Y + 110
$rowHeight = 83

for ($i = 0; $i -lt $segments.Count; $i++) {
    $ry = $rowStart + ($i * $rowHeight)
    $segName = $segments[$i][0]
    $segCnt = $segments[$i][1]
    $cPct = [double]$segments[$i][2]
    $rPct = [double]$segments[$i][3]
    $revStr = $segments[$i][4]
    $kpiStr = $segments[$i][5]
    $sBrush = $segments[$i][6]

    # Row divider
    $g.DrawLine($gridPen, $p1X + 20, $ry + $rowHeight - 6, $p1X + $p1W - 20, $ry + $rowHeight - 6)

    # Labels on left
    $g.DrawString($segName, $lblBoldFont, $darkBrush, $p1X + 22, $ry + 8)
    $g.DrawString($segCnt, $lblRegFont, $mutedBrush, $p1X + 22, $ry + 32)

    # Customer % Bar
    $cW = [int]([Math]::Max(6, ($cPct / 75.0) * $maxBarW))
    $g.FillRectangle($custBarBrush, $chartLeft, $ry + 8, $cW, 22)
    $g.DrawString("$cPct% of buyers", $lblRegFont, $darkBrush, $chartLeft + $cW + 10, $ry + 9)

    # Revenue % Bar
    $rW = [int]([Math]::Max(6, ($rPct / 75.0) * $maxBarW))
    $g.FillRectangle($sBrush, $chartLeft, $ry + 36, $rW, 26)
    $g.DrawString("$rPct% of Net Rev ($revStr)", $lblBoldFont, $darkBrush, $chartLeft + $rW + 10, $ry + 39)

    # Right KPI Badge
    $g.DrawString($kpiStr, $monoFont, $mutedBrush, $p1X + 985, $ry + 24)
}

# ==============================================================================
# 3. RIGHT PANEL: NTILE(5) QUINTILE BOUNDARIES & PARETO CONCENTRATION (X=1420, Y=278, W=940, H=630)
# ==============================================================================
$p2X = 1420; $p2Y = 278; $p2W = 940; $p2H = 630
$g.FillRectangle($shadowBrush, $p2X + 5, $p2Y + 5, $p2W, $p2H)
$g.FillRectangle($cardBg, $p2X, $p2Y, $p2W, $p2H)
$g.DrawRectangle($borderPen, $p2X, $p2Y, $p2W, $p2H)

$p2HeaderBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(15, 118, 110))
$g.FillRectangle($p2HeaderBrush, $p2X, $p2Y, $p2W, 56)
$g.DrawString("2. EMPIRICAL NTILE(5) QUINTILE THRESHOLDS & PARETO CONCENTRATION", $secTitleFont, $whiteBrush, $p2X + 20, $p2Y + 14)

$g.DrawString("A. Exact SQL/Python NTILE(5) Score Cutoffs Across 5,832 Scored Buyers (Ref Date: 2011-12-10)", $lblBoldFont, $darkBrush, $p2X + 20, $p2Y + 72)

$qHeaders = @("Quintile Score", "Buyers/Bucket", "Recency (R_Score)", "Frequency (F_Score)", "Monetary Net (M_Score)")
$qCols = @($p2X + 25, $p2X + 175, $p2X + 315, $p2X + 515, $p2X + 700)
$tblHeaderBg = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(241, 245, 249))
$g.FillRectangle($tblHeaderBg, $p2X + 20, $p2Y + 102, $p2W - 40, 32)
for ($c = 0; $c -lt $qHeaders.Count; $c++) {
    $g.DrawString($qHeaders[$c], $lblBoldFont, $darkBrush, $qCols[$c], $p2Y + 108)
}

$qRows = @(
    @("Score 5 (Top 20%)", "1,166", "1 to 20 days", "8 to 373 orders", "£2,849.83 to £578,408.64"),
    @("Score 4 (60-80%)", "1,166", "20 to 59 days", "4 to 8 orders", "£1,180.47 to £2,846.13"),
    @("Score 3 (40-60%)", "1,166", "59 to 186 days", "2 to 4 orders", "£594.00 to £1,180.34"),
    @("Score 2 (20-40%)", "1,167", "186 to 409 days", "1 to 2 orders", "£278.34 to £593.61"),
    @("Score 1 (Bottom 20%)", "1,167", "409 to 739 days", "1 order (One-Time)", "£2.90 to £277.94")
)

for ($r = 0; $r -lt $qRows.Count; $r++) {
    $qy = $p2Y + 140 + ($r * 36)
    for ($c = 0; $c -lt $qRows[$r].Count; $c++) {
        $fontToUse = if ($c -eq 0) { $lblBoldFont } else { $monoFont }
        $g.DrawString($qRows[$r][$c], $fontToUse, $darkBrush, $qCols[$c], $qy)
    }
    $g.DrawLine($gridPen, $p2X + 20, $qy + 28, $p2X + $p2W - 20, $qy + 28)
}

# Pareto Concentration Visual Section inside Right Panel
$g.DrawString("B. Customer Revenue Concentration (Pareto Law Verification Across 5,832 Buyers)", $lblBoldFont, $darkBrush, $p2X + 20, $p2Y + 340)

$paretoRows = @(
    @("Top 1% Customers (58 B2B Accounts)", 31.05, "£5,080,970.98 Net Revenue", $revBarBrushVip),
    @("Top 5% Customers (292 Accounts)", 51.14, "£8,367,699.02 Net Revenue", $revBarBrushLoyal),
    @("Top 10% Customers (583 Accounts)", 63.17, "£10,336,230.30 Net Revenue", $revBarBrushPot),
    @("Top 20% Customers (1,166 Accounts)", 76.70, "£12,548,577.16 Net Revenue", $revBarBrushRisk)
)

for ($p = 0; $p -lt $paretoRows.Count; $p++) {
    $py = $p2Y + 378 + ($p * 60)
    $pLabel = $paretoRows[$p][0]
    $pPct = [double]$paretoRows[$p][1]
    $pVal = $paretoRows[$p][2]
    $pBrush = $paretoRows[$p][3]

    $g.DrawString($pLabel, $lblBoldFont, $darkBrush, $p2X + 25, $py)
    $barW = [int](($pPct / 100.0) * 520.0)
    $g.FillRectangle($pBrush, $p2X + 25, $py + 24, $barW, 22)
    $g.DrawString("$pPct% ($pVal)", $lblBoldFont, $darkBrush, $p2X + 35 + $barW, $py + 25)
}

# ==============================================================================
# 4. BOTTOM PANEL: STRATEGIC CRM & ACCOUNT MANAGEMENT ACTION PLAYBOOK (X=40, Y=930, W=2320, H=510)
# ==============================================================================
$p3X = 40; $p3Y = 930; $p3W = 2320; $p3H = 510
$g.FillRectangle($shadowBrush, $p3X + 5, $p3Y + 5, $p3W, $p3H)
$g.FillRectangle($cardBg, $p3X, $p3Y, $p3W, $p3H)
$g.DrawRectangle($borderPen, $p3X, $p3Y, $p3W, $p3H)

$p3HeaderBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(15, 23, 42))
$g.FillRectangle($p3HeaderBrush, $p3X, $p3Y, $p3W, 56)
$g.DrawString("3. SEGMENT-BY-SEGMENT BUSINESS ACTION PLAYBOOK & FORMAL CLASSIFICATION RULES", $secTitleFont, $whiteBrush, $p3X + 20, $p3Y + 14)

$playbooks = @(
    @("1. VIP (1,327 Buyers | £11.41M | 69.73%)", "Rule: R >= 4 AND F >= 4 AND M >= 4", "Profile: Ordered in last 59d (Avg 20.1d), 4+ orders (Avg 16.56), £1,180+ spend (Avg £8,598). Top accounts: #18102 (£578.4k), #14646 (£523.2k).", "Action: Assign dedicated Key Account Manager, priority Q4 inventory allocation, early seasonal catalog access, and automated 45-day inactivity alert.", $revBarBrushVip),
    @("2. Loyal (1,157 Buyers | £2.49M | 15.22%)", "Rule: R >= 3 AND F >= 3 AND M >= 3 (Not VIP)", "Profile: Active within 186d (Avg 73.8d), 2+ orders (Avg 5.78), £594+ spend (Avg £2,153). Lowest cancellation loss rate of any major segment (1.74%).", "Action: Upsell to VIP via tiered volume rebates (e.g., 5% rebate at £3,000 annual spend) and cross-sell high-margin Regency Cakestand & Jumbo Bag bundles.", $revBarBrushLoyal),
    @("3. At Risk (476 Buyers | £1.33M | 8.12%)", "Rule: R <= 2 AND (F >= 4 OR M >= 4)", "Profile: Historically high-value repeat buyers (Avg 6.31 orders, Avg £2,790 spend) who have NOT ordered in 186+ days (Avg 358.7d). Watchlist: #16754 (£54.7k), #13093 (£53.3k).", "Action: Urgent 14-day executive win-back call + root-cause check for recent return disputes (5.47% cancel rate) + personalized restocking credit.", $revBarBrushRisk),
    @("4. New (165 Buyers | £31.7k | 0.19%)", "Rule: R >= 4 AND F = 1", "Profile: Acquired within the last 59 days (Avg 29.5d) with exactly 1 completed order (Avg £192.05 spend) and ultra-low 0.55% cancellation rate.", "Action: Trigger automated 30-day 'Second-Order Onboarding Voucher' (£25 off next £200 order) to bridge the critical 1st-to-2nd order loyalty gap.", $revBarBrushNew),
    @("5. Potential Loyal (724 Buyers | £360.9k | 2.21%)", "Rule: R >= 3 AND (F >= 2 OR M >= 2)", "Profile: Recent/moderate buyers (Avg 64.4d recency, Avg 2.19 orders, Avg £498.53 net spend). High gross cancel rate (32.91% driven by large anomaly returns).", "Action: Enrol in 45-day automated replenishment reminders, resolve first-time return friction, and offer free-shipping threshold incentives (£350+ basket).", $revBarBrushPot),
    @("6. Lost (1,983 Buyers | £741.0k | 4.53%)", "Rule: R <= 2 AND Low F/M (Remaining)", "Profile: Inactive for 186 to 739 days (Avg 420.8d), mostly 1-2 historical orders (Avg 1.59 orders, Avg £373.70 net spend). Largest headcount (34.00%) but small revenue.", "Action: Suppress expensive print catalogs and manual phone outreach; restrict spend to low-cost seasonal email blasts and reallocate budget to At-Risk & VIP.", $revBarBrushLost)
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
Write-Output "Successfully rendered RFM Customer Segmentation Chart PNGs."
"""


def generate_rfm_png() -> None:
    DOC_RFM_PNG.parent.mkdir(parents=True, exist_ok=True)
    SCREENSHOT_RFM_PNG.parent.mkdir(parents=True, exist_ok=True)

    script = POWERSHELL_DRAW_SCRIPT.replace("__OUT_DOC__", str(DOC_RFM_PNG)).replace(
        "__OUT_SHOT__", str(SCREENSHOT_RFM_PNG)
    )
    res = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
        capture_output=True,
        text=True,
        check=True,
    )
    print(res.stdout.strip())
    print(f"[PNG] Saved -> {DOC_RFM_PNG} ({DOC_RFM_PNG.stat().st_size:,} bytes)")
    print(f"[PNG] Saved -> {SCREENSHOT_RFM_PNG} ({SCREENSHOT_RFM_PNG.stat().st_size:,} bytes)")


if __name__ == "__main__":
    generate_rfm_png()
