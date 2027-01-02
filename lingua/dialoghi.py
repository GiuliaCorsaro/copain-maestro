"""Dialoghi a piu' battute, per insegnargli a tenere il filo.
File dialoghiN.txt: un dialogo per blocco, blocchi separati da una riga vuota.
  testo: un brano che Copain ha appena letto (facoltativo): le domande dopo parlano di quello
  ricordo: quello che Copain sa gia' di chi gli scrive (facoltativo)
  > messaggio di chi scrive
  < risposta di Copain
Nella rete diventano una riga sola: <s> [testo </s>] [ricordo </s>] msg1 <sep> risp1 </s> msg2 <sep> risp2 </s> ...
Dopo </s> parla chi scrive (o il ricordo), dopo <sep> parla Copain: nessun segno nuovo, lo stesso formato delle righe di una battuta.
Si impara su tutte le risposte di Copain; se non ci sta, si tolgono le battute piu' vecchie, mai il ricordo."""
import os, re, hashlib
from trasformatore import S, FINE, SEP

def leggi(cartella):
    o = []
    for f in sorted(os.listdir(cartella)):
        if not re.fullmatch(r'dialoghi\d+\.txt', f): continue
        for b in re.split(r'\n\s*\n', open(os.path.join(cartella, f), encoding='utf-8').read()):
            ric, tes, turni, m = None, None, [], None
            for l in b.splitlines():
                l = l.strip()
                if not l or l.startswith('#'): continue
                if l.lower().startswith('ricordo:'): ric = l.split(':', 1)[1].strip()
                elif l.lower().startswith('testo:'): tes = l.split(':', 1)[1].strip()
                elif l.startswith('>'): m = l[1:].strip()
                elif l.startswith('<') and m: turni.append((m, l[1:].strip())); m = None
            if len(turni) >= 2 or (tes and turni): o.append(((tes, ric) if tes else ric, tuple(turni)))
    return o

def in_prova(d):  # un dialogo su dieci resta per la prova, sempre lo stesso (dal primo messaggio)
    return hashlib.blake2b(d[1][0][0].lower().encode(), digest_size=2).digest()[0] % 10 == 0

def riga(z, d, T):
    ric, turni = d; tes, ric = ric if isinstance(ric, tuple) else (None, ric)
    testa = [S] + ((z.codifica('testo: ' + tes) + [FINE]) if tes else []) + ((z.codifica('ricordo: ' + ric) + [FINE]) if ric else [])
    pezzi = [(z.codifica(m) + [SEP], z.codifica(r) + [FINE]) for m, r in turni]
    while len(pezzi) > 1 and len(testa) + sum(len(a) + len(b) for a, b in pezzi) > T + 1: pezzi.pop(0)
    q = list(testa); w = [0.] * len(testa)
    for a, b in pezzi: q += a + b; w += [0.] * len(a) + [1.] * len(b)
    q = q[:T + 1]; w = w[:T + 1]
    return q[:-1], q[1:], w[1:]
