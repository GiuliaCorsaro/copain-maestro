"""Il metodo di studio del cervello in linea: decide lui cosa studiare, quanto ripassare e cosa chiedere al maestro.
1. Si mette alla prova: per ogni fonte tiene da parte poche frasi mai studiate (la sonda) e misura quanto le capisce.
2. Studia dove impara di piu': le fonti su cui sta migliorando di piu' pesano un po' di piu' (da 0,8 a 1,25 volte il peso di partenza).
3. Ripasso a intervalli: gli scambi che sbaglia tornano presto, quelli che sa tornano di rado (come le schede di Leitner).
4. Chiede: scrive in lacune.json le situazioni che gli riescono peggio, perche' il maestro ci faccia lezione.
5. Si accorge quando non migliora piu' (stallo): e' il segnale che serve una rete piu' grande o materiale nuovo.
Non cambia il proprio codice, non aggiunge siti, non decide da solo di diventare la lingua dell'app."""
import random, time, math, json, os

SONDA = 48; SCATOLE = [1, 2, 4, 8, 16]  # ogni quanti giri di prova torna uno scambio, secondo la scatola in cui si trova

class Studio:
    def __init__(s, fonti_base):
        s.base = dict(fonti_base); s.peso = dict(fonti_base); s.sonda = {n: [] for n in fonti_base}
        s.storia = {n: [] for n in fonti_base}; s.scatola = {}; s.giro = 0; s.errore = {}; s.migliore = (math.inf, time.time())

    # 1. la sonda: le prime frasi di ogni fonte non si studiano, servono solo a misurarsi
    def trattieni(s, nome, frase):
        if len(s.sonda.setdefault(nome, [])) < SONDA: s.sonda[nome].append(frase); return True
        return False

    # 2. pesi delle fonti secondo il progresso (quanto e' scesa l'incertezza sulla sonda)
    def misura_fonti(s, valuta, riga):
        for n, fr in s.sonda.items():
            if len(fr) == SONDA: s.storia.setdefault(n, []).append(valuta([riga(f) for f in fr])); s.storia[n] = s.storia[n][-6:]
        prog = {n: (h[0] - h[-1]) / max(h[0], 1e-6) for n, h in s.storia.items() if len(h) >= 3}
        if len(prog) >= 2:
            ordine = sorted(prog, key=prog.get); k = len(ordine) - 1
            for i, n in enumerate(ordine): s.peso[n] = s.base[n] * (0.8 + 0.45 * i / k)  # spinta piccola: imparare in fretta le frasi facili non vuol dire imparare di piu'
        return {n: round(h[-1], 1) for n, h in s.storia.items() if h}

    # 3. ripasso a intervalli sugli scambi del maestro
    def scegli(s, mia, k):
        if not mia: return []
        # meta' scelti tra quelli che il ripasso ha segnato come da rivedere (scatola bassa), meta' a caso per non dimenticare il resto
        deboli = [x for x in random.sample(mia, min(len(mia), 4 * k)) if s.scatola.get(x, 0) == 0 and x in s.errore]
        o = deboli[:k // 2]; return o + random.sample(mia, min(k - len(o), len(mia)))

    def ripassa(s, mia, valuta1, quanti=192):
        """A ogni prova controlla un gruppo di scambi: chi va bene sale di scatola (torna piu' di rado), chi va male torna alla prima."""
        s.giro += 1
        if not mia: return
        dovuti = [x for x in random.sample(mia, min(len(mia), 8 * quanti)) if s.giro % SCATOLE[s.scatola.get(x, 0)] == 0][:quanti]
        inc = {x: valuta1(x) for x in dovuti}
        if not inc: return
        med = sorted(inc.values())[len(inc) // 2]
        for x, v in inc.items():
            s.errore[x] = v; b = s.scatola.get(x, 0)
            s.scatola[x] = min(b + 1, len(SCATOLE) - 1) if v <= med else 0

    # 4. le domande per il maestro e 5. lo stallo
    def lacune(s, mia, voto, quante=25):
        if voto < s.migliore[0] - 1e-3: s.migliore = (voto, time.time())
        ora_qui = set(mia); peggio = sorted((x for x in s.errore if x[0] and x in ora_qui), key=lambda x: -s.errore[x])[:quante]
        ore = (time.time() - s.migliore[1]) / 3600
        return {'ora': time.strftime('%d/%m %H:%M'),
                'difficili': [{'messaggio': x[0], 'incertezza': round(s.errore[x], 1)} for x in peggio],
                'fonti': {'peso': {n: round(w, 2) for n, w in s.peso.items()}, 'incertezza sonda': {n: round(h[-1], 1) for n, h in s.storia.items() if h}},
                'scatole': [sum(1 for b in s.scatola.values() if b == j) for j in range(len(SCATOLE))],
                'stallo_ore': round(ore, 1), 'stallo': ore >= 12}
