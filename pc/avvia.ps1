# Cervello in linea di Copain sul PC Windows: installa quello che serve e lo avvia in una finestra ridotta a icona.
# Uso, in PowerShell:  irm https://raw.githubusercontent.com/GiuliaCorsaro/copain-maestro/main/pc/avvia.ps1 | iex
# Si puo' rilanciare quando vuoi: aggiorna il programma e riparte da dove era arrivato.
# i programmi esterni (pip, ollama) scrivono avvisi sull'uscita degli errori: non devono fermare tutto
$ErrorActionPreference = 'Continue'
$base = Join-Path $env:USERPROFILE 'copain'; $casa = Join-Path $base 'cervello'; $ud = Join-Path $base 'ud'
New-Item -ItemType Directory -Force -Path $base, $casa, $ud | Out-Null
Write-Host "== Copain: preparo il cervello in linea sul PC =="

# 1. Python (solo per questo utente, senza permessi di amministratore)
function Trova-Python { foreach ($p in @("$env:LOCALAPPDATA\Programs\Python\Python312\python.exe", "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe")) { if (Test-Path $p) { return $p } }
  $c = Get-Command python -ErrorAction SilentlyContinue; if ($c -and $c.Source -notlike '*WindowsApps*') { return $c.Source }; return $null }
$py = Trova-Python
if (-not $py) { Write-Host "Installo Python 3.12..."; winget install -e --id Python.Python.3.12 --scope user --silent --accept-package-agreements --accept-source-agreements | Out-Null; $py = Trova-Python }
if (-not $py) { Write-Host "Non trovo Python dopo l'installazione: chiudi e riapri PowerShell e rilancia la riga."; return }
Write-Host "Python: $py"
& $py -m pip install --user --quiet --disable-pip-version-check --no-warn-script-location numpy certifi 2>$null

# 1b. Scheda grafica NVIDIA: PyTorch con CUDA (circa 2,5 GB, una volta sola) e l'insegnante (Ollama + mistral-nemo, circa 7 GB)
$gpu = $false; $insegnante = ''
if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) {
  $gpu = $true
  $ha = (& $py -c "try:`n import torch; print(torch.cuda.is_available())`nexcept Exception:`n print(False)" 2>$null | Select-Object -Last 1)
  if ($ha -ne 'True') { Write-Host "Installo PyTorch per la scheda grafica (qualche minuto)..."; & $py -m pip install --user --quiet --disable-pip-version-check --no-warn-script-location torch --index-url https://download.pytorch.org/whl/cu124 2>$null
    $ha = (& $py -c "try:`n import torch; print(torch.cuda.is_available())`nexcept Exception:`n print(False)" 2>$null | Select-Object -Last 1)
    if ($ha -eq 'True') { Write-Host "PyTorch vede la scheda grafica." -ForegroundColor Green } else { Write-Host "PyTorch non vede la scheda grafica: continuo senza (va bene lo stesso)." } }
  $ol = "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe"
  # l'insegnante locale e' un aiuto al maestro; per spegnerlo: $env:COPAIN_INSEGNANTE = 'no' prima di lanciare
  if ($env:COPAIN_INSEGNANTE -eq 'no') { $ol = '' }
  elseif (-not (Test-Path $ol)) { Write-Host "Installo Ollama..."; winget install -e --id Ollama.Ollama --silent --accept-package-agreements --accept-source-agreements | Out-Null }
  if ($ol -and (Test-Path $ol)) {
    if (-not (Get-Process ollama -ErrorAction SilentlyContinue)) { Start-Process -FilePath $ol -ArgumentList 'serve' -WindowStyle Hidden; Start-Sleep 5 }
    Write-Host "Scarico l'insegnante mistral-nemo (circa 7 GB, una volta sola)..."; & $ol pull mistral-nemo
    if ($LASTEXITCODE -eq 0) { $insegnante = 'mistral-nemo' }
  }
}

# prima di aggiornare i file, fermo quello che gira (se no Windows non li lascia sostituire)
Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -like '*in_linea.py*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Start-Sleep 2
# 2. Il programma del maestro (ultima versione)
$zip = Join-Path $base 'maestro.zip'; Invoke-WebRequest -UseBasicParsing 'https://github.com/GiuliaCorsaro/copain-maestro/archive/refs/heads/main.zip' -OutFile $zip
$dest = Join-Path $base 'copain-maestro-main'; if (Test-Path $dest) { Remove-Item -Recurse -Force $dest }; Expand-Archive -Force $zip -DestinationPath $base; Remove-Item $zip

