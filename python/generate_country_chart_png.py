"""
generate_country_chart_png.py — High-Resolution Country & Geographic Market Analysis PNG Generator
Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)
Phase 19: Country & Geographic Market Intelligence Analysis

Uses Windows .NET System.Drawing (via PowerShell bridge) to render a crisp 2400x1480
visual dashboard chart summarizing:
  1. Geographic & Export Headline KPI Cards
  2. Top 14 International Export Markets Bar Chart (Net Revenue, Export Share %, Gross AOV, YoY %, Top Buyer Share %)
  3. Empirical 5-Tier Market Classification & 6-Macro-Region Summary Tables
  4. Evidence-Based Geographic Strategy Playbook (Strictly Grounded in Empirical Data Without Speculative Claims)

Outputs:
  - documentation/Country_Market_Analysis_Chart.png
  - screenshots/Country_Market_Analysis_Chart.png
"""

import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DOC_COUNTRY_PNG = BASE_DIR / "documentation" / "Country_Market_Analysis_Chart.png"
SCREENSHOT_COUNTRY_PNG = BASE_DIR / "screenshots" / "Country_Market_Analysis_Chart.png"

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

$g.DrawString("PHASE 19: COUNTRY & GEOGRAPHIC MARKET INTELLIGENCE DASHBOARD", $titleFont, $whiteBrush, 40, 20)
$g.DrawString("43 Countries Analyzed | UK Domestic Core (£16.17M / 85.43%) vs. 42 International Export Markets (£2.76M / 14.57%, Gross AOV £853.19) | Evidence-Based Market Tiers", $subFont, $mutedBannerBrush, 42, 68)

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
$lblBoldFont = New-Object System.Drawing.Font("Segoe UI", 10, [System.Drawing.FontStyle]::Bold)
$lblRegFont = New-Object System.Drawing.Font("Segoe UI", 9.5, [System.Drawing.FontStyle]::Regular)
$monoFont = New-Object System.Drawing.Font("Consolas", 9.5, [System.Drawing.FontStyle]::Bold)

# ==============================================================================
# 1. TOP KPI CARDS (6 Cards across Y=135, H=122)
# ==============================================================================
$kpis = @(
    @("UK DOMESTIC CORE ANCHOR", "£16,168,943", "85.43% Global Share | 36,184 Orders", [System.Drawing.Color]::FromArgb(30, 64, 175)),
    @("INTERNATIONAL EXPORT NET REV", "£2,758,493", "14.57% Global Share | 42 Export Markets", [System.Drawing.Color]::FromArgb(15, 118, 110)),
    @("EXPORT B2B WHOLESALE AOV", "£853.19", "1.84x Higher than UK Domestic (£464.32)", [System.Drawing.Color]::FromArgb(21, 128, 61)),
    @("STRONG EXPORT PILLARS (5)", "£1,983,499", "71.90% of Export Sales | +12.03% YoY", [System.Drawing.Color]::FromArgb(109, 40, 217)),
    @("GROWING POTENTIAL MARKETS (9)", "£436,501", "+63.26% YoY Surge (£159.8k -> £261.0k)", [System.Drawing.Color]::FromArgb(37, 99, 235)),
    @("WEAK LONG-TAIL MARKETS (24)", "£128,879", "Only 0.68% of Co. Sales (183 Orders)", [System.Drawing.Color]::FromArgb(180, 83, 9))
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
# 2. LEFT PANEL: TOP 14 INTERNATIONAL EXPORT MARKETS (X=40, Y=278, W=1360, H=630)
# ==============================================================================
$p1X = 40; $p1Y = 278; $p1W = 1360; $p1H = 630
$g.FillRectangle($shadowBrush, $p1X + 5, $p1Y + 5, $p1W, $p1H)
$g.FillRectangle($cardBg, $p1X, $p1Y, $p1W, $p1H)
$g.DrawRectangle($borderPen, $p1X, $p1Y, $p1W, $p1H)

$pHeaderBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(30, 64, 175))
$g.FillRectangle($pHeaderBrush, $p1X, $p1Y, $p1W, 56)
$g.DrawString("1. TOP 14 INTERNATIONAL EXPORT MARKETS: NET REVENUE, GROSS AOV, YOY GROWTH & BUYER CONCENTRATION", $secTitleFont, $whiteBrush, $p1X + 20, $p1Y + 14)

$strongBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(15, 118, 110))
$growBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(37, 99, 235))
$pullBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(217, 119, 6))
$weakBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(225, 29, 72))

$g.FillRectangle($strongBrush, $p1X + 25, $p1Y + 70, 18, 13)
$g.DrawString("Tier 2: Strong Export (>=£100k)", $lblBoldFont, $darkBrush, $p1X + 48, $p1Y + 67)
$g.FillRectangle($growBrush, $p1X + 335, $p1Y + 70, 18, 13)
$g.DrawString("Tier 3A: Growing Potential (>=£20k, YoY+)", $lblBoldFont, $darkBrush, $p1X + 358, $p1Y + 67)
$g.FillRectangle($pullBrush, $p1X + 715, $p1Y + 70, 18, 13)
$g.DrawString("Tier 3B: Mid-Tier Pullback (>=£20k, YoY-)", $lblBoldFont, $darkBrush, $p1X + 738, $p1Y + 67)

$exports = @(
    @("#2 EIRE", 603116.61, "£603,117 (21.9% Exp)", "581 ord | AOV £1,073 | YoY -24.9% | Top Buyer #14156 = 49.4%", $strongBrush),
    @("#3 Netherlands", 546095.43, "£546,095 (19.8% Exp)", "216 ord | AOV £2,545 | YoY  +7.2% | Top Buyer #14646 = 95.8%", $strongBrush),
    @("#4 Germany", 374573.51, "£374,574 (13.6% Exp)", "753 ord | AOV   £509 | YoY  +5.6% | 107 buyers (Top = 8.9%)", $strongBrush),
    @("#5 France", 293431.20, "£293,431 (10.6% Exp)", "598 ord | AOV   £520 | YoY +51.2% |  93 buyers (Top = 11.0%)", $strongBrush),
    @("#6 Australia", 166282.15, "£166,282 ( 6.0% Exp)", " 89 ord | AOV £1,885 | YoY +349.6%| Top Buyer #12415 = 86.1%", $strongBrush),
    @("#7 Switzerland", 92918.06, "£92,918  ( 3.4% Exp)", " 85 ord | AOV £1,106 | YoY +24.4% |  22 buyers (Top = 24.9%)", $growBrush),
    @("#8 Spain", 84811.56, "£84,812  ( 3.1% Exp)", "144 ord | AOV   £679 | YoY +85.2% |  38 buyers (Top = 22.6%)", $growBrush),
    @("#9 Sweden", 84345.17, "£84,345  ( 3.1% Exp)", " 99 ord | AOV   £872 | YoY -36.9% | Top Buyer #17404 = 54.4%", $pullBrush),
    @("#10 Denmark", 63355.59, "£63,356  ( 2.3% Exp)", " 42 ord | AOV £1,605 | YoY -62.5% | Top Buyer #13902 = 47.9%", $pullBrush),
    @("#11 Belgium", 56598.89, "£56,599  ( 2.1% Exp)", "143 ord | AOV   £399 | YoY +65.0% |  29 buyers (Top = 12.7%)", $growBrush),
    @("#12 Portugal", 46707.99, "£46,708  ( 1.7% Exp)", " 85 ord | AOV   £557 | YoY +29.8% |  23 buyers (Top = 20.9%)", $growBrush),
    @("#13 Channel Isl.", 41841.81, "£41,842  ( 1.5% Exp)", " 54 ord | AOV   £815 | YoY  -7.9% |  13 buyers (Top = 29.6%)", $pullBrush),
    @("#14 Japan", 39746.77, "£39,747  ( 1.4% Exp)", " 33 ord | AOV £1,304 | YoY +126.4%| Top Buyer #12753 = 52.9%", $growBrush),
    @("#15 Norway", 38413.68, "£38,414  ( 1.4% Exp)", " 39 ord | AOV   £989 | YoY +198.7%| Top Buyer #12433 = 43.7%", $growBrush)
)

