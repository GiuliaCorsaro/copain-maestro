"""Come Lingua.parla(): il ricordo delle parole viste vicine propone, la rete sceglie. Mai una frase letta: ogni pezzo di sei parole
già visto fa scartare la frase. Serve al maestro per vedere cosa sa dire e per scegliere le frasi sue da dare al telefono."""
import re, math, random, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from allena import pezzi, N

BRUTTE = re.compile(r".*(cazz|stronz|puttan|troi[ae]|merd|coglion|negr[oaie]|froci|suicid|stupr|uccid|uccis|omicid|mort[eoia]|mor[iì]|strage|nazis|terroris|sess).*|razza|razze")
CODE = re.compile(r"[,;:]|il|lo|la|i|gli|le|un|uno|una|di|a|da|in|con|su|per|tra|fra|e|ed|o|che|del|dello|della|dei|degli|delle|al|allo|alla|ai|agli|alle|dal|dalla|dai|dalle|nel|nella|nei|nelle|sul|sulla|sui|sulle|ma|se|come|non|si|è|sono|ha|hanno|più|molto|questo|questa|suo|sua|quale|ogni|così|anche|mi|ti|ci|vi|ne|era|cui")

class Parla:
    def __init__(s, parole, pesi, testi, d, h):
        s.p = parole['p']; s.v = parole['v']; s.g = parole['g']; s.n = n = len(s.p); s.id = {w: i for i, w in enumerate(s.p) if i > 2}
        o = 0; s.e = pesi[o:o + n * d].reshape(n, d); o += n * d; s.w1 = pesi[o:o + h * N * d].reshape(h, N * d); o += h * N * d
        s.b1 = pesi[o:o + h]; o += h; s.w2 = pesi[o:o + n * h].reshape(n, h); o += n * h; s.b2 = pesi[o:o + n]
        s.lette = {re.sub(r'\W+', ' ', t.lower()).strip() for t in testi}; s.dopo = {}; s.viste = set(); s.via = {i for i in range(3, n) if s.g[i] * 2 > s.v[i] or BRUTTE.fullmatch(s.p[i])}
        for t in testi:
            q = [0] * N + [s.id.get(w.lower(), 2) for w in pezzi(t)] + [1]
            for i in range(N, len(q)):
                for k in ((q[i - 2], q[i - 1]), (-1, q[i - 1])):
                    c = s.dopo.setdefault(k, {}); c[q[i]] = c.get(q[i], 0) + 1
                if i >= N + 5: s.viste.add(tuple(q[i - 5:i + 1]))
    def punti(s, q, i):
        x = s.e[q[i - N:i]].ravel(); h = np.tanh(s.w1 @ x + s.b1); return s.w2 @ h + s.b2
    def frase(s, tema=None, caldo=.8, r=random):
        t = s.id.get(tema) if tema else None; buone, col = [], []
        for _ in range(30):
            if len(buone) >= 4 or col: break
            q = [0] * N; lp = 0.; usate = set(); fine = copia = False
            while len(q) < N + 18:
                i = len(q); c = dict(s.dopo.get((q[i - 2], q[i - 1]), {})); c1 = s.dopo.get((-1, q[i - 1]), {})
                if len(c) < 6:
                    for w, k in c1.items(): c.setdefault(w, .12 * k)
                c.pop(2, None)
                for w in list(c):
                    if w in s.via: del c[w]
                if not c: break
                z = s.punti(q, i); l = list(c); y = np.array([z[w] / caldo + .5 * math.log(c[w]) for w in l])
                for j, w in enumerate(l):
                    if w in usate and s.v[w] < s.v[1] / 6: y[j] -= 3
                    if w == 1 and i < N + 4: y[j] -= 4
                    if t is not None and w == t and w not in usate: y[j] += 3
                y = np.exp(np.clip(y - y.max(), -30, 30)); y /= y.sum(); j = r.choices(range(len(l)), weights=y)[0]; w = l[j]; lp += math.log(y[j])
                q.append(w); usate.add(w)
                if i >= N + 5 and tuple(q[i - 5:i + 1]) in s.viste: copia = True
                if w == 1: fine = True; break
            if not fine or copia: continue
            corpo = q[N:-1]
            if len(corpo) < 4 or lp / len(corpo) < -3.2: continue
            ult = s.p[corpo[-1]]
            if ult.endswith(("'", '’')) or CODE.fullmatch(ult): continue
            f = s.scrivi(corpo)
            if re.sub(r'\W+', ' ', f.lower()).strip() in s.lette: continue
            buone.append(f)
            if t is not None and t in corpo: col.append(f)
        return col[0] if col else (r.choice(buone) if buone else None)
    def scrivi(s, corpo):
        o = ''
        for k in corpo:
            w = s.p[k]
            if o and not re.fullmatch(r'[,;:]', w) and (not o.endswith(("'", '’')) or re.search(r'(?:po|mo)[\'’]$', o)): o += ' '
            o += w
        return o[:1].upper() + o[1:] + '.'

    def fluida(s, f):
        """Quanto la sua rete trova naturale la frase, parola per parola (media del log della probabilita')."""
        q = [0] * N + [s.id.get(w.lower(), 2) for w in pezzi(f)] + [1]; t = 0.
        for i in range(N, len(q)):
            z = s.punti(q, i) + .75 * np.log(np.maximum(1, np.array(s.v, np.float64))); z[0] = -1e9; m = z.max(); t += z[q[i]] - m - math.log(np.exp(z - m).sum())
        return t / (len(q) - N)
