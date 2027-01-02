"""Dove legge il cervello in linea. Solo fonti libere (licenze aperte o pubblico dominio), lette piano e con nome chiaro.
Ogni fonte e' un generatore di testi (stringhe); chi legge li spezza in frasi, li pulisce e li tiene una volta sola.
Pesi: quante frasi prendere da ciascuna rispetto alle altre. La sua voce (scambi del maestro) non e' qui: la mescola l'allenatore."""
import json, time, gzip, bz2, io, re, os, random, tarfile, urllib.request, urllib.parse

AGENTE = 'CopainLettore/1.0 (https://giuliacorsaro.com; companion che impara l\'italiano; una richiesta al secondo)'
PAUSA = float(os.environ.get('PAUSA', 1.0))

import threading, ssl, html
WIKI = threading.Lock(); _ultima = [0.]; HF = threading.Lock(); _ultima_hf = [0.]
try:
    import certifi; CTX = ssl.create_default_context(cafile=certifi.where())
except Exception: CTX = None

def prendi(url, tempo=60, byte=False):
    if 'huggingface.co' in url:  # Hugging Face (web e Capybara insieme): al massimo una richiesta ogni 6 secondi, se no risponde 429
        with HF:
            d = 6.0 - (time.time() - _ultima_hf[0])
            if d > 0: time.sleep(d)
            _ultima_hf[0] = time.time()
    if 'wiki' in url:  # tutti i progetti Wikimedia insieme: al massimo una richiesta ogni 2 secondi (se no rispondono 429)
        with WIKI:
            d = 2.0 - (time.time() - _ultima[0])
            if d > 0: time.sleep(d)
            _ultima[0] = time.time()
    r = urllib.request.Request(url, headers={'User-Agent': AGENTE, 'Accept-Encoding': 'identity'})
    try:
        with urllib.request.urlopen(r, timeout=tempo) as f: b = f.read()
    except urllib.error.URLError as e:
        if CTX is None or 'CERTIFICATE' not in str(e): raise
        with urllib.request.urlopen(r, timeout=tempo, context=CTX) as f: b = f.read()
    time.sleep(PAUSA); return b if byte else b.decode('utf-8', 'replace')

def wiki(sito, n=20):
    """Pagine a caso di un progetto Wikimedia in italiano (Wikipedia, Wikiquote, Wikisource): solo testo, senza tabelle."""
    q = urllib.parse.urlencode({'action': 'query', 'format': 'json', 'generator': 'random', 'grnnamespace': 0, 'grnlimit': n,
                                'prop': 'extracts', 'explaintext': 1, 'exlimit': 'max', 'exsectionformat': 'plain'})
    j = json.loads(prendi(f'https://{sito}/w/api.php?{q}'))
    for p in (j.get('query', {}).get('pages', {}) or {}).values():
        t = p.get('extract') or ''
        if len(t) > 200: yield t

def tatoeba(cartella):
    """Frasi brevi e quotidiane (Tatoeba, CC BY 2.0 FR): si scarica una volta l'elenco italiano, poi si legge a pezzi."""
    f = os.path.join(cartella, 'tatoeba_ita.txt')
    if not os.path.exists(f):
        b = prendi('https://downloads.tatoeba.org/exports/per_language/ita/ita_sentences.tsv.bz2', 600, True)
        with open(f, 'w', encoding='utf-8') as o:
            for l in bz2.decompress(b).decode('utf-8', 'replace').splitlines():
                c = l.split('\t')
                if len(c) >= 3: o.write(c[2].strip() + '\n')
    righe = open(f, encoding='utf-8').read().splitlines(); random.shuffle(righe)
    for i in range(0, len(righe), 200): yield '\n'.join(righe[i:i + 200])

