"""Sul cloud, ogni 5 minuti: se il PC ha mandato una versione nuova ed e' arrivata intera, la passa alla mente (che la ricarica da sola).
Intera vuol dire: i tre file ci sono, parla.json (mandato per ultimo) non e' piu' vecchio di parla.q, e nessuno e' cambiato nell'ultimo minuto."""
import os, sys, time, shutil, json
casa = sys.argv[1] if len(sys.argv) > 1 else '/home/copain/cervello'
dal, pub = os.path.join(casa, 'dal_pc'), os.path.join(casa, 'pubblica')
nomi = ('pezzi.json', 'parla.json', 'parla.q')  # parla.q per ultimo: e' quello che la mente guarda per ricaricarsi
f = {n: os.path.join(dal, n) for n in nomi}
if not all(os.path.exists(x) for x in f.values()): sys.exit(0)
t = {n: os.path.getmtime(x) for n, x in f.items()}
if time.time() - max(t.values()) < 60 or t['parla.json'] < t['parla.q']: sys.exit(0)
q = os.path.join(pub, 'parla.q')
if os.path.exists(q) and os.path.getmtime(q) >= t['parla.q']: sys.exit(0)
json.load(open(f['parla.json'], encoding='utf-8'))  # se e' rotto si ferma qui e la mente tiene la versione di prima
for n in nomi:
    shutil.copy2(f[n], os.path.join(pub, n + '.nuovo')); os.replace(os.path.join(pub, n + '.nuovo'), os.path.join(pub, n))
print('nuova versione passata alla mente:', json.load(open(f['parla.json'], encoding='utf-8')).get('era', '?'))
