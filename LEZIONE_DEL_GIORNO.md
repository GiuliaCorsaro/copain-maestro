# Come si fa la lezione del giorno

Regole che non cambiano:
- Niente dati personali di nessuno: niente nomi veri, niente conversazioni, niente fatti privati di Giulia o di chi usa Copain.
- Le battute hanno il suo carattere: scorbutico, breve, tenero sotto sotto. Mai consigli medici con dosi, mai istruzioni pericolose. Per chi sta male davvero c'è già una parte a parte nell'app: non toccarla.
- Le frasi dell'esame (`cervello/prove/esame.py`) non vanno MAI copiate negli esempi di addestramento.
- Le curiosità devono essere vere. Nel dubbio, non metterle.
- Si pubblica solo se il voto all'esame è uguale o migliore dell'ultima riga di `registro.md`.

Passi:
0. Frasi vere: leggi con WebFetch https://giuliacorsaro.com/compagni/api.php?a=frasi_vere (frasi anonime che almeno tre telefoni non hanno capito). Usale come spunto per esempi e argomenti nuovi, riscritte a parole tue. Mai nell'esame, mai nomi.
0b. Domande al maestro: leggi con WebFetch https://giuliacorsaro.com/compagni/api.php?a=domande (sono quelle per cui qualcuno ha toccato «Chiedilo al maestro»; `k` è la chiave). Per ognuna:
    - se è di carattere generale (una parola, un fatto, un modo di dire, come si risponde a una frase), scrivi la risposta con la sua voce, corta e vera, in `lezione.json` → `voci`: `{"k": "la chiave k della domanda, identica", "p": [2-4 parole chiave della domanda, senza articoli], "r": "la risposta"}` (con `k` il telefono che l'ha chiesta riceve la risposta da solo entro pochi minuti e la impara); niente fatti inventati, se non sei sicuro dillo con parole sue;
    - se dipende da chi scrive (quando ci siamo sentiti, i suoi conti, le sue persone) o contiene dati personali, non rispondere: è un lavoro per l'app, annotalo nel registro;
    - in ogni caso aggiungi `k` a `lezione.json` → `fatte`, così non torna più nell'elenco.
1. Scrivi 20-30 frasi nuove, come le direbbe una persona vera al suo compagno, su argomenti che ci sono già o che mancano. Mettine un terzo nell'esame (`ESAME.update(...)`) PRIMA di guardare come le capisce.
2. Prova il cervello attuale: `cd cervello && ESAME=1 OUT=/tmp/e.json python3 addestra.py && python3 prove/valuta.py /tmp/e.json -v`. Guarda dove sbaglia.
3. In `insegna.py` aggiungi un blocco nuovo (`NUOVE3`, `ANCORA3`, ...) con esempi vicini agli errori (mai le frasi dell'esame). Al massimo 3 argomenti nuovi al giorno, ognuno con almeno 25 esempi.
4. In `battute.py` aggiungi le battute degli argomenti nuovi (lato "" con almeno 4 frasi, più tenero, pungente, calmo, scatenato). Se serve, battute in più per argomenti vecchi.
5. Rifai l'esame (come al punto 2). Se il voto è più basso dell'ultima riga del registro, aggiusta o fermati senza pubblicare.
6. Addestra il cervello finale: `python3 addestra.py` (scrive `rete.json`), copialo nella radice dell'archivio.
7. Aggiorna `lezione.json`: aggiungi i concetti nuovi (chiave, gesto, battute) senza togliere quelli che ci sono; `lezione` +1; `data`; `cervello.v` +1 e `cervello.impronta` = SHA-256 del nuovo `rete.json`.
8. Cervello grande (gira sul server): `DROP=.3 EP=4 ESAME=1 python3 grande.py` per il voto, poi `DROP=.3 EP=4 python3 grande.py` per `grande.bin`; copialo nella radice e aggiorna `lezione.json` → `grande` {v +1, impronta SHA-256, byte}. Piccolo e grande si pubblicano ognuno solo se il suo voto è almeno quello dell'ultima volta che è stato pubblicato (vedi registro).
9. Dialoghi guidati (domande di ritorno): in `cervello/dialoghi.py` puoi aggiungere o migliorare dialoghi (una sola domanda per argomento, detta in modi diversi; rami con radici di parole [a-z0-9 |] e risposte col suo carattere). Poi copia il dizionario `D` in `lezione.json` → `dialoghi`.
10. La sua lingua (`lingua/`), non tutti i giorni: una volta alla settimana, o quando hai aggiunto almeno 200 frasi nuove con la sua voce.
    - Scrivi frasi nuove in `lingua/voce*.txt`: corte, quotidiane, dette da lui a lei, italiano corretto, nessun nome o dato personale.
    - Allena `cd lingua && python3 allena.py`. Serve `pubblico-ud.txt` (frasi UD italiane, non ripubblicarlo): se manca, scaricalo da raw.githubusercontent.com/UniversalDependencies/UD_Italian-ISDT, -VIT e -ParTUT (righe `# text = ...`). Pubblica la nuova era (parole.json, pesi.q, `lingua` in lezione.json con le impronte) solo se l'incertezza sulla sua voce scende almeno del 3% rispetto a `esito.json`. Un'era nuova rimette a zero l'allenamento dei telefoni: non più di una al mese.
    - Frasi sue (`sue.libere` in lezione.json): falle generare alla rete (`parla.py`), poi leggile una per una come le leggerebbe Giulia. Tieni SOLO quelle che hanno un senso chiaro e si possono dire a una persona senza spiegazioni: italiano corretto, nessun accostamento strano o «poetico» (esempi scartati: «Il soffitto oggi mi convince», «La neve ha pubblicato un pezzo di pace»), nessun consiglio sbagliato, nessun fatto inventato su persone o luoghi. Non ritoccarle: o vanno bene come sono o si buttano. Nel dubbio, via. Al massimo 60, sostituendo le più vecchie.
11. Aggiungi una riga a `registro.md`, fai commit e push su `main`.

Il server accetta solo: chiavi `[a-z_]`, gesti dell'elenco, righe fino a 220 caratteri, rete fino a 900 KB con impronta giusta.
