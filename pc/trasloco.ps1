# Copia la mente pubblicata dal PC al cloud (solo la versione migliore: parla.q, parla.json, pezzi.json).
# Uso, in PowerShell sul PC:
#   irm "https://raw.githubusercontent.com/GiuliaCorsaro/copain-maestro/main/pc/trasloco.ps1" | iex
# Ti chiede l'indirizzo del server; la password di root la scrivi tu quando te la chiede (due volte). Non viene salvata.
$ip = (Read-Host "Indirizzo del server (per esempio 82.165.10.20)").Trim()
$p = "$env:USERPROFILE\copain\cervello\pubblica"
foreach ($f in "parla.q", "parla.json", "pezzi.json") { if (-not (Test-Path "$p\$f")) { Write-Host "Manca $p\$f : il PC non ha ancora pubblicato una versione." -ForegroundColor Red; return } }
Write-Host "Copio la mente sul server (ti chiede la password di root)..."
scp "$p\parla.q" "$p\parla.json" "$p\pezzi.json" "root@${ip}:/home/copain/cervello/pubblica/"
if ($LASTEXITCODE -ne 0) { Write-Host "Copia non riuscita. Hai gia' lanciato installa.sh sul server?" -ForegroundColor Red; return }
Write-Host "Avvio la mente (ti chiede di nuovo la password)..."
ssh "root@$ip" "chown -R copain:copain /home/copain/cervello && systemctl restart copain-mente && sleep 8 && curl -s http://127.0.0.1:8765/stato; echo"
