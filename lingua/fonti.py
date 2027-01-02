"""Dove legge il cervello in linea. Solo fonti libere (licenze aperte o pubblico dominio), lette piano e con nome chiaro.
Ogni fonte e' un generatore di testi (stringhe); chi legge li spezza in frasi, li pulisce e li tiene una volta sola.
Pesi: quante frasi prendere da ciascuna rispetto alle altre. La sua voce (scambi del maestro) non e' qui: la mescola l'allenatore."""
import json, time, gzip, bz2, io, re, os, random, tarfile, urllib.request, urllib.parse

AGENTE = 'CopainLettore/1.0 (https://giuliacorsaro.com; companion che impara l\'italiano; una richiesta al secondo)'
PAUSA = float(os.environ.get('PAUSA', 1.0))

import threading, ssl
WIKI = threading.Lock(); _ultima = [0.]
try:
    import certifi; CTX = ssl.create_default_context(cafile=certifi.where())
except Exception: CTX = None

def prendi(url, tempo=60, byte=False):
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

def alveare():
    """Le frasi vere che i telefoni non hanno capito (anonime, con consenso): poche, ma sono la lingua di chi gli parla."""
    j = json.loads(prendi('https://giuliacorsaro.com/compagni/api.php?a=frasi_vere'))
    t = [x for x in (j.get('frasi') or []) if isinstance(x, str)] if isinstance(j, dict) else []
    if t: yield '\n'.join(x[:1].upper() + x[1:] + ('' if x[-1:] in '.?!' else '.') for x in t)

def ud(cartella):
    """Le frasi pubbliche UD gia' scaricate (file .conllu in $UD): si leggono in ordine sparso, una volta."""
    d = os.environ.get('UD', os.path.expanduser('~/ud')); righe = []
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if f.endswith('.conllu'): righe += [l[9:].strip() for l in open(os.path.join(d, f), encoding='utf-8') if l.startswith('# text = ')]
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

FONTI = {  # nome: (peso, fabbrica)
    'ud': (1, lambda c: ud(c)),
    'tatoeba': (4, lambda c: tatoeba(c)),
    'wikiquote': (2, lambda c: (t for _ in iter(int, 1) for t in wiki('it.wikiquote.org'))),
    'wikisource': (1, lambda c: (t for _ in iter(int, 1) for t in wiki('it.wikisource.org'))),
    'wikinews': (1, lambda c: (t for _ in iter(int, 1) for t in wiki('it.wikinews.org'))),
    'wikibooks': (1, lambda c: (t for _ in iter(int, 1) for t in wiki('it.wikibooks.org'))),
    'wikivoyage': (1, lambda c: (t for _ in iter(int, 1) for t in wiki('it.wikivoyage.org'))),
    'europarl': (1, lambda c: europarl(c)),
    'gutenberg': (2, lambda c: gutenberg(c)),
    'alveare': (1, lambda c: (t for _ in iter(int, 1) for t in alveare() for _ in [time.sleep(3600)])),
    'wikipedia': (1, lambda c: (t for _ in iter(int, 1) for t in wiki('it.wikipedia.org'))),
}
