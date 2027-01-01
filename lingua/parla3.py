"""Come parlera' il telefono con il transformer: legge il messaggio, scrive pezzo dopo pezzo pescando nel "nucleo"
(le parole che insieme fanno il 90% della probabilita', come nei modelli grandi), prova alcune frasi e tiene una frase nuova e sicura."""
import os, sys, json, math, random, re
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trasformatore as Tf
from pezzi import Pezzi, parole

class Parla:
    def __init__(s, cartella, testi=()):
        s.R = Tf.apri(cartella); s.z = Pezzi(json.load(open(os.path.join(Tf.QUI, 'pezzi.json'), encoding='utf-8')))
        s.lette = {' '.join(parole(t)) for t in testi}; s.viste = set()
        for t in testi:
            w = parole(t)
            for i in range(len(w) - 5): s.viste.add(tuple(w[i:i + 6]))
    def inizio(s, msg): return [Tf.S] + (s.z.codifica(msg)[:s.R.c['t'] // 2] if msg else []) + [Tf.SEP]
    def logit(s, q):
        lg, _ = Tf.avanti(s.R, np.array([q[-s.R.c['t']:]], np.int32)); return lg[0, -1].astype(np.float64)
    def una(s, msg, caldo=.8, nucleo=.9, r=random):
        q = s.inizio(msg); n0 = len(q); lp = 0.
        for _ in range(40):
            lg = s.logit(q); lg[[0, 1, 3, 4]] = -1e9; pr = np.exp((lg - lg.max()) / caldo); pr /= pr.sum()
            o = np.argsort(-pr); c = np.cumsum(pr[o]); tieni = o[:int(np.searchsorted(c, nucleo)) + 1]
            w = int(r.choices(list(tieni), weights=list(pr[tieni]))[0]); m = lg.max(); lp += lg[w] - m - math.log(np.exp(lg - m).sum())
            if w == Tf.FINE: break
            q.append(w)
        else: return None
        f = s.z.scrivi(q[n0:]); w = parole(f)
        if len(w) < 3 or w[-1] not in '.?!' or ' '.join(w) in s.lette or any(tuple(w[i:i + 6]) in s.viste for i in range(len(w) - 5)): return None
        return f, lp / (len(q) - n0 + 1)
    def frase(s, msg=None, prove=8, r=random):
        c = [x for x in (s.una(msg, r=r) for _ in range(prove)) if x]
        return max(c, key=lambda x: x[1]) if c else None
    def logp_parole(s, msg, f):
        """Probabilita' della frase divisa per il numero di parole: confrontabile con le reti a parole intere."""
        q = s.inizio(msg); r = s.z.codifica(f) + [Tf.FINE]; lg, _ = Tf.avanti(s.R, np.array([(q + r)[:-1][-s.R.c['t']:]], np.int32))
        lg = lg[0, -len(r):].astype(np.float64); m = lg.max(-1, keepdims=True); lz = m[:, 0] + np.log(np.exp(lg - m).sum(-1))
        return float((lg[np.arange(len(r)), r] - lz).sum()), len([w for w in parole(f)]) + 1

if __name__ == '__main__':
    import allena2 as A
    d = A.dati(); P = Parla(sys.argv[1], d['voce'] + d['pub'] + [r for _, r in d['coppie']]); r = random.Random(int(os.environ.get('SEME', 3)))
    for m in [None] * 6 + ['sono stanca', 'piove', 'ho fame', 'ho litigato con il mio ragazzo', 'domani ho un esame', 'sto disegnando', 'come stai', 'mi annoio', 'buonanotte', 'il mio gatto dorme sempre', 'oggi ho finito presto', 'non trovo le chiavi']:
        print(m, '->', P.frase(m, r=r))
