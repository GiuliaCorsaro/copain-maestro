"""La rete cresce senza dimenticare: la rete grande nasce dalla piccola e all'inizio risponde esattamente come lei.
Metodo dello Staged Training (Shen e colleghi, ICML 2022), che conserva la perdita anche con la LayerNorm:
- larghezza x2: ogni dimensione del flusso si duplica ([x, x]); la LayerNorm di [x, x] e' [LN(x), LN(x)], quindi nulla cambia.
  Le matrici diventano [[W, W], [W, W]] / 2 (entra il doppio, esce lo stesso), le teste raddoppiano (stessa misura di testa),
  e la LayerNorm finale si dimezza perche' le parole (E condivisa) sommano due copie.
- profondita' x2: dopo ogni strato se ne inserisce una copia con le proiezioni d'uscita a zero: uno strato che all'inizio non fa nulla.
- memoria piu' lunga: i posti nuovi si aggiungono in fondo, piccoli e a caso; quelli imparati restano.
Le copie gemelle si separano da sole studiando (il dropout le spinge in modo diverso): piu' spazio per imparare."""
import numpy as np

def _doppia(W):  # matrice (entra, esce) -> (2 entra, 2 esce) con la stessa uscita duplicata
    return np.block([[W, W], [W, W]]) / 2

def larghezza(p, c):
    d, L = c['d'], c['l']; q = {'E': np.concatenate([p['E'], p['E']], 1), 'P': np.concatenate([p['P'], p['P']], 1),
                                 'gf': np.concatenate([p['gf'], p['gf']]) / 2, 'bf': np.concatenate([p['bf'], p['bf']]) / 2}
    for i in range(L):
        for n in (f'g1{i}', f'b1{i}', f'g2{i}', f'b2{i}'): q[n] = np.concatenate([p[n], p[n]])
        W = p[f'qkv{i}']; q[f'qkv{i}'] = np.concatenate([_doppia(W[:, k * d:(k + 1) * d]) for k in range(3)], 1)  # q, k, v: le teste si duplicano
        for n in (f'o{i}', f'w1{i}', f'w2{i}'): q[n] = _doppia(p[n])
    return {n: a.astype(p[n].dtype) for n, a in q.items()}, dict(c, d=2 * d, h=2 * c['h'])

def profondita(p, c):
    L = c['l']; q = {n: p[n] for n in ('E', 'P', 'gf', 'bf')}; nomi = ('g1', 'b1', 'qkv', 'o', 'g2', 'b2', 'w1', 'w2')
    for i in range(L):
        for j, muto in ((2 * i, False), (2 * i + 1, True)):
            for n in nomi:
                a = p[f'{n}{i}'].copy()
                if muto and n in ('o', 'w2'): a[:] = 0  # la copia non aggiunge niente al flusso: e' come se non ci fosse
                q[f'{n}{j}'] = a
    return q, dict(c, l=2 * L)

def memoria(p, c, t, seme=11):
    if t <= c['t']: return p, c
    q = dict(p); nuovi = (np.random.default_rng(seme).standard_normal((t - c['t'], p['P'].shape[1])) * .02).astype(p['P'].dtype)
    q['P'] = np.concatenate([p['P'], nuovi]); return q, dict(c, t=t)

def cresci(p, c, verso):
    """Da c alla taglia verso (d e l possono solo raddoppiare una o piu' volte, t solo allungarsi)."""
    while c['d'] < verso['d']: p, c = larghezza(p, c)
    while c['l'] < verso['l']: p, c = profondita(p, c)
    p, c = memoria(p, c, verso['t'])
    if {k: c[k] for k in 'dlht'} != {k: verso[k] for k in 'dlht'}: raise ValueError(f'non so crescere da {c} a {verso}')
    return p, c

def si_puo(c, verso):
    ok = lambda a, b: b >= a and (b // a) * a == b and ((b // a) & (b // a - 1)) == 0
    return ok(c['d'], verso['d']) and ok(c['l'], verso['l']) and verso['h'] * c['d'] == c['h'] * verso['d'] and verso['t'] >= c['t']

if __name__ == '__main__':  # prova: la rete cresciuta deve dare gli stessi numeri della piccola
    import trasformatore as Tf
    c = dict(d=48, l=2, t=16, h=2); R = Tf.Rete(50, c, seme=3); rng = np.random.default_rng(1)
    for n, a in R.p.items(): a += rng.standard_normal(a.shape).astype(a.dtype) * .05  # pesi non banali (anche LayerNorm e bias)
    X = rng.integers(0, 50, (3, 12)).astype(np.int32)
    a, _ = Tf.avanti(R, X); p2, c2 = cresci(R.p, c, dict(d=96, l=4, t=32, h=4)); G = Tf.Rete(50, c2); G.p = p2; b, _ = Tf.avanti(G, X)
    print('da', c, 'a', c2, 'parametri', sum(x.size for x in R.p.values()), '->', sum(x.size for x in p2.values()), 'differenza massima', float(np.abs(a - b).max()))