$cLeft = $p1X + 165
$maxW = 390.0 # corresponds to £620,000
$rStart = $p1Y + 100
$rH = 36

for ($i = 0; $i -lt $exports.Count; $i++) {
    $ry = $rStart + ($i * $rH)
    $cName = $exports[$i][0]
    $cVal = [double]$exports[$i][1]
    $cLbl = $exports[$i][2]
    $cMeta = $exports[$i][3]
    $cBrush = $exports[$i][4]

    $g.DrawString($cName, $lblBoldFont, $darkBrush, $p1X + 20, $ry + 5)
    $bW = [int]([Math]::Max(8, ($cVal / 620000.0) * $maxW))
    $g.FillRectangle($cBrush, $cLeft, $ry + 4, $bW, 22)
    $g.DrawString($cLbl, $lblBoldFont, $darkBrush, $cLeft + $bW + 8, $ry + 5)
    $g.DrawString($cMeta, $monoFont, $mutedBrush, $p1X + 765, $ry + 5)
    $g.DrawLine($gridPen, $p1X + 18, $ry + 31, $p1X + $p1W - 18, $ry + 31)
}

# ==============================================================================
# 3. RIGHT PANEL: 5-TIER CLASSIFICATION & 6-MACRO-REGION TABLES (X=1420, Y=278, W=940, H=630)
# ==============================================================================
$p2X = 1420; $p2Y = 278; $p2W = 940; $p2H = 630
$g.FillRectangle($shadowBrush, $p2X + 5, $p2Y + 5, $p2W, $p2H)
$g.FillRectangle($cardBg, $p2X, $p2Y, $p2W, $p2H)
$g.DrawRectangle($borderPen, $p2X, $p2Y, $p2W, $p2H)

$p2HeaderBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(15, 118, 110))
$g.FillRectangle($p2HeaderBrush, $p2X, $p2Y, $p2W, 56)
$g.DrawString("2. EMPIRICAL MARKET TIER CLASSIFICATION & MACRO-REGION PERFORMANCE", $secTitleFont, $whiteBrush, $p2X + 20, $p2Y + 14)

$g.DrawString("A. Empirical 5-Tier Geographic Market Classification (All 43 Countries)", $lblBoldFont, $darkBrush, $p2X + 20, $p2Y + 70)

$tblHeaderBg = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(241, 245, 249))
$g.FillRectangle($tblHeaderBg, $p2X + 20, $p2Y + 96, $p2W - 40, 28)
$tCols = @($p2X + 25, $p2X + 355, $p2X + 445, $p2X + 550, $p2X + 700, $p2X + 820)
$tHeaders = @("Empirical Market Tier", "Mkts", "Orders", "Net Revenue (£)", "Share %", "Gross AOV")
for ($c = 0; $c -lt $tHeaders.Count; $c++) {
    $g.DrawString($tHeaders[$c], $lblBoldFont, $darkBrush, $tCols[$c], $p2Y + 101)
}

$tierRows = @(
    @("1. Core Domestic Anchor (UK)", "1", "36,184", "£16,168,942.53", "85.43%", "£464.32"),
    @("2. Strong Export (>=£100k & >=80 ord)", "5", "2,237", "£1,983,498.90", "10.48%", "£909.86"),
    @("3A. Growing Potential (£20k-£99k, YoY+)", "9", "677", "£436,500.97", "2.31%", "£674.04"),
    @("3B. Mid-Tier Pullback (£20k-£99k, YoY-)", "4", "235", "£209,614.17", "1.11%", "£927.95"),
    @("4. Weak / Opportunistic (<£20k 2-Yr)", "24", "183", "£128,879.08", "0.68%", "£727.23")
)

