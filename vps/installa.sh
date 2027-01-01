#!/bin/bash
# Cervello in linea di Copain: installa e avvia tutto su un VPS Ubuntu 24.04 appena creato.
# Uso (nella console del server, come root):
#   curl -fsSL https://raw.githubusercontent.com/GiuliaCorsaro/copain-maestro/main/vps/installa.sh | bash
# Si puo' rilanciare: aggiorna e riavvia senza perdere quello che ha gia' imparato.
set -e
echo "== Copain: installo il cervello in linea =="
export DEBIAN_FRONTEND=noninteractive
apt-get update -y -q
apt-get install -y -q python3-numpy git nginx ufw curl unattended-upgrades
# un po' di memoria di scorta, per sicurezza
if [ ! -f /swapfile ]; then fallocate -l 2G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile && echo '/swapfile none swap sw 0 0' >> /etc/fstab; fi
id copain >/dev/null 2>&1 || useradd -m -s /bin/bash copain
cd /home/copain
if [ -d copain-maestro ]; then sudo -u copain git -C copain-maestro pull -q; else sudo -u copain git clone -q https://github.com/GiuliaCorsaro/copain-maestro; fi
# frasi pubbliche per la grammatica (Universal Dependencies): servono solo per allenare, non si ripubblicano
sudo -u copain mkdir -p ud cervello/pubblica
for r in ISDT VIT ParTUT PoSTWITA; do f=$(echo $r | tr A-Z a-z); for s in train dev; do
  [ -s ud/${r}_$s.conllu ] || sudo -u copain curl -fsSL -o ud/${r}_$s.conllu "https://raw.githubusercontent.com/UniversalDependencies/UD_Italian-$r/master/it_${f}-ud-$s.conllu" || true
done; done
chmod o+x /home/copain /home/copain/cervello; chmod -R o+rX /home/copain/cervello/pubblica
cat > /etc/systemd/system/copain.service <<'U'
[Unit]
Description=Cervello in linea di Copain
After=network-online.target
Wants=network-online.target
[Service]
User=copain
WorkingDirectory=/home/copain/copain-maestro/lingua
Environment=UD=/home/copain/ud OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
ExecStart=/usr/bin/python3 -u /home/copain/copain-maestro/lingua/in_linea.py /home/copain/cervello
Restart=always
RestartSec=30
Nice=10
[Install]
WantedBy=multi-user.target
U
# solo lettura, solo la cartella pubblica: pesi, pezzi e stato (niente di segreto)
cat > /etc/nginx/sites-available/default <<'N'
server {
  listen 80 default_server;
  listen [::]:80 default_server;
  root /home/copain/cervello/pubblica;
  autoindex off;
  location / { limit_except GET HEAD { deny all; } add_header Access-Control-Allow-Origin *; add_header Cache-Control "no-cache"; try_files $uri =404; }
}
N
systemctl daemon-reload
systemctl enable -q copain nginx
systemctl restart copain nginx
ufw allow OpenSSH >/dev/null; ufw allow 80/tcp >/dev/null; ufw --force enable >/dev/null
sleep 5
echo
systemctl is-active --quiet copain && echo "OK: il cervello in linea sta girando." || { echo "ATTENZIONE: non e' partito. Ultime righe:"; journalctl -u copain -n 20 --no-pager; }
IP=$(curl -fsS -4 https://api.ipify.org 2>/dev/null || hostname -I | cut -d' ' -f1)
echo "Indirizzo del server: $IP"
echo "Tra qualche minuto lo stato sara' qui: http://$IP/stato.json"
echo "Per vedere cosa fa: journalctl -u copain -f"
