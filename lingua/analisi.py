"""Analisi logica scritta in frasi, ricavata dagli alberi sintattici di Universal Dependencies.

Si usano solo le raccolte italiane con licenza che permette ogni uso (PUD, MarkIT, ParlaMint: CC BY-SA e CC BY) e solo
le frasi semplici, con un verbo solo: li' la corrispondenza tra l'albero e l'analisi logica di scuola e' sicura.
I complementi indiretti si nominano per tipo solo quando l'albero lo dice (d'agente, di termine, di specificazione);
gli altri si dicono con la preposizione che li introduce, senza tirare a indovinare.
"""
import random

FILE = ['UD_Italian-PUD/master/it_pud-ud-test.conllu',
        'UD_Italian-MarkIT/master/it_markit-ud-train.conllu', 'UD_Italian-MarkIT/master/it_markit-ud-dev.conllu',
        'UD_Italian-MarkIT/master/it_markit-ud-test.conllu',
        'UD_Italian-ParlaMint/master/it_parlamint-ud-train.conllu', 'UD_Italian-ParlaMint/master/it_parlamint-ud-test.conllu']
RADICE = 'https://raw.githubusercontent.com/UniversalDependencies/'
CLAUSOLE = {'csubj', 'ccomp', 'xcomp', 'advcl', 'acl', 'acl:relcl', 'parataxis', 'conj'}


def frasi(testo):
    """(testo, parole) per ogni frase: parole = {id: dict(forma, lemma, pos, testa, rel)}; si saltano le parole composte."""
    t, p, m = None, {}, {}
    for r in testo.split('\n'):
        if r.startswith('# text = '): t = r[9:].strip()
        elif not r.strip():
            if t and p: yield t, _unisci(p, m)
            t, p, m = None, {}, {}
        elif not r.startswith('#'):
            c = r.split('\t')
            if len(c) == 10 and c[0].isdigit():
                p[int(c[0])] = dict(forma=c[1], lemma=c[2], pos=c[3], testa=int(c[6]), rel=c[7])
            elif len(c) == 10 and '-' in c[0]:
                a, b = c[0].split('-'); m[int(a)] = (int(b), c[1])
    if t and p: yield t, _unisci(p, m)


def _unisci(p, m):
    """Le preposizioni articolate tornano intere: «di il» -> «del» sulla prima parte, la seconda resta ma non si scrive."""
    for a, (b, forma) in m.items():
        if a in p:
            p[a]['scritta'] = forma
            for k in range(a + 1, b + 1):
                if k in p: p[k]['scritta'] = ''
    return p


def _sotto(p, i):
    """Le parole del sottoalbero di i, in ordine, senza la punteggiatura."""
    f = {i}; cambiato = True
    while cambiato:
        cambiato = False
        for k, w in p.items():
            if k not in f and w['testa'] in f: f.add(k); cambiato = True
    return ' '.join(x for k in sorted(f) if p[k]['pos'] != 'PUNCT' for x in [p[k].get('scritta', p[k]['forma'])] if x).replace("' ", "'")


def _figli(p, i, *rel):
    return [k for k, w in p.items() if w['testa'] == i and w['rel'] in rel]


def analizza(t, p):
    """Il testo dell'analisi logica, o None se la frase non e' semplice."""
    if not 4 <= len(p) <= 22: return None
    if any(w['rel'] in ('mark', 'dislocated', 'expl', 'reparandum', 'orphan') for w in p.values()): return None
    radici = [k for k, w in p.items() if w['testa'] == 0]
    if len(radici) != 1: return None
    r = radici[0]
    if t.rstrip().endswith(':') or p[r]['forma'].lower().endswith(('ando', 'endo')): return None
    if any(w['rel'] in ('obj', 'iobj') and w['forma'].lower() in ('mi', 'ti', 'si', 'ci', 'vi') for w in p.values()): return None  # riflessivi: dubbi
    if any(w['rel'] in CLAUSOLE for w in p.values()): return None
    if sum(1 for w in p.values() if w['pos'] == 'VERB') > 1: return None
    righe = [f'Analisi logica di: «{t}»']
    cop = _figli(p, r, 'cop')
    aus = sorted(_figli(p, r, 'aux', 'aux:pass') + cop)
    nsog = _figli(p, r, 'nsubj', 'nsubj:pass')
    if nsog: righe.append(f'Soggetto: {_sotto(p, nsog[0])}.')
    else: righe.append('Soggetto: sottinteso.')
    if cop and p[r]['pos'] in ('NOUN', 'ADJ', 'PROPN', 'PRON'):
        righe.append(f'Predicato nominale: {" ".join(p[k]["forma"] for k in aus)} {p[r]["forma"]} (copula «{p[cop[0]]["forma"]}» e nome del predicato «{p[r]["forma"]}»).')
    elif p[r]['pos'] in ('VERB', 'AUX'):
        neg = [p[k]['forma'] for k in _figli(p, r, 'advmod') if p[k]['lemma'] == 'non']
        righe.append(f'Predicato verbale: {" ".join(neg + [p[k]["forma"] for k in aus] + [p[r]["forma"]])}.')
    else: return None
    for k in _figli(p, r, 'obj'): righe.append(f'Complemento oggetto: {_sotto(p, k)}.')
    for k in _figli(p, r, 'iobj'): righe.append(f'Complemento di termine: {_sotto(p, k)}.')
    for k in _figli(p, r, 'obl:agent'): righe.append(f"Complemento d'agente: {_sotto(p, k)}.")
    for k in _figli(p, r, 'obl'):
        prep = [p[c]['lemma'] for c in _figli(p, k, 'case')]
        s = _sotto(p, k)
        if prep == ['a'] and p[k]['pos'] in ('PROPN', 'PRON'): righe.append(f'Complemento di termine: {s}.')
        elif prep: righe.append(f'Complemento indiretto introdotto da «{prep[0]}»: {s}.')
        else: righe.append(f'Complemento indiretto: {s}.')
    for k, w in p.items():
        if w['rel'] == 'nmod' and [p[c]['lemma'] for c in _figli(p, k, 'case')] == ['di']:
            righe.append(f'Complemento di specificazione: {_sotto(p, k)}, che specifica «{p[w["testa"]]["forma"]}».')
        elif w['rel'] == 'amod' and w['pos'] == 'ADJ':
            righe.append(f'Attributo: {w["forma"]}, riferito a «{p[w["testa"]]["forma"]}».')
        elif w['rel'] == 'appos':
            righe.append(f'Apposizione: {_sotto(p, k)}, riferita a «{p[w["testa"]]["forma"]}».')
    return '\n'.join(righe) if len(righe) >= 4 else None


def tutte(testi):
    o = [a for x in testi for t, p in frasi(x) for a in [analizza(t, p)] if a]
    random.shuffle(o); return o


if __name__ == '__main__':
    import sys
    o = tutte(open(f, encoding='utf-8').read() for f in sys.argv[1:])
    print(len(o)); print('\n\n'.join(o[:6]))
