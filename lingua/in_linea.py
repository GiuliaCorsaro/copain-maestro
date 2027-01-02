"""Il cervello in linea: gira sempre (PC o VPS). Legge da fonti libere, pulisce, impara di continuo e si misura.
- ogni lettore (fonti.py) lavora per conto suo; le frasi nuove si vedono UNA volta sola (niente imparare a memoria)
- se c'e' un insegnante (Ollama, insegnante.py) scrive scambi nel carattere di Copain, giudicati e filtrati
- ogni passo mescola: frasi nuove (secondo i pesi delle fonti), la sua voce (scambi del maestro), scambi dell'insegnante, ripasso
- con la scheda grafica (GPU=1 e PyTorch) usa gpu.py e una rete piu' grande; prima controlla che i conti tornino uguali a trasformatore.py
- ogni OGNI passi si misura sulle stesse prove del maestro; pubblica in pubblica/ solo quando il voto migliora
- ogni ora aggiorna l'archivio del maestro (git pull, se c'e' git): scambi nuovi, frasi giudicate
- non legge mai le chat di nessuno
Uso: python3 in_linea.py CARTELLA_DI_LAVORO"""
import os, sys, json, time, math, random, hashlib, threading, collections, subprocess, re, traceback
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
import trasformatore as Tf, allena2 as A, fonti, studio, dialoghi as D, crescita, turni
from pezzi import Pezzi, parole
from allena import frasi

CASA = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/cervello'); PUB = os.path.join(CASA, 'pubblica'); os.makedirs(PUB, exist_ok=True)
LR = float(os.environ.get('LR', 3e-4 if os.environ.get('GPU') else 5e-4)); OGNI = int(os.environ.get('OGNI', 400)); EPOCHE = float(os.environ.get('EPOCHE') or 4); RITMO = min(1., max(.1, float(os.environ.get('RITMO') or 1))); T = 512 if os.environ.get('GPU') else 64  # con la scheda grafica vede fino a 512 pezzi: conversazioni e brani interi
ITALIANO = set('il lo la i gli le un una di a da in con su per e che non è mi ti si ci ma come del della al alla nel sono ho ha'.split())
BRUTTE = A.VOCE_VIA  # vale per la SUA voce: qualche parolaccia ammessa (Giulia), niente insulti razzisti, porno, suicidio, violenza, politici
# per la LETTURA quasi niente filtri, come ha chiesto Giulia: politica, cronaca, storia, religione, sesso come argomento restano.
# Restano fuori solo gli insulti razzisti e omofobi, la pornografia e il suicidio (niente metodi in testa a un companion).
LETTURA_VIA = re.compile(r"\b(negr[oaie]|froci\w*|porn\w*|suicid\w*)\b", re.I); ST = None; stato = {'avvio': time.time(), 'letto': collections.Counter(), 'errori': {}, 'passi': 0}
nuove = {k: collections.deque(maxlen=20000) for k in fonti.FONTI}; ripasso = []; visti = set(); serr = threading.Lock(); dall_insegnante = collections.deque(maxlen=200000)

LETTO = 'testo letto'  # le frasi lette arrivano come risposta a questo segno: cosi' <s><sep> resta solo la voce di Copain
def lettura(z, s, T): return Tf.riga(z, LETTO, s, T)

def log(*x): print(time.strftime('%H:%M:%S'), *x, flush=True)
def impronta(s): return hashlib.blake2b(s.lower().encode(), digest_size=8).digest()

