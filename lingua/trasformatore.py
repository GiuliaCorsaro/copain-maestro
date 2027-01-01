"""La sua lingua, quinta era: un transformer piccolo, con lo schema di nanoGPT (GPT-2) ma scritto a mano in numpy.
- pezzi di parola (pezzi.py); riga = <s> messaggio <sep> risposta </s>; impara solo sulla risposta (come i modelli che conversano)
- normalizzazione prima di ogni blocco (pre-LN), attenzione causale a piu' teste, MLP 4x con GELU, posizioni imparate
- parole d'ingresso e d'uscita con gli stessi pesi; pesi iniziali 0.02, proiezioni di ritorno 0.02/sqrt(2L); nessun bias nei lineari
- AdamW (beta2 0.99, weight decay 0.1 sulle matrici), riscaldamento breve e discesa a coseno, taglio del gradiente a 1
Uscita: parla.json (era, dimensioni, pezzi) e parla.q (NXQ3: blocchi da 256 numeri da un byte con la loro scala)."""
import os, sys, json, gzip, struct, hashlib, math, random, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pezzi import Pezzi

QUI = os.path.dirname(os.path.abspath(__file__))
C = dict(d=int(os.environ.get('D', 96)), l=int(os.environ.get('L', 4)), t=int(os.environ.get('T', 64)), h=int(os.environ.get('TESTE', 4)))
EP = int(os.environ.get('EP', 8)); LR = float(os.environ.get('LR', 1e-3)); B = int(os.environ.get('B', 32)); DROP = float(os.environ.get('DROP', .15)); WD = .1
S, FINE, SEP = 1, 2, 3

def gelu(u): t = np.tanh(.7978845608 * (u + .044715 * u ** 3)); return .5 * u * (1 + t), t
def dgelu(u, t): return .5 * (1 + t) + .5 * u * (1 - t * t) * .7978845608 * (1 + 3 * .044715 * u * u)

class Rete:
    def __init__(s, V, c=C, seme=1, f=np.float32):
        r = np.random.default_rng(seme); d, L, T = c['d'], c['l'], c['t']; s.c = dict(c); s.V = V; n = lambda *sh, sd=.02: (r.standard_normal(sh) * sd).astype(f)
        s.p = {'E': n(V, d), 'P': n(T, d), 'gf': np.ones(d, f), 'bf': np.zeros(d, f)}
        for i in range(L):
            s.p.update({f'g1{i}': np.ones(d, f), f'b1{i}': np.zeros(d, f), f'qkv{i}': n(d, 3 * d), f'o{i}': n(d, d, sd=.02 / math.sqrt(2 * L)),
                        f'g2{i}': np.ones(d, f), f'b2{i}': np.zeros(d, f), f'w1{i}': n(d, 4 * d), f'w2{i}': n(4 * d, d, sd=.02 / math.sqrt(2 * L))})
    def nomi(s): return list(s.p)

def ln(x, g, b):
    mu = x.mean(-1, keepdims=True); v = ((x - mu) ** 2).mean(-1, keepdims=True); r = 1 / np.sqrt(v + 1e-5); xh = (x - mu) * r
    return xh * g + b, (xh, r, g)
def dln(dy, cache):
    xh, r, g = cache; dg = (dy * xh).reshape(-1, xh.shape[-1]).sum(0); db = dy.reshape(-1, xh.shape[-1]).sum(0); dxh = dy * g
    return r * (dxh - dxh.mean(-1, keepdims=True) - xh * (dxh * xh).mean(-1, keepdims=True)), dg, db

def avanti(R, X, drop=0., rng=None):
    p = R.p; Bn, T = X.shape; d = R.c['d']; H = R.c['h']; dh = d // H; cs = {'X': X}; mask = np.triu(np.full((T, T), -1e9, np.float32), 1)
    def dr(x):
        if not drop: return x, None
        m = (rng.random(x.shape) >= drop).astype(x.dtype) / (1 - drop); return x * m, m
    h = p['E'][X] + p['P'][:T]; h, cs['m0'] = dr(h)
    for i in range(R.c['l']):
        a, c1 = ln(h, p[f'g1{i}'], p[f'b1{i}']); qkv = a @ p[f'qkv{i}']
        q, k, v = [z.reshape(Bn, T, H, dh).transpose(0, 2, 1, 3) for z in np.split(qkv, 3, -1)]
        sc = q @ k.transpose(0, 1, 3, 2) / math.sqrt(dh) + mask; sc -= sc.max(-1, keepdims=True); pa = np.exp(sc); pa /= pa.sum(-1, keepdims=True)
        o = (pa @ v).transpose(0, 2, 1, 3).reshape(Bn, T, d); y = o @ p[f'o{i}']; y, ma = dr(y); h = h + y
        m, c2 = ln(h, p[f'g2{i}'], p[f'b2{i}']); u = m @ p[f'w1{i}']; gu, tt = gelu(u); z = gu @ p[f'w2{i}']; z, mz = dr(z); h = h + z
        cs[i] = (a, c1, q, k, v, pa, o, ma, m, c2, u, gu, tt, mz)
    f, cf = ln(h, p['gf'], p['bf']); cs['f'] = (f, cf)
    return f @ p['E'].T, cs

