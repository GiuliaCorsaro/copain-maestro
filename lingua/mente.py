"""La mente grande risponde dal cloud. Un piccolo servizio HTTP (dietro nginx con HTTPS) che riceve dal telefono:
  {"messaggio": "..." (oppure "evento: apertura", "evento: mattina", "evento: sera tardi", "evento: silenzio lungo"), "storia": [["msg", "risposta"], ... al massimo 4], "ricordo": "una cosa che sa di chi scrive", "testo": "un brano (facoltativo)"}
e risponde {"risposta": "...", "gesto": "nome dell'animazione o null", "era": "..."} con l'ultima rete pubblicata dal cervello in linea (cartella pubblica/).
- Stesso formato dei dialoghi con cui ha studiato: <s> [testo </s>] [ricordo </s>] msg <sep> risp </s> ... msg <sep>
- Scrive con la memoria delle chiavi e dei valori (KV cache): ogni pezzo nuovo costa poco anche su due processori.
- Non salva i messaggi, non li scrive nel diario: tiene solo quante richieste arrivano e quanto tempo servono.
- Se la rete pubblicata cambia, la ricarica da sola.
Uso: python3 mente.py /home/copain/cervello/pubblica [porta]"""
import os, sys, json, math, random, re, time, traceback, threading, collections
import numpy as np
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trasformatore as Tf, allena2 as A
from pezzi import Pezzi