for ($r = 0; $r -lt $tierRows.Count; $r++) {
    $ty = $p2Y + 132 + ($r * 34)
    for ($c = 0; $c -lt $tierRows[$r].Count; $c++) {
        $fUse = if ($c -eq 0) { $lblBoldFont } else { $monoFont }
        $g.DrawString($tierRows[$r][$c], $fUse, $darkBrush, $tCols[$c], $ty)
    }
    $g.DrawLine($gridPen, $p2X + 20, $ty + 26, $p2X + $p2W - 20, $ty + 26)
}

$g.DrawString("B. Macro-Regional Rollup Summary (Matches Excel Table 7A SUMIFS Matrix)", $lblBoldFont, $darkBrush, $p2X + 20, $p2Y + 318)
$g.FillRectangle($tblHeaderBg, $p2X + 20, $p2Y + 344, $p2W - 40, 28)
$rCols = @($p2X + 25, $p2X + 285, $p2X + 385, $p2X + 495, $p2X + 665, $p2X + 795)
$rHeaders = @("Macro Region Group", "Countries", "Orders", "Net Revenue (£)", "Global %", "Gross AOV")
for ($c = 0; $c -lt $rHeaders.Count; $c++) {
    $g.DrawString($rHeaders[$c], $lblBoldFont, $darkBrush, $rCols[$c], $p2Y + 349)
}

$regRows = @(
    @("1. UK Domestic", "1", "36,184", "£16,168,942.53", "85.43%", "£464.32"),
    @("2. Europe (Ex-UK)", "23", "3,099", "£2,468,389.44", "13.04%", "£821.03"),
    @("3. Asia-Pacific (APAC)", "6", "143", "£236,862.94", "1.25%", "£1,691.17"),
    @("4. Middle East & Africa", "7", "39", "£28,962.37", "0.15%", "£775.51"),
    @("5. Americas", "5", "27", "£13,373.21", "0.07%", "£572.35"),
    @("6. Unspecified Origin", "1", "24", "£10,905.16", "0.06%", "£455.30")
)

for ($r = 0; $r -lt $regRows.Count; $r++) {
    $ry2 = $p2Y + 380 + ($r * 34)
    for ($c = 0; $c -lt $regRows[$r].Count; $c++) {
        $fUse = if ($c -eq 0) { $lblBoldFont } else { $monoFont }
        $g.DrawString($regRows[$r][$c], $fUse, $darkBrush, $rCols[$c], $ry2)
    }
    $g.DrawLine($gridPen, $p2X + 20, $ry2 + 26, $p2X + $p2W - 20, $ry2 + 26)
}

# ==============================================================================
# 4. BOTTOM PANEL: EVIDENCE-BASED GEOGRAPHIC STRATEGY PLAYBOOK (X=40, Y=930, W=2320, H=510)
# ==============================================================================
$p3X = 40; $p3Y = 930; $p3W = 2320; $p3H = 510
$g.FillRectangle($shadowBrush, $p3X + 5, $p3Y + 5, $p3W, $p3H)
$g.FillRectangle($cardBg, $p3X, $p3Y, $p3W, $p3H)
$g.DrawRectangle($borderPen, $p3X, $p3Y, $p3W, $p3H)

$p3HeaderBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(15, 23, 42))
$g.FillRectangle($p3HeaderBrush, $p3X, $p3Y, $p3W, 56)
$g.DrawString("3. EVIDENCE-BASED GEOGRAPHIC MARKET PLAYBOOK & ANTI-SPECULATION GUARDRAILS", $secTitleFont, $whiteBrush, $p3X + 20, $p3Y + 14)

