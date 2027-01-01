# Come si fa la lezione del giorno

Regole che non cambiano:
- Niente dati personali di nessuno: niente nomi veri, niente conversazioni, niente fatti privati di Giulia o di chi usa Copain.
- Le battute hanno il suo carattere: scorbutico, breve, tenero sotto sotto. Mai consigli medici con dosi, mai istruzioni pericolose. Per chi sta male davvero c'è già una parte a parte nell'app: non toccarla.
- Le frasi dell'esame (`cervello/prove/esame.py`) non vanno MAI copiate negli esempi di addestramento.
- Le curiosità devono essere vere. Nel dubbio, non metterle.
- Si pubblica solo se il voto all'esame è uguale o migliore dell'ultima riga di `registro.md`.

Passi:
0. Frasi vere: leggi con WebFetch https://giuliacorsaro.com/compagni/api.php?a=frasi_vere (frasi anonime che almeno tre telefoni non hanno capito). Usale come spunto per esempi e argomenti nuovi, riscritte a parole tue. Mai nell'esame, mai nomi.
1. Scrivi 20-30 frasi nuove, come le direbbe una persona vera al suo compagno, su argomenti che ci sono già o che mancano. Mettine un terzo nell'esame (`ESAME.update(...)`) PRIMA di guardare come le capisce.
2. Prova il cervello attuale: `cd cervello && ESAME=1 OUT=/tmp/e.json python3 addestra.py && python3 prove/valuta.py /tmp/e.json -v`. Guarda dove sbaglia.
3. In `insegna.py` aggiungi un blocco nuovo (`NUOVE3`, `ANCORA3`, ...) con esempi vicini agli errori (mai le frasi dell'esame). Al massimo 3 argomenti nuovi al giorno, ognuno con almeno 25 esempi.
4. In `battute.py` aggiungi le battute degli argomenti nuovi (lato "" con almeno 4 frasi, più tenero, pungente, calmo, scatenato). Se serve, battute in più per argomenti vecchi.
5. Rifai l'esame (come al punto 2). Se il voto è più basso dell'ultima riga del registro, aggiusta o fermati senza pubblicare.
6. Addestra il cervello finale: `python3 addestra.py` (scrive `rete.json`), copialo nella radice dell'archivio.
7. Aggiorna `lezione.json`: aggiungi i concetti nuovi (chiave, gesto, battute) senza togliere quelli che ci sono; `lezione` +1; `data`; `cervello.v` +1 e `cervello.impronta` = SHA-256 del nuovo `rete.json`.
8. Cervello grande (gira sul server): `DROP=.3 EP=4 ESAME=1 python3 grande.py` per il voto, poi `DROP=.3 EP=4 python3 grande.py` per `grande.bin`; copialo nella radice e aggiorna `lezione.json` → `grande` {v +1, impronta SHA-256, byte}. Piccolo e grande si pubblicano ognuno solo se il suo voto è almeno quello dell'ultima volta che è stato pubblicato (vedi registro).
9. Dialoghi guidati (domande di ritorno): in `cervello/dialoghi.py` puoi aggiungere o migliorare dialoghi (una sola domanda per argomento, detta in modi diversi; rami con radici di parole [a-z0-9 |] e risposte col suo carattere). Poi copia il dizionario `D` in `lezione.json` → `dialoghi`.
10. Aggiungi una riga a `registro.md`, fai commit e push su `main`.

Il server accetta solo: chiavi `[a-z_]`, gesti dell'elenco, righe fino a 220 caratteri, rete fino a 900 KB con impronta giusta.