def perdita_e_grad(R, X, Y, W, drop=0., rng=None, grad=True):
    lg, cs = avanti(R, X, drop, rng); lg = lg - lg.max(-1, keepdims=True); pr = np.exp(lg); pr /= pr.sum(-1, keepdims=True)
    k = max(float(W.sum()), 1.); ix = np.arange(X.shape[0])[:, None], np.arange(X.shape[1])[None]
    L = -float((np.log(pr[ix + (Y,)] + 1e-12) * W).sum()) / k
    if not grad: return L, None
    p = R.p; G = {n: np.zeros_like(a) for n, a in p.items()}; Bn, T = X.shape; d = R.c['d']; H = R.c['h']; dh = d // H
    dl = pr; dl[ix + (Y,)] -= 1; dl *= (W / k)[..., None]
    f, cf = cs['f']; G['E'] += dl.reshape(-1, R.V).T @ f.reshape(-1, d); df = dl @ p['E']
    dh_, G['gf'], G['bf'] = dln(df, cf)
    for i in range(R.c['l'] - 1, -1, -1):
        a, c1, q, kk, v, pa, o, ma, m, c2, u, gu, tt, mz = cs[i]
        dz = dh_ * mz if mz is not None else dh_
        G[f'w2{i}'] = gu.reshape(-1, 4 * d).T @ dz.reshape(-1, d); dgu = dz @ p[f'w2{i}'].T; du = dgu * dgelu(u, tt)
        G[f'w1{i}'] = m.reshape(-1, d).T @ du.reshape(-1, 4 * d); dm = du @ p[f'w1{i}'].T
        dx, G[f'g2{i}'], G[f'b2{i}'] = dln(dm, c2); dh_ = dh_ + dx
        dy = dh_ * ma if ma is not None else dh_
        G[f'o{i}'] = o.reshape(-1, d).T @ dy.reshape(-1, d); do = (dy @ p[f'o{i}'].T).reshape(Bn, T, H, dh).transpose(0, 2, 1, 3)
        dpa = do @ v.transpose(0, 1, 3, 2); dv = pa.transpose(0, 1, 3, 2) @ do
        ds = pa * (dpa - (dpa * pa).sum(-1, keepdims=True)) / math.sqrt(dh); dq = ds @ kk; dk = ds.transpose(0, 1, 3, 2) @ q
        dqkv = np.concatenate([z.transpose(0, 2, 1, 3).reshape(Bn, T, d) for z in (dq, dk, dv)], -1)
        G[f'qkv{i}'] = a.reshape(-1, d).T @ dqkv.reshape(-1, 3 * d); da = dqkv @ p[f'qkv{i}'].T
        dx, G[f'g1{i}'], G[f'b1{i}'] = dln(da, c1); dh_ = dh_ + dx
    if cs['m0'] is not None: dh_ = dh_ * cs['m0']
    G['P'][:T] += dh_.sum(0); np.add.at(G['E'], X, dh_)
    return L, G