def gutenberg(cartella):
    """Libri italiani di pubblico dominio (Project Gutenberg). L'elenco viene dal catalogo di gutenberg.org; gutendex.com
    (lento e a volte irraggiungibile) non serve piu'."""
    import csv, gzip, io
    fatti = os.path.join(cartella, 'gutenberg_letti.txt'); letti = set(open(fatti).read().split()) if os.path.exists(fatti) else set()
    cat = csv.DictReader(io.TextIOWrapper(gzip.GzipFile(fileobj=io.BytesIO(prendi('https://www.gutenberg.org/cache/epub/feeds/pg_catalog.csv.gz', 180, True))), encoding='utf-8'))
    libri = [x['Text#'] for x in cat if x.get('Type') == 'Text' and x.get('Language') == 'it']
    random.shuffle(libri)
    for k in libri:
        if k in letti: continue
        t = prendi(f'https://www.gutenberg.org/cache/epub/{k}/pg{k}.txt', 120)
        i = t.find('*** START'); j_ = t.find('*** END'); t = t[t.find('\n', i) + 1 if i >= 0 else 0: j_ if j_ > 0 else len(t)]
        open(fatti, 'a').write(k + '\n'); letti.add(k)
        for p in range(0, len(t), 20000): yield t[p:p + 20000]
        time.sleep(5)  # gentile con gutenberg.org: un libro ogni qualche secondo

def hf_righe(nome, cartella, prendi_testi, passo=100):
    """Una raccolta di Hugging Face letta una volta sola, cento righe alla volta (solo JSON, niente librerie in piu'). Riparte da dove era arrivata."""
    fatto = os.path.join(cartella, nome.replace('/', '_') + '_fino.txt'); da = int(open(fatto).read() or 0) if os.path.exists(fatto) else 0
    while True:
        j = json.loads(prendi(f'https://datasets-server.huggingface.co/rows?dataset={urllib.parse.quote(nome)}&config=default&split=train&offset={da}&length={passo}', 60))
        righe = j.get('rows') or []
        if not righe: return
        for r in righe:
            t = prendi_testi(r.get('row') or {})
            if t: yield t
        da += len(righe); open(fatto, 'w').write(str(da)); time.sleep(1)

def capybara(cartella):
    """Dialoghi ragionati in italiano (efederici/capybara-claude-15k-ita, licenza MIT): si leggono come testo, senza codice ne' tabelle."""
    def testi(r):
        t = '\n'.join(m.get('content', '') for m in r.get('conversations') or [] if isinstance(m, dict))
        t = re.sub(r'```.*?```', ' ', t, flags=re.S); t = re.sub(r'^\s*([|#>*-]|\d+\.).*$', ' ', t, flags=re.M)
        return re.sub(r'[*_`#]+', '', t)
    return hf_righe('efederici/capybara-claude-15k-ita', cartella, testi)

PARLATO = re.compile(r'«([^«»]{3,300})»|^\s*[—–-]\s*([^\n]{3,300})$|^\s*[A-ZÀÈÌÒÙ][A-ZÀÈÌÒÙ \']{2,30}[.:]\s+([^\n]{3,300})$', re.M)

def wikisource(n=10):
    """Pagine a caso di Wikisource. Qui il riassunto in testo (extracts) non esiste, quindi si prende la pagina vera e si tolgono i tag."""
    q = urllib.parse.urlencode({'action': 'query', 'format': 'json', 'list': 'random', 'rnnamespace': 0, 'rnlimit': n})
    for p in json.loads(prendi(f'https://it.wikisource.org/w/api.php?{q}')).get('query', {}).get('random', []):
        q = urllib.parse.urlencode({'action': 'parse', 'format': 'json', 'formatversion': 2, 'prop': 'text', 'page': p['title']})
        h = (json.loads(prendi(f'https://it.wikisource.org/w/api.php?{q}')).get('parse') or {}).get('text') or ''
        h = re.sub(r'(?s)<(style|script|table|sup|div class="(?:ws-noexport|noprint)[^"]*")[^>]*>.*?</\1?[a-z]*>', ' ', h)
        h = re.sub(r'<br\s*/?>|</p>|</div>|</dd>|</li>', '\n', h); h = re.sub(r'<[^>]+>', '', h)
        t = html.unescape(h)
        if len(t) > 200: yield t

