#!/bin/bash
# La mente di Copain sul cloud: installa e avvia tutto su un VPS Ubuntu (22.04 o 24.04) appena creato.
# Uso, nella console del server come root:
#   curl -fsSL https://raw.githubusercontent.com/GiuliaCorsaro/copain-maestro/main/vps/installa.sh | bash
# Con il dominio (per HTTPS, serve prima il record A che punta al server):
#   curl -fsSL https://raw.githubusercontent.com/GiuliaCorsaro/copain-maestro/main/vps/installa.sh | DOMINIO=mente.giuliacorsaro.com bash
# Si puo' rilanciare: aggiorna e riavvia senza toccare la mente gia' copiata.
#
# Cosa fa: sistema aggiornato da solo, firewall (solo 22, 80, 443), blocco di chi sbaglia l'accesso (fail2ban),
# un utente senza privilegi "copain", la mente che risponde SOLO in locale (127.0.0.1:8765) e nginx davanti,
# con un limite di richieste per indirizzo e messaggi piccoli. Nessun messaggio viene salvato, tranne le chiacchierate di chi
# accende "Impara dalle nostre chiacchierate" nell'app: restano qui (cervello/conversazioni) al massimo 30 giorni, per l'insegnante sul PC.
# Lo studio sul cloud (copain.service) parte quando c'e' un punto di studio mandato dal PC, e si ferma da solo quando il PC studia.
set -e
echo "== Copain: preparo la mente sul cloud =="
export DEBIAN_FRONTEND=noninteractive
apt-get update -y -q
apt-get upgrade -y -q
apt-get install -y -q python3 python3-numpy python3-pip git nginx ufw curl unattended-upgrades fail2ban certbot python3-certbot-nginx
dpkg-reconfigure -f noninteractive unattended-upgrades >/dev/null 2>&1 || true
systemctl enable -q --now fail2ban
# memoria di scorta
if [ ! -f /swapfile ]; then fallocate -l 4G /swapfile && chmod 600 /swapfile && mkswap /swapfile >/dev/null && swapon /swapfile && echo '/swapfile none swap sw 0 0' >> /etc/fstab; fi
id copain >/dev/null 2>&1 || useradd -m -s /bin/bash copain
cd /home/copain
if [ -d copain-maestro ]; then sudo -u copain git -C copain-maestro fetch -q origin main && sudo -u copain git -C copain-maestro reset -q --hard origin/main; else sudo -u copain git clone -q https://github.com/GiuliaCorsaro/copain-maestro; fi
sudo -u copain mkdir -p cervello/pubblica cervello/dal_pc cervello/conversazioni && chmod 700 cervello/conversazioni
# PyTorch senza scheda grafica, per studiare sul cloud quando il PC e' spento
python3 -c "import torch" 2>/dev/null || pip3 install -q --break-system-packages torch --index-url https://download.pytorch.org/whl/cpu || echo "ATTENZIONE: PyTorch non installato, lo studio sul cloud usera' numpy (piu' lento)" 
chmod 700 /home/copain

cat > /etc/systemd/system/copain-mente.service <<'U'
[Unit]
Description=La mente di Copain: risponde ai telefoni
After=network-online.target
Wants=network-online.target
ConditionPathExists=/home/copain/cervello/pubblica/parla.q
[Service]
User=copain
WorkingDirectory=/home/copain/copain-maestro/lingua
Environment=OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
ExecStart=/usr/bin/python3 -u /home/copain/copain-maestro/lingua/mente.py /home/copain/cervello/pubblica 8765
Restart=always
RestartSec=10
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=read-only
ReadWritePaths=/home/copain/copain-maestro/lingua /home/copain/cervello/conversazioni
[Install]
WantedBy=multi-user.target
U

# lo studio sul cloud: un processore solo e precedenza bassa, cosi' la mente risponde sempre prima; si ferma da solo quando studia il PC
cat > /etc/systemd/system/copain.service <<'U'
[Unit]
Description=Studio di Copain sul cloud (a turno col PC)
After=network-online.target
ConditionPathExists=|/home/copain/cervello/punto_gpu.npz
ConditionPathExists=|/home/copain/cervello/dal_pc/punto_gpu.npz
[Service]
User=copain
WorkingDirectory=/home/copain/copain-maestro/lingua
Environment=GPU=1 GPU_FORZA=1 LOTTO=24 TURNO=cloud OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ExecStart=/usr/bin/python3 -u /home/copain/copain-maestro/lingua/in_linea.py /home/copain/cervello
Restart=always
RestartSec=60
Nice=15
CPUWeight=20
MemoryMax=3G
[Install]
WantedBy=multi-user.target
U

