# Il cervello grande: stessi esempi del piccolo, ma molti piu' neuroni e un modo piu' fine di leggere le parole.
# Gira sul server (api.php?a=pensa), non sul telefono. Uso:
#   ESAME=1 python3 grande.py          -> si allena senza le frasi dell'esame e dice il voto
#   python3 grande.py                  -> cervello finale in grande.bin (+ grande.json con impronta)
import os, sys, re, json, random, struct, hashlib, unicodedata, time
import numpy as np, scipy.sparse as sp
sys.path.insert(0, '.'); from insegna import F
ESCLUDI, ESAME = set(), {}
if os.environ.get('ESAME'):
    sys.path.insert(0, 'prove'); from esame import ESAME
    ESCLUDI = {x for v in ESAME.values() for x in v}
random.seed(7); np.random.seed(7)
D = 1 << 15; H = int(os.environ.get('H', '384')); EP = int(os.environ.get('EP', '18'))

def liscia(t): t = unicodedata.normalize('NFD', t.lower()); t = ''.join(c for c in t if not '\u0300' <= c <= '\u036f'); return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]', ' ', t)).strip()
def h(s):
    x = 2166136261
    for c in s: x = ((x ^ ord(c)) * 16777619) & 0xffffffff
    return x % D
def tratti(t):
    """Parole intere, pezzi di parola da 2 a 5 lettere, coppie e terne di parole. Identico in api.php."""
    p = [w for w in liscia(t).split(' ') if w]; v = {}
    for w in p:
        v[h('=' + w)] = 1.0; q = '<' + w + '>'
        for n in (2, 3, 4, 5):
            for i in range(len(q) - n + 1): v[h(q[i:i + n])] = .5
    for a, b in zip(p, p[1:]): v[h(a + '_' + b)] = .8
    for a, b, c in zip(p, p[1:], p[2:]): v[h(a + '_' + b + '_' + c)] = .7
    s = sum(x * x for x in v.values()) ** .5 or 1
    return {k: x / s for k, x in v.items()}
def matrice(ts):
    r, c, d = [], [], []
    for i, t in enumerate(ts):
        for k, x in tratti(t).items(): r.append(i); c.append(k); d.append(x)
    return sp.csr_matrix((np.array(d, np.float32), (r, c)), shape=(len(ts), D))

K = list(F)
PRE = ['', '', '', 'oggi ', 'senti ', 'uffa ', 'oddio ', 'guarda ', 'boh ', 'ma ', 'sai che ', 'allora ', 'ti dico che ', 'copain ', 'ehi ']
POST = ['', '', '', ' oggi', ' davvero', ' da morire', ' tantissimo', ' adesso', ' un sacco', ' ultimamente', ' sai', ' eh']
def refuso(s):
    if len(s) < 6: return s
    i = random.randrange(1, len(s) - 1); r = random.random()
    return s[:i] + s[i + 1:] if r < .35 else s[:i] + s[i] + s[i:] if r < .6 else s[:i] + s[i + 1] + s[i] + s[i + 2:] if r < .9 else s[:i] + random.choice('abcdeilmnorst') + s[i + 1:]
def genere(s): return re.sub(r'(stanc|content|arrabbiat|preoccupat|stressat|annoiat|agitat|esaust|distrutt|sol|malat|furios|nervos)(o|a)\b', lambda m: m.group(1) + random.choice('oa'), s)
def aumenta(base, n):
    o = []
    for _ in range(n):
        s = genere(random.choice(base))
        if len(s.split()) > 1: s = random.choice(PRE) + s + random.choice(POST)
        for _ in range(random.choice([0, 0, 0, 1, 1, 2])): s = refuso(s)
        o.append(s)
    return o

X, Y = [], []
for i, k in enumerate(K):
    f = [x for x in F[k].split('|') if liscia(x) not in ESCLUDI]
    a = f + aumenta(f, 700 if k != 'altro' else 1100); X += a; Y += [i] * len(a)
