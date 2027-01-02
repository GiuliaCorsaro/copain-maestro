"""La sua lingua, quarta era: una rete che ricorda tutta la frase (GRU) e sa di che cosa state parlando.
Legge il messaggio come media delle sue parole (c), parte da h0 = tanh(Wc c + bc) e a ogni passo riceve [parola, c].
L'uscita usa le stesse parole dell'ingresso (pesi legati): o = Wp h + bp, punteggio = E o + bo.
Allenata qui con numpy, senza librerie esterne. Il telefono la usa solo per parlare, non la allena.
Uscita: voce.json (era, parole, dimensioni) e voce.q (NXQ1, blocchi da 256 con la loro scala)."""
import os, re, json, gzip, struct, hashlib, random, time, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from allena import frase_ok, leggi, QUI
P2 = re.compile(r"[^\W\d_]+['’]?|[,;:.?!]")
def pezzi(s): return P2.findall(s.replace('’', "'"))

V = int(os.environ.get('V', 9000)); D = int(os.environ.get('D', 64)); H = int(os.environ.get('H', 192))
EP = int(os.environ.get('EP', 10)); LR = float(os.environ.get('LR', 2e-3)); B = 48; DROP = float(os.environ.get('DROP', .2))
OUT = os.environ.get('OUT', QUI); UD = os.environ.get('UD', '/home/claude/ud')
BRUTTE = re.compile(r"\b(cazz\w*|stronz\w*|puttan\w*|troi[ae]|merd\w*|coglion\w*|negr[oaie]|froci\w*|suicid\w*|stupr\w*|uccid\w*|uccis\w*|omicid\w*|strage|nazis\w*|terroris\w*|sess\w*|porn\w*|droga|fascis\w*|renzi|salvini|berlusconi|grillo|governo|partito|elezioni|politic\w*)\b", re.I)
# per la SUA voce (lezioni, insegnante, risposte della mente): qualche parolaccia puo' scappargli, come ha deciso Giulia;
# restano fuori solo gli insulti razzisti e omofobi, la pornografia, il suicidio, la violenza vera e i nomi dei politici (niente tifo politico in bocca a lui)
VOCE_VIA = re.compile(r"\b(negr[oaie]|froci\w*|porn\w*|suicid\w*|stupr\w*|uccid\w*|uccis\w*|omicid\w*|strage|nazis\w*|terroris\w*|renzi|salvini|berlusconi|grillo|meloni|schlein|conte)\b", re.I)

def pubbliche():
    o = []
    for f in sorted(os.listdir(UD)) if os.path.isdir(UD) else []:
        if not f.endswith('.conllu'): continue
        for l in open(os.path.join(UD, f), encoding='utf-8'):
            if l.startswith('# text = '):
                s = frase_ok(l[9:].strip())
                if s and not BRUTTE.search(s) and len(pezzi(s)) <= 20: o.append(s)
    return list(dict.fromkeys(o))

def coppie():
    o = []; n = 0
    for f in sorted(os.listdir(QUI)):
        if not (f.startswith('coppie') and f.endswith('.txt')): continue
        for l in open(os.path.join(QUI, f), encoding='utf-8'):
            if l.startswith('#') or '=>' not in l: continue
            a, b = l.split('=>', 1); n += 1
            for m in a.split('|'):
                for r in b.split('/'):
                    r = frase_ok(r.strip()) if r.strip()[-1:] in '.!?' else None
                    if m.strip() and r: o.append((n, m.strip(), r))
    return o

