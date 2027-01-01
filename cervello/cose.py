# Conoscenza del mondo, non opinioni: com'è fatta ogni cosa. L'opinione la calcola lui.
# f forte, q quiete, d dolce, s scuro, l luce, c caldo, fr freddo, g gente, m movimento,
# n natura, a aria di casa, al allegria, st strano, mo morbido
import json
T = """
cibo|la pizza|pizze|c.5 g.5 a.6 al.5
cibo|la pasta|pastasciutta spaghetti|a.8 c.4
cibo|il sushi||st.4 fr.3 q.3
cibo|il cioccolato|cioccolata|d.9 s.5 mo.4 a.4
cibo|il gelato|gelati|d.8 fr.7 al.6 l.4
cibo|la frutta||d.5 n.7 l.4
cibo|la verdura|verdure|n.7 q.3
cibo|l'insalata|insalate|n.5 fr.4 q.3
cibo|il formaggio|formaggi|a.5 mo.4 st.2
cibo|le patatine|patatine fritte|f.3 al.5 g.4
cibo|i dolci|dolce torte torta|d.9 al.5 a.5
cibo|il piccante|peperoncino|c.9 f.8 st.4
cibo|la carne||c.5 f.4 g.3
cibo|il pesce||n.5 fr.3 q.3
cibo|le caramelle|caramella|d.9 al.6 st.2
cibo|il pane||a.8 mo.5 q.3
cibo|la zuppa|minestra brodo|c.8 a.8 q.6 mo.5
cibo|il ramen||c.7 a.5 st.3
cibo|i biscotti|biscotto|d.7 a.7 mo.3
cibo|la nutella||d.9 a.6 mo.6 s.4
cibo|l'hamburger|hamburger panino|f.4 g.5 al.4
cibo|il kebab||c.5 g.4 s.3
cibo|le uova|uovo|a.5 q.3
cibo|il cibo giapponese|giapponese|st.4 q.4
cibo|il cibo cinese|cinese|st.3 g.4
bevanda|il caffè|caffe espresso|c.7 s.7 f.5 m.4
bevanda|il tè|te the tisana|c.6 q.8 a.7
bevanda|la cioccolata calda||c.8 d.8 a.9 mo.6 s.4
bevanda|la birra|birre|g.7 al.5 fr.5
bevanda|il vino||s.4 g.5 q.3
bevanda|l'acqua||n.5 fr.4 q.5
bevanda|la coca cola|coca|d.6 fr.5 al.4 f.3
bevanda|i succhi|succo|d.6 l.4 al.3
bevanda|gli spritz|spritz aperitivo|g.8 al.7 l.5
animale|i gatti|gatto gattini gattino|mo.7 q.6 s.4 st.3 a.6
animale|i cani|cane cagnolino cuccioli|al.8 m.7 g.4 mo.5
animale|gli uccelli|uccello uccellini|l.5 n.7 m.5
animale|i pesci|pesce rosso pesciolini|q.7 fr.4 n.5
animale|i serpenti|serpente|s.6 st.6 fr.5
animale|i ragni|ragno|s.7 st.7
animale|i pipistrelli|pipistrello|s.9 st.7 q.4
animale|i conigli|coniglio coniglietti|mo.9 d.6 q.5
animale|i cavalli|cavallo|m.8 n.8 f.4
animale|gli orsi|orso|f.6 n.8 mo.5
animale|i polpi|polpo|st.9 fr.5 q.4
animale|i corvi|corvo|s.9 st.5 q.3
animale|i criceti|criceto|mo.8 d.5 m.4
animale|le tartarughe|tartaruga|q.9 n.6
colore|il nero||s.9 q.5
colore|il bianco||l.8 q.6
colore|il rosa||d.8 al.5 l.4
colore|il rosso||f.8 c.6
colore|il blu|azzurro|fr.5 q.6
colore|il verde||n.9 q.5
colore|il giallo||l.9 al.8 c.4
colore|il viola||s.5 st.6
colore|l'arancione|arancio|al.7 c.6 l.6
colore|il grigio||q.6 s.4 fr.3
stagione|l'estate||c.9 l.9 g.7 al.6
stagione|l'inverno||fr.9 s.6 q.5 a.6
stagione|l'autunno||s.4 q.7 a.6 n.5
stagione|la primavera||l.6 n.8 al.6
momento|la notte|notti|s.9 q.8
momento|la mattina|mattino alba|l.7 fr.3 m.4
momento|la sera|serata tramonto|s.5 q.5 a.5
momento|il weekend|fine settimana|al.7 g.5 q.3
momento|il lunedì|lunedi|m.5 g.5
momento|natale||g.7 a.7 l.5 al.6 fr.5
momento|capodanno||g.9 f.8 al.8 s.4
momento|halloween||s.8 st.8 g.5 al.5
momento|i compleanni|compleanno feste di compleanno|g.7 al.8 d.5
luogo|il mare|spiaggia|n.7 l.7 c.6 g.5 m.4
luogo|la montagna|montagne|n.9 fr.6 q.7
luogo|la città|citta|g.8 f.7 m.7
luogo|la campagna||n.8 q.8
luogo|la casa|casa mia stare a casa|a.9 q.6 mo.5
luogo|il cinema||s.7 g.5 q.5
luogo|le discoteche|discoteca|g.9 f.9 s.6 m.8
luogo|i musei|museo|q.7 st.4
luogo|le biblioteche|biblioteca|q.9 a.5
luogo|i centri commerciali|centro commerciale|g.9 f.6 l.6
luogo|il bosco|boschi foresta|n.9 s.5 q.7
luogo|la pioggia||fr.5 s.5 q.6 n.5
luogo|la neve||fr.9 l.6 q.7 mo.5
luogo|il sole||l.9 c.8 al.6
luogo|i temporali|temporale fulmini tuoni|f.9 s.7 st.4
luogo|il vento||m.6 fr.5 n.5
luogo|la nebbia||s.6 q.7 st.5 fr.5
attivita|la musica|canzoni|f.5 al.5 m.3
attivita|la musica classica|classica|q.6 d.4
attivita|il rock||f.9 m.6 s.4
attivita|il metal||f.10 s.8 m.6
attivita|il rap|trap|f.7 m.5 g.4
attivita|il pop||al.7 g.5 l.4
attivita|il jazz||q.4 st.4 s.4
attivita|ballare|il ballo danza|m.9 g.6 al.7 f.5
attivita|cantare|il canto karaoke|f.6 al.6 g.5
attivita|disegnare|il disegno|q.8 st.3 a.5
attivita|leggere|la lettura libri|q.9 a.6
attivita|i videogiochi|videogioco giocare ai videogiochi|s.5 st.4 m.4
attivita|i film horror|horror film dell orrore|s.9 st.6 f.5
attivita|le commedie|commedia film comici|al.8 g.3
attivita|i film romantici|film d amore romantici|d.9 mo.5
attivita|i cartoni animati|cartoni anime|al.6 st.5 l.4
attivita|le serie tv|serie telefilm|a.6 q.4
attivita|dormire|il sonno|q.9 s.6 mo.7 a.7
attivita|cucinare|la cucina|a.8 c.5
attivita|viaggiare|i viaggi viaggio|m.7 g.5 st.5 l.4
attivita|fare shopping|lo shopping|g.8 l.6 m.5
attivita|le feste|festa party|g.9 f.8 al.8
attivita|camminare|le passeggiate passeggiare|n.6 q.6 m.4
attivita|la fotografia|foto fotografare|q.5 st.3 l.4
attivita|i social|social network instagram tiktok|g.8 l.7 m.6 f.4
attivita|la moda|vestiti|l.5 g.6 st.3
attivita|la scuola||g.7 m.4
attivita|il lavoro||g.6 m.6
attivita|i puzzle|puzzle|q.9 st.3
attivita|gli scacchi|scacchi|q.9 s.4
attivita|i giochi da tavolo|giochi di societa|g.6 al.6 a.5
attivita|la poesia|poesie|q.8 d.5 s.4
attivita|l'arte||st.6 q.5
attivita|la matematica||q.6 st.4 fr.4
attivita|la tecnologia|computer telefoni|l.6 st.4 m.4
sport|il calcio||g.9 f.8 m.8
sport|il nuoto|nuotare piscina|m.7 fr.5 q.4
sport|la corsa|correre|m.9 n.4
sport|la palestra||m.8 g.6 f.5
sport|lo yoga||q.9 mo.5 n.3
sport|il tennis||m.8 g.4
sport|il basket|pallacanestro|m.9 g.7 f.6
sport|la pallavolo|volley|m.8 g.7 al.5
sport|lo sci|sciare|fr.9 m.8 n.6
sport|la bici|bicicletta ciclismo|m.7 n.6
sport|il pattinaggio|pattinare|m.7 fr.5 st.3
oggetto|i peluche|peluche pupazzi|mo.10 d.7 a.7
oggetto|le coperte|coperta plaid|mo.9 c.7 a.9 q.7
oggetto|le candele|candela|s.5 c.5 q.8 a.6
oggetto|i fiori|fiore|n.8 d.6 l.5
oggetto|i libri|libro|q.8 a.6
oggetto|i cappucci|cappuccio felpe felpa|s.6 mo.7 a.7
oggetto|le scarpe|scarpe da ginnastica sneakers|m.5 st.2
oggetto|gli specchi|specchio|l.6 st.4
oggetto|i soldi|denaro|g.5 fr.4
oggetto|i regali|regalo|al.8 d.6 g.4
oggetto|le sveglie|sveglia|f.7 l.4 m.4
oggetto|i telefoni|telefono cellulare|l.6 m.5 g.5
persone|la gente|persone|g.10 f.5
persone|i bambini|bambino|f.6 al.8 m.8
persone|gli amici|amici amico amica|g.7 al.7 a.5
persone|la famiglia||a.8 g.5
persone|la solitudine|stare da solo stare da soli|q.9 s.5
persone|il silenzio||q.10 s.4
persone|il rumore|confusione caos|f.10 g.6 m.6
persone|l'amore||d.9 mo.6 a.6
persone|le sorprese|sorpresa|st.7 al.7 f.4
persone|gli abbracci|abbraccio|mo.9 d.8 c.6 a.7
persone|il buio||s.10 q.7 st.4
persone|la luce||l.10 al.4
persone|il caldo||c.10 l.6
persone|il freddo||fr.10 q.4
"""
COSE = {}
for r in T.strip().splitlines():
    c, a, al, p = r.split('|')
    n = a.split(' ', 1)[1] if a.split(' ', 1)[0] in ('il', 'lo', 'la', 'i', 'gli', 'le') else a.split("'", 1)[1] if a.startswith("l'") else a
    COSE[n] = {'a': a, 'c': c, 'al': [x for x in al.split(' ') if x], 'p': {k: int(v) / 10 for k, v in (x.split('.') for x in p.split())}}
