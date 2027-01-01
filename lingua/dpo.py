"""Imparare dai giudizi (DPO, Rafailov e altri 2023): per lo stesso messaggio una risposta promossa e una bocciata.
La rete viene spinta a rendere piu' probabile la promossa e meno la bocciata, restando vicina a com'era (la copia di partenza).
Perdita: -log sigma(beta * ((log p(buona) - log p0(buona)) - (log p(cattiva) - log p0(cattiva)))).
Le coppie vengono da lingua/giudizi.jsonl: stesso messaggio, voti 2-2-2 contro voti con almeno uno 0.
Uso: OUT=cartella python3 dpo.py cartella_di_partenza"""
import os, sys, json, math, copy, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trasformatore as Tf
from pezzi import Pezzi

BETA = float(os.environ.get('BETA', .1)); LR = float(os.environ.get('LR', 5e-5)); EP = int(os.environ.get('EP', 3))

def logp(R, z, msg, f):
    """log p della risposta e il suo gradiente (come somma sui pezzi della risposta)."""
    x, y, w = Tf.riga(z, msg, f, R.c['t']); X = np.array([x], np.int32); Y = np.array([y], np.int32); W = np.array([w], np.float32)
    L, G = Tf.perdita_e_grad(R, X, Y, W); k = float(W.sum()); return -L * k, {n: -g * k for n, g in G.items()}

def coppie(giudizi):
    per = {}
    for g in giudizi:
        ok = g['g'] == 2 and g['s'] == 2 and g['v'] == 2; no = min(g['g'], g['s'], g['v']) == 0
        if ok or no: per.setdefault(g.get('m') or '', ([], []))[0 if ok else 1].append(g['f'])
    return [(m or None, b, c) for m, (bb, cc) in per.items() for b in bb for c in cc]

def allena(R, z, cp):
    R0 = copy.deepcopy(R); rng = random.Random(1); ad = {n: [np.zeros_like(a), np.zeros_like(a)] for n, a in R.p.items()}; t = 0
    rif = [(Tf.riga, logp(R0, z, m, b)[0], logp(R0, z, m, c)[0]) for m, b, c in cp]
    for e in range(EP):
        o = list(range(len(cp))); rng.shuffle(o); tot = vinte = 0
        for i in o:
            m, b, c = cp[i]; _, lb0, lc0 = rif[i]; lb, gb = logp(R, z, m, b); lc, gc = logp(R, z, m, c)
            d = BETA * ((lb - lb0) - (lc - lc0)); s = 1 / (1 + math.exp(-d)); tot += -math.log(s + 1e-12); vinte += d > 0; t += 1
            for n, a in R.p.items():
                g = -(1 - s) * BETA * (gb[n] - gc[n]); mm, vv = ad[n]; mm *= .9; mm += .1 * g; vv *= .99; vv += .01 * g * g
                a -= LR * (mm / (1 - .9 ** t)) / (np.sqrt(vv / (1 - .99 ** t)) + 1e-8)
        print(f'giro {e + 1}: perdita {tot / len(cp):.3f}, promosse davanti {vinte}/{len(cp)}', flush=True)
    return R

if __name__ == '__main__':
    src = sys.argv[1]; R = Tf.apri(src); z = Pezzi(json.load(open(os.path.join(Tf.QUI, 'pezzi.json'), encoding='utf-8')))
    g = [json.loads(l) for l in open(os.path.join(Tf.QUI, 'giudizi.jsonl'), encoding='utf-8') if l.strip()]
    cp = coppie(g); print(len(g), 'giudizi,', len(cp), 'coppie')
    if not cp: sys.exit('nessuna coppia: servono, per lo stesso messaggio, una frase 2-2-2 e una con almeno uno 0')
    R = allena(R, z, cp); out = os.environ.get('OUT', src); os.makedirs(out, exist_ok=True)
    esito = json.load(open(os.path.join(src, 'parla.json'), encoding='utf-8')).get('esito', {})
    print('era', *Tf.salva(R, z, out, {**esito, 'dpo': len(cp)}))