M = matrice(X); Y = np.array(Y); n = len(Y); print(len(K), 'argomenti,', n, 'esempi, D', D, 'H', H, flush=True)
W1 = (np.random.randn(D, H) * .03).astype(np.float32); b1 = np.zeros(H, np.float32); W2 = (np.random.randn(H, len(K)) * .08).astype(np.float32); b2 = np.zeros(len(K), np.float32)
m1 = np.zeros_like(W1); v1 = np.zeros_like(W1); P2 = [b1, W2, b2]; m2 = [np.zeros_like(p) for p in P2]; v2 = [np.zeros_like(p) for p in P2]
lr, t, t0 = .003, 0, time.time()
for e in range(EP):
    o = np.random.permutation(n)
    for s in range(0, n, 256):
        j = o[s:s + 256]; x = M[j].copy(); x.data *= (np.random.rand(len(x.data)) > float(os.environ.get("DROP", ".15"))); t += 1
        z = np.tanh(x @ W1 + b1); l = z @ W2 + b2; q = np.exp(l - l.max(1, keepdims=True)); q /= q.sum(1, keepdims=True)
        g = q; g[np.arange(len(j)), Y[j]] -= 1; g /= len(j); gz = (g @ W2.T) * (1 - z * z)
        rows = np.unique(x.indices); G1 = (x.T @ gz)[rows] + 1e-5 * W1[rows]
        m1[rows] = .9 * m1[rows] + .1 * G1; v1[rows] = .999 * v1[rows] + .001 * G1 * G1
        W1[rows] -= lr * (m1[rows] / (1 - .9 ** t)) / (np.sqrt(v1[rows] / (1 - .999 ** t)) + 1e-8)
        for p, gg, a, bb in zip(P2, [gz.sum(0), z.T @ g + 1e-5 * W2, g.sum(0)], m2, v2):
            a *= .9; a += .1 * gg; bb *= .999; bb += .001 * gg * gg; p -= lr * (a / (1 - .9 ** t)) / (np.sqrt(bb / (1 - .999 ** t)) + 1e-8)
    print(f'giro {e + 1}/{EP} ({int(time.time() - t0)} s)', flush=True)

def prevedi(ts):
    z = np.tanh(matrice(ts) @ W1 + b1); l = z @ W2 + b2; q = np.exp(l - l.max(1, keepdims=True)); return q / q.sum(1, keepdims=True)
if ESAME:
    fr = [(f, k) for k, v in ESAME.items() for f in v]; q = prevedi([f for f, _ in fr])
    ok = sum(K[int(q[i].argmax())] == k for i, (f, k) in enumerate(fr))
    print(f'cervello grande: capisce {ok} frasi su {len(fr)} ({100 * ok // len(fr)}%)')
    for i, (f, k) in enumerate(fr):
        if K[int(q[i].argmax())] != k: print(f'  {f:38} voleva {k:11} ha capito {K[int(q[i].argmax())]} {q[i].max():.2f}')
else:
    # righe: 4 byte di scala + H byte; poi b1, W2, b2 in float32. Intestazione JSON prima di tutto.
    sc = np.abs(W1).max(1) / 127 + 1e-12; Q = np.round(W1 / sc[:, None]).astype(np.int8)
    testa = json.dumps({'k': K, 'd': D, 'h': H, 'f': 2}).encode()
    with open('grande.bin', 'wb') as o:
        o.write(b'CPG1' + struct.pack('<I', len(testa)) + testa)
        for i in range(D): o.write(struct.pack('<f', float(sc[i])) + Q[i].tobytes())
        o.write(b1.astype('<f4').tobytes()); o.write(W2.astype('<f4').tobytes()); o.write(b2.astype('<f4').tobytes())
    b = open('grande.bin', 'rb').read(); json.dump({'k': K, 'd': D, 'h': H, 'byte': len(b), 'impronta': hashlib.sha256(b).hexdigest()}, open('grande.json', 'w'))
    print('grande.bin', len(b) // 1024, 'KB')