PAROLE = {  # parole che si trovano in una descrizione e cosa dicono di una cosa
 'sport': {'m': .8, 'g': .4}, 'squadra': {'g': .7, 'm': .5}, 'palla': {'m': .6, 'g': .4}, 'racchetta': {'m': .7}, 'gara': {'m': .7, 'f': .4, 'g': .5},
 'musica': {'f': .5, 'al': .4}, 'canzone': {'al': .5, 'f': .3}, 'rumore': {'f': .9}, 'forte': {'f': .6}, 'silenzio': {'q': .9}, 'tranquillo': {'q': .8}, 'calmo': {'q': .8}, 'rilassante': {'q': .8, 'mo': .3},
 'dolce': {'d': .8}, 'zucchero': {'d': .8}, 'cioccolato': {'d': .7, 's': .3}, 'piccante': {'c': .6, 'f': .6}, 'caldo': {'c': .8}, 'freddo': {'fr': .8}, 'ghiaccio': {'fr': .9},
 'notte': {'s': .8, 'q': .4}, 'buio': {'s': .9}, 'nero': {'s': .8}, 'scuro': {'s': .7}, 'sole': {'l': .8, 'c': .5}, 'luce': {'l': .8}, 'colorato': {'al': .6, 'l': .5}, 'colori': {'al': .5, 'l': .5},
 'gente': {'g': .9}, 'persone': {'g': .6}, 'festa': {'g': .8, 'f': .7, 'al': .7}, 'amici': {'g': .6, 'al': .5}, 'folla': {'g': 1, 'f': .6},
 'correre': {'m': .9}, 'veloce': {'m': .8}, 'movimento': {'m': .8}, 'ballare': {'m': .8, 'g': .5}, 'lento': {'q': .6}, 'fermo': {'q': .6},
 'natura': {'n': .9}, 'albero': {'n': .8}, 'alberi': {'n': .8}, 'fiori': {'n': .7, 'd': .4}, 'mare': {'n': .6, 'l': .5}, 'montagna': {'n': .8, 'fr': .4}, 'animale': {'n': .6, 'mo': .3}, 'pianta': {'n': .8, 'q': .4},
 'casa': {'a': .8}, 'famiglia': {'a': .7, 'g': .4}, 'coperta': {'a': .8, 'mo': .8}, 'morbido': {'mo': .9}, 'peloso': {'mo': .7}, 'coccole': {'mo': .8, 'd': .6},
 'divertente': {'al': .8}, 'allegro': {'al': .8}, 'ridere': {'al': .8}, 'gioco': {'al': .6, 'st': .3}, 'giocare': {'al': .6, 'm': .4},
 'strano': {'st': .8}, 'misterioso': {'st': .7, 's': .5}, 'paura': {'s': .7, 'st': .5}, 'horror': {'s': .9, 'st': .6}, 'magia': {'st': .8}, 'fantasia': {'st': .6, 'al': .4},
 'computer': {'st': .3, 'l': .5}, 'schermo': {'l': .6}, 'libro': {'q': .8, 'a': .4}, 'leggere': {'q': .8}, 'arte': {'st': .5, 'q': .4}, 'disegno': {'q': .7, 'st': .3},
}
json.dump({'cose': COSE, 'parole': PAROLE}, open('/home/claude/c4/assets/cose.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(COSE), 'cose,', len(PAROLE), 'parole')
