"""La sua lingua, allenata dal maestro. Stessa rete di Lingua.java: quattro parole di contesto, uno strato tanh, un punteggio per parola.
Qui si allena con la softmax intera (il telefono usa il campionamento negativo): i punteggi restano confrontabili perché
a entrambi si somma 0.75 * log(volte), come fanno logp() sul telefono ed esame() sull'origine.
Uscita: parole.json (era, p, v, g, d, h) e pesi.q (NXQ1 compresso, lo stesso formato di Coro.java)."""
import os, re, math, json, gzip, struct, hashlib, random, sys, time
import numpy as np

V, N = 9000, 4
D = int(os.environ.get('D', 48)); H = int(os.environ.get('H', 160))
EP = int(os.environ.get('EP', 12)); LR = float(os.environ.get('LR', 1e-3)); B = 256; DROP = float(os.environ.get('DROP', .3)); WD = float(os.environ.get('WD', 1e-5))
QUI = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('OUT', QUI)
P = re.compile(r"[^\W\d_]+['’]?|[,;:]")

def pezzi(s): return P.findall(s)
def frase_ok(s):
    s = re.sub(r'\s+', ' ', re.sub(r'\([^)]*\)', '', s)).strip(); k = len(pezzi(s))
    return s if 4 <= k <= 24 and not re.search(r'[0-9\[\]{}=<>|/\\@#%]', s) and re.match(r'^[A-ZÀ-ÝÈ].*[.!?]$', s) else None
def frasi(t):
    o = []
    for s in re.split(r'(?<=[.!?])\s+(?=[A-ZÀ-ÝÈ])', re.sub(r'\s+', ' ', t)):
        x = frase_ok(s)
        if x: o.append(x)
    return o

def leggi(nome):
    f = os.path.join(QUI, nome)
    return frasi(open(f, encoding='utf-8').read().replace('\n', ' ')) if os.path.exists(f) else []

