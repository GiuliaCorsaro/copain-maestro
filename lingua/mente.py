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
    def rispondi(s, msg, storia=(), ricordo=None, testo=None, prove=8, r=random, soglia=None):
        """Piu' candidati; vince quello che c'entra di piu' con il messaggio: probabilita' con il messaggio meno meta' di quella
        senza (cosi' le frasi buone per tutto perdono). Se nessuno c'entra abbastanza, non risponde: il telefono usa le sue regole."""
        # per ora la rete tiene poco il filo: delle battute di prima tiene solo l'ultima, e solo se e' corta (una risposta storta non ne trascina altre)
        storia = [(a, b) for a, b in list(storia)[-1:] if len(a) <= 120 and len(b) <= 90]
        s.ricarica(); q = s.inizio(msg, storia, ricordo, testo); vuoto = [Tf.S, Tf.SEP]
        c = [x for x in (s.una(q, r=r) for _ in range(prove)) if x]
        c = list({f: lp for f, lp in c}.items())
        p = []
        for f, lp in c:
            (fr, g) = separa(f)
            if not fr or 'gesto' in fr.lower() or fuori_ora(fr): continue
            if any(fr == b for _, b in storia): continue  # non ripete quello che ha appena detto
            ids = s.z.codifica(f); p.append((lp - .5 * s.prob(vuoto, ids) - .4 * RECENTI.count(fr), lp, fr, g))
        p = [x for x in p if x[1] >= (SOGLIA if soglia is None else soglia)]  # le frasi storte hanno quasi sempre poca sicurezza: via
        if not p: return None, None
        mmi, lp, f, g = max(p); RECENTI.append(f)
        return maiuscole(f, msg, ricordo or ''), g

RECENTI = collections.deque(maxlen=300)  # le frasi uscite di recente (a tutti): quelle gia' dette tante volte perdono punti
SOGLIA = float(os.environ.get('SOGLIA', '-0.9'))  # sotto questa sicurezza (log medio per pezzo) meglio le regole del telefono
def fuori_ora(f, ora=None):
    """«Buongiorno» alle quattro del pomeriggio no: l'ora e' quella italiana."""
    import datetime, zoneinfo
    h = (ora if ora is not None else datetime.datetime.now(zoneinfo.ZoneInfo('Europe/Rome')).hour); t = f.lower()
    if 'buongiorno' in t and not 5 <= h < 13: return True
    if 'buonasera' in t and not (h >= 17 or h < 2): return True
    if 'buonanotte' in t and 7 <= h < 20: return True
    return False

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
                return self._json(200, {'era': mente.era, 'rete': mente.R.c, 'richieste': CONTI['ok'], 'secondi_medi': round(CONTI['t'] / max(1, CONTI['ok']), 2)})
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
                t0 = time.time(); r, g = mente.rispondi(msg, storia, ric, tes); CONTI['ok'] += 1; CONTI['t'] += time.time() - t0
                self._json(200, {'risposta': r, 'gesto': g, 'era': mente.era})
            except Exception as e: traceback.print_exc(); self._json(500, {'errore': type(e).__name__})
    ThreadingHTTPServer(('127.0.0.1', porta), G).serve_forever()  # solo in locale: fuori si passa da nginx con HTTPS

if __name__ == '__main__':
    servi(Mente(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 8765)
