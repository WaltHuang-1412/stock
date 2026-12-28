# 盤後分析自動化腳本
# 排程時間：每日 14:30（週一到週五）
# 假日/週末自動跳過

$ErrorActionPreference = "Continue"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

# === 設定 ===
$ProjectDir = "C:\Users\walter.huang\Documents\github\investing\stock"
$Date = Get-Date -Format "yyyy-MM-dd"
$LogDir = "$ProjectDir\automation\logs"
$LogFile = "$LogDir\${Date}_after_market.log"

# 固定模型，不跟隨使用者的預設模型（2026-12-28：預設模型額度用完，整天停擺）
$ClaudeModel = "opus"

# === 暫停開關檢查 ===
if (Test-Path "$ProjectDir\automation\PAUSED") {
    Write-Output "[$(Get-Date -Format 'HH:mm:ss')] 排程已暫停（PAUSED 檔案存在），跳過"
    exit 0
}

# === 市場狀態判斷（台股行事曆）===
$MarketStatus = (python "$ProjectDir\scripts\check_market_status.py" --date $Date --mode after_market 2>$null).Trim()
if ($MarketStatus -ne "full") {
    Write-Output "[$(Get-Date -Format 'HH:mm:ss')] 台股休市，跳過盤後分析"
    exit 0
}

# === Auth 檢查：token 是否有效（含 retry，避免開機初期網路未就緒）===
$env:CLAUDECODE = $null
$AuthOK = $false
for ($i = 1; $i -le 3; $i++) {
    $AuthCheck = claude auth status 2>&1 | Out-String
    if ($AuthCheck -match '"loggedIn":\s*true') {
        $AuthOK = $true
        break
    }
    if ($i -lt 3) { Start-Sleep -Seconds 30 }
}
if (-not $AuthOK) {
    $msg = "排程失敗 ($Date 盤後): Claude auth token 過期，需重新登入 (claude login)"
    Write-Output "[ERROR] $msg"
    python "$ProjectDir\scripts\notify_line.py" $msg
    exit 1
}

# === 前置檢查：盤中分析是否完成 ===
$IntradayFile = "$ProjectDir\data\$Date\intraday_analysis.md"
if (!(Test-Path $IntradayFile)) {
    New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
    Write-Output "[$(Get-Date -Format 'HH:mm:ss')] [ERROR] 盤中分析未完成，跳過盤後分析" | Tee-Object -FilePath $LogFile -Append
    Write-Output "缺少: $IntradayFile" | Tee-Object -FilePath $LogFile -Append
    python "$ProjectDir\scripts\notify_line.py" "⚠️ 盤後分析已跳過 ($Date)：盤中分析未完成，請補跑盤中後再重跑盤後" 2>&1 | Tee-Object -FilePath $LogFile -Append
    exit 1
}

# === 準備目錄 ===
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

# === 記錄開始 ===
$StartTime = Get-Date
Write-Output "========================================" | Tee-Object -FilePath $LogFile
Write-Output "盤後分析自動化 - $Date" | Tee-Object -FilePath $LogFile -Append
Write-Output "開始時間: $(Get-Date -Format 'HH:mm:ss')" | Tee-Object -FilePath $LogFile -Append
Write-Output "========================================" | Tee-Object -FilePath $LogFile -Append

# === 執行 Claude Code（含重試機制）===
# 清除 CLAUDECODE 環境變數，避免巢狀 session 檢查
$env:CLAUDECODE = $null
Set-Location $ProjectDir
$Prompt = Get-Content "$ProjectDir\automation\prompts\after_market.md" -Raw -Encoding UTF8

$MaxRetries = 2
$RetryDelay = 120  # 秒
$MainOutputFile = "$ProjectDir\data\$Date\after_market_analysis.md"

for ($attempt = 1; $attempt -le ($MaxRetries + 1); $attempt++) {
    if ($attempt -gt 1) {
        Write-Output "" | Tee-Object -FilePath $LogFile -Append
        Write-Output "[RETRY] 第 $attempt 次嘗試（等待 ${RetryDelay} 秒後重跑）" | Tee-Object -FilePath $LogFile -Append
        Start-Sleep -Seconds $RetryDelay
        $env:CLAUDECODE = $null
    }

    Write-Output "[$(Get-Date -Format 'HH:mm:ss')] Claude 執行中（第 $attempt 次）..." | Tee-Object -FilePath $LogFile -Append
    claude -p $Prompt --model $ClaudeModel --dangerously-skip-permissions 2>&1 | Tee-Object -FilePath $LogFile -Append

    # 檢查主要輸出檔是否產生
    if (Test-Path $MainOutputFile) {
        Write-Output "[$(Get-Date -Format 'HH:mm:ss')] 主要輸出檔已產生，成功" | Tee-Object -FilePath $LogFile -Append
        break
    } else {
        Write-Output "[$(Get-Date -Format 'HH:mm:ss')] 主要輸出檔未產生" | Tee-Object -FilePath $LogFile -Append
        if ($attempt -le $MaxRetries) {
            Write-Output "[WARN] 將重試..." | Tee-Object -FilePath $LogFile -Append
        } else {
            Write-Output "[ERROR] 已達最大重試次數 ($MaxRetries)，放棄" | Tee-Object -FilePath $LogFile -Append
        }
    }
}

# === 驗證輸出檔案 ===
Write-Output "" | Tee-Object -FilePath $LogFile -Append
Write-Output "========================================" | Tee-Object -FilePath $LogFile -Append
Write-Output "驗證輸出檔案" | Tee-Object -FilePath $LogFile -Append
Write-Output "========================================" | Tee-Object -FilePath $LogFile -Append