def corpus():
    """La voce sua pesa tre volte: e' quella che deve imparare a fare. Le frasi pubbliche danno la grammatica."""
    voce, schemi = [], leggi('voce_schemi.txt')
    for f in ('voce1.txt', 'voce2.txt', 'voce_esistente.txt'): voce += leggi(f)
    pub = []
    for f in sorted(os.listdir(QUI)):
        if f.startswith('pubblico') and f.endswith('.txt'): pub += [l.strip() for l in open(os.path.join(QUI, f), encoding='utf-8') if frase_ok(l.strip())]
    voce = list(dict.fromkeys(voce)); pub = list(dict.fromkeys(pub))
    r = random.Random(7); r.shuffle(voce); r.shuffle(pub)
    kv, kp = max(60, len(voce) // 12), max(60, len(pub) // 20)
    # l'esame sulla sua voce solo su frasi scritte a mano: gli schemi si somigliano troppo e direbbero che e' bravissimo
    return voce[kv:] + schemi, pub[kp:], voce[:kv], pub[:kp]

def parole(testi):
    c, g, S = {}, {}, 0
    for x in testi:
        S += 1
        for i, w in enumerate(pezzi(x)):
            k = w.lower(); c[k] = c.get(k, 0) + 1
            if i > 0 and w[:1].isupper(): g[k] = g.get(k, 0) + 1
    tutte = sorted(((k, n) for k, n in c.items() if n >= 2), key=lambda z: (-z[1], z[0]))
    tenute = tutte[:V - 3]; ign = sum(n for _, n in tutte[V - 3:])
    p = ['<s>', '</s>', '<?>'] + [k for k, _ in tenute]
    v = [1 + N * S, 1 + S, 1 + ign] + [n for _, n in tenute]
    gr = [0, 0, 0] + [g.get(k, 0) for k, _ in tenute]
    return p, v, gr

def codifica(testi, id):
    X, Y = [], []
    for f in testi:
        q = [0] * N + [id.get(w.lower(), 2) for w in pezzi(f)] + [1]
        for i in range(N, len(q)):
            if q[i] == 2: continue
            X.append(q[i - N:i]); Y.append(q[i])
    return np.array(X, dtype=np.int32), np.array(Y, dtype=np.int32)

class Rete:
    def __init__(s, n, seme=1):
        r = np.random.default_rng(seme); s.n = n
        s.e = (r.standard_normal((n, D)) * .1).astype(np.float32)
        s.w1 = (r.standard_normal((H, N * D)) / np.sqrt(N * D)).astype(np.float32); s.b1 = np.zeros(H, np.float32)
        s.w2 = (r.standard_normal((n, H)) * .01).astype(np.float32); s.b2 = np.zeros(n, np.float32)
    def tutti(s): return [s.e, s.w1, s.b1, s.w2, s.b2]
    def avanti(s, X, drop=0., rng=None):
        x = s.e[X].reshape(len(X), N * D)
        if drop: x = x * (rng.random(x.shape) >= drop) / (1 - drop)
        h = np.tanh(x @ s.w1.T + s.b1); return x, h
    def logit(s, h, prior): z = h @ s.w2.T + s.b2 + prior; z[:, 0] = -1e9; return z

def logp_medio(R, X, Y, prior):
    t = 0.
    for i in range(0, len(X), 2048):
        _, h = R.avanti(X[i:i + 2048]); z = R.logit(h, prior); m = z.max(1, keepdims=True)
        lz = m[:, 0] + np.log(np.exp(z - m).sum(1)); t += (z[np.arange(len(z)), Y[i:i + 2048]] - lz).sum()
    return t / len(X)

def allena(R, X, Y, prior, prove, ep=EP):
    m = [np.zeros_like(a) for a in R.tutti()]; v = [np.zeros_like(a) for a in R.tutti()]; t = 0; rng = np.random.default_rng(3); meglio = None
    for e in range(ep):
        o = rng.permutation(len(X)); t0 = time.time()
        for i in range(0, len(o), B):
            j = o[i:i + B]; xb, yb = X[j], Y[j]; x, h = R.avanti(xb, DROP, rng); z = R.logit(h, prior)
            z -= z.max(1, keepdims=True); p = np.exp(z); p /= p.sum(1, keepdims=True); p[np.arange(len(j)), yb] -= 1; p /= len(j)
            gw2 = p.T @ h; gb2 = p.sum(0); gh = p @ R.w2; gh *= 1 - h * h
            gw1 = gh.T @ x; gb1 = gh.sum(0); gx = (gh @ R.w1).reshape(len(j), N, D)
            ge = np.zeros_like(R.e); np.add.at(ge, xb, gx * (x.reshape(len(j), N, D) != 0) if DROP else gx)
            t += 1
            for k, (a, g) in enumerate(zip(R.tutti(), [ge, gw1, gb1, gw2, gb2])):
                m[k] = .9 * m[k] + .1 * g; v[k] = .999 * v[k] + .001 * g * g
                a -= LR * ((m[k] / (1 - .9 ** t)) / (np.sqrt(v[k] / (1 - .999 ** t)) + 1e-8) + WD * a)
        r = [round(float(np.exp(-logp_medio(R, a, b, prior))), 1) for a, b in prove]
        print(f'giro {e + 1}: incertezza {r} ({time.time() - t0:.0f} s)', flush=True)
        voto = math.log(r[0]) * .6 + math.log(r[1]) * .4
        if meglio is None or voto < meglio[0]: meglio = (voto, r, [a.copy() for a in R.tutti()]); resta = 2
        else:
            resta -= 1
            if not resta: print('smette: non migliora più'); break
    for a, b in zip(R.tutti(), meglio[2]): a[...] = b
    return meglio[1]

def piatti(R): return np.concatenate([a.ravel() for a in R.tutti()]).astype(np.float32)

def stringi(x, n):
    """Come Coro.stringi: blocchi di 256 numeri da un byte, con la loro scala."""
    F = len(x); o = bytearray(b'NXQ1' + struct.pack('<4i', F, n, D, H))
    for i in range(0, F, 256):
        b = x[i:i + 256]; s = float(np.abs(b).max()) / 127
        o += struct.pack('<f', s); o += (np.clip(np.round(b / s), -127, 127) if s > 0 else np.zeros(len(b))).astype(np.int8).tobytes()
    return gzip.compress(bytes(o), 6, mtime=0)

if __name__ == '__main__':
    voce, pub, pv, pp = corpus()
    print(f'sua voce {len(voce)} frasi, pubbliche {len(pub)} frasi; a parte per l\'esame {len(pv)} + {len(pp)}')
    p, v, g = parole(voce * 3 + pub); id = {w: i for i, w in enumerate(p) if i > 2}
    prior = (.75 * np.log(np.maximum(1, np.array(v, np.float64)))).astype(np.float32)
    X, Y = codifica(voce * 3 + pub, id); prove = [codifica(pv, id), codifica(pp, id)]
    print(f'{len(p)} parole, {len(X)} posti da indovinare, rete D={D} H={H}')
    R = Rete(len(p)); esito = allena(R, X, Y, prior, prove)
    era = hashlib.sha256(('\n'.join(p) + f'\n{D}x{H}').encode()).hexdigest()[:12]
    json.dump({'era': era, 'p': p, 'v': v, 'g': g, 'd': D, 'h': H}, open(os.path.join(OUT, 'parole.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    q = stringi(piatti(R), len(p)); open(os.path.join(OUT, 'pesi.q'), 'wb').write(q)
    np.save(os.path.join(OUT, 'pesi.npy'), piatti(R))
    json.dump({'era': era, 'incertezza': esito, 'frasi': [len(voce), len(pub)]}, open(os.path.join(OUT, 'esito.json'), 'w'))
    print('era', era, 'pesi', len(q), 'byte', 'incertezza sua voce / pubbliche', esito)
