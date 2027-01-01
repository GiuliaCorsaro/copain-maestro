"""Il cervello in linea: gira sempre sul VPS. Legge da fonti libere, pulisce, impara di continuo e si misura.
- ogni lettore (fonti.py) lavora per conto suo, piano; le frasi nuove si vedono UNA volta sola (niente imparare a memoria)
- ogni passo di allenamento mescola: meta' frasi nuove (secondo i pesi delle fonti), un terzo la sua voce (scambi del maestro), il resto ripasso
- ogni 400 passi si misura sulle stesse prove del maestro; pubblica in pubblica/ solo quando il voto migliora
- ogni ora aggiorna l'archivio del maestro (git pull): scambi nuovi, frasi giudicate
- non legge mai le chat di nessuno
Uso: python3 in_linea.py CARTELLA_DI_LAVORO"""
import os, sys, json, time, math, random, hashlib, threading, collections, subprocess, re, traceback
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
import trasformatore as Tf, allena2 as A, fonti
from pezzi import Pezzi, parole
from allena import frasi

CASA = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/cervello'); PUB = os.path.join(CASA, 'pubblica'); os.makedirs(PUB, exist_ok=True)
LR = float(os.environ.get('LR', 5e-4)); B = 32; OGNI = 400; ITALIANO = set('il lo la i gli le un una di a da in con su per e che non è mi ti si ci ma come del della al alla nel sono ho ha'.split())
BRUTTE = A.BRUTTE; stato = {'avvio': time.time(), 'letto': collections.Counter(), 'scartato': collections.Counter(), 'errori': {}, 'passi': 0}
nuove = {k: collections.deque(maxlen=20000) for k in fonti.FONTI}; ripasso = []; visti = set(); serr = threading.Lock()

def log(*x): print(time.strftime('%H:%M:%S'), *x, flush=True)