def dati():
    voce = []
    for f in ('voce1.txt', 'voce2.txt', 'voce_esistente.txt'): voce += leggi(f)
    if os.path.exists(os.path.join(QUI, 'voce_giudicata.txt')): voce += [x for x in (frase_ok(l.strip()) for l in open(os.path.join(QUI, 'voce_giudicata.txt'), encoding='utf-8')) if x]
    voce = list(dict.fromkeys(voce)); schemi = leggi('voce_schemi.txt'); pub = pubbliche(); cp = coppie()
    r = random.Random(7); r.shuffle(voce); r.shuffle(pub)
    righe = sorted({n for n, _, _ in cp}); r.shuffle(righe); esame_m = set(righe[:max(8, len(righe) // 12)])
    kv, kp = max(60, len(voce) // 12), max(200, len(pub) // 40)
    return dict(voce=voce[kv:] + schemi, pub=pub[kp:], coppie=[c[1:] for c in cp if c[0] not in esame_m],
                es_voce=voce[:kv], es_pub=pub[:kp], es_coppie=[c[1:] for c in cp if c[0] in esame_m])

def vocabolario(testi):
    c = {}
    for x in testi:
        for w in pezzi(x): k = w.lower(); c[k] = c.get(k, 0) + 1
    tenute = sorted(((k, n) for k, n in c.items() if n >= 2), key=lambda z: (-z[1], z[0]))[:V - 3]
    return ['<s>', '</s>', '<?>'] + [k for k, _ in tenute]

def ids(s, id): return [id.get(w.lower(), 2) for w in pezzi(s)]

class Rete:
    def __init__(s, n, seme=1):
        r = np.random.default_rng(seme); f = np.float32; s.n = n
        s.E = (r.standard_normal((n, D)) * .1).astype(f)
        s.Wc = (r.standard_normal((H, D)) / np.sqrt(D)).astype(f); s.bc = np.zeros(H, f)
        s.W = (r.standard_normal((3 * H, 2 * D)) / np.sqrt(2 * D)).astype(f); s.U = (r.standard_normal((3 * H, H)) / np.sqrt(H)).astype(f)
        s.b = np.zeros(3 * H, f); s.bu = np.zeros(H, f)
        s.Wp = (r.standard_normal((D, H)) / np.sqrt(H)).astype(f); s.bp = np.zeros(D, f); s.bo = np.zeros(n, f)
    NOMI = ['E', 'Wc', 'bc', 'W', 'U', 'b', 'bu', 'Wp', 'bp', 'bo']
    def tutti(s): return [getattr(s, k) for k in s.NOMI]

def sig(x): return 1 / (1 + np.exp(-x))

def lotto(es):
    """es: liste (cond, frase). Restituisce C (B,Lc) con maschera, X e Y (B,T) con maschera."""
    Bn = len(es); Lc = max(1, max(len(c) for c, _ in es)); T = max(len(f) for _, f in es) + 1
    C = np.zeros((Bn, Lc), np.int32); Cm = np.zeros((Bn, Lc), np.float32); X = np.zeros((Bn, T), np.int32); Y = np.zeros((Bn, T), np.int32); M = np.zeros((Bn, T), np.float32)
    for i, (c, f) in enumerate(es):
        c = [w for w in c if w > 2]
        if c: C[i, :len(c)] = c; Cm[i, :len(c)] = 1
        q = [0] + f; y = f + [1]; X[i, :len(q)] = q; Y[i, :len(y)] = y; M[i, :len(y)] = [0 if w == 2 else 1 for w in y]
    return C, Cm, X, Y, M

def avanti(R, C, Cm, X, drop=0., rng=None):
    Bn, T = X.shape; n = Cm.sum(1, keepdims=True)
    c = (R.E[C] * Cm[:, :, None]).sum(1) / np.maximum(n, 1)
    h = np.tanh(c @ R.Wc.T + R.bc); st = {'c': c, 'n': n, 'h0': h, 'hs': [], 'g': []}
    ex = R.E[X]
    mk = (rng.random(ex.shape) >= drop).astype(np.float32) / (1 - drop) if drop else None
    if drop: ex = ex * mk
    st['ex'] = ex; st['mk'] = mk
    for t in range(T):
        x = np.concatenate([ex[:, t], c], 1); a = x @ R.W.T + R.b; un = h @ R.U[2 * H:].T + R.bu; hu = h @ R.U[:2 * H].T
        z = sig(a[:, :H] + hu[:, :H]); r = sig(a[:, H:2 * H] + hu[:, H:]); nn = np.tanh(a[:, 2 * H:] + r * un)
        hn = (1 - z) * nn + z * h; st['g'].append((x, h, z, r, un, nn)); h = hn; st['hs'].append(h)
    Hs = np.stack(st['hs'], 1)
    if drop:
        mh = (rng.random(Hs.shape) >= drop).astype(np.float32) / (1 - drop); st['mh'] = mh; Hd = Hs * mh
    else: st['mh'] = None; Hd = Hs
    O = Hd @ R.Wp.T + R.bp; st['Hd'] = Hd; st['O'] = O
    return O @ R.E.T + R.bo, st

def perdita(R, lotti):
    t, k = 0., 0.
    for C, Cm, X, Y, M in lotti:
        z, _ = avanti(R, C, Cm, X); z[:, :, 0] = -1e9; m = z.max(2, keepdims=True); lz = m[..., 0] + np.log(np.exp(z - m).sum(2))
        lp = np.take_along_axis(z, Y[..., None], 2)[..., 0] - lz; t += (lp * M).sum(); k += M.sum()
    return float(np.exp(-t / max(k, 1)))

def indietro(R, C, Cm, X, Y, M, st, z):
    Bn, T = X.shape; G = {k: np.zeros_like(getattr(R, k)) for k in R.NOMI}
    z[:, :, 0] = -1e9; z = z - z.max(2, keepdims=True); p = np.exp(z); p /= p.sum(2, keepdims=True)
    k = max(M.sum(), 1); p[np.arange(Bn)[:, None], np.arange(T)[None], Y] -= 1; p *= (M / k)[..., None]
    O = st['O']; G['bo'] = p.sum((0, 1)); G['E'] += np.einsum('btv,btd->vd', p, O, optimize=True); dO = p @ R.E
    G['Wp'] = np.einsum('btd,bth->dh', dO, st['Hd'], optimize=True); G['bp'] = dO.sum((0, 1)); dH = dO @ R.Wp
    if st['mh'] is not None: dH = dH * st['mh']
    dh = np.zeros((Bn, H), np.float32); dc = np.zeros((Bn, D), np.float32); dex = np.zeros_like(st['ex'])
    for t in range(T - 1, -1, -1):
        x, h, zg, r, un, nn = st['g'][t]; dh = dh + dH[:, t]
        dnn = dh * (1 - zg); dz = dh * (h - nn); dhp = dh * zg
        dan = dnn * (1 - nn * nn); dr = dan * un; dun = dan * r
        daz = dz * zg * (1 - zg); dar = dr * r * (1 - r)
        da = np.concatenate([daz, dar, dan], 1); dhu = np.concatenate([daz, dar], 1)
        G['W'] += da.T @ x; G['b'] += da.sum(0); G['U'][:2 * H] += dhu.T @ h; G['U'][2 * H:] += dun.T @ h; G['bu'] += dun.sum(0)
        dhp += dhu @ R.U[:2 * H] + dun @ R.U[2 * H:]; dx = da @ R.W; dex[:, t] = dx[:, :D]; dc += dx[:, D:]; dh = dhp
    d0 = dh * (1 - st['h0'] ** 2); G['Wc'] = d0.T @ st['c']; G['bc'] = d0.sum(0); dc += d0 @ R.Wc
    if st['mk'] is not None: dex = dex * st['mk']
    np.add.at(G['E'], X, dex)
    dcw = (dc / np.maximum(st['n'], 1))[:, None, :] * Cm[:, :, None]; np.add.at(G['E'], C, dcw)
    return G

def allena(R, es, prove, ep=EP):
    es = sorted(es, key=lambda e: len(e[1])); rng = np.random.default_rng(3)
    blocchi = [es[i:i + B] for i in range(0, len(es), B)]
    m = {k: np.zeros_like(getattr(R, k)) for k in R.NOMI}; v = {k: np.zeros_like(getattr(R, k)) for k in R.NOMI}; t = 0; meglio = None; resta = 2
    for e in range(ep):
        t0 = time.time(); rng.shuffle(blocchi); lr = LR * (.75 ** max(0, e - 3))
        for bl in blocchi:
            C, Cm, X, Y, M = lotto(bl); z, st = avanti(R, C, Cm, X, DROP, rng); G = indietro(R, C, Cm, X, Y, M, st, z)
            nrm = np.sqrt(sum(float((g * g).sum()) for g in G.values())); f = min(1., 5. / (nrm + 1e-8)); t += 1
            for k in R.NOMI:
                g = G[k] * f; a = getattr(R, k); m[k] = .9 * m[k] + .1 * g; v[k] = .999 * v[k] + .001 * g * g
                a -= lr * (m[k] / (1 - .9 ** t)) / (np.sqrt(v[k] / (1 - .999 ** t)) + 1e-8)
        r = [round(perdita(R, p), 1) for p in prove]
        print(f'giro {e + 1}: incertezza voce/pubbliche/risposte {r} ({time.time() - t0:.0f} s)', flush=True)
        voto = np.log(r[0]) * .4 + np.log(r[2]) * .4 + np.log(r[1]) * .2
        if meglio is None or voto < meglio[0]: meglio = (voto, r, [a.copy() for a in R.tutti()]); resta = 2
        else:
            resta -= 1
            if not resta: print('smette: non migliora più'); break
    for a, b in zip(R.tutti(), meglio[2]): a[...] = b
    return meglio[1]

def piatti(R): return np.concatenate([a.ravel() for a in R.tutti()]).astype(np.float32)

def stringi(x, n):
    F = len(x); o = bytearray(b'NXQ2' + struct.pack('<4i', F, n, D, H))
    for i in range(0, F, 256):
        b = x[i:i + 256]; s = float(np.abs(b).max()) / 127
        o += struct.pack('<f', s); o += (np.clip(np.round(b / s), -127, 127) if s > 0 else np.zeros(len(b))).astype(np.int8).tobytes()
    return gzip.compress(bytes(o), 6, mtime=0)

def apri(cartella=QUI):
    j = json.load(open(os.path.join(cartella, 'voce.json'), encoding='utf-8')); b = gzip.decompress(open(os.path.join(cartella, 'voce.q'), 'rb').read())
    F, n, d, h = struct.unpack('<4i', b[4:20]); x = np.zeros(F, np.float32); o = 20
    for i in range(0, F, 256):
        s = struct.unpack('<f', b[o:o + 4])[0]; o += 4; k = min(256, F - i); x[i:i + k] = np.frombuffer(b[o:o + k], np.int8) * s; o += k
    global D, H; D, H = d, h; R = Rete(n); o = 0
    for k in R.NOMI:
        a = getattr(R, k); a[...] = x[o:o + a.size].reshape(a.shape); o += a.size
    return R, j

if __name__ == '__main__':
    d = dati(); print({k: len(v) for k, v in d.items()})
    rip = int(os.environ.get('RIP', 4))
    p = vocabolario(d['voce'] * 3 + [r for _, r in d['coppie']] * 2 + [m for m, _ in d['coppie']] + d['pub']); id = {w: i for i, w in enumerate(p) if i > 2}
    es = [([], ids(f, id)) for f in d['voce'] * 2 + d['pub']] + [(ids(m, id), ids(r, id)) for m, r in d['coppie']] * rip
    prove = [[lotto(x[i:i + 64]) for i in range(0, len(x), 64)] for x in (
        [([], ids(f, id)) for f in d['es_voce']], [([], ids(f, id)) for f in d['es_pub']], [(ids(m, id), ids(r, id)) for m, r in d['es_coppie']])]
    print(f'{len(p)} parole, {len(es)} esempi, rete D={D} H={H}', flush=True)
    R = Rete(len(p)); esito = allena(R, es, prove)
    senza = round(perdita(R, [lotto([([], f) for _, f in [(ids(m, id), ids(r, id)) for m, r in d['es_coppie']]][i:i + 64]) for i in range(0, len(d['es_coppie']), 64)]), 1)
    era = hashlib.sha256(('\n'.join(p) + f'\nGRU{D}x{H}').encode()).hexdigest()[:12]
    json.dump({'era': era, 'tipo': 'gru', 'p': p, 'd': D, 'h': H}, open(os.path.join(OUT, 'voce.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    q = stringi(piatti(R), len(p)); open(os.path.join(OUT, 'voce.q'), 'wb').write(q)
    json.dump({'era': era, 'incertezza': esito, 'risposte_senza_messaggio': senza, 'esempi': {k: len(v) for k, v in d.items()}}, open(os.path.join(OUT, 'esito2.json'), 'w'))
    print('era', era, 'pesi', len(q), 'byte; incertezza', esito, 'risposte se non legge il messaggio', senza)
