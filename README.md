# Le lezioni di Copain

Copain è il personaggio disegnato da Giulia Corsaro. Questo archivio è la sua **scuola**: il server di giuliacorsaro.com legge `lezione.json` ogni ora e passa ai telefoni le battute nuove e, quando c'è, un cervello nuovo.

- `lezione.json`: la lezione corrente (argomenti e battute, più il riferimento al cervello con la sua impronta SHA-256).
- `rete.json`: il cervello che riconosce gli argomenti.
- `cervello/`: come viene addestrato, con l'esame su frasi che il cervello non vede mai.
- `registro.md`: una riga per ogni lezione, con il voto all'esame.

Qui non ci sono conversazioni né dati di nessuno: solo quello che Copain sa e come lo dice.

## La sua lingua (`lingua/`)
La rete che inventa frasi parola per parola (la stessa di `Lingua.java`), allenata qui e consegnata al server come «era» nuova, più grande (D=48, H=160). I telefoni ripartono da lì e continuano ad allenarla di notte.
- `allena.py` allena la rete; `parla.py` la fa parlare come il telefono e misura quanto trova naturale una frase.
- La sua voce: `voce1.txt`, `voce2.txt`, `voce_esistente.txt` (le sue battute), `voce_schemi.txt` (schemi di frasi quotidiane). Scritte apposta, nessun dato personale.
- La grammatica dell'italiano scritto viene anche da frasi dei treebank Universal Dependencies italiani (ISDT, VIT, ParTUT, licenze CC BY-NC-SA): usate solo per allenare, non ripubblicate qui. Copain è un progetto gratuito e non commerciale.
- `sue` in `lezione.json`: frasi inventate dalla sua rete, scelte dal maestro senza ritoccarle.

## Cervello in linea (VPS)

`vps/installa.sh` installa su un VPS Ubuntu 24.04 il programma `lingua/in_linea.py`: legge in continuo da fonti libere (`lingua/fonti.py`: Tatoeba, Wikiquote, Wikisource, Project Gutenberg, Wikipedia, frasi vere anonime dell'alveare), allena il transformer in prova tenendo sempre la sua voce, si misura ogni 400 passi sulle stesse prove e pubblica in `http://<server>/` (parla.q, parla.json, pezzi.json, stato.json) solo quando migliora. Non legge chat di nessuno.
