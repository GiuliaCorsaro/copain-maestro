"""Frasi e periodi costruiti bene, all'infinito: la grammatica dell'italiano mostrata con esempi, non spiegata.

Perche': una rete piccola impara a comporre le frasi dagli esempi, e impara meglio da esempi semplici e coerenti
(TinyStories, Eldan e Li 2023) che da testi lunghi e difficili. Qui ogni frase ha soggetto, verbo e complementi che si
accordano (persona, genere, numero) e ogni periodo ha un senso: la causa porta a quella conseguenza, il luogo va con
quell'azione. I legami: e, ma, perche', quindi, quando, se, mentre, prima di, dopo che. Vocabolario di tutti i giorni."""
import random

# presente dei verbi che servono: io, tu, lui/lei, noi, voi, loro
V = {
    'andare': 'vado vai va andiamo andate vanno', 'restare': 'resto resti resta restiamo restate restano',
    'prendere': 'prendo prendi prende prendiamo prendete prendono', 'mettere': 'metto metti mette mettiamo mettete mettono',
    'bere': 'bevo bevi beve beviamo bevete bevono', 'spegnere': 'spengo spegni spegne spegniamo spegnete spengono',
    'aprire': 'apro apri apre apriamo aprite aprono', 'fare': 'faccio fai fa facciamo fate fanno',
    'ordinare': 'ordino ordini ordina ordiniamo ordinate ordinano', 'cucinare': 'cucino cucini cucina cuciniamo cucinate cucinano',
    'mangiare': 'mangio mangi mangia mangiamo mangiate mangiano', 'comprare': 'compro compri compra compriamo comprate comprano',
    'chiamare': 'chiamo chiami chiama chiamiamo chiamate chiamano', 'guardare': 'guardo guardi guarda guardiamo guardate guardano',
    'dormire': 'dormo dormi dorme dormiamo dormite dormono', 'leggere': 'leggo leggi legge leggiamo leggete leggono',
    'uscire': 'esco esci esce usciamo uscite escono', 'accendere': 'accendo accendi accende accendiamo accendete accendono',
    'avere': 'ho hai ha abbiamo avete hanno', 'essere': 'sono sei è siamo siete sono',
}
V = {k: v.split() for k, v in V.items()}
# una situazione: la causa (col verbo coniugabile) e le conseguenze che hanno senso
SITUAZIONI = [
    ('piove', ['restare|a casa', 'prendere|l\'ombrello', 'guardare|un film sul divano']),
    ('fa freddo', ['mettere|il cappotto', 'bere|una tisana calda', 'accendere|il riscaldamento']),
    ('il frigo è vuoto', ['andare|al supermercato', 'ordinare|una pizza', 'comprare|il pane e il latte']),
    ('è tardi', ['andare|a dormire', 'spegnere|la luce', 'prendere|un taxi']),
    ('c\'è il sole', ['andare|al parco', 'fare|una passeggiata', 'aprire|la finestra']),
    ('@avere|fame', ['cucinare|la pasta', 'mangiare|un panino', 'ordinare|una pizza']),
    ('@avere|sonno', ['andare|a dormire presto', 'spegnere|il telefono', 'bere|un caffè']),
    ('@essere|stanc*', ['restare|sul divano', 'dormire|un po\'', 'andare|a letto presto']),
    ('domani c\'è un esame', ['leggere|gli appunti', 'restare|a casa a studiare', 'andare|a letto presto']),
    ('è il compleanno della nonna', ['comprare|dei fiori', 'chiamare|la nonna', 'fare|una torta']),
    ('@essere|content*', ['chiamare|un\'amica', 'uscire|a festeggiare', 'fare|una passeggiata']),
    ('@avere|freddo', ['mettere|un maglione', 'bere|una cosa calda', 'chiudere|la finestra']),
]
V['chiudere'] = 'chiudo chiudi chiude chiudiamo chiudete chiudono'.split()
CHI = [('io', 0, None), ('tu', 1, None), ('Marta', 2, 'f'), ('Luca', 2, 'm'), ('mia sorella', 2, 'f'), ('il mio vicino', 2, 'm'),
       ('la nonna', 2, 'f'), ('Paolo', 2, 'm'), ('noi', 3, None), ('voi', 4, None), ('i miei amici', 5, 'm'), ('le mie cugine', 5, 'f')]
QUANDO = ['stasera', 'oggi', 'domenica', 'dopo cena', 'stamattina', 'adesso']

def _chi(r):
    s, p, g = r.choice(CHI); return s, p, g or r.choice('mf')

def _fin(p, g):
    return ('e' if g == 'f' else 'i') if p >= 3 else ('a' if g == 'f' else 'o')

def _agg(radice, f):
    return radice + ('h' if radice.endswith(('c', 'g')) and f in 'ie' else '') + f  # stanco -> stanchi, stanche

def _azione(a, p):
    v, resto = a.split('|'); return f'{V[v][p]} {resto}'

def _causa(c, p, g):
    if not c.startswith('@'): return c, False
    v, resto = c[1:].split('|'); w = resto.split('*')[0]; return (f'{V[v][p]} {_agg(w, _fin(p, g))}' if '*' in resto else f'{V[v][p]} {resto}'), True

def _con(s, p, testo, tacito):
    """Il soggetto davanti, o sottinteso quando e' io, tu, noi, voi (in italiano si puo')."""
    return testo if (tacito and p in (0, 1, 3, 4)) else f'{s} {testo}'

def periodo(r):
    s, p, g = _chi(r)
    while True:  # niente «la nonna chiama la nonna»
        causa, conseg = r.choice(SITUAZIONI); scelta = r.choice(conseg)
        if s.split()[-1] not in causa + scelta: break
    c, personale = _causa(causa, p, g); a = _azione(scelta, p)
    tacito = r.random() < .5; k = r.random(); q = r.choice(QUANDO) + ' ' if r.random() < .3 else ''
    if personale:  # la causa riguarda il soggetto: «Marta ha fame, quindi cucina la pasta»
        if k < .3: t = f'{_con(s, p, c, tacito)}, quindi {q}{a}'
        elif k < .6: t = f'{q}{_con(s, p, a, tacito)} perché {c}'
        elif k < .8: t = f'Quando {_con(s, p, c, tacito)}, {a}'
        else: t = f'Se {_con(s, p, c, tacito)}, {a}'
    else:
        if k < .25: t = f'{q}{_con(s, p, a, tacito)} perché {c}'
        elif k < .5 and not c.startswith('domani'): t = f'Quando {c}, {_con(s, p, a, tacito)}'
        elif k < .7: t = f'{c[0].upper() + c[1:]}, quindi {_con(s, p, a, tacito)}'
        elif k < .85: t = f'Se {c}, {_con(s, p, a, tacito)}'
        else:
            b = _azione(r.choice(conseg), p)
            t = f'{c[0].upper() + c[1:]}: {_con(s, p, a, tacito)} e {b}' if b != a else f'{c[0].upper() + c[1:]}, quindi {_con(s, p, a, tacito)}'
    t = t.strip(); return t[0].upper() + t[1:] + '.'

def racconto(r=random, n=None):
    """Tre-cinque periodi, come in un libro semplice per chi impara."""
    return ' '.join(periodo(r) for _ in range(n or r.randint(3, 5)))

if __name__ == '__main__':
    r = random.Random(1)
    for _ in range(6): print(racconto(r)); print()