def dialoghi_libri():
    """Le battute dei personaggi nei libri e nelle commedie di pubblico dominio su Wikisource: tra «», dopo il trattino,
    o dopo il NOME del personaggio. Solo le battute, una dopo l'altra: sono lettura, non la voce di Copain."""
    while True:
        for t in wikisource():
            b = [next(x for x in m.groups() if x).strip() for m in PARLATO.finditer(t)]
            b = [x for x in b if len(x.split()) >= 2]
            b = [x.rstrip(',;: —–-') for x in b]
            if len(b) >= 6: yield '\n'.join(x if x[-1:] in '.?!' else x + '.' for x in b if x)

PRIVATO = re.compile(r'@|https?://|www\.|\d[\d .-]{6,}\d|\b(iscriviti|cookie|privacy|carrello|password|login|newsletter|clicca|casin[oò]|roulette|scommess\w*|slot|escort|incontri|bonus|spedizion\w*)\b', re.I)

def web():
    """Il web italiano scelto per qualita' (FineWeb2-HQ dell'EPFL, ita_Latn: 21 milioni di pagine da Common Crawl, il 10% migliore di FineWeb-2; licenza ODC-By).
    Si pesca in punti a caso, cosi' spazia su tutto. Si tolgono le righe con indirizzi, numeri lunghi, email e pezzi di sito."""
    while True:
        da = random.randrange(0, 21_180_000)
        j = json.loads(prendi(f'https://datasets-server.huggingface.co/rows?dataset=epfml%2FFineWeb2-HQ&config=ita_Latn&split=train&offset={da}&length=50', 60))
        for r in j.get('rows') or []:
            t = (r.get('row') or {}).get('text') or ''
            t = '\n'.join(l for l in t.splitlines() if len(l.split()) >= 4 and not PRIVATO.search(l))
            if len(t) > 200: yield t
        time.sleep(1)

def alveare():
    """Le frasi vere che i telefoni non hanno capito (anonime, con consenso): poche, ma sono la lingua di chi gli parla."""
    j = json.loads(prendi('https://giuliacorsaro.com/compagni/api.php?a=frasi_vere'))
    t = [x for x in (j.get('frasi') or []) if isinstance(x, str)] if isinstance(j, dict) else []
    if t: yield '\n'.join(x[:1].upper() + x[1:] + ('' if x[-1:] in '.?!' else '.') for x in t)

NON_COMMERCIALI = re.compile(r'isdt|vit|partut|postwita|twittiro|kiparla', re.I)  # licenza CC BY-NC: non si leggono piu'

def ud(cartella):
    """Le frasi pubbliche UD gia' scaricate (file .conllu in $UD): si leggono in ordine sparso, una volta."""
    d = os.environ.get('UD', os.path.expanduser('~/ud')); righe = []
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if f.endswith('.conllu') and not NON_COMMERCIALI.search(f): righe += [l[9:].strip() for l in open(os.path.join(d, f), encoding='utf-8') if l.startswith('# text = ')]
    random.shuffle(righe)
    for i in range(0, len(righe), 100): yield ' '.join(righe[i:i + 100])
    while True: time.sleep(3600); yield ''

def europarl(cartella):
    """Discorsi del Parlamento europeo in italiano (Europarl, uso libero), dalla raccolta OPUS: si scarica una volta."""
    f = os.path.join(cartella, 'europarl_it.txt')
    if not os.path.exists(f):
        b = prendi('https://object.pouta.csc.fi/OPUS-Europarl/v8/mono/it.txt.gz', 1200, True)
        with open(f, 'w', encoding='utf-8') as o: o.write(gzip.decompress(b).decode('utf-8', 'replace'))
    righe = open(f, encoding='utf-8').read().splitlines(); random.shuffle(righe)
    for i in range(0, len(righe), 200): yield '\n'.join(righe[i:i + 200])

FORME = re.compile(r'^(plurale|femminile|maschile|prima|seconda|terza|participio|gerundio|indicativo|congiuntivo|condizionale|imperativo|infinito|forma|variante|grafia|abbreviazione|sigla)\b', re.I)