$playbooks = @(
    @("Tier 1: UK Domestic Core (£16.17M | 85.43% Global)", "5,334 Active Reg Buyers + 2,823 Guest Orders (£2.53M)", "Diagnosis: UK generates 85.43% of net revenue (£464.32 Gross AOV), but declined -3.54% YoY in 2011 due to Q4 whale cancellations and 458 At-Risk UK buyers.", "Action: Focus 80% of CRM retention bandwidth on UK VIP/At-Risk accounts and add B2B VAT registration incentives at checkout to convert the £2.53M UK Guest pool.", $pHeaderBrush),
    @("Tier 2A: Broad B2B Strong Exports (Germany & France)", "Germany (£374.6k, 107 buyers) | France (£293.4k, 93 buyers)", "Diagnosis: Broad, diversified B2B boutique bases where top buyer is <11% of country sales. France surged +51.15% YoY (£114.8k -> £173.6k); Germany grew +5.59%.", "Action: Scale low-Risk European B2B growth via localized EUR price lists, cross-channel pallet freight subsidies on orders >= £750, and Q4 restocking outreach.", $strongBrush),
    @("Tier 2B: Single-Distributor Strong Exports (NL, EIRE, AU)", "Netherlands (95.8% = #14646) | EIRE (92.2% = 2 VIPs) | AU (86.1%)", "Diagnosis: High revenue & massive AOV (NL £2,545, AU £1,885, EIRE £1,073), but extreme concentration in 1-2 master distributors (#14646, #14156/#14911, #12415)!", "Action: Do NOT misread single-distributor volume as broad retail presence. Lock in multi-year B2B supply contracts with those 4 VIPs and diversify secondary accounts.", $strongBrush),
    @("Tier 3A: Growing Potential Markets (9 Countries | £436.5k)", "CH (+24%), ES (+85%), BE (+65%), PT (+30%), JP (+126%), NO (+199%)", "Diagnosis: 9 mid-tier markets (£24k-£93k Net) with proven repeat B2B buyers (175 registered accounts, 677 orders) that grew +63.26% YoY from £159.8k to £261.0k.", "Action: Expand digital catalog distribution and assign a dedicated European Export Account Manager to nurture existing repeat trade accounts toward £100k+ Strong tier.", $growBrush),
    @("Tier 3B: Mid-Tier Pullback Markets (SE, DK, Channel Isl., AT)", "Sweden (-36.9%), Denmark (-62.5%), Channel Isl. (-7.9%), Austria (-10.8%)", "Diagnosis: Proven >£20k B2B markets (£209.6k combined, £927.95 AOV) whose 2011 drop was caused by single dormant whales (Denmark #13902 £30.4k; Sweden #12482 £21.9k).", "Action: Execute targeted executive win-back outreach to dormant Nordic wholesale accounts (#13902 and #12482) before spending budget on cold customer acquisition.", $pullBrush),
    @("Tier 4: Weak Long-Tail Markets (24 Countries | £128.9k | 0.68%)", "24 Markets < £20k Over 2 Years (Avg 7.6 Orders / Market)", "Diagnosis: 24 countries combined generate just 0.68% of revenue. Many (Singapore, Iceland, Lithuania, Thailand, Bermuda) are 100% dependent on a single buyer.", "Action: STRICT ANTI-SPECULATION RULE: Zero foreign office/warehouse CapEx and zero localized ad spend. Serve strictly via prepaid self-service web checkout (MOQ >= £350).", $weakBrush)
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
Write-Output "Successfully rendered Country Market Analysis Chart PNGs."
"""


def generate_country_png() -> None:
    DOC_COUNTRY_PNG.parent.mkdir(parents=True, exist_ok=True)
    SCREENSHOT_COUNTRY_PNG.parent.mkdir(parents=True, exist_ok=True)

    script = POWERSHELL_DRAW_SCRIPT.replace("__OUT_DOC__", str(DOC_COUNTRY_PNG)).replace(
        "__OUT_SHOT__", str(SCREENSHOT_COUNTRY_PNG)
    )
    res = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
        capture_output=True,
        text=True,
        check=True,
    )
    print(res.stdout.strip())
    print(f"[PNG] Saved -> {DOC_COUNTRY_PNG} ({DOC_COUNTRY_PNG.stat().st_size:,} bytes)")
    print(f"[PNG] Saved -> {SCREENSHOT_COUNTRY_PNG} ({SCREENSHOT_COUNTRY_PNG.stat().st_size:,} bytes)")


if __name__ == "__main__":
    generate_country_png()
