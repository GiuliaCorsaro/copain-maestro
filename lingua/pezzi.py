"""Pezzi di parola (BPE), come fanno i modelli grandi: le parole frequenti restano intere,
le altre si spezzano in pezzi che si ripetono (stanc|o, stanc|a). Nessuna parola e' mai sconosciuta."""
import re, json
P = re.compile(r"[^\W\d_]+['’]?|[,;:.?!]")
SPECIALI = ['<pad>', '<s>', '</s>', '<sep>', '<?>']
FINE = '·'  # segna la fine di una parola

def parole(s): return [w.lower().replace('’', "'") for w in P.findall(s)]

def impara(testi, fusioni=3000):
    conta = {}
    for t in testi:
        for w in parole(t): conta[w] = conta.get(w, 0) + 1
    voc = {tuple(w[:-1]) + (w[-1] + FINE,): n for w, n in conta.items()}
    lettere = sorted({c for p in voc for c in p}); regole = []
    for _ in range(fusioni):
        coppie = {}
        for p, n in voc.items():
            for a, b in zip(p, p[1:]): coppie[(a, b)] = coppie.get((a, b), 0) + n
        if not coppie: break
        (a, b), n = max(coppie.items(), key=lambda z: (z[1], z[0]))
        if n < 3: break
        regole.append((a, b)); nuovo = {}
        for p, k in voc.items():
            q, i = [], 0
            while i < len(p):
                if i < len(p) - 1 and p[i] == a and p[i + 1] == b: q.append(a + b); i += 2
                else: q.append(p[i]); i += 1
            nuovo[tuple(q)] = k
        voc = nuovo
    pezzi = SPECIALI + lettere + [a + b for a, b in regole]
    return {'pezzi': list(dict.fromkeys(pezzi)), 'regole': regole}

class Pezzi:
    def __init__(s, d):
        s.pezzi = d['pezzi']; s.id = {p: i for i, p in enumerate(s.pezzi)}; s.rango = {tuple(r): i for i, r in enumerate(d['regole'])}; s.cache = {}
    def parola(s, w):
        if w in s.cache: return s.cache[w]
        p = list(w[:-1]) + [w[-1] + FINE]
        while len(p) > 1:
            k = min(range(len(p) - 1), key=lambda i: s.rango.get((p[i], p[i + 1]), 1e9))
            if (p[k], p[k + 1]) not in s.rango: break
            p[k:k + 2] = [p[k] + p[k + 1]]
        o = [s.id.get(x, 4) for x in p]; s.cache[w] = o; return o
    def codifica(s, t): return [i for w in parole(t) for i in s.parola(w)]
    def scrivi(s, ids):
        t = ''.join(s.pezzi[i] for i in ids if i > 4).replace(FINE, ' ')
        t = re.sub(r"\s+", " ", t.replace("' ", "'").replace("po'", "po' ")); t = re.sub(r" ([,;:.?!])", r"\1", t).strip()
        t = re.sub(r"\s+", " ", t); o = ''
        for i, c in enumerate(t): o += c.upper() if i == 0 or (i > 1 and t[i - 2] in '.?!') else c
        return o

if __name__ == '__main__':
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import allena2 as A
    d = A.dati(); testi = d['voce'] + d['pub'] + [r for _, r in d['coppie']] + [m for m, _ in d['coppie']]
    b = impara(testi, int(os.environ.get('FUSIONI', 3000))); json.dump(b, open(os.path.join(A.QUI, 'pezzi.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    z = Pezzi(b); print(len(b['pezzi']), 'pezzi')
    for t in ['Sono stanca, ma contenta.', 'La notte è sopravvalutata?', 'Precipitevolissimevolmente!']:
        q = z.codifica(t); print(t, '->', [z.pezzi[i] for i in q], '->', z.scrivi(q))