def _pulisci_wikt(x):
    x = re.sub(r"\{\{(?:Term|term)\|([^|}]+)[^}]*\}\}", r"(\1)", x)
    x = re.sub(r"\{\{[^{}]*\}\}", "", x); x = re.sub(r"\{\{[^{}]*\}\}", "", x)
    x = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", x); x = re.sub(r"<ref[^>]*/>|<ref.*?</ref>|<[^>]+>", "", x)
    x = x.replace("'" * 3, "").replace("'" * 2, "")
    return re.sub(r"\s+", " ", html.unescape(x)).strip(" :;,")

def vocabolario(n=10):
    """Il vocabolario: voci italiane a caso del Wikizionario (CC BY-SA), scritte come frasi: la parola, cosa vuol dire,
    un esempio e i modi di dire. Si saltano le parole di altre lingue e le voci che sono solo forme (plurali, coniugazioni)."""
    q = urllib.parse.urlencode({'action': 'query', 'format': 'json', 'formatversion': 2, 'generator': 'random', 'grnnamespace': 0,
                                'grnlimit': n, 'prop': 'revisions', 'rvprop': 'content', 'rvslots': 'main'})
    punto = lambda z: z if z[-1:] in '.?!' else z + '.'
    for p in json.loads(prendi(f'https://it.wiktionary.org/w/api.php?{q}')).get('query', {}).get('pages', []):
        w = ((p.get('revisions') or [{}])[0].get('slots', {}).get('main', {}) or {}).get('content', '')
        m = re.search(r'\{\{-it-\}\}(.*?)(?=\n==\s*\{\{-[a-z]{2,3}-\}\}|\Z)', w, re.S)
        if not m: continue
        defi, es, modi = [], [], []
        for r in m.group(1).split('\n'):
            if r.startswith('#') and not r.startswith(('#*', '#:')):
                d = _pulisci_wikt(r.lstrip('# '))
                if len(d.split()) >= 2 and not FORME.match(d): defi.append(d)
            elif r.startswith(('#*', '#:')) and len(es) < 3:
                e = _pulisci_wikt(r.lstrip('#*: '))
                if 3 <= len(e.split()) <= 30: es.append(e)
            elif r.startswith('*') and "'" * 3 in r and len(modi) < 3:
                e = _pulisci_wikt(r.lstrip('* '))
                if 3 <= len(e.split()) <= 30: modi.append(e)
        if not defi: continue
        t = p['title']
        righe = [punto(f'«{t}» vuol dire: {defi[0]}')] + [punto(f'Può voler dire anche: {d}') for d in defi[1:4]]
        righe += [punto(f'Per esempio: {e[0].upper() + e[1:]}') for e in es] + [punto(e[0].upper() + e[1:]) for e in modi]
        yield '\n'.join(righe)

def _titoli(sito, **q):
    q = dict(q, action='query', format='json', formatversion=2)
    while True:
        j = json.loads(prendi(f'https://{sito}/w/api.php?{urllib.parse.urlencode(q)}'))
        for k in ('categorymembers', 'allpages'):
            for p in j.get('query', {}).get(k, []):
                if p.get('ns', 0) == 0: yield p['title']
        if 'continue' not in j: return
        q.update(j['continue'])

def _estratti(sito, titoli):
    for t in titoli:  # una pagina per volta: il testo intero si ha solo cosi'
        q = urllib.parse.urlencode({'action': 'query', 'format': 'json', 'formatversion': 2, 'titles': t,
                                    'prop': 'extracts', 'explaintext': 1, 'exsectionformat': 'plain'})
        try: pp = json.loads(prendi(f'https://{sito}/w/api.php?{q}')).get('query', {}).get('pages', [])
        except Exception: continue
        for p in pp:
            x = p.get('extract') or ''
            if len(x) > 300: yield x