# ---- i dati: righe <s> messaggio <sep> risposta </s>, pesate solo sulla risposta
def riga(z, msg, frase, T):
    m = z.codifica(msg)[:T // 2] if msg else []; r = z.codifica(frase)
    q = [S] + m + [SEP] + r + [FINE]; q = q[:T + 1]; w = [0.] * (len(m) + 1) + [1.] * (len(q) - len(m) - 2)
    return q[:-1], q[1:], w

def lotti(righe, B, rng=None):
    righe = sorted(righe, key=lambda r: len(r[0])); bl = [righe[i:i + B] for i in range(0, len(righe), B)]
    if rng is not None: rng.shuffle(bl)
    for b in bl:
        T = max(len(x) for x, _, _ in b); X = np.zeros((len(b), T), np.int32); Y = np.zeros_like(X); W = np.zeros(X.shape, np.float32)
        for j, (x, y, w) in enumerate(b): X[j, :len(x)] = x; Y[j, :len(y)] = y; W[j, :len(w)] = w
        yield X, Y, W

def valuta(R, righe):
    t = k = 0.
    for X, Y, W in lotti(righe, 64):
        L, _ = perdita_e_grad(R, X, Y, W, grad=False); t += L * W.sum(); k += W.sum()
    return round(math.exp(t / max(k, 1)), 1)

def allena(R, tr, prove, ep=EP):
    rng = np.random.default_rng(3); m = {n: np.zeros_like(a) for n, a in R.p.items()}; v = {n: np.zeros_like(a) for n, a in R.p.items()}
    passi = ep * math.ceil(len(tr) / B); t = 0; meglio = None; resta = 2
    for e in range(ep):
        t0 = time.time()
        for X, Y, W in lotti(tr, B, rng):
            t += 1; lr = LR * t / 100 if t < 100 else LR / 10 + (LR - LR / 10) * .5 * (1 + math.cos(math.pi * min(1, (t - 100) / max(1, passi - 100))))
            _, G = perdita_e_grad(R, X, Y, W, DROP, rng); nr = math.sqrt(sum(float((g * g).sum()) for g in G.values())); f = min(1., 1. / (nr + 1e-8))
            for n, a in R.p.items():
                g = G[n] * f; m[n] = .9 * m[n] + .1 * g; v[n] = .99 * v[n] + .01 * g * g
                if a.ndim == 2: a *= 1 - lr * WD
                a -= lr * (m[n] / (1 - .9 ** t)) / (np.sqrt(v[n] / (1 - .99 ** t)) + 1e-8)
        r = [valuta(R, p) for p in prove]
        print(f'giro {e + 1}: incertezza voce/pubbliche/risposte {r} ({time.time() - t0:.0f} s)', flush=True)
        voto = math.log(r[0]) * .4 + math.log(r[2]) * .4 + math.log(r[1]) * .2
        if meglio is None or voto < meglio[0]: meglio = (voto, r, {n: a.copy() for n, a in R.p.items()}); resta = 2
        else:
            resta -= 1
            if not resta: print('smette: non migliora più'); break
    R.p = meglio[2]; return meglio[1]

# ---- salvare e riaprire: l'ordine dei pesi e' quello di R.nomi(), lo stesso che leggera' il telefono
def salva(R, z, cartella, esito):
    x = np.concatenate([R.p[n].ravel() for n in R.nomi()]).astype(np.float32); c = R.c
    o = bytearray(b'NXQ3' + struct.pack('<6i', len(x), R.V, c['d'], c['l'], c['h'], c['t']))
    for i in range(0, len(x), 256):
        b = x[i:i + 256]; s = float(np.abs(b).max()) / 127
        o += struct.pack('<f', s); o += (np.clip(np.round(b / s), -127, 127) if s > 0 else np.zeros(len(b))).astype(np.int8).tobytes()
    q = gzip.compress(bytes(o), 6, mtime=0); open(os.path.join(cartella, 'parla.q'), 'wb').write(q)
    era = hashlib.sha256(q).hexdigest()[:12]
    json.dump({'era': era, 'tipo': 'transformer', **c, 'v': R.V, 'nomi': R.nomi(), 'esito': esito}, open(os.path.join(cartella, 'parla.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    return era, len(q)

def apri(cartella):
    j = json.load(open(os.path.join(cartella, 'parla.json'), encoding='utf-8')); b = gzip.decompress(open(os.path.join(cartella, 'parla.q'), 'rb').read())
    F = struct.unpack('<i', b[4:8])[0]; x = np.zeros(F, np.float32); o = 28
    for i in range(0, F, 256):
        s = struct.unpack('<f', b[o:o + 4])[0]; o += 4; k = min(256, F - i); x[i:i + k] = np.frombuffer(b[o:o + k], np.int8) * s; o += k
    R = Rete(j['v'], {k: j[k] for k in 'dlth'}); o = 0
    for n in j['nomi']:
        a = R.p[n]; a[...] = x[o:o + a.size].reshape(a.shape); o += a.size
    return R

if __name__ == '__main__':
    import allena2 as A
    d = A.dati(); z = Pezzi(json.load(open(os.path.join(QUI, 'pezzi.json'), encoding='utf-8'))); T = C['t']
    tr = [riga(z, None, f, T) for f in d['voce'] + d['pub']] + [riga(z, m, r, T) for m, r in d['coppie']]
    prove = [[riga(z, None, f, T) for f in d['es_voce']], [riga(z, None, f, T) for f in d['es_pub']], [riga(z, m, r, T) for m, r in d['es_coppie']]]
    R = Rete(len(z.pezzi)); n = sum(a.size for a in R.p.values())
    print(f"{len(z.pezzi)} pezzi, {len(tr)} righe, {sum(len(x) for x, _, _ in tr)} pezzi da leggere, rete {C} = {n} pesi", flush=True)
    esito = allena(R, tr, prove)
    senza = valuta(R, [riga(z, None, r, T) for _, r in d['es_coppie']])
    out = os.environ.get('OUT', QUI); os.makedirs(out, exist_ok=True); era, k = salva(R, z, out, {'incertezza': esito, 'risposte_senza_messaggio': senza})
    print('era', era, 'pesi', k, 'byte; incertezza', esito, 'risposte se non legge il messaggio', senza)