# 3. Frasi pubbliche per la grammatica (Universal Dependencies): solo per allenare
foreach ($r in 'ISDT','VIT','ParTUT','PoSTWITA') { $f = $r.ToLower(); foreach ($s in 'train','dev') { $o = Join-Path $ud "$($r)_$s.conllu"
  if (-not (Test-Path $o)) { try { Invoke-WebRequest -UseBasicParsing "https://raw.githubusercontent.com/UniversalDependencies/UD_Italian-$r/master/it_$f-ud-$s.conllu" -OutFile $o } catch { } } } }

# 4. Avvio: fermo quello vecchio se c'era, poi parto con priorita' bassa e meta' dei processori, cosi' il PC resta usabile
$fili = if ($gpu) { 8 } else { [Math]::Max(1, [int]([Environment]::ProcessorCount / 2)) }
$lancia = Join-Path $base 'lancia.cmd'
@"
@echo off
set UD=$ud
set OMP_NUM_THREADS=$fili
set OPENBLAS_NUM_THREADS=$fili
set PYTHONIOENCODING=utf-8
set GPU=$(if ($gpu) { '1' } else { '' })
set INSEGNANTE=$insegnante
rem ritmo: 1 = al massimo, 0.6 = circa il 60% del tempo (piu' silenzioso). Per cambiarlo: scrivi il numero in ritmo.txt accanto a lancia.cmd
set RITMO=0.4
if exist "%~dp0ritmo.txt" set /p RITMO=<"%~dp0ritmo.txt"
set OLLAMA_FILI=4
rem il cloud: se c'e' remoto.txt (lo scrive chiave.ps1) il PC gli manda da solo la versione migliore
if exist "%~dp0remoto.txt" set /p REMOTO=<"%~dp0remoto.txt"
if exist "%~dp0chiave_cloud" set CHIAVE=%~dp0chiave_cloud
rem studio a turno: il PC manda anche il suo punto di studio, cosi' quando e' spento il cloud continua da li'
if exist "%~dp0remoto.txt" set MANDA_PUNTO=1
netstat -ano | findstr /c:"127.0.0.1:11434" >nul || if not "%INSEGNANTE%"=="" start "" /b "%LOCALAPPDATA%\Programs\Ollama\ollama.exe" serve
cd /d "$dest\lingua"
"$py" -u in_linea.py "$casa" >> "$casa\diario.txt" 2>&1
"@ | Set-Content -Encoding ASCII $lancia
$p = Start-Process -FilePath $lancia -WindowStyle Minimized -PassThru
Start-Sleep 3; Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -like '*in_linea.py*' } | ForEach-Object { (Get-Process -Id $_.ProcessId).PriorityClass = 'BelowNormal' }

# 5. Due icone sul desktop: «Copain studia» e «Copain fermati»
$desk = [Environment]::GetFolderPath('Desktop')
"@echo off`r`nstart `"`" /min `"$lancia`"" | Set-Content -Encoding ASCII (Join-Path $desk 'Copain studia.cmd')
@'
Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -like '*in_linea.py*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Write-Host "Copain ha smesso di studiare. Se il PC non studia, tra 50 minuti continua il cloud."
Start-Sleep 4
'@ | Set-Content -Encoding UTF8 (Join-Path $base 'fermati.ps1')
"@echo off`r`npowershell -NoProfile -ExecutionPolicy Bypass -File `"$base\fermati.ps1`"" | Set-Content -Encoding ASCII (Join-Path $desk 'Copain fermati.cmd')

# 6. Ripartenza automatica all'accensione, a meno che tu non abbia scelto di decidere tu (file manuale.txt accanto a lancia.cmd)
if (Test-Path (Join-Path $base 'manuale.txt')) {
  try { Unregister-ScheduledTask -TaskName 'Copain cervello' -Confirm:$false -ErrorAction Stop } catch {}
  Write-Host "Ripartenza automatica: spenta. Fai studiare il PC con l'icona «Copain studia» sul desktop."
} else {
  $az = New-ScheduledTaskAction -Execute $lancia; $tr = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
  $st = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -Priority 7 -ExecutionTimeLimit (New-TimeSpan -Days 365)
  try { Register-ScheduledTask -TaskName 'Copain cervello' -Action $az -Trigger $tr -Settings $st -Force | Out-Null; Write-Host "Ripartenza automatica all'accensione: attiva." } catch { Write-Host "Ripartenza automatica non attivata (va bene lo stesso)." }
}

Write-Host ""
Write-Host "OK: il cervello in linea sta girando (finestra ridotta a icona)." -ForegroundColor Green
Write-Host "Diario: $casa\diario.txt"
Write-Host "Per fermarlo: chiudi la finestra ridotta a icona. Per toglierlo del tutto: Unregister-ScheduledTask 'Copain cervello'"