def grammatica():
    """Grammatica e analisi logica da testi liberi (CC BY-SA): i manuali di Wikibooks «Italiano», «Grammatica contestuale»
    e «Suoni, segni e idee», e le voci di Wikipedia sulla grammatica italiana. Sono pochi: si scaricano una volta e si rileggono
    una volta."""
    libri = list(_titoli('it.wikibooks.org', list='categorymembers', cmtitle='Categoria:Italiano', cmlimit=500))
    for pre in ('Grammatica contestuale/', 'Suoni, segni e idee/'):
        libri += list(_titoli('it.wikibooks.org', list='allpages', apprefix=pre, aplimit=500))
    voci = list(_titoli('it.wikipedia.org', list='categorymembers', cmtitle='Categoria:Grammatica italiana', cmlimit=500))
    testi = list(_estratti('it.wikibooks.org', libri)) + list(_estratti('it.wikipedia.org', voci))
    if not testi: raise RuntimeError('nessun testo di grammatica')
    random.shuffle(testi)
    for t in testi: yield t
    while True: time.sleep(3600); yield ''  # una volta sola: le frasi gia' lette si scartano, rileggerle farebbe solo girare a vuoto

def analisi_logica(cartella):
    """Frasi vere con la loro analisi logica, ricavate dagli alberi di Universal Dependencies con licenza libera (vedi analisi.py).
    Si scaricano una volta (pochi MB) e si leggono una volta."""
    import analisi
    testi = []
    for f in analisi.FILE:
        p = os.path.join(cartella, 'ud_' + os.path.basename(f))
        if not os.path.exists(p): open(p, 'w', encoding='utf-8').write(prendi(analisi.RADICE + f, tempo=120))
        testi.append(open(p, encoding='utf-8').read())
    o = analisi.tutte(testi)
    if not o: raise RuntimeError('nessuna analisi logica')
    for i in range(0, len(o), 5): yield '\n\n'.join(o[i:i + 5])
    while True: time.sleep(3600); yield ''  # una volta sola, come la grammatica

def periodi_semplici():
    """Frasi e periodi semplici e coerenti (periodi.py), sempre nuovi; con calma, un paragrafo al secondo, cosi' non gira a vuoto."""
    import periodi
    while True: yield periodi.racconto(); time.sleep(1)

FONTI = {  # nome: (peso, fabbrica)
    'ud': (1, lambda c: ud(c)),
    'tatoeba': (2, lambda c: tatoeba(c)),  # meno di prima: parlava come il libro di frasi di Tatoeba (Tom e Mary)
    'wikiquote': (2, lambda c: (t for _ in iter(int, 1) for t in wiki('it.wikiquote.org'))),
    'wikisource': (1, lambda c: (t for _ in iter(int, 1) for t in wikisource())),
    'wikinews': (1, lambda c: (t for _ in iter(int, 1) for t in wiki('it.wikinews.org'))),
    'wikibooks': (1, lambda c: (t for _ in iter(int, 1) for t in wiki('it.wikibooks.org'))),
    'wikivoyage': (1, lambda c: (t for _ in iter(int, 1) for t in wiki('it.wikivoyage.org'))),
    'europarl': (1, lambda c: europarl(c)),
    'gutenberg': (2, lambda c: gutenberg(c)),
    'alveare': (1, lambda c: (t for _ in iter(int, 1) for t in alveare() for _ in [time.sleep(3600)])),
    'wikipedia': (1, lambda c: (t for _ in iter(int, 1) for t in wiki('it.wikipedia.org'))),
    # 'capybara' tolta: sono conversazioni scritte da Claude, non si usano per allenare
    'dialoghi_libri': (1, lambda c: dialoghi_libri()),
    'web': (2, lambda c: web()),
    'vocabolario': (2, lambda c: (t for _ in iter(int, 1) for t in vocabolario())),
    'grammatica': (1, lambda c: grammatica()),
    'analisi_logica': (1, lambda c: analisi_logica(c)),
    'periodi': (2, lambda c: periodi_semplici()),  # frasi e periodi semplici e coerenti, sempre nuovi
}