$RequiredFiles = @(
    "$ProjectDir\data\$Date\after_market_analysis.md",
    "$ProjectDir\data\predictions\predictions.json"
)

$AllExist = $true
foreach ($f in $RequiredFiles) {
    if (Test-Path $f) {
        Write-Output "[OK] $f" | Tee-Object -FilePath $LogFile -Append
    } else {
        Write-Output "[MISSING] $f" | Tee-Object -FilePath $LogFile -Append
        $AllExist = $false
    }
}

# === 結果 ===
Write-Output "" | Tee-Object -FilePath $LogFile -Append
Write-Output "[validate] 執行 validate_analysis.py after_market..." | Tee-Object -FilePath $LogFile -Append
python "$ProjectDir\scripts\validate_analysis.py" after_market $Date 2>&1 | Tee-Object -FilePath $LogFile -Append
$ValidatePassed = ($LASTEXITCODE -eq 0)
if (-not $ValidatePassed) {
    Write-Output "[validate] 驗證未通過（見上方輸出），資料仍保留但需人工修正" | Tee-Object -FilePath $LogFile -Append
    python "$ProjectDir\scripts\notify_line.py" "⚠️ after_market 驗證未通過 ($Date)，請檢查 log"
} else {
    Write-Output "[validate] 通過" | Tee-Object -FilePath $LogFile -Append
}

$EndTime = Get-Date
$Duration = $EndTime - $StartTime

Write-Output "" | Tee-Object -FilePath $LogFile -Append
Write-Output "========================================" | Tee-Object -FilePath $LogFile -Append
if ($AllExist) {
    Write-Output "盤後分析完成 (耗時: $($Duration.ToString('hh\:mm\:ss')))" | Tee-Object -FilePath $LogFile -Append
    $LineFile = "$ProjectDir\data\$Date\after_market_line.txt"
    if (Test-Path $LineFile) {
        python "$ProjectDir\scripts\notify_line.py" --file $LineFile 2>&1 | Tee-Object -FilePath $LogFile -Append
    } else {
        Write-Output "[WARN] after_market_line.txt 不存在，略過 LINE 推送" | Tee-Object -FilePath $LogFile -Append
    }

    # === 本週最後交易日：跑規則有效性驗證 + 準確率週報 ===
    # 檢查明天是否為交易日，不是的話代表本週結束（處理週五休市、連假前等情況）
    $Tomorrow = (Get-Date).AddDays(1).ToString("yyyy-MM-dd")
    $TomorrowStatus = (python "$ProjectDir\scripts\check_market_status.py" --date $Tomorrow --mode after_market 2>$null).Trim()
    $IsLastTradingDay = ($TomorrowStatus -ne "full")
    if ($IsLastTradingDay) {
        Write-Output "" | Tee-Object -FilePath $LogFile -Append
        Write-Output "[週報] 執行規則有效性驗證..." | Tee-Object -FilePath $LogFile -Append
        python "$ProjectDir\scripts\weekly_rule_check.py" 2>&1 | Tee-Object -FilePath $LogFile -Append
        python "$ProjectDir\scripts\accuracy_report.py" 2>&1 | Tee-Object -FilePath $LogFile -Append

        $WeeklyFile = "$ProjectDir\data\reports\weekly_rule_check_$Date.txt"
        if ((Test-Path $WeeklyFile) -and (Get-Item $WeeklyFile).Length -gt 0) {
            python "$ProjectDir\scripts\notify_line.py" --file $WeeklyFile
            Write-Output "[週報] LINE 推送完成" | Tee-Object -FilePath $LogFile -Append
        }
    }
    Write-Output "" | Tee-Object -FilePath $LogFile -Append
    Write-Output "[git] 檢查未 commit 資料..." | Tee-Object -FilePath $LogFile -Append
    git -C $ProjectDir add data/ 2>&1 | Out-Null
    $GitStatus = git -C $ProjectDir status --porcelain 2>&1
    if ($GitStatus) {
        Write-Output "[git] 補 commit 未提交資料..." | Tee-Object -FilePath $LogFile -Append
        git -C $ProjectDir commit -m "auto: 盤後分析 $Date（排程補 commit）" 2>&1 | Tee-Object -FilePath $LogFile -Append
    }
    Write-Output "[git] 推送至 remote..." | Tee-Object -FilePath $LogFile -Append
    git -C $ProjectDir push 2>&1 | Tee-Object -FilePath $LogFile -Append
    if ($LASTEXITCODE -eq 0) {
        Write-Output "[git] push 成功" | Tee-Object -FilePath $LogFile -Append
    } else {
        Write-Output "[git] push 失敗（exit $LASTEXITCODE），請手動確認" | Tee-Object -FilePath $LogFile -Append
    }
} else {
    Write-Output "盤後分析有缺漏檔案！請檢查 log (耗時: $($Duration.ToString('hh\:mm\:ss')))" | Tee-Object -FilePath $LogFile -Append
    python "$ProjectDir\scripts\notify_line.py" "盤後分析失敗 ($Date) 有缺漏檔案，請檢查 log"
}
Write-Output "========================================" | Tee-Object -FilePath $LogFile -Append

# 失敗要讓工作排程器看得到（原本一律回傳 0）
if (-not $AllExist -or -not $ValidatePassed) { exit 1 }
exit 0
