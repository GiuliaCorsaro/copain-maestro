# Collegamento automatico PC -> cloud, con una chiave dedicata (deciso da Giulia il 2/1/2027).
# Uso, in PowerShell sul PC:
#   irm "https://raw.githubusercontent.com/GiuliaCorsaro/copain-maestro/main/pc/chiave.ps1" | iex
# Crea la chiave C:\Users\<te>\copain\chiave_cloud (resta solo sul PC), la fa accettare dal server SOLO per l'utente
# "copain" (niente root, niente terminale, niente inoltri), e scrive remoto.txt: da li' il PC manda da solo al cloud
# la versione migliore ogni 20 minuti. La password di root la scrivi tu una volta; non viene salvata.
# Per togliere il collegamento: sul server cancella la riga "copain-pc" da /home/copain/.ssh/authorized_keys.
$ip = (Read-Host "Indirizzo del server (per esempio 213.165.83.213)").Trim()
$base = "$env:USERPROFILE\copain"; $k = "$base\chiave_cloud"
$PSNativeCommandArgumentPassing = 'Legacy'  # cosi' '""' arriva a ssh-keygen come password vuota, in ogni PowerShell
if (-not (Test-Path $k)) { ssh-keygen -q -t ed25519 -N '""' -f $k -C copain-pc }
if (-not (Test-Path "$k.pub")) { Write-Host "Non sono riuscito a creare la chiave." -ForegroundColor Red; return }
$pub = (Get-Content "$k.pub" -Raw).Trim()
if ($pub -notmatch '^ssh-ed25519 [A-Za-z0-9+/=]+ copain-pc$') { Write-Host "La chiave non ha la forma attesa: mi fermo." -ForegroundColor Red; return }
Write-Host "Faccio accettare la chiave al server e aggiorno il server (ti chiede la password di root, poi ci mette un minuto)..."
ssh "root@$ip" "install -d -m 700 -o copain -g copain /home/copain/.ssh && touch /home/copain/.ssh/authorized_keys && grep -q 'copain-pc' /home/copain/.ssh/authorized_keys || echo 'restrict $pub' >> /home/copain/.ssh/authorized_keys; chown copain:copain /home/copain/.ssh/authorized_keys && chmod 600 /home/copain/.ssh/authorized_keys && sudo -u copain git -C /home/copain/copain-maestro pull -q && bash /home/copain/copain-maestro/vps/installa.sh > /root/installa.log 2>&1; systemctl is-active copain-aggiorna.timer"
if ($LASTEXITCODE -ne 0) { Write-Host "Il server non ha accettato: riprova." -ForegroundColor Red; return }
Write-Host "Provo la chiave (non deve chiedere password)..."
ssh -i $k -o BatchMode=yes -o StrictHostKeyChecking=accept-new "copain@$ip" "test -d cervello/dal_pc && echo 'chiave OK'"
if ($LASTEXITCODE -ne 0) { Write-Host "La chiave non funziona ancora." -ForegroundColor Red; return }
Set-Content -Encoding ASCII "$base\remoto.txt" "copain@$ip"
Write-Host "Fatto. Adesso rilancia la riga di avvia.ps1: da li' il PC manda da solo al cloud la versione migliore." -ForegroundColor Green