def pulisci(testo):
    for s in frasi(re.sub(r'\s+', ' ', testo)):
        w = parole(s); h = hashlib.blake2b(s.lower().encode(), digest_size=8).digest()
        if h in visti or BRUTTE.search(s) or len(w) > 30 or sum(x in ITALIANO for x in w) < max(1, len(w) // 8): continue
        visti.add(h); yield s

def lettore(nome):
    peso, fabbrica = fonti.FONTI[nome]; cart = os.path.join(CASA, 'fonti'); os.makedirs(cart, exist_ok=True); attesa = 60
    while True:
        try:
            for t in fabbrica(cart):
                for s in pulisci(t):
                    while len(nuove[nome]) >= 19000: time.sleep(5)
                    nuove[nome].append(s); stato['letto'][nome] += 1
            attesa = 60
        except Exception as e:
            with serr: stato['errori'][nome] = f'{time.strftime("%d/%m %H:%M")} {type(e).__name__}: {str(e)[:160]}'
            log('lettore', nome, e); time.sleep(attesa); attesa = min(attesa * 2, 3600)

def voce():
    try: subprocess.run(['git', '-C', os.path.dirname(QUI), 'pull', '-q'], timeout=120)
    except Exception as e: log('git', e)
    import importlib; importlib.reload(A); d = A.dati()
    return d, [(None, f) for f in d['voce']] + list(d['coppie'])

def pesca_nuove(k):
    piene = [n for n in nuove if nuove[n]]; o = []
    if not piene: return o
    pesi = [fonti.FONTI[n][0] for n in piene]
    for n in random.choices(piene, weights=pesi, k=k):
        if nuove[n]: o.append(nuove[n].popleft())
    return o

def salva_punto(R, m, v, t, f):
    np.savez(f + '.tmp.npz', **{'p_' + n: a for n, a in R.p.items()}, **{'m_' + n: a for n, a in m.items()}, **{'v_' + n: a for n, a in v.items()}, t=t)
    os.replace(f + '.tmp.npz', f + '.npz')

def main():
    z = Pezzi(json.load(open(os.path.join(QUI, 'pezzi.json'), encoding='utf-8'))); T = 64
    punto = os.path.join(CASA, 'punto'); R = Tf.apri(os.path.join(QUI, 'era5')); m = {n: np.zeros_like(a) for n, a in R.p.items()}; v = {n: np.zeros_like(a) for n, a in R.p.items()}; t = 0
    if os.path.exists(punto + '.npz'):
        q = np.load(punto + '.npz')
        for n in R.p: R.p[n] = q['p_' + n]; m[n] = q['m_' + n]; v[n] = q['v_' + n]
        t = int(q['t']); log('riprendo dal passo', t)
    d, mia = voce(); ultimo_pull = time.time()
    fp = os.path.join(CASA, 'prove.json')  # le prove restano sempre le stesse, cosi' i voti si confrontano nel tempo
    if not os.path.exists(fp): json.dump({'voce': d['es_voce'], 'pub': d['es_pub'], 'coppie': d['es_coppie']}, open(fp, 'w', encoding='utf-8'), ensure_ascii=False)
    P = json.load(open(fp, encoding='utf-8')); esame = {mm for mm, _ in P['coppie']} | set(P['voce'])
    prove = [[Tf.riga(z, None, f, T) for f in P['voce']], [Tf.riga(z, None, f, T) for f in P['pub']], [Tf.riga(z, mm, r, T) for mm, r in P['coppie']]]
    mia = [x for x in mia if (x[0] or x[1]) not in esame]
    for x in P['voce'] + P['pub'] + [r for _, r in P['coppie']]: visti.add(hashlib.blake2b(x.lower().encode(), digest_size=8).digest())  # le frasi delle prove non si leggono mai
    best = json.load(open(os.path.join(PUB, 'parla.json'))).get('esito', {}).get('voto', 1e9) if os.path.exists(os.path.join(PUB, 'parla.json')) else 1e9
    if os.environ.get('PROVA'): fonti.FONTI = {'prova': (1, lambda c: (open(os.environ['PROVA'], encoding='utf-8').read()[i:i + 5000] for i in range(0, 10 ** 7, 5000)))}; nuove.clear(); nuove['prova'] = collections.deque(maxlen=20000)
    for n in fonti.FONTI: threading.Thread(target=lettore, args=(n,), daemon=True).start()
    rng = np.random.default_rng(int(time.time())); ultimo_punto = time.time()
    while True:
        nv = pesca_nuove(B // 2); ripasso.extend(nv); del ripasso[:max(0, len(ripasso) - 200000)]
        es = [Tf.riga(z, None, s, T) for s in nv] + [Tf.riga(z, a, b, T) for a, b in random.sample(mia, B // 3)]
        if ripasso: es += [Tf.riga(z, None, s, T) for s in random.sample(ripasso, min(len(ripasso), B - len(es)))]
        for X, Y, W in Tf.lotti(es, len(es)):
            t += 1; lr = LR * min(1, t / 200); _, G = Tf.perdita_e_grad(R, X, Y, W, Tf.DROP, rng)
            nr = math.sqrt(sum(float((g * g).sum()) for g in G.values())); f = min(1., 1. / (nr + 1e-8))
            for n, a in R.p.items():
                g = G[n] * f; m[n] = .9 * m[n] + .1 * g; v[n] = .99 * v[n] + .01 * g * g
                if a.ndim == 2: a *= 1 - lr * Tf.WD
                a -= lr * (m[n] / (1 - .9 ** t)) / (np.sqrt(v[n] / (1 - .99 ** t)) + 1e-8)
        stato['passi'] = t
        if t % OGNI == 0:
            r = [Tf.valuta(R, p) for p in prove]; voto = math.log(r[0]) * .4 + math.log(r[2]) * .4 + math.log(r[1]) * .2
            stato['prova'] = {'passo': t, 'incertezza voce/pubbliche/risposte': r, 'ora': time.strftime('%d/%m %H:%M')}; log('prova', t, r)
            if voto < best - 1e-3:
                best = voto; era, k = Tf.salva(R, z, PUB, {'incertezza': r, 'voto': voto, 'passo': t}); stato['pubblicata'] = {'era': era, 'byte': k, 'passo': t, 'incertezza': r, 'ora': time.strftime('%d/%m %H:%M')}
                json.dump(json.load(open(os.path.join(QUI, 'pezzi.json'), encoding='utf-8')), open(os.path.join(PUB, 'pezzi.json'), 'w', encoding='utf-8'), ensure_ascii=False)
                log('pubblicata', era)
            with serr: json.dump({**stato, 'letto': dict(stato['letto']), 'in_attesa': {n: len(q) for n, q in nuove.items()}, 'ripasso': len(ripasso)},
                                 open(os.path.join(PUB, 'stato.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        if time.time() - ultimo_punto > 600: salva_punto(R, m, v, t, punto); ultimo_punto = time.time()
        if time.time() - ultimo_pull > 3600:
            try: d, mia = voce(); mia = [x for x in mia if (x[0] or x[1]) not in esame]
            except Exception as e: log('voce', e)
            ultimo_pull = time.time()

if __name__ == '__main__':
    try: main()
    except Exception: traceback.print_exc(); time.sleep(30); raise
