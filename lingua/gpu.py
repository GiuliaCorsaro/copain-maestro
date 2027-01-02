"""Lo stesso transformer di trasformatore.py, ma allenato con PyTorch sulla scheda grafica (se c'e').
Stessi nomi e forme dei pesi, stessa riga <s> messaggio <sep> risposta </s>, stessa perdita pesata sulla risposta:
i pesi che escono si salvano con trasformatore.salva e il telefono li legge uguale."""
import math
import numpy as np
import torch, torch.nn.functional as F

class Rete(torch.nn.Module):
    def __init__(s, p, c, drop=.15):
        super().__init__(); s.c = c; s.drop = drop; s.nomi = list(p)
        s.p = torch.nn.ParameterDict({n: torch.nn.Parameter(torch.tensor(a, dtype=torch.float32)) for n, a in p.items()})
    def forward(s, X):
        p = s.p; B, T = X.shape; d, H = s.c['d'], s.c['h']; dh = d // H; dr = lambda x: F.dropout(x, s.drop, s.training)
        h = dr(p['E'][X] + p['P'][:T])
        for i in range(s.c['l']):
            a = F.layer_norm(h, (d,), p[f'g1{i}'], p[f'b1{i}'], 1e-5); q, k, v = (a @ p[f'qkv{i}']).split(d, -1)
            q, k, v = [z.view(B, T, H, dh).transpose(1, 2) for z in (q, k, v)]
            o = F.scaled_dot_product_attention(q, k, v, is_causal=True).transpose(1, 2).reshape(B, T, d)
            h = h + dr(o @ p[f'o{i}'])
            m = F.layer_norm(h, (d,), p[f'g2{i}'], p[f'b2{i}'], 1e-5)
            h = h + dr(F.gelu(m @ p[f'w1{i}'], approximate='tanh') @ p[f'w2{i}'])
        return F.layer_norm(h, (d,), p['gf'], p['bf'], 1e-5) @ p['E'].T
    def numpy(s): return {n: s.p[n].detach().float().cpu().numpy() for n in s.nomi}

def perdita(R, X, Y, W):
    lg = R(X); lg = lg.clone(); lg[..., 0] = -1e9
    l = F.cross_entropy(lg.reshape(-1, lg.shape[-1]), Y.reshape(-1), reduction='none').view(Y.shape)
    return (l * W).sum() / W.sum().clamp(min=1)

class Allenatore:
    """AdamW come in trasformatore.py: beta2 0.99, weight decay 0.1 solo sulle matrici, taglio del gradiente a 1."""
    def __init__(s, p, c, lr=5e-4, drop=.15):
        s.dev = 'cuda' if torch.cuda.is_available() else 'cpu'; s.R = Rete(p, c, drop).to(s.dev); s.lr = lr
        mat = [v for n, v in s.R.p.items() if v.dim() == 2]; vec = [v for n, v in s.R.p.items() if v.dim() != 2]
        s.opt = torch.optim.AdamW([{'params': mat, 'weight_decay': .1}, {'params': vec, 'weight_decay': 0.}], lr=lr, betas=(.9, .99), eps=1e-8); s.t = 0
        # la media dei pesi (EMA): si misura e si pubblica questa, che non oscilla a ogni passo; si studia con quelli veri
        s.media = {n: v.detach().clone() for n, v in s.R.p.items()}
    def passo(s, X, Y, W):
        s.R.train(); s.t += 1
        for g in s.opt.param_groups: g['lr'] = s.lr * min(1, s.t / 200)
        X, Y, W = (torch.as_tensor(a).to(s.dev) for a in (X.astype(np.int64), Y.astype(np.int64), W))
        l = perdita(s.R, X, Y, W); s.opt.zero_grad(set_to_none=True); l.backward(); torch.nn.utils.clip_grad_norm_(s.R.parameters(), 1.); s.opt.step()
        with torch.no_grad():
            d = min(.999, (1 + s.t) / (10 + s.t))
            for n, v in s.R.p.items(): s.media[n].mul_(d).add_(v.detach(), alpha=1 - d)
        return float(l)
    @torch.no_grad()
    def scambia(s):  # mette la media al posto dei pesi veri, o li rimette: due chiamate di fila tornano come prima
        for n, v in s.R.p.items(): tmp = v.detach().clone(); v.copy_(s.media[n]); s.media[n].copy_(tmp)
    def numpy_media(s): return {n: s.media[n].float().cpu().numpy() for n in s.R.nomi}
    @torch.no_grad()
    def valuta(s, lotti):
        s.scambia()
        try: return s._valuta(lotti)
        finally: s.scambia()
    @torch.no_grad()
    def _valuta(s, lotti):
        s.R.eval(); t = k = 0.
        for X, Y, W in lotti:
            X, Y, Wt = (torch.as_tensor(a).to(s.dev) for a in (X.astype(np.int64), Y.astype(np.int64), W)); n = float(W.sum())
            t += float(perdita(s.R, X, Y, Wt)) * n; k += n
        return round(math.exp(t / max(k, 1)), 1)