# ogni 5 minuti: se il PC ha mandato una versione nuova (in cervello/dal_pc), la passa alla mente
cat > /etc/systemd/system/copain-aggiorna.service <<'U'
[Unit]
Description=Passa alla mente la versione mandata dal PC
[Service]
Type=oneshot
User=copain
ExecStart=/usr/bin/python3 /home/copain/copain-maestro/vps/aggiorna.py /home/copain/cervello
U
cat > /etc/systemd/system/copain-aggiorna.timer <<'U'
[Unit]
Description=Ogni 5 minuti controlla se il PC ha mandato una versione nuova
[Timer]
OnBootSec=2min
OnUnitActiveSec=5min
[Install]
WantedBy=timers.target
U

# quando arriva il primo punto di studio dal PC, lo studio sul cloud parte da solo
cat > /etc/systemd/system/copain.path <<'U'
[Unit]
Description=Fa partire lo studio sul cloud quando c'e' un punto di studio
[Path]
PathExists=/home/copain/cervello/dal_pc/punto_gpu.npz
Unit=copain.service
[Install]
WantedBy=multi-user.target
U

cat > /etc/nginx/conf.d/copain-limiti.conf <<'N'
limit_req_zone $binary_remote_addr zone=copain:10m rate=20r/m;
N
# nasconde la versione di nginx, se nginx.conf non lo fa gia'
grep -q '^\s*server_tokens' /etc/nginx/nginx.conf || sed -i 's/^\(\s*\)# *server_tokens off;/\1server_tokens off;/' /etc/nginx/nginx.conf
V6=''; [ -f /proc/net/if_inet6 ] && V6='listen [::]:80 default_server;'  # senza IPv6 nel sistema nginx non partirebbe
cat > /etc/nginx/sites-available/default <<N
server {
  listen 80 default_server;
  $V6
  server_name ${DOMINIO:-_};
  client_max_body_size 16k;
  location = /parla { limit_except POST { deny all; } limit_req zone=copain burst=5 nodelay; proxy_pass http://127.0.0.1:8765; proxy_set_header X-Real-IP \$remote_addr; proxy_read_timeout 30s; }
  location = /stato { limit_except GET HEAD { deny all; } limit_req zone=copain burst=5 nodelay; proxy_pass http://127.0.0.1:8765; }
  location / { return 404; }
}
N
nginx -t -q
systemctl daemon-reload
systemctl enable -q nginx copain-mente
systemctl enable -q --now copain-aggiorna.timer
systemctl enable -q copain
systemctl enable -q --now copain.path
systemctl restart nginx
[ -f /home/copain/cervello/pubblica/parla.q ] && systemctl restart copain-mente || true
systemctl restart copain 2>/dev/null || true
ufw allow OpenSSH >/dev/null; ufw allow 80/tcp >/dev/null; ufw allow 443/tcp >/dev/null; ufw --force enable >/dev/null
if [ -n "$DOMINIO" ]; then
  certbot --nginx -d "$DOMINIO" --non-interactive --agree-tos --register-unsafely-without-email --redirect -q && echo "OK: HTTPS attivo su https://$DOMINIO" || echo "ATTENZIONE: HTTPS non riuscito. Il record A di $DOMINIO punta gia' a questo server?"
fi
sleep 3
echo
IP=$(curl -fsS -4 https://api.ipify.org 2>/dev/null || hostname -I | cut -d' ' -f1)
echo "Indirizzo del server: $IP"
if systemctl is-active --quiet copain-mente; then echo "OK: la mente risponde. Prova: curl http://$IP/stato"
elif [ -f /home/copain/cervello/pubblica/parla.q ]; then echo "ATTENZIONE: la mente non e' partita:"; journalctl -u copain-mente -n 20 --no-pager
else echo "Manca ancora la mente: copiala dal PC con pc/trasloco.ps1, poi rilancia questo script."; fi
