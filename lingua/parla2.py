"""Come parlerà il telefono con la quarta era: legge il messaggio, propone alcune frasi, tiene la più sicura.
Mai una frase già letta: un pezzo di sei parole visto negli esempi la fa scartare."""
import os, re, sys, math, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import allena2 as A

PICCOLE = set('il lo la i gli le un uno una di a da in con su per tra fra e ed o che del dello della dei degli delle al allo alla ai agli alle dal dalla dai dalle nel nella nei nelle sul sulla non mi ti si ci vi ma se come'.split())

class Parla:
    def __init__(s, cartella=A.QUI, testi=()):
        s.R, j = A.apri(cartella); s.p = j['p']; s.id = {w: i for i, w in enumerate(s.p) if i > 2}; s.viste = set()
        for t in testi:
            q = A.ids(t, s.id)
            for i in range(len(q) - 5): s.viste.add(tuple(q[i:i + 6]))
    def passo(s, x, c, h):
        R = s.R; H = A.H; v = np.concatenate([R.E[x], c]); a = R.W @ v + R.b; hu = R.U[:2 * H] @ h; un = R.U[2 * H:] @ h + R.bu
        z = A.sig(a[:H] + hu[:H]); r = A.sig(a[H:2 * H] + hu[H:]); n = np.tanh(a[2 * H:] + r * un); h = (1 - z) * n + z * h
        o = R.Wp @ h + R.bp; lg = R.E @ o + R.bo; lg[0] = -1e9; lg[2] = -1e9; return lg, h
    def inizio(s, msg):
        q = [w for w in A.ids(msg or '', s.id) if w > 2]; c = s.R.E[q].mean(0) if q else np.zeros(A.D, np.float32)
        return c, np.tanh(s.R.Wc @ c + s.R.bc)
    def una(s, msg, caldo=.75, k=40, r=random):
        c, h = s.inizio(msg); x = 0; out = []; lp = 0.
        for _ in range(22):
            lg, h = s.passo(x, c, h); z = lg / caldo; top = np.argpartition(-z, k)[:k]; pz = np.exp(z[top] - z[top].max()); pz /= pz.sum()
            w = int(r.choices(list(top), weights=list(pz))[0]); m = lg.max(); lp += lg[w] - m - math.log(np.exp(lg - m).sum())
            if w == 1: break
            out.append(w); x = w
            if len(out) >= 6 and tuple(out[-6:]) in s.viste: return None
        else: return None
        if len(out) < 3 or s.p[out[-1]] not in '.?!' or s.p[out[-2]] in PICCOLE or s.p[out[-2]] in ',;:': return None
        return out, lp / (len(out) + 1)
    def frase(s, msg=None, prove=12, r=random):
        c = [x for x in (s.una(msg, r=r) for _ in range(prove)) if x]
        if not c: return None
        c.sort(key=lambda x: -x[1]); return s.scrivi(c[0][0]), round(float(c[0][1]), 2)
    def scrivi(s, q):
        o = ''
        for k in q:
            w = s.p[k]
            if o and not re.fullmatch(r'[,;:.?!]', w) and not (o.endswith("'") and not o.endswith("po'")): o += ' '
            o += w.capitalize() if not o or o.rstrip()[-1:] in '.?!' else w
        o = o[:1].upper() + o[1:]
        return o if o[-1:] in '.?!' else o + '.'
    def fluida(s, msg, f):
        c, h = s.inizio(msg); x = 0; t = 0.; q = A.ids(f, s.id) + [1]
        for w in q:
            lg, h = s.passo(x, c, h); m = lg.max(); t += lg[w] - m - math.log(np.exp(lg - m).sum()); x = w
        return t / len(q)

if __name__ == '__main__':
    d = A.dati(); P = Parla(sys.argv[1] if len(sys.argv) > 1 else A.QUI, d['voce'] + d['pub'] + [r for _, r in d['coppie']])
    r = random.Random(int(os.environ.get('SEME', 3)))
    for m in [None] * 6 + ['sono stanca', 'piove', 'ho fame', 'ho litigato con il mio ragazzo', 'domani ho un esame', 'sto disegnando', 'come stai', 'mi annoio', 'buonanotte', 'il mio gatto dorme sempre', 'oggi ho finito presto', 'non trovo le chiavi']:
        print(m, '->', P.frase(m, r=r))