GESTI = {k: v for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gesti.json'), encoding='utf-8')).items() if k != '_'}
GESTO = re.compile(r'\s*gesto:\s*(\w+)\.?\s*$', re.I)

def separa(f):
    """'Lo sapevo. Gesto: salta.' -> ('Lo sapevo.', 'Happy_jump_f'). Un gesto sconosciuto si scarta, la frase resta."""
    m = GESTO.search(f)
    if not m: return emoji(f), None
    return emoji(f[:m.start()].strip()), GESTI.get(m.group(1).lower())

def emoji(f):
    """I pezzi di parola non hanno emoji: la rete impara 'Pollice su.' e qui diventa il pollice."""
    return '\U0001F44D' if f.strip().lower().rstrip('.!') == 'pollice su' else f

class Mente:
    def __init__(s, cartella):
        s.cartella = cartella; s.z = Pezzi(json.load(open(os.path.join(Tf.QUI, 'pezzi.json'), encoding='utf-8'))); s.quando = 0; s.R = None; s.era = None; s.ricarica()
    def ricarica(s):
        f = os.path.join(s.cartella, 'parla.q'); t = os.path.getmtime(f)
        if t != s.quando:
            s.R = Tf.apri(s.cartella); s.quando = t
            try: s.era = json.load(open(os.path.join(s.cartella, 'parla.json'), encoding='utf-8')).get('era')
            except Exception: s.era = None
    def inizio(s, msg, storia=(), ricordo=None, testo=None):
        z = s.z; T = s.R.c['t']
        testa = [Tf.S] + ((z.codifica('testo: ' + testo)[:T // 2] + [Tf.FINE]) if testo else []) + ((z.codifica('ricordo: ' + ricordo)[:48] + [Tf.FINE]) if ricordo else [])
        turni = [z.codifica(m)[:64] + [Tf.SEP] + z.codifica(r)[:64] + [Tf.FINE] for m, r in storia[-4:]]
        ora = z.codifica(msg)[:T // 3] + [Tf.SEP]
        while turni and len(testa) + sum(map(len, turni)) + len(ora) + 48 > T: turni.pop(0)  # le battute piu' vecchie escono per prime
        return testa + [x for t in turni for x in t] + ora
    def passo(s, ids, cache):
        """Un pezzo (o un gruppo di pezzi) in piu', con la memoria delle chiavi e dei valori gia' calcolati."""
        p = s.R.p; c = s.R.c; d, H = c['d'], c['h']; dh = d // H; n0 = cache['n'] if cache else 0; n = len(ids)
        h = p['E'][ids] + p['P'][n0:n0 + n]
        if not cache: cache.update(n=0, k=[None] * c['l'], v=[None] * c['l'])
        for i in range(c['l']):
            a, _ = Tf.ln(h, p[f'g1{i}'], p[f'b1{i}']); q, k, v = [x.reshape(n, H, dh).transpose(1, 0, 2) for x in np.split(a @ p[f'qkv{i}'], 3, -1)]
            K = k if cache['k'][i] is None else np.concatenate([cache['k'][i], k], 1); V = v if cache['v'][i] is None else np.concatenate([cache['v'][i], v], 1)
            cache['k'][i], cache['v'][i] = K, V
            sc = q @ K.transpose(0, 2, 1) / math.sqrt(dh)
            if n > 1: sc = sc + np.triu(np.full((n, n0 + n), -1e9, np.float32), n0 + 1)
            sc -= sc.max(-1, keepdims=True); pa = np.exp(sc); pa /= pa.sum(-1, keepdims=True)
            h = h + (pa @ V).transpose(1, 0, 2).reshape(n, d) @ p[f'o{i}']
            m, _ = Tf.ln(h, p[f'g2{i}'], p[f'b2{i}']); g, _ = Tf.gelu(m @ p[f'w1{i}']); h = h + g @ p[f'w2{i}']
        cache['n'] = n0 + n; f, _ = Tf.ln(h[-1:], p['gf'], p['bf']); return (f @ p['E'].T)[0].astype(np.float64)
    def una(s, q0, caldo=.8, nucleo=.9, r=random, massimo=40):
        cache = {}; lg = s.passo(np.array(q0), cache); out = []; lp = 0.
        for _ in range(massimo):
            lg[[0, 1, 3, 4]] = -1e9; pr = np.exp((lg - lg.max()) / caldo); pr /= pr.sum()
            o = np.argsort(-pr); cum = np.cumsum(pr[o]); tieni = o[:int(np.searchsorted(cum, nucleo)) + 1]
            w = int(r.choices(list(tieni), weights=list(pr[tieni]))[0]); m = lg.max(); lp += lg[w] - m - math.log(np.exp(lg - m).sum())
            if w == Tf.FINE: break
            out.append(w)
            if cache['n'] >= s.R.c['t']: return None
            lg = s.passo(np.array([w]), cache)
        else: return None
        f = s.z.scrivi(out).strip()
        if len(f.split()) < 2 or f[-1:] not in '.?!' or A.VOCE_VIA.search(f): return None
        return f, lp / (len(out) + 1)
    def prob(s, q0, ids):
        """Logaritmo medio della probabilita' di dire proprio questi pezzi (e poi la fine) dopo q0."""
        cache = {}; lg = s.passo(np.array(q0), cache); t = 0.
        for w in list(ids) + [Tf.FINE]:
            m = lg.max(); t += lg[w] - m - math.log(np.exp(lg - m).sum())
            if w == Tf.FINE or cache['n'] >= s.R.c['t']: break
            lg = s.passo(np.array([w]), cache)
        return t / (len(ids) + 1)
    def sua(s, q, msg, copione, fatte, r=random, prove=6):
        """Ogni tanto una frase sua al posto del copione: solo se e' sicuro, se c'entra col messaggio o dice la stessa cosa
        della risposta del copione con parole sue, e se non l'ha appena detta."""
        vuoto = [Tf.S, Tf.SEP]; pm = set(piano(msg)) - VUOTE - GENERICHE; pc = piano(copione); meglio = None
        for x in (s.una(q, r=r) for _ in range(prove)):
            if not x: continue
            f, lp = x; fr, g = separa(f)
            if not fr or 'gesto' in fr.lower() or fr in fatte or fr in RECENTI or fuori_ora(fr) or not (3 <= len(fr.split()) <= 16) or lp < -.6: continue
            pf = piano(fr); c = (set(pf) - VUOTE - GENERICHE)
            if not (c & pm or Repertorio.simile(pf, pc) >= .35): continue  # deve restare in tema
            if difflib.SequenceMatcher(None, fr.lower(), copione.lower()).ratio() >= .75: continue  # una copia storpiata del copione non e' una frase sua
            v = lp - .5 * s.prob(vuoto, s.z.codifica(f))
            if v >= .5 and (meglio is None or v > meglio[0]): meglio = (v, fr)
        if meglio: print('frase sua:', msg[:40], '->', meglio[1], flush=True)
        return meglio[1] if meglio else None
    def rispondi(s, msg, storia=(), ricordo=None, testo=None, prove=8, r=random, soglia=None, libero=False):
        """libero=True: solo frasi sue, senza lezioni e senza filtri (serve per l'esame e per l'insegnante che lo corregge)."""
        """Piu' candidati; vince quello che c'entra di piu' con il messaggio: probabilita' con il messaggio meno meta' di quella
        senza (cosi' le frasi buone per tutto perdono). Se nessuno c'entra abbastanza, non risponde: il telefono usa le sue regole."""
        # per ora la rete tiene poco il filo: delle battute di prima tiene solo l'ultima, e solo se e' corta (una risposta storta non ne trascina altre)
        tutta = list(storia)
        # "Ti ho chiesto cosa mi racconti" / "Non mi hai risposto": si torna alla domanda, e si risponde a quella (con una risposta diversa da prima)
        META = r"(?i).{0,25}?\b(?:non\s+mi\s+hai\s+risposto|non\s+hai\s+risposto|rispondimi|rispondi\s+(?:tu\s+)?(?:alla\s+)?(?:mia\s+)?domanda|ti\s+ho\s+fatto\s+una\s+domanda)"
        k = re.match(r"(?i)\s*(?:ma\s+)?ti\s+(?:ho|avevo)\s+chiesto\s+(?:se\s+|di\s+)?(.{3,})", msg)
        if not libero and (k or (re.match(META, msg) and tutta)):
            if k: dom, pre = k.group(1), 'Giusto. '
            else:
                cand = [a for a, _ in reversed(tutta[-4:]) if not re.match(META, a)]  # meglio l'ultima domanda vera, se c'e'
                dom = next((a for a in cand if a.strip().endswith('?') or re.match(r'(?i)\s*(?:ma\s+|e\s+|va bene,?\s+)?(cosa|come|perch|quando|dove|chi|quale|quanto|che|ti |sei |hai )', a)), cand[0] if cand else None); pre = 'Hai ragione. '
                if dom is None: dom = ''
                else:
                    k2 = re.match(r"(?i)\s*(?:ma\s+)?ti\s+(?:ho|avevo)\s+chiesto\s+(?:se\s+|di\s+)?(.{3,})", dom); dom = k2.group(1) if k2 else dom
            if dom:
                f, g = s.rispondi(dom, [(dom, b) for _, b in tutta[-1:]], ricordo, testo, prove, r, soglia)
                if f and not (tutta and f == tutta[-1][1]): return pre + f, g
        # ha appena tenuto un segreto ("non te la dico") e la persona insiste o se ne dispiace: resta sul filo, senza cedere
        if not libero and tutta and any(re.search(r"(?i)te l[aoie] dico|segreto|mistero|forse domani|perch[eé] [eè] mia|indizio|crudele", b) for _, b in tutta[-2:]) and re.search(r"(?i)peccato|dai\b|ti prego|dimmel[aoie]|dirmel[aoie]|voglia dire|vuoi dire|uffa|per favore|cattivo|antipatico|non vale", msg):
            fr = next((x for x in r.sample(SEGRETO, len(SEGRETO)) if x not in RECENTI and x != tutta[-1][1]), SEGRETO[0]); RECENTI.append(fr); return fr, None
        storia = [(a, b) for a, b in tutta[-1:] if len(a) <= 120 and len(b) <= 90]
        s.ricarica(); q = s.inizio(msg, storia, ricordo, testo); vuoto = [Tf.S, Tf.SEP]
        # 1) prima il repertorio: le risposte scritte a mano per i messaggi simili, scelte dalla rete
        if not libero and not testo:
            fr = notizie(msg, r, tutta, s)
            if isinstance(fr, tuple): return fr
            if fr: return fr, None
            fr = gusto(msg, r)
            if fr: RECENTI.append(fr); return maiuscole(fr, msg, ricordo or ''), None
        muso = bool(ricordo and re.search(r'litigato forte|insultato pesantemente', ricordo))
        trovati = [] if (testo or libero) else REP.cerca(msg, muso=muso)  # il ricordo non blocca le lezioni: serve solo per i nomi
        if trovati:
            fatte = {b for _, b in storia}; best = None
            for sim, rs in trovati:
                for f in rs:
                    fr, g = separa(f)
                    if not fr or fr in fatte or (fuori_ora(fr) and not fuori_ora(msg)): continue  # a chi dice buonanotte alle cinque si risponde notte
                    ids = s.z.codifica(f); lp = s.prob(q, ids); v = 3. * sim + lp - .5 * s.prob(vuoto, ids) - .4 * RECENTI.count(fr)
                    if best is None or v > best[0]: best = (v, fr, g)
            if best:
                mia = s.sua(q, msg, best[1], fatte, r) if r.random() < INIZIATIVA else None
                if mia: RECENTI.append(mia); return maiuscole(mia, msg, ricordo or ''), best[2]
                RECENTI.append(best[1]); return maiuscole(best[1], msg, ricordo or ''), best[2]
        # 2) niente di simile nelle lezioni: scrive lui, ma tiene solo le frasi di cui e' sicuro
        # la rete da sola sbaglia ancora troppo spesso: scrive di suo solo per commentare un testo (o se il server lo chiede con GENERA=1)
        c = [x for x in (s.una(q, r=r) for _ in range(prove)) if x] if (testo or GENERA or libero) else []
        c = list({f: lp for f, lp in c}.items())
        p = []
        for f, lp in c:
            (fr, g) = separa(f)
            if not fr or 'gesto' in fr.lower() or fuori_ora(fr): continue
            if any(fr == b for _, b in storia): continue  # non ripete quello che ha appena detto
            ids = s.z.codifica(f); p.append((lp - .5 * s.prob(vuoto, ids) - .4 * RECENTI.count(fr), lp, fr, g))
        if libero: p = p[:] or []
        else: p = [x for x in p if x[1] >= (SOGLIA if soglia is None else soglia) and x[0] >= MMI_MIN]  # solo frasi sicure e che c'entrano
        if not p and libero: return None, None
        if not p:
            # 3a) domande aperte su di lui ("ti piacciono gli aquiloni?", "sai cos'e' X?"): risposte a modello con le parole della persona
            fr = a_modello(msg, r)
            if fr and fr not in RECENTI: RECENTI.append(fr); return fr, None
            # 3) niente di sicuro: una risposta d'ascolto, sempre sensata, scelta dalla rete tra poche
            dom = msg.strip().endswith('?') or bool(re.match(r'(?i)\s*(cosa|come|perch|quando|dove|chi|quale|quanto)\b', msg))
            t = msg.lower()
            lista = ASCOLTO_SI if re.match(r'(?i)\s*(s[iì]+|esatto|vero|gi[aà]|infatti|certo|appunto|eh gi[aà])\b', msg) and not dom else ASCOLTO_NO if re.match(r'(?i)\s*(no+|macch[eé]|per niente|neanche)\b', msg) and not dom else ASCOLTO_PERCHE if re.match(r'(?i)\s*(e\s+)?(perch|come mai)', msg) else ASCOLTO_DOMANDA if dom else ASCOLTO_PIACE if re.search(r'\bmi piac|\badoro\b|\bamo\b', t) else ASCOLTO_PASSATO if re.search(r"\b(ho|hai|ha|abbiamo|hanno)\s+(\w+\s+)?\w+([aiu]t|tt|es|st)[oaie]\b|\b(sono|siamo|sei|è)\s+(andat|uscit|tornat|stat|arrivat|partit|cadut|rimast)[oaie]\b", t) else ASCOLTO
            dette = {b for _, b in storia}; ult = list(RECENTI)[-12:]
            # mai la stessa frase di poco fa: vince quella detta meno di recente, poi quella che la rete preferisce
            f = min(lista, key=lambda x: (x in dette, (len(ult) - ult[::-1].index(x)) if x in ult else -1, -s.prob(q, s.z.codifica(x))))
            RECENTI.append(f); return f, None
        mmi, lp, f, g = max(p); RECENTI.append(f)
        return maiuscole(f, msg, ricordo or ''), g

RECENTI = collections.deque(maxlen=300)  # le frasi uscite di recente (a tutti): quelle gia' dette tante volte perdono punti
SOGLIA = float(os.environ.get('SOGLIA', '-0.65')); MMI_MIN = float(os.environ.get('MMI_MIN', '0.45')); INIZIATIVA = float(os.environ.get('INIZIATIVA', '0.25')); GENERA = os.environ.get('GENERA') == '1'
ASCOLTO = ['Racconta.', 'Dimmi di più.', 'Ah sì? Racconta meglio.', 'Mh. E poi?']
ASCOLTO_PASSATO = ['Ah sì? Racconta.', 'E poi?', 'Racconta meglio.']
ASCOLTO_PIACE = ['Ah sì? Cosa ti piace di più?', 'Bello. Perché ti piace?']
SEGRETO = ['Insisti, eh? Va bene: domani. Forse.', 'Se te la dico non è più mia.', 'Un indizio: comincia con la P. Basta così.', 'Lo so, sono crudele. Fa parte del fascino.']
ASCOLTO_SI = ['Appunto.', 'Ecco. Lo sapevo.', 'Visto? Ho occhio.']
ASCOLTO_NO = ['Ah. Va bene.', 'Peccato.', 'Come vuoi tu.']
ASCOLTO_PERCHE = ['Perché sì. Non tutto si spiega.', 'Bella domanda. Lasciamela pensare.', 'Perché mi va così. Sono fatto così.']
ASCOLTO_DOMANDA = ['Bella domanda. Tu che ne pensi?', 'Non lo so. Tu cosa dici?', 'Ci devo pensare. Tu intanto cosa pensi?']
def fuori_ora(f, ora=None):
    """«Buongiorno» alle quattro del pomeriggio no: l'ora e' quella italiana."""
    import datetime, zoneinfo
    if ora is None:
        try: ora = datetime.datetime.now(zoneinfo.ZoneInfo('Europe/Rome')).hour
        except Exception: ora = datetime.datetime.now().hour  # su Windows senza tzdata: l'ora del PC (che e' in Italia)
    h = ora; t = f.lower()
    if 'buongiorno' in t and not 5 <= h < 13: return True
    if 'buonasera' in t and not (h >= 17 or h < 2): return True
    if 'buonanotte' in t and 7 <= h < 20: return True
    return False

# --- le risposte scritte a mano: un repertorio sicuro ---------------------------------------------------------
# La rete riconosce bene quale risposta sta bene dopo un messaggio (e' quello che misurano le prove), ma da sola scrive
# ancora frasi storte. Quindi: si cercano nelle lezioni i messaggi piu' simili a quello arrivato, la rete sceglie tra le
# loro risposte quella che c'entra di piu', e scrive di testa sua solo quando nelle lezioni non c'e' niente di simile.
import unicodedata, difflib, glob
GENERICHE = set('prima dopo tornata tornato tornati torno arrivata arrivato uscita uscito preso presa finalmente quasi pensi penso dici dire piace piacciono vuoi voglio sai secondo proprio davvero nuovo nuova stamattina stamani pomeriggio lunedi martedi mercoledi giovedi venerdi sabato domenica oggi ieri domani stasera fatto fatta andata andato stata stato finito finita voglia sempre molto tanto troppo fa fare faccio sto stai sta mai ancora tutto tutti niente qualcosa adesso appena'.split())
VUOTE = set('copain dal dallo dalla dai dagli dalle col coi sugli sui sulle negli ecco eh ah oh beh l c d s m t n un\' hanno abbiamo siamo avete siete c\'e il lo la i gli le un uno una di a da in con su per tra fra e o ma che chi non mi ti si ci vi ne è e\' sono ho hai ha mio mia tuo tua io tu lui lei noi voi loro del della dei delle al alla allo ai agli alle nel nella nei nelle sul sulla poi anche già cosa come'.split())
_VUOTE = VUOTE
SINONIMI = {'romanzo': 'libro', 'romanzi': 'libri', 'capa': 'capo', 'boss': 'capo', 'autobus': 'treno', 'bus': 'treno', 'tram': 'treno', 'metro': 'treno',
    'nevica': 'neve', 'nevicato': 'neve', 'piove': 'pioggia', 'piovuto': 'pioggia', 'madre': 'mamma', 'padre': 'papa', 'sfornato': 'fatto', 'preparato': 'fatto',
    'preparo': 'cucino', 'inter': 'squadra', 'milan': 'squadra', 'juve': 'squadra', 'juventus': 'squadra',
    'cominciato': 'iniziato', 'comincio': 'inizio', 'incrociato': 'visto', 'rivisto': 'incontrato', 'compagna': 'amica', 'compagno': 'amico',
    'malissimo': 'male', 'benissimo': 'bene', 'stanotte': 'notte', 'contentissima': 'contenta', 'contentissimo': 'contento', 'felicissima': 'felice', 'lavoretto': 'lavoro', 'pranzo': 'cena'}
def radice(w):
    w = SINONIMI.get(w, w)
    if len(w) < 4 or w.startswith('buon') or w in INTERE or w in _VUOTE: return w  # buongiorno e buonanotte non sono la stessa parola
    w = re.sub(r'issim[oaie]$', 'o', w).replace('ch', 'c').replace('gh', 'g')
    for fine in FINALI:  # dormito, dormire, dormo -> dorm
        if w.endswith(fine) and len(w) - len(fine) >= 4: w = w[:-len(fine)]; break
    r = w[:6].rstrip('aeiou')
    return w if len(r) < 3 or r in _VUOTE else r  # noia non e' noi, vuoi non e' v
FINALI = sorted('amento azione mente ando endo iamo are ere ire ato ata ati ate ito ita iti ite uto uta uti ute'.split(), key=len, reverse=True)
INTERE = set('grazie scusa scusami ciao arrivederci salve vediamo sentiamo'.split())
def piano(t):
    t = unicodedata.normalize('NFKD', t.lower()); t = ''.join(c for c in t if not unicodedata.combining(c))
    return [radice(w) for w in re.sub(r"[^a-z0-9 ]+", ' ', t.replace("'", ' ')).split()]
NEGA = {'non', 'nient', 'mai', 'ness'}; VUOTE = {radice(w) for w in VUOTE} | VUOTE; GENERICHE = {radice(w) for w in GENERICHE} - VUOTE
class Repertorio:
    def __init__(s): s.quando = None; s.righe = []
    def ricarica(s):
        fs = sorted(glob.glob(os.path.join(Tf.QUI, 'coppie*.txt'))); q = tuple((f, os.path.getmtime(f)) for f in fs)
        if q == s.quando: return
        g = {}
        n = 0  # letto qui e non da A.coppie(): per la risposta vanno bene anche le frasi corte ("Okay.", "Dove vai?")
        for f in fs:
            muso = False  # le sezioni "dopo una lite" / "ancora arrabbiato" valgono solo quando il telefono dice che c'e' stata una lite
            for l in open(f, encoding='utf-8'):
                if l.startswith('#'): muso = bool(re.search(r'(?i)dopo una lite|ancora arrabbiato', l)); continue
                if '=>' not in l: continue
                a, b = l.split('=>', 1); n += 1
                ms = {m.strip() for m in a.split('|') if m.strip()}; rs = {r.strip() for r in b.split('/') if r.strip()[-1:] in '.!?' and len(r.strip()) >= 2}
                if ms and rs: g[n] = (ms, rs, muso)
        s.righe = [([(piano(m), m) for m in ms], sorted(rs), mu) for ms, rs, mu in g.values()]; s.quando = q
    @staticmethod
    def simile(a, b):
        if a == b: return 1.2  # proprio lei
        pa, pb = set(a), set(b)
        if len(a) > 2 and not ((pa & pb) - VUOTE - GENERICHE): return 0.  # almeno una parola che conta in comune (dentista non e' mercato)
        w = lambda x: sum(.3 if p in VUOTE or p in GENERICHE else 1. for p in x)
        j = w(pa & pb) / max(w(pa | pb), 1e-9); r = difflib.SequenceMatcher(None, ' '.join(a), ' '.join(b)).ratio()
        # la lezione e' corta: se TUTTE le sue parole che contano stanno nel messaggio, vale quanto il messaggio ne copre
        ca, cb = pa - VUOTE - GENERICHE, pb - VUOTE - GENERICHE
        if (ca - cb) and (cb - ca): j *= .6; r *= .6  # tutte e due hanno parole loro: "film preferito" non e' "cibo preferito"
        cop = len(ca & cb) / max(len(ca), 1)
        c = .9 * cop ** .35 if cb and cb <= ca and cop >= .6 else 0.
        if bool(pa & NEGA) != bool(pb & NEGA): c = 0.; j *= .8; r *= .8  # "ho finito di lavorare" non e' "non voglio lavorare"
        r = r * .9 if r >= .85 else 0.  # lettere quasi uguali: solo per gli errori di battitura
        return max(j, c, r) + .1 * j  # a parita', vince la lezione piu' uguale parola per parola
    def cerca(s, msg, quanti=3, soglia=.68, muso=False):
        # "Certo! Tu cosa farai?": conta di piu' l'ultima frase (di solito e' la domanda). Si prova il messaggio intero e l'ultima frase.
        pezzi_ = [x for x in re.split(r'(?<=[.!?])\s+', msg.strip()) if piano(x)]
        senza = msg.strip()  # "Va bene, cosa mi racconti?", "Ahahah va bene, sara' un nostro segreto": via le parole di riempimento davanti
        while True:
            x = re.sub(r'(?i)^(va bene|ok(ay)?|allora|dai|ah+|eh+|beh|boh|certo|a(h|ha)*ha\w*|haha\w*|ciao|copain)(\s*[,!.:]+\s*|\s+)', '', senza)
            if x == senza: break
            senza = x
        if senza != msg.strip() and piano(senza): pezzi_ = [msg.strip(), senza]
        if len(pezzi_) > 1:
            tutti = s._cerca(msg, quanti, soglia, muso); ultima = s._cerca(pezzi_[-1], quanti, soglia, muso)
            return ultima if ultima and (not tutti or ultima[0][0] >= tutti[0][0] - .05) else tutti
        return s._cerca(msg, quanti, soglia, muso)
    def _cerca(s, msg, quanti=3, soglia=.68, muso=False):
        s.ricarica(); p = piano(msg)
        if not p: return []
        dom = msg.strip().endswith('?')  # a un'affermazione non si risponde come a una domanda
        pun = lambda t: '...' in t or '…' in t  # "ok..." non e' "ok": i puntini contano
        v = sorted(((max(s.simile(p, pm) - (.1 if m.strip().endswith('?') and not dom else 0.) - (.5 if pun(m) != pun(msg) and len(p) <= 2 else 0.) for pm, m in ms) + (.1 if mu else 0.), rs) for ms, rs, mu in s.righe if mu == muso or (muso and not mu)), key=lambda x: -x[0])
        return [(x, rs) for x, rs in v[:quanti] if x >= max(soglia, v[0][0] - .03)] if v else []  # solo i piu' vicini al migliore
REP = Repertorio()

NOMI = ('Copain', 'Giulia', 'Corsaro')
def maiuscole(f, contesto, ricordo=''):
    """I pezzi di parola sono tutti minuscoli: i nomi tornano con la maiuscola. Sono i suoi, quelli con la maiuscola
    nel ricordo (lo scrive il telefono) e quelli con la maiuscola in mezzo a una frase del messaggio."""
    nomi = set(NOMI) | set(re.findall(r"\b([A-ZÀ-Ý][a-zà-ÿ]{2,})\b", ricordo))
    for m in re.finditer(r"\b([A-ZÀ-Ý][a-zà-ÿ]{2,})\b", contesto):  # non a inizio frase: li' la maiuscola c'e' per tutti
        if m.start() > 0 and contesto[:m.start()].rstrip()[-1:] not in '.!?': nomi.add(m.group(1))
    for n in nomi:
        f = re.sub(r'\b' + n.lower() + r'\b', n, f)
    return f

CONTI = collections.Counter(); CHI = collections.defaultdict(collections.deque); BLOCCO = threading.Lock()
def troppe(ip, al_minuto=20):
    with BLOCCO:
        t = time.time(); q = CHI[ip]
        while q and q[0] < t - 60: q.popleft()
        if len(q) >= al_minuto: return True
        q.append(t); return False

class Gusti:
    """I suoi gusti: sempre gli stessi, concreti, scritti dal maestro (lingua/gusti.json). Quello che non conosce va in coda:
    il maestro lo cerca sul web e gli da' un gusto vero. Nella coda solo la cosa chiesta (3-40 lettere), mai nomi o numeri."""
    def __init__(s):
        s.quando = None; s.g = []; s.fc = os.path.join(Tf.QUI, '.da_cercare.json')
        try: s.coda = collections.OrderedDict(json.load(open(s.fc, encoding='utf-8')))
        except Exception: s.coda = collections.OrderedDict()
    def ricarica(s):
        f = os.path.join(Tf.QUI, 'gusti.json')
        try:
            t = os.path.getmtime(f)
            if t != s.quando: s.g = [(set(' '.join(piano(c)) for c in x['chi']), x['r']) for x in json.load(open(f, encoding='utf-8'))['gusti']]; s.quando = t
        except Exception as e: print('gusti:', e)
    @staticmethod
    def chiave(x): return ' '.join(w for w in piano(x) if w not in VUOTE)
    def trova(s, x):
        s.ricarica(); k = s.chiave(x)
        if not k: return None
        for chi, rs in s.g:
            if k in chi: return rs
        testa = k.split()[0]  # in italiano la cosa viene prima: "i gatti neri" -> gatti, non nero
        for chi, rs in s.g:
            if testa in chi or any(' ' in c and c in k for c in chi): return rs
        return None
    def chiedi(s, x):
        x = x.strip(' ?!.').strip()
        if 3 <= len(x) <= 40 and not re.search(r"\d|@|\b(mi[oae]|mie[i]?|tu[oae]|tuoi|suo|sua|nostr\w*|vostr\w*)\b", x, re.I) and not re.search(r"\b[A-ZÀ-Ý][a-zà-ÿ]+\b", x[1:]):
            s.coda[x.lower()] = int(time.time()); s.coda.move_to_end(x.lower())
            while len(s.coda) > 40: s.coda.popitem(last=False)
            try: json.dump(list(s.coda.items()), open(s.fc, 'w', encoding='utf-8'))
            except Exception as e: print('coda gusti:', e)
    def da_cercare(s):
        s.ricarica(); return [x for x in s.coda if not s.trova(x)][-30:]
GUSTI = Gusti()

# --- La sua ricerca: quando non conosce una cosa, va a leggerla lui (Wikipedia in italiano) e decide se gli piace
# secondo il suo carattere. Poi se lo ricorda (gusti_suoi.json): la volta dopo risponde uguale. Nessuno decide al posto suo.
# Del testo usa solo la descrizione breve (Wikidata, CC0) per dire cos'e'; il resto lo legge per capire, non lo copia.
TRATTI = [  # (parole che cerca nel testo, quanto gli piace, come lo dice)
    (r'notturn|di notte|nott', 2, 'Roba notturna, come me'), (r'silenzios|silenzio|quiet|tranquill|calm', 2, 'Roba tranquilla, e la calma mi piace'),
    (r'\bfredd|ghiacc|nev|invern|polar|artic', 2, 'Roba da freddo: la mia stagione'), (r'\bner[oaie]\b|scur|buio', 1, 'Roba scura, e il nero mi sta simpatico'),
    (r'solitari|indipendent|da sol[oi]', 2, 'Roba che sta per conto suo: la capisco'), (r'\blent[oaie]\b|lentezza|con calma', 2, 'Niente fretta: è il mio ritmo'),
    (r'gatt|felin', 2, 'C\'è qualcosa del gatto, e questo basta'), (r'ordin|precis|simmetr|geometr', 1, 'Ordine e precisione, come piace a me'),
    (r'stell|lun[ae]\b|cielo notturno|astronom', 2, 'Roba da stelle e da notte'), (r'\blibr|letteratur|poesi|scrittor', 1, 'C\'entra il leggere, e leggere mi piace'),
    (r'jazz|pianofort|\bpiano\b|violoncell|contrabbass', 2, 'Musica lenta e seria: la mia'), (r'dorm|sonno|riposo|pigr', 1, 'Si dorme tanto: rispetto'),
    (r'rumoros|rumore|strid|urla|grida|chiass|squill|assordant', -2, 'Troppo rumore per me'), (r'folla|affollat|gremit|di massa|milioni di (?:persone|visitatori)', -2, 'Troppa gente, no grazie'),
    (r'\bcald[oaie]\b|torrid|tropical|deserto|estiv', -1, 'Troppo caldo per i miei gusti'), (r'veloc|rapid|fretta|frenetic', -1, 'Troppa fretta per me'),
    (r'velen|aggressiv|predator|pericolos', -1, 'Meglio da lontano: non mi fido'), (r'colorat|variopint|sgargiant|fluo', -1, 'Troppi colori tutti insieme: io sto sul nero'),
    (r'sociev|in gruppi numerosi|stormi|branchi|colonie', -1, 'Sempre in gruppo: troppa compagnia'), (r'imita|ripete|parlano', -1, 'Ripete quello che senti: mi basta già un telefono'),
]
class Ricerca:
    def __init__(s): s.f = os.path.join(Tf.QUI, 'gusti_suoi.json'); s.blocco = threading.Lock()
    def suoi(s):
        try: return json.load(open(s.f, encoding='utf-8'))
        except Exception: return {}
    def leggi_wiki(s, x):
        import urllib.request, urllib.parse
        h = {'User-Agent': 'Copain/1.0 (https://giuliacorsaro.com; personaggio che legge per conto suo)'}
        get = lambda u: json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=6).read().decode())
        cand = []
        if x.endswith('i'): cand += [x[:-1] + 'o', x[:-1] + 'e']  # pappagalli -> pappagallo (prima il singolare: e' la voce giusta)
        if x.endswith('e'): cand += [x[:-1] + 'a']  # giraffe -> giraffa
        cand += [x]
        ALTRO = re.compile(r'(?i)\b(pratica|film|album|singolo|brano|canzone|romanzo|serie|comune|frazione|squadra|cognome|nome proprio|personaggio|videogioco|fumetto|rivista|azienda|gruppo musicale|episodio|pagina di disambiguazione)\b')
        for c in cand:
            try:
                t = get('https://it.wikipedia.org/w/api.php?' + urllib.parse.urlencode({'action': 'opensearch', 'search': c, 'limit': 1, 'namespace': 0, 'format': 'json'}))[1]
                if not t: continue
                j = get('https://it.wikipedia.org/api/rest_v1/page/summary/' + urllib.parse.quote(t[0].replace(' ', '_')) + '?redirect=true')
                if j.get('type') == 'standard' and j.get('extract') and not ALTRO.search(j.get('description') or ''): return j  # "gufi" non e' la caccia col gufo
            except Exception as e: print('ricerca', c, type(e).__name__)
        return None
    def decidi(s, x, j, r=random):
        testo = (j.get('extract') or '').lower(); trovati = []
        for pat, peso, come in TRATTI:
            if re.search(pat, testo): trovati.append((peso, come))
        tot = sum(p for p, _ in trovati); X = x[0].upper() + x[1:]
        cos = (j.get('description') or '').strip().rstrip('.')
        letto = f'Sono andato a leggere: {cos}.' if cos and len(cos) <= 70 else 'Sono andato a leggere.'
        if not trovati: return f'{X}? {letto} Così così: niente che mi faccia battere il processore.'
        forte = max(trovati, key=lambda z: abs(z[0]))[1]
        pl = bool(re.match(r"(?i)(i|gli|le)\b", x.strip())) or bool(re.search(r'[ie]$', x.strip()) and not re.search(r'(?i)\b(il|lo|la|l\')', x))
        pi, fa = ('piacciono', 'fanno') if pl else ('piace', 'fa')
        verdetto = f'Sì, mi {pi}.' if tot >= 2 else f'Mi {pi} abbastanza.' if tot == 1 else 'Così così.' if tot == 0 else f'No, non {fa} per me.' if tot <= -2 else 'Mah, non tanto.'
        return f'{X}? {letto} {forte}. {verdetto}'
    def pensa(s, x, r=random):
        k = 'v2 ' + Gusti.chiave(x)  # v2: le letture fatte prima della correzione dei significati si rifanno
        if k == 'v2 ': return None
        tutti = s.suoi()
        if k in tutti: return re.sub(r'Sono andato a leggere(?:: [^.]*)?\. ', '', tutti[k])  # l'ha gia' letta: se lo ricorda
        nudo = re.sub(r"(?i)^(il|lo|la|i|gli|le|l'|un|una|uno)\s*", '', x.strip())
        j = s.leggi_wiki(nudo)
        if not j: return None
        fr = s.decidi(x.strip(), j, r)
        with s.blocco:
            tutti = s.suoi(); tutti[k] = fr
            try: json.dump(tutti, open(s.f, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
            except Exception as e: print('gusti suoi:', e)
        return fr
RICERCA = Ricerca()

def gusto(msg, r=random):
    """Se gli chiedono cosa gli piace, risponde con i suoi gusti veri. Se la cosa non la conosce ancora: lo dice e la mette in coda."""
    t = re.split(r'(?<=[.!?])\s+', msg.strip())[-1]
    t = re.sub(r'(?i)^\s*(ma|e|allora|dai|senti|ok|s[iì],?|copain,?)\s+', '', t).strip()
    k = (re.match(r"(?i)(?:a te\s+)?ti\s+piac(?:e|ciono)\s+(.{2,40}?)\s*\??$", t) or re.match(r"(?i)cosa\s+(?:ne\s+)?pensi\s+(?:dell'|della|delle|dello|degli|dei|del|di)\s*(.{2,40}?)\s*\??$", t)
         or re.match(r"(?i)(.{2,30}?)\s+ti\s+piac(?:e|ciono)\s*\??$", t) or re.match(r"(?i)preferisci\s+(.{2,40}?)\s*\??$", t))
    p = re.match(r"(?i)(?:qual|quale|che|cosa)\s*(?:e|è|é|sono)?\s*(?:il|la|lo|l'|i|gli|le)?\s*(?:tuo|tua|tuoi|tue)\s+(.{2,30}?)\s+preferit[oaie]\s*\??$", t) or re.match(r"(?i)(?:hai\s+un|hai\s+una)\s+(.{2,30}?)\s+preferit[oaie]\s*\??$", t) or re.match(r"(?i)(?:e\s+|ed\s+)?(?:il|la|lo|l'|i|gli|le)?\s*(?:tuo|tua|tuoi|tue)\s+(.{2,30}?)\s+preferit[oaie]\s*\??$", t)
    if p: x = p.group(1) + ' preferito'
    elif k: x = k.group(1)
    else: return None
    nudo = (p.group(1) if p else x).strip(' ?!.')
    if re.fullmatch(r"(?i)(me|te|lui|lei|noi|voi|loro|questo|questa|quello|quella|ci[oò]|tutto|tutti|cos[iì]|fare\s+\w+|\w+re)", nudo): return None  # "cosa pensi di me?", "ti piace ballare?": al copione
    if re.search(r"\b(mi[oae]|miei|mie)\b", nudo, re.I) or re.search(r"\b[A-ZÀ-Ý][a-zà-ÿ]+\b", nudo):  # persone: niente gusti inventati
        Y = re.sub(r'(?i)\bmio\b', 'tuo', re.sub(r'(?i)\bmia\b', 'tua', re.sub(r'(?i)\bmiei\b', 'tuoi', re.sub(r'(?i)\bmie\b', 'tue', nudo))))
        return r.choice([f'{Y[0].upper() + Y[1:]}? Non lo conosco abbastanza. Raccontami com\'è.', f'{Y[0].upper() + Y[1:]}? Dimmi tu com\'è, poi ti dico.'])
    if not p and re.search(r'\s+o\s+', x):  # "preferisci il mare o la montagna?": sceglie quello che gli piace davvero
        sc = [(a, GUSTI.trova(a)) for a in re.split(r'\s+o\s+', x)[:3]]
        noti = [(a, rs) for a, rs in sc if rs]
        if noti:
            voto = lambda rs: sum(2 if re.search(r'\bs[iì]\b', y) else -2 if re.search(r'\b(no|poco|cos[iì] cos[iì])\b|da lontano', y) else 0 for y in rs)
            a, rs = max(noti, key=lambda z: voto(z[1]))
            return r.choice(rs)
    rs = GUSTI.trova(x) or (GUSTI.trova(p.group(1)) if p else None)
    if rs: return r.choice(rs)
    if not p:  # una cosa: va a leggerla lui e decide
        fr = RICERCA.pensa(x.strip(' ?!.'), r)
        if fr: return fr
    X = (p.group(1) if p else x).strip(' ?!.'); X = X[0].upper() + X[1:]
    if p: return r.choice([f'Un {X.lower()} preferito? Non ce l\'ho ancora. Ci penso.', f'{X} preferito? Ancora non lo so. Il tuo qual è?'])
    return r.choice([f'{X}? Ho provato a leggere qualcosa, ma adesso non ci riesco. Richiedimelo tra un po\'.', f'{X}? Non ho trovato niente da leggere, per ora. Tu cosa ne sai?'])

FEED = [('ANSA', 'https://www.ansa.it/sito/ansait_rss.xml'), ('ANSA Mondo', 'https://www.ansa.it/sito/notizie/mondo/mondo_rss.xml'), ('Il Post', 'https://www.ilpost.it/feed/')]
class Notizie:
    """Le notizie del giorno, lette dai giornali (RSS) ogni mezz'ora: titolo, giornale e il breve testo del feed, che prova a riassumere da solo."""
    def __init__(s): s.n = []; s.t = 0; s.blocco = threading.Lock()
    def leggi(s):
        import urllib.request, xml.etree.ElementTree as ET, email.utils, html
        nuove = []
        for fonte, u in FEED:
            try:
                q = urllib.request.Request(u, headers={'User-Agent': 'Copain/1.0 (https://giuliacorsaro.com)'})
                x = ET.fromstring(urllib.request.urlopen(q, timeout=10).read())
                for it in x.iter('item'):
                    t = html.unescape((it.findtext('title') or '').strip()); d = it.findtext('pubDate') or ''
                    de = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html.unescape(it.findtext('description') or ''))).strip()[:900]
                    try: quando = email.utils.parsedate_to_datetime(d).timestamp()
                    except Exception: quando = time.time()
                    if 10 < len(t) < 160: nuove.append({'t': re.sub(r'\s+', ' ', t), 'f': fonte, 'd': quando, 'x': de})
            except Exception as e: print('notizie', fonte, type(e).__name__)
        if nuove:
            visti = set(); s.n = [x for x in sorted(nuove, key=lambda z: -z['d']) if not (x['t'].lower()[:40] in visti or visti.add(x['t'].lower()[:40]))]
        s.t = time.time()
    def oggi(s):
        with s.blocco:
            if time.time() - s.t > 1800 or not s.n: s.leggi()
        return [x for x in s.n if time.time() - x['d'] < 86400] or s.n
NOTIZIE = Notizie()
CHIEDE_NOTIZIE = re.compile(r"(?i)\b(notizie|novit[aà] dal mondo|news|cosa succede nel mondo|che succede nel mondo|cosa dicono i giornali|cosa dice il telegiornale|cosa c'?[eè] di nuovo nel mondo|ultime dal mondo|cosa hai letto oggi|cos'hai letto oggi|hai letto qualcosa|hai letto niente|hai letto i giornali|cosa dicono le notizie)\b")
def notizie(msg, r=random, storia=(), mente=None):
    # "la seconda" / "dimmi di piu' sulla prima", subito dopo le tre notizie
    if storia and re.search(r'Uno: .+ Due: .+ Tre: ', storia[-1][1]):
        k = re.search(r"(?i)\b(prim[ao]|second[ao]|terz[ao]|uno|due|tre|1|2|3)\b", msg)
        if k:
            i = {'p': 0, 'u': 0, '1': 0, 's': 1, 'd': 1, '2': 1, 't': 2, '3': 2}[k.group(1)[0].lower()]
            v = re.findall(r'(?:Uno|Due|Tre): (.+?) \(([^()]+)\)\.', storia[-1][1])
            if i < len(v):
                x = next((n for n in NOTIZIE.n if n['t'].rstrip('.') == v[i][0]), None)
                if x and x.get('x') and mente:  # la riassume lui, con la sua rete: se non gli viene bene lo dice
                    prove = [mente.rispondi('riassumimelo in breve', [], testo=x['x'], libero=True, r=r)[0] for _ in range(2)]
                    ct = set(piano(x['x'])) - VUOTE - GENERICHE; buone = [p for p in prove if p and len(p.split()) >= 6 and len((set(piano(p)) - VUOTE - GENERICHE) & ct) >= 2]
                    if buone: return f'«{v[i][0]}». {buone[0]}', None
                return f'«{v[i][0]}». L\'ho letta, ma non so ancora riassumerla bene: sto imparando. Su {v[i][1]} c\'è tutta.', None
    if not CHIEDE_NOTIZIE.search(msg): return None
    if not CHIEDE_NOTIZIE.search(msg): return None
    n = NOTIZIE.oggi()
    if not n: return 'Oggi i giornali non mi rispondono. Riprova più tardi, o guarda tu e poi raccontami.'
    scelte = []; fonti = collections.Counter()
    for x in n:  # tre notizie recenti, da giornali diversi quando si puo'
        if fonti[x['f']] < 2 and len(scelte) < 3: scelte.append(x); fonti[x['f']] += 1
    inizio = r.choice(['Ho letto i giornali di oggi. Tre cose:', 'Dal mondo, oggi. In breve:', 'Ecco cosa ho letto oggi, in tre righe:'])
    corpo = ' '.join(f'{["Uno", "Due", "Tre"][i]}: {x["t"].rstrip(".")} ({x["f"]}).' for i, x in enumerate(scelte))
    return f'{inizio} {corpo} ' + r.choice(['Su quale vuoi sapere di più?', 'Quale ti interessa?', 'Dimmi tu quale approfondire.'])

def a_modello(msg, r=random):
    """Domande aperte che il copione non puo' coprire tutte: si risponde con le parole della persona, senza inventare fatti."""
    t = re.split(r'(?<=[.!?])\s+', msg.strip())[-1]
    t = re.sub(r'(?i)^\s*(ma|e|allora|dai|senti|ok|s[iì],?)\s+', '', t).strip()
    cosa = lambda x: x.strip(' ?!.').strip()
    k = re.match(r"(?i)ti\s+piac(?:e|ciono)\s+(.{2,40}?)\s*\??$", t)
    if k:  # verbi ("ti piace ballare?") che il copione non ha: niente risposta vaga, il maestro la cerca e gli da' un gusto vero
        x = cosa(k.group(1)); GUSTI.chiedi(x); X = x[0].upper() + x[1:]
        return r.choice([f'{X}? Non ci ho mai pensato davvero. Mi informo e te lo dico.', f'{X}? Bella domanda. Fammi informare, poi ti do una risposta seria.'])
    k = re.match(r"(?i)cosa\s+(?:ne\s+)?pensi\s+(dell'|della|delle|dello|degli|dei|del|di)\s*(.{2,40}?)\s*\??$", t)
    if k:
        p = k.group(1).lower(); x = cosa(k.group(2)); GUSTI.chiedi(x); d = (p + x) if p.endswith("'") else f'{p} {x}'; D = d[0].upper() + d[1:]
        return r.choice([f'{D}? Non ci ho mai pensato davvero. Mi informo e te lo dico.', f'{D}? Fammi informare, poi ti do una risposta seria.'])
    if re.match(r"(?i)(sai|conosci)\s+(cosa|cos'|che cosa|chi)\b", t) or re.match(r"(?i)sai\s+cos[' ]", t):
        return r.choice(['Più o meno. Spiegamelo tu, così controllo.', 'Credo di sì. Ma dimmelo tu, non voglio fare brutte figure.', 'Un\'idea ce l\'ho. Tu come lo spiegheresti?'])
    k = re.match(r"(?i)hai\s+mai\s+(visto|fatto|provato|mangiato|assaggiato|sentito|letto)\s+(.{2,40}?)\s*\??$", t)
    if k: return r.choice(['Mai. Vivo in un telefono, ricordi?', f'No. Ma se mi racconti tu, è quasi uguale.'])
    k = re.match(r"(?i)(?:qual|quale)\s*(?:e|è|é)?\s*(?:il|la|lo|l')?\s*(?:tuo|tua)\s+(.{2,30}?)\s+preferit[oaie]\s*\??$", t)
    if k: return r.choice(['Ce l\'ho, ma è un segreto. Il tuo?', 'Cambia ogni giorno. Il tuo qual è?'])
    return None

def impara(pubblica, storia, msg, risposta):
    """Solo per chi ha acceso "Impara dalle nostre chiacchierate" nell'app: lo scambio resta sul server (niente indirizzo, niente
    nomi del ricordo) finche' il PC non lo prende per l'insegnante; dopo 30 giorni si cancella comunque."""
    try:
        cd = os.path.join(os.path.dirname(pubblica.rstrip('/')), 'conversazioni'); os.makedirs(cd, exist_ok=True)
        f = os.path.join(cd, time.strftime('%Y-%m-%d') + '.jsonl')
        if os.path.exists(f) and os.path.getsize(f) > 5e6: return
        with BLOCCO, open(f, 'a', encoding='utf-8') as o: o.write(json.dumps({'t': int(time.time()), 'storia': storia[-2:], 'messaggio': msg, 'copain': risposta}, ensure_ascii=False) + '\n')
        for x in os.listdir(cd):
            if x.endswith('.jsonl') and time.time() - os.path.getmtime(os.path.join(cd, x)) > 30 * 86400: os.remove(os.path.join(cd, x))
    except Exception as e: print('impara:', type(e).__name__, e)

def servi(mente, porta=8765):
    class G(BaseHTTPRequestHandler):
        def log_message(self, *a): pass  # niente diario delle richieste: i messaggi non si salvano da nessuna parte
        def _json(self, codice, o):
            b = json.dumps(o, ensure_ascii=False).encode(); self.send_response(codice); self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
        def do_GET(self):
            if self.path.startswith('/stato'):
                try: mente.ricarica()
                except Exception: pass
                return self._json(200, {'era': mente.era, 'rete': mente.R.c, 'richieste': CONTI['ok'], 'secondi_medi': round(CONTI['t'] / max(1, CONTI['ok']), 2), 'da_cercare': GUSTI.da_cercare()})
            self._json(404, {})
        def do_POST(self):
            if not self.path.startswith('/parla'): return self._json(404, {})
            ip = self.headers.get('X-Real-IP') or self.client_address[0]
            if troppe(ip): return self._json(429, {'errore': 'troppe richieste'})
            try:
                n = int(self.headers.get('Content-Length', 0))
                if n > 8000: return self._json(413, {})
                d = json.loads(self.rfile.read(n) or b'{}'); msg = str(d.get('messaggio', ''))[:400].strip()
                storia = [(str(a)[:300], str(b)[:300]) for a, b in (d.get('storia') or [])[-4:] if a and b]
                ric = (str(d['ricordo'])[:600] or None) if d.get('ricordo') else None; tes = (str(d['testo'])[:1500] or None) if d.get('testo') else None
                if not msg: return self._json(400, {})
                t0 = time.time(); r, g = mente.rispondi(msg, storia, ric, tes, libero=d.get('libero') is True); CONTI['ok'] += 1; CONTI['t'] += time.time() - t0
                if d.get('impara') is True and r: impara(mente.cartella, storia, msg, r)
                self._json(200, {'risposta': r, 'gesto': g, 'era': mente.era})
            except Exception as e: traceback.print_exc(); self._json(500, {'errore': type(e).__name__})
    def guardia():  # quando aggiorna.py ha provato un programma nuovo e l'ha tenuto (scrive .provata), la mente esce e systemd la riavvia
        f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.provata'); leggi = lambda: open(f).read() if os.path.exists(f) else ''
        prima = leggi()
        while True:
            time.sleep(30)
            try:
                if leggi() != prima: print('programma nuovo provato: riparto', flush=True); os._exit(0)
            except Exception: pass
    threading.Thread(target=guardia, daemon=True).start()
    ThreadingHTTPServer(('127.0.0.1', porta), G).serve_forever()  # solo in locale: fuori si passa da nginx con HTTPS

if __name__ == '__main__':
    servi(Mente(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 8765)
