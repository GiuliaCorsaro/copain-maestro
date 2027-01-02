"""Sul cloud, ogni 5 minuti: se il PC ha mandato una versione nuova ed e' arrivata intera, la passa alla mente (che la ricarica da sola).
Intera vuol dire: i tre file ci sono, parla.json (mandato per ultimo) non e' piu' vecchio di parla.q, e nessuno e' cambiato nell'ultimo minuto."""
import os, sys, time, shutil, json, subprocess
casa = sys.argv[1] if len(sys.argv) > 1 else '/home/copain/cervello'
# tutto l'archivio (lezioni e programma), come ha deciso Giulia: la versione nuova si prova prima di tenerla.
# Se la mente nuova non parte o non risponde, si torna alla versione di prima. La mente si riavvia da sola quando vede i suoi file cambiati.
repo = os.path.join(os.path.dirname(casa), 'copain-maestro')
def git(*a, **k): return subprocess.run(['git', '-C', repo, *a], capture_output=True, text=True, timeout=120, **k)
try:
    prima = git('rev-parse', 'HEAD').stdout.strip()
    if git('fetch', '-q', 'origin', 'main').returncode == 0:
        dopo = git('rev-parse', 'FETCH_HEAD').stdout.strip()
        if dopo and dopo != prima:
            git('reset', '-q', '--hard', 'FETCH_HEAD')
            prova = subprocess.run([sys.executable, '-c', "import sys; sys.path.insert(0, sys.argv[1]); import mente; m = mente.Mente(sys.argv[2]); r = m.rispondi('ciao come stai?', [])[0]; assert r, 'nessuna risposta'; print(r)",
                                    os.path.join(repo, 'lingua'), os.path.join(casa, 'pubblica')], capture_output=True, text=True, timeout=240, cwd=os.path.join(repo, 'lingua'))
            if prova.returncode != 0:
                git('reset', '-q', '--hard', prima); print('versione', dopo[:7], 'scartata, resto su', prima[:7], ':', (prova.stderr or '')[-300:])
            else:
                open(os.path.join(repo, 'lingua', '.provata'), 'w').write(dopo)  # la mente lo vede e riparte con il programma nuovo
                print('aggiornato a', dopo[:7], '| prova:', prova.stdout.strip()[:80])
except Exception as e: print('archivio non aggiornato:', e)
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
