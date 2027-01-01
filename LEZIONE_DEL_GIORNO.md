# Come si fa la lezione del giorno

Regole che non cambiano:
- Niente dati personali di nessuno: niente nomi veri, niente conversazioni, niente fatti privati di Giulia o di chi usa Copain.
- Le battute hanno il suo carattere: scorbutico, breve, tenero sotto sotto. Mai consigli medici con dosi, mai istruzioni pericolose. Per chi sta male davvero c'è già una parte a parte nell'app: non toccarla.
- Le frasi dell'esame (`cervello/prove/esame.py`) non vanno MAI copiate negli esempi di addestramento.
- Le curiosità devono essere vere. Nel dubbio, non metterle.
- Si pubblica solo se il voto all'esame è uguale o migliore dell'ultima riga di `registro.md`.

Passi:
1. Scrivi 20-30 frasi nuove, come le direbbe una persona vera al suo compagno, su argomenti che ci sono già o che mancano. Mettine un terzo nell'esame (`ESAME.update(...)`) PRIMA di guardare come le capisce.
2. Prova il cervello attuale: `cd cervello && ESAME=1 OUT=/tmp/e.json python3 addestra.py && python3 prove/valuta.py /tmp/e.json -v`. Guarda dove sbaglia.
3. In `insegna.py` aggiungi un blocco nuovo (`NUOVE3`, `ANCORA3`, ...) con esempi vicini agli errori (mai le frasi dell'esame). Al massimo 3 argomenti nuovi al giorno, ognuno con almeno 25 esempi.
4. In `battute.py` aggiungi le battute degli argomenti nuovi (lato "" con almeno 4 frasi, più tenero, pungente, calmo, scatenato). Se serve, battute in più per argomenti vecchi.
5. Rifai l'esame (come al punto 2). Se il voto è più basso dell'ultima riga del registro, aggiusta o fermati senza pubblicare.
6. Addestra il cervello finale: `python3 addestra.py` (scrive `rete.json`), copialo nella radice dell'archivio.
7. Aggiorna `lezione.json`: aggiungi i concetti nuovi (chiave, gesto, battute) senza togliere quelli che ci sono; `lezione` +1; `data`; `cervello.v` +1 e `cervello.impronta` = SHA-256 del nuovo `rete.json`.
8. Aggiungi una riga a `registro.md`, fai commit e push su `main`.

Il server accetta solo: chiavi `[a-z_]`, gesti dell'elenco, righe fino a 220 caratteri, rete fino a 900 KB con impronta giusta.