def pulisci(testo):
    for s in frasi(re.sub(r'\s+', ' ', testo)):
        w = parole(s); h = impronta(s)
        if h in visti or LETTURA_VIA.search(s) or len(w) > 30 or sum(x in ITALIANO for x in w) < max(1, len(w) // 8): continue
        visti.add(h); yield s

def lettore(nome):
    peso, fabbrica = fonti.FONTI[nome]; cart = os.path.join(CASA, 'fonti'); os.makedirs(cart, exist_ok=True); attesa = 60
    while True:
        try:
            for t in fabbrica(cart):
                for s in pulisci(t):
                    while len(nuove[nome]) >= 19000: time.sleep(5)
                    nuove[nome].append(s); stato['letto'][nome] += 1
            attesa = 60
        except Exception as e:
            with serr: stato['errori'][nome] = f'{time.strftime("%d/%m %H:%M")} {type(e).__name__}: {str(e)[:160]}'
            log('lettore', nome, e); time.sleep(attesa); attesa = min(attesa * 2, 3600)

def dati_nuovi():
    """Senza git (sul PC): scarica dall'archivio del maestro solo i testi degli esempi (coppieN.txt, voce_giudicata.txt). Solo testo, mai codice."""
    import urllib.request
    l = json.loads(urllib.request.urlopen(urllib.request.Request('https://api.github.com/repos/GiuliaCorsaro/copain-maestro/contents/lingua', headers={'User-Agent': 'Copain'}), timeout=30).read())
    n = 0
    for f in l:
        nome = f.get('name', '')
        if not re.fullmatch(r'coppie\d+\.txt|dialoghi\d+\.txt|voce_giudicata\.txt', nome) or f.get('size', 0) > 2_000_000: continue
        dest = os.path.join(QUI, nome)
        if os.path.exists(dest) and os.path.getsize(dest) == f['size']: continue
        t = urllib.request.urlopen(f['download_url'], timeout=60).read().decode('utf-8')
        with open(dest + '.nuovo', 'w', encoding='utf-8') as o: o.write(t)
        os.replace(dest + '.nuovo', dest); n += 1
    if n: log('esempi nuovi dal maestro:', n, 'file')

def voce():
    if os.path.isdir(os.path.join(os.path.dirname(QUI), '.git')):
        try: subprocess.run(['git', '-C', os.path.dirname(QUI), 'pull', '-q'], timeout=120)
        except Exception as e: log('git', e)
    else:
        try: dati_nuovi()
        except Exception as e: log('esempi dal maestro', e)
    import importlib; importlib.reload(A); d = A.dati()
    # Le lezioni e le frasi della voce sono scritte da Claude: le regole di Anthropic vietano di usarle per allenare un modello
    # che genera testo (vedi DECISIONS di NEXUS). Restano per la prova e come copione del server, mai nell'allenamento.
    return d, []

def pesca_nuove(k):
    piene = [n for n in nuove if nuove[n]]; o = []
    if not piene: return o
    for n in random.choices(piene, weights=[ST.peso.get(n, fonti.FONTI[n][0]) for n in piene], k=k):
        if nuove[n]:
            f = nuove[n].popleft()
            if not ST.trattieni(n, f): o.append(f)  # le prime frasi di ogni fonte restano da parte per misurarsi
    return o

class Motore:
    """Un solo modo di allenare, con numpy (trasformatore.py) o con PyTorch (gpu.py)."""
    def __init__(s, p, c, gpu):
        s.c = c; s.gpu = gpu
        if gpu:
            import gpu as G; s.al = G.Allenatore(p, c, LR, Tf.DROP)
        else:
            s.R = Tf.Rete(len(p['E']), c); s.R.p = p; s.m = {n: np.zeros_like(a) for n, a in p.items()}; s.v = {n: np.zeros_like(a) for n, a in p.items()}; s.t = 0; s.rng = np.random.default_rng(int(time.time()))
    def passo(s, X, Y, W):
        if s.gpu: return s.al.passo(X, Y, W)
        s.t += 1; lr = LR * min(1, s.t / 200); _, G = Tf.perdita_e_grad(s.R, X, Y, W, Tf.DROP, s.rng)
        nr = math.sqrt(sum(float((g * g).sum()) for g in G.values())); f = min(1., 1. / (nr + 1e-8))
        for n, a in s.R.p.items():
            g = G[n] * f; s.m[n] = .9 * s.m[n] + .1 * g; s.v[n] = .99 * s.v[n] + .01 * g * g
            if a.ndim == 2: a *= 1 - lr * Tf.WD
            a -= lr * (s.m[n] / (1 - .9 ** s.t)) / (np.sqrt(s.v[n] / (1 - .99 ** s.t)) + 1e-8)
    def valuta(s, righe): return s.al.valuta(list(Tf.lotti(righe, 64))) if s.gpu else Tf.valuta(s.R, righe)
    def pesi(s): return s.al.R.numpy() if s.gpu else s.R.p
    def rete(s):  # quella che si pubblica: con la scheda grafica e' la media dei pesi, la stessa che si e' misurata
        p = s.al.numpy_media() if s.gpu else s.pesi(); R = Tf.Rete(len(p['E']), s.c); R.p = {n: a.copy() for n, a in p.items()}; return R

def prova_gpu(p, c, es):
    """La rete PyTorch deve dare la stessa perdita di trasformatore.py sugli stessi pesi, senza dropout."""
    try:
        import torch, gpu as G
        if not torch.cuda.is_available() and not os.environ.get('GPU_FORZA'): log('PyTorch non vede la scheda grafica: uso numpy'); return False
        R = Tf.Rete(len(p['E']), c); R.p = {n: a.copy() for n, a in p.items()}; X, Y, W = next(Tf.lotti(es, len(es)))
        a, _ = Tf.perdita_e_grad(R, X, Y, W, grad=False); al = G.Allenatore(p, c); al.R.eval()
        with torch.no_grad(): b = float(G.perdita(al.R, *(torch.as_tensor(z).to(al.dev) for z in (X.astype(np.int64), Y.astype(np.int64), W))))
        log(f'prova scheda grafica: numpy {a:.5f}, PyTorch {b:.5f}, {torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu"}'); return abs(a - b) < 2e-3
    except Exception as e: log('PyTorch non va:', e); return False

def main():
    global T, ST
    z = Pezzi(json.load(open(os.path.join(QUI, 'pezzi.json'), encoding='utf-8'))); V = len(z.pezzi)
    d, mia = voce(); ultimo_pull = time.time()
    fp = os.path.join(CASA, 'prove.json')  # le prove restano sempre le stesse, cosi' i voti si confrontano nel tempo
    if os.environ.get('TURNO') == 'cloud' and os.path.exists(os.path.join(CASA, 'dal_pc', 'prove.json')): import shutil; shutil.copy(os.path.join(CASA, 'dal_pc', 'prove.json'), fp)  # sul cloud: le prove del PC
    if not os.path.exists(fp): json.dump({'voce': d['es_voce'], 'pub': d['es_pub'], 'coppie': d['es_coppie']}, open(fp, 'w', encoding='utf-8'), ensure_ascii=False)
    P = json.load(open(fp, encoding='utf-8'))
    if P.get('versione', 1) < 2:  # la prova d'italiano era presa per due terzi da ISDT (licenza non commerciale): ora e' PUD (CC BY-SA), mai letto
        import analisi; pf = os.path.join(CASA, 'fonti', 'ud_it_pud-ud-test.conllu'); os.makedirs(os.path.dirname(pf), exist_ok=True)
        if not os.path.exists(pf): open(pf, 'w', encoding='utf-8').write(fonti.prendi(analisi.RADICE + 'UD_Italian-PUD/master/it_pud-ud-test.conllu', tempo=120))
        fr = [t for t, _ in analisi.frasi(open(pf, encoding='utf-8').read()) if 5 <= len(t.split()) <= 30]
        P['pub'] = random.Random(7).sample(fr, min(210, len(fr))); P['versione'] = 2
        json.dump(P, open(fp, 'w', encoding='utf-8'), ensure_ascii=False); log('prova d\'italiano nuova: frasi PUD, licenza libera')
    esame = {mm for mm, _ in P['coppie']} | set(P['voce'])
    prove = [[Tf.riga(z, None, f, T) for f in P['voce']], [lettura(z, f, T) for f in P['pub']], [Tf.riga(z, mm, r, T) for mm, r in P['coppie']]]
    mia = [x for x in mia if (x[0] or x[1]) not in esame]
    for x in P['voce'] + P['pub'] + [r for _, r in P['coppie']]: visti.add(impronta(x))  # le frasi delle prove non si leggono mai
    vuole_gpu = bool(os.environ.get('GPU')); c = dict(d=384, l=12, t=T, h=12) if vuole_gpu else dict(Tf.C)
    def carica(c, punto):
        if not os.path.exists(punto + '.npz'): return None, 0
        q = np.load(punto + '.npz', allow_pickle=False); cq = json.loads(str(q['c'])) if 'c' in q.files else dict(Tf.C)
        p = {n[2:]: q[n] for n in q.files if n.startswith('p_')}
        if cq != c:
            if not crescita.si_puo(cq, c): raise SystemExit(f'non so far crescere la rete da {cq} a {c}: mi fermo per non ripartire da zero')
            import shutil; copia = punto + '_prima_di_crescere_' + time.strftime('%Y%m%d_%H%M') + '.npz'; shutil.copy(punto + '.npz', copia)
            p, _ = crescita.cresci(p, cq, c)  # la rete cresce senza dimenticare: all'inizio risponde come prima (crescita.py)
            log('rete cresciuta da', cq, 'a', c, f'({sum(a.size for a in p.values()) / 1e6:.1f} milioni di parametri); la rete di prima e\' in', copia)
        log('riprendo dal passo', int(q['t']), c); return p, int(q['t'])
    punto = os.path.join(CASA, 'punto_gpu' if vuole_gpu else 'punto')
    TP, TC = turni.PC(CASA, log), turni.Cloud(CASA, log)  # il testimone tra PC e cloud (turni.py)
    if vuole_gpu: TP.all_avvio(punto); TC.all_avvio(punto)
    p, t = carica(c, punto)
    if p is None: p = Tf.Rete(V, c, seme=int(time.time()) % 1000).p if vuole_gpu else Tf.apri(os.path.join(QUI, 'era5')).p
    gpu = vuole_gpu and prova_gpu(p, c, prove[2][:16])
    if vuole_gpu and not gpu:
        T = 64; prove = [[Tf.riga(z, None, f, T) for f in P['voce']], [lettura(z, f, T) for f in P['pub']], [Tf.riga(z, mm, r, T) for mm, r in P['coppie']]]
        c = dict(Tf.C); punto = os.path.join(CASA, 'punto'); p, t = carica(c, punto)
        if p is None: p = Tf.apri(os.path.join(QUI, 'era5')).p
    M = Motore(p, c, gpu); B = int(os.environ.get('LOTTO') or (96 if gpu else 32)); stato['motore'] = {'gpu': gpu, 'rete': c}; log('motore', stato['motore'])
    fv = os.path.join(PUB, 'parla.json'); jv = json.load(open(fv)) if os.path.exists(fv) else {}
    best = jv.get('esito', {}).get('voto', 1e9) if jv.get('d') == c['d'] and jv.get('l') == c['l'] and jv.get('esito', {}).get('formato') == 3 else 1e9
    if best == 1e9 and os.path.exists(os.path.join(PUB, 'parla.q')):  # prova cambiata: la versione pubblicata finora si tiene da parte, intatta
        import shutil; vecchia = os.path.join(CASA, 'pubblicata_prima_' + time.strftime('%Y%m%d_%H%M')); shutil.copytree(PUB, vecchia, dirs_exist_ok=True); log('versione pubblicata di prima salvata in', vecchia)
    if os.environ.get('PROVA'): fonti.FONTI = {'prova': (1, lambda cc: (open(os.environ['PROVA'], encoding='utf-8').read()[i:i + 5000] for i in range(0, 10 ** 7, 5000)))}; nuove.clear(); nuove['prova'] = collections.deque(maxlen=20000)
    RIAS = os.path.join(CASA, 'riassunti'); os.makedirs(RIAS, exist_ok=True)  # i dialoghi di riassunto scritti con l'insegnante
    dtutti = D.leggi(RIAS); dprova = [x for x in D.leggi(QUI) + dtutti if D.in_prova(x)]; dstudio = [x for x in dtutti if not D.in_prova(x)]; log('dialoghi', len(dstudio), 'da studiare,', len(dprova), 'per la prova')
    ST = studio.Studio({n: fonti.FONTI[n][0] for n in fonti.FONTI})
    for n in fonti.FONTI: threading.Thread(target=lettore, args=(n,), daemon=True).start()
    if os.environ.get('INSEGNANTE'):
        import insegnante; fi = os.path.join(CASA, 'insegnante.txt')
        if os.path.exists(fi):
            for l in open(fi, encoding='utf-8'):
                if '=>' in l: a_, b_ = l.split('=>', 1); dall_insegnante.extend((m.strip(), r.strip()) for m in insegnante.coerenti([x.strip() for x in a_.split('|') if x.strip()]) for r in b_.split('/') if m.strip() not in esame and insegnante.pulita(r) and not insegnante.ASSISTENTE.search(r))  # i gruppi vecchi che mescolavano argomenti: resta solo il primo messaggio
        def consegna(coppie, riga):
            dall_insegnante.extend(x for x in coppie if x[0] not in esame)
            with open(fi, 'a', encoding='utf-8') as o: o.write(riga.replace('\n', ' ') + '\n')
        threading.Thread(target=insegnante.lavora, args=([], consegna, stato), daemon=True).start()  # senza esempi di Claude: solo il carattere scritto da Giulia; log('insegnante', insegnante.MODELLO)
        if os.path.exists(os.path.join(PUB, 'parla.q')):  # e parla con Copain: lui risponde con le sue frasi, l'insegnante corregge
            threading.Thread(target=insegnante.conversa, args=(PUB, consegna, stato, CASA, log), daemon=True).start(); log('insegnante: dialogo con Copain acceso')
        if os.environ.get('REMOTO'):  # e rilegge le chiacchierate vere arrivate dal server (solo di chi ha acceso "Impara")
            threading.Thread(target=insegnante.rivedi, args=(CASA, consegna, stato, log), daemon=True).start(); log('insegnante: rilettura delle chiacchierate accesa')
        if os.path.exists(os.path.join(PUB, 'parla.q')):  # e gli insegna a riassumere: lui prova, l'insegnante corregge
            threading.Thread(target=insegnante.riassunti, args=(PUB, CASA, stato, log), daemon=True).start(); log('insegnante: scuola di riassunto accesa')
    ultimo_punto = time.time()
    t_fatti = [0, time.time()]
    def salva():
        np.savez(punto + '.tmp.npz', **{'p_' + n: a for n, a in M.pesi().items()}, t=t, c=json.dumps(c)); os.replace(punto + '.tmp.npz', punto + '.npz')
    while True:
        TC.aspetta_il_pc(salva, punto, PUB)
        # meta' della riga e' conversazione (la sua voce + l'insegnante), meta' lettura: cosi' impara a rispondere, non solo a leggere
        nv = pesca_nuove(B // 3); ripasso.extend(nv); del ripasso[:max(0, len(ripasso) - 300000)]
        # il maestro guida, l'insegnante locale aiuta: finche' gli scambi del maestro sono pochi ne entra un ottavo (se no li impara a memoria), poi cresce fino a un quarto; l'insegnante resta sempre sotto il maestro
        # quanto spesso ripassare gli esempi curati (lezioni, insegnante, dialoghi): al massimo EPOCHE volte l'ora ciascuno,
        # se no con la scheda grafica li rivede decine di volte l'ora e li impara a memoria (peggiora sulle cose mai viste)
        passi_ora = 3600 * t_fatti[0] / max(60., time.time() - t_fatti[1]); quota = lambda n: n * EPOCHE / max(passi_ora, 1.)
        a_caso = lambda x: int(x) + (random.random() < x - int(x))
        nm = min(B // 2, a_caso(2 * quota(len(mia)))); ni = min(len(dall_insegnante), B // 6, a_caso(quota(len(dall_insegnante))))  # le lezioni del maestro (le piu' pulite) il doppio
        es = [lettura(z, s, T) for s in nv] + [Tf.riga(z, a, b, T) for a, b in ST.scegli(mia, nm)]
        if ni: es += [Tf.riga(z, a, b, T) for a, b in random.sample(list(dall_insegnante), ni)]
        nd = min(len(dstudio), B // 12, a_caso(quota(len(dstudio))))
        if nd: es += [D.riga(z, x, T) for x in random.sample(dstudio, nd)]  # dialoghi interi: impara a tenere il filo
        if ripasso: es += [lettura(z, s, T) for s in random.sample(ripasso, min(len(ripasso), max(B // 6, B - len(es))))]  # il resto del lotto e' lettura
        t0_ = time.time()
        for X, Y, W in Tf.lotti(es, max(1, len(es) // 2)): M.passo(X, Y, W)  # due lotti per lunghezza: le righe lunghe non gonfiano tutte le altre
        if RITMO < 1: time.sleep((time.time() - t0_) * (1 / RITMO - 1))  # pause tra un passo e l'altro: meno caldo e meno ventole
        t += 1; stato['passi'] = t; t_fatti[0] += 1
        if t % OGNI == 0:
            r = [M.valuta(pp) for pp in prove]; voto = math.log(r[0]) * .4 + math.log(r[2]) * .4 + math.log(r[1]) * .2
            rd = round(M.valuta([D.riga(z, x, T) for x in dprova]), 1) if dprova else None
            stato['prova'] = {'passo': t, 'incertezza voce/pubbliche/risposte': r, 'dialoghi': rd, 'ora': time.strftime('%d/%m %H:%M')}; log('prova', t, r, 'dialoghi', rd, f'| per lotto: maestro {nm}, insegnante {ni}, dialoghi {nd}, passi/ora {passi_ora:.0f}')
            try:  # il metodo di studio: si misura per fonte, ripassa a intervalli, scrive cosa gli riesce peggio
                ST.misura_fonti(M.valuta, lambda f: lettura(z, f, T)); ST.ripassa(mia, lambda x: M.valuta([Tf.riga(z, x[0], x[1], T)]))
                lac = ST.lacune(mia, voto); json.dump(lac, open(os.path.join(PUB, 'lacune.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
                stato['studio'] = {k_: lac[k_] for k_ in ('fonti', 'scatole', 'stallo_ore', 'stallo')}
                if t % (OGNI * 10) == 0: log('studio', lac['fonti']['peso'], 'scatole', lac['scatole'], 'stallo ore', lac['stallo_ore'])
            except Exception as e: log('studio', e)
            if voto < best - 1e-3:
                best = voto; era, k = Tf.salva(M.rete(), z, PUB, {'incertezza': r, 'voto': voto, 'passo': t, 'formato': 3}); stato['pubblicata'] = {'era': era, 'byte': k, 'passo': t, 'incertezza': r, 'ora': time.strftime('%d/%m %H:%M')}
                json.dump(json.load(open(os.path.join(QUI, 'pezzi.json'), encoding='utf-8')), open(os.path.join(PUB, 'pezzi.json'), 'w', encoding='utf-8'), ensure_ascii=False); log('pubblicata', era)
            with serr: json.dump({**stato, 'letto': dict(stato['letto']), 'in_attesa': {n: len(q) for n, q in nuove.items()}, 'ripasso': len(ripasso), 'insegnante_coppie': len(dall_insegnante)},
                                 open(os.path.join(PUB, 'stato.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        if time.time() - ultimo_punto > 600:
            salva(); ultimo_punto = time.time(); TP.dopo_il_punto(punto, PUB)
        if time.time() - ultimo_pull > 3600:
            try:
                d, nuova = voce(); mia[:] = [x for x in nuova if (x[0] or x[1]) not in esame]
                dtutti = D.leggi(RIAS); dprova[:] = [x for x in D.leggi(QUI) + dtutti if D.in_prova(x)]; dstudio[:] = [x for x in dtutti if not D.in_prova(x)]
            except Exception as e: log('voce', e)
            ultimo_pull = time.time()

if __name__ == '__main__':
    try: main()
    except Exception: traceback.print_exc(); time.sleep(30); raise
