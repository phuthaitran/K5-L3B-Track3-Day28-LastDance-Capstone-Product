$Host.UI.RawUI.WindowTitle = "LASTDANCE_DEMO"
chcp 65001 | Out-Null
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$env:PYTHONUTF8 = "1"; $env:PYTHONIOENCODING = "utf-8"
Set-Location "C:\Users\Admin\Documents\Lab\K5-L3B-Track3-Day28-LastDance-Capstone-Product"
function Step($t) { Write-Host ""; Write-Host "=== $t ===" -ForegroundColor Cyan }
function Run($c) { Write-Host "PS> $c" -ForegroundColor Yellow; Invoke-Expression $c }
Clear-Host
Step "NHIP 1 - Chay ca chuoi: python run.py all"
Start-Sleep 3
Run "python run.py all"
Start-Sleep 7
Clear-Host
Step "NHIP 2 - C-002 (seed 11), ban v0"
Run "python submission/show_case.py trace before C-002"
Start-Sleep 7
Step "NHIP 2 - C-002 (seed 11), ban cuoi"
Run "python submission/show_case.py trace after C-002"
Start-Sleep 8
Clear-Host
Step "NHIP 3 - C-007 (seed 11), ban cuoi"
Run "python submission/show_case.py trace after C-007 note"
Start-Sleep 10
Step "NHIP 3 - ca hop dong hanh_dong-poison-1: v0 vs ban cuoi"
Run "python submission/show_case.py poison1"
Start-Sleep 7
Run "python run.py contracts | Select-String 'hanh_dong-poison-1|Ranh gi'"
Start-Sleep 7
Clear-Host
Step "NHIP 4 - pass^3 va CI (cp2_chain.json)"
Run "python submission/show_case.py cp2"
Start-Sleep 10
