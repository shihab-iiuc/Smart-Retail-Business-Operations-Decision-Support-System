# ==============================================================================
# push_to_github.ps1 — Phase 31: One-Command GitHub Repo Creation & Full Push
# Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)
# Target Account: https://github.com/shihab-iiuc (Md. Shihab Uddin Chy.)
# Repository Name: Smart-Retail-Business-Operations-Decision-Support-System
# ==============================================================================

$ErrorActionPreference = "Stop"
$RepoName = "Smart-Retail-Business-Operations-Decision-Support-System"
$RepoOwner = "shihab-iiuc"
$RepoDesc = "Smart Retail Business Operations & Decision Support System (SROB-DSS) — End-to-End Business Analysis, Python ETL, 3NF SQL, 9-Sheet Excel, 4-Page Power BI Star Schema/DAX, Automated Alerts, Recommendations & Governance Suite on UCI Online Retail II (1.067M Rows)."

# Use system git/gh if installed, else fallback to local portable tools if present
$ScratchTools = "C:\Users\User\.gemini\antigravity\brain\19ccf455-0c33-4777-a422-d56896996e1c\scratch\tools"
if (-not (Get-Command git -ErrorAction SilentlyContinue) -and (Test-Path "$ScratchTools\mingit\cmd\git.exe")) {
    $env:PATH = "$ScratchTools\mingit\cmd;$ScratchTools\gh\bin;$env:PATH"
}

Write-Host "1. Verifying GitHub CLI authentication for $RepoOwner..." -ForegroundColor Cyan
gh auth status
if ($LASTEXITCODE -ne 0) {
    Write-Host "Please authenticate your GitHub account ($RepoOwner) in the browser window..." -ForegroundColor Yellow
    gh auth login --hostname github.com --git-protocol https --web
}

Write-Host "2. Ensuring Git repository is initialized and all files are committed..." -ForegroundColor Cyan
if (-not (Test-Path ".git")) {
    git init -b main
}
git config user.name "Md. Shihab Uddin Chy."
git config user.email "shihab-iiuc@users.noreply.github.com"

git add -A
$status = git status --porcelain
if ($status) {
    git commit -m "feat: complete SROB-DSS end-to-end Business Analysis, ETL, SQL, Excel, Power BI & Governance repository"
}

Write-Host "3. Creating repository $RepoOwner/$RepoName on GitHub and pushing all files..." -ForegroundColor Cyan
$existingRemote = git remote
if ($existingRemote -contains "origin") {
    git push -u origin main
} else {
    gh repo create "$RepoOwner/$RepoName" --public --description "$RepoDesc" --source=. --remote=origin --push
}

Write-Host "SUCCESS! Live Repository URL: https://github.com/$RepoOwner/$RepoName" -ForegroundColor Green
