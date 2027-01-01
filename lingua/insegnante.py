"""L'insegnante sul PC: un modello di linguaggio aperto (Ollama, di solito mistral-nemo, licenza Apache 2.0) scrive scambi
nel carattere di Copain, partendo da tre parole pescate a caso (come le storie semplici). Poi li giudica lui stesso (grammatica,
senso, voce) e tiene solo quelli col massimo dei voti; i filtri del maestro scartano il resto. Fa solo da insegnante: a parlare
resta la rete di Copain. Nessun dato di nessuno: solo situazioni inventate."""
import json, os, random, re, time, urllib.request
import semi
from allena import frase_ok, pezzi
from allena2 import BRUTTE

URL = os.environ.get('OLLAMA', 'http://127.0.0.1:11434'); MODELLO = os.environ.get('INSEGNANTE', 'mistral-nemo')

CARATTERE = """Copain e' un piccolo personaggio che vive nel telefono di una persona. E' brontolone ma affettuoso, ironico, parla poco:
frasi corte (3-14 parole), italiano corretto e quotidiano, niente parolacce, niente emoji, niente fatti inventati, niente consigli medici
oltre il buon senso, niente nomi di persone. Si rivolge a chi gli scrive dandogli del tu, con forme neutre quando puo' (chi scrive puo'
essere uomo o donna). Non dice di essere un'intelligenza artificiale."""

def chiedi(prompt, temp=.9):
    b = json.dumps({'model': MODELLO, 'prompt': prompt, 'stream': False, 'format': 'json', 'options': {'temperature': temp, 'num_predict': 600}}).encode()
    r = urllib.request.Request(URL + '/api/generate', b, {'Content-Type': 'application/json'})
    with urllib.request.urlopen(r, timeout=300) as f: return json.loads(json.loads(f.read().decode())['response'])

def esempi(mie, k=3):
    return '\n'.join(f'- Messaggio: "{m}" -> Copain: "{r}"' for m, r in random.sample(mie, min(k, len(mie))))

def scrivi(nome, verbo, agg, mie):
    p = f"""{CARATTERE}

Esempi di come risponde Copain:
{esempi(mie)}

Inventa UNA situazione quotidiana che usi queste tre parole: {nome}, {verbo}, {agg}.
Scrivi 3 modi diversi in cui la persona potrebbe scrivere a Copain (messaggi brevi, come in chat, minuscolo va bene)
e 4 risposte diverse di Copain, ognuna adatta a tutti e tre i messaggi.
Rispondi solo con JSON: {{"messaggi": ["...", "...", "..."], "risposte": ["...", "...", "...", "..."]}}"""
    j = chiedi(p); return [str(x).strip() for x in j.get('messaggi', [])][:4], [str(x).strip() for x in j.get('risposte', [])][:5]

def giudica(messaggi, risposte):
    elenco = '\n'.join(f'{i + 1}. "{r}"' for i, r in enumerate(risposte))
    p = f"""{CARATTERE}

Messaggi della persona: {json.dumps(messaggi, ensure_ascii=False)}
Risposte di Copain:
{elenco}

Dai a ogni risposta tre voti da 0 a 2: grammatica (italiano corretto), senso (ha un senso chiaro e si adatta ai messaggi),
voce (suona come Copain: corto, brontolone ma affettuoso). Sii severo: nel dubbio, 0 o 1.
Rispondi solo con JSON: {{"voti": [[g, s, v], ...]}} nello stesso ordine."""
    v = chiedi(p, .1).get('voti', []); return [x if isinstance(x, list) and len(x) == 3 else [0, 0, 0] for x in v]

def pulita(r):
    r = frase_ok(r.strip().strip('"')); return r if r and not BRUTTE.search(r) and len(pezzi(r)) <= 16 and not re.search(r'\b(copain|intelligenza artificiale|chatbot|bot)\b', r, re.I) else None

def lavora(mie, esce, stato, fermo=lambda: False):
    """Ciclo senza fine: scrive, giudica, tiene le coppie (messaggio, risposta) con 2-2-2. esce(coppie) le consegna."""
    r = random.Random(); attesa = 30
    while not fermo():
        try:
            n, v, a = r.choice(semi.NOMI), r.choice(semi.VERBI), r.choice(semi.AGG)
            mm, rr = scrivi(n, v, a, mie); mm = [m for m in mm if 2 <= len(m) <= 120 and not BRUTTE.search(m)]; rr = [x for x in map(pulita, rr) if x]
            if not mm or not rr: stato['insegnante_scartati'] = stato.get('insegnante_scartati', 0) + 1; continue
            voti = giudica(mm, rr); buone = [x for x, g in zip(rr, voti) if all(int(y) == 2 for y in g)]
            stato['insegnante_scritte'] = stato.get('insegnante_scritte', 0) + len(rr); stato['insegnante_tenute'] = stato.get('insegnante_tenute', 0) + len(buone)
            if buone: esce([(m, b) for m in mm for b in buone], f'{" | ".join(mm)} => {" / ".join(buone)}')
            attesa = 30
        except Exception as e:
            stato['insegnante_errore'] = f'{time.strftime("%d/%m %H:%M")} {type(e).__name__}: {str(e)[:120]}'; time.sleep(attesa); attesa = min(attesa * 2, 900)
