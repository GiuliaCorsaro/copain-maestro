# Frasi mai usate per addestrarlo: servono solo a misurare quanto capisce. Non copiarle negli esempi.
ESAME = {
 "saluto": ["ciao bello", "ehi ciao", "salve", "buongiorno copain", "ciaooo"],
 "come_stai": ["come ti senti oggi", "tutto ok da te", "come te la passi", "stai bene", "come butta"],
 "cosa_fai": ["che fai", "cosa fai", "che stai combinando", "cosa hai fatto oggi", "sei impegnato adesso", "che fai di bello stasera"],
 "gusti": ["ti piace la pizza", "qual e il tuo colore preferito", "che musica ascolti", "preferisci il mare o la montagna", "ti piacciono i gatti"],
 "rientro": ["sono tornata a casa", "eccomi qua", "rieccomi", "appena rientrata dal lavoro", "finalmente a casa"],
 "racconta": ["raccontami qualcosa", "dimmi una curiosita", "parlami un po", "sorprendimi", "che mi racconti di bello"],
 "pensieri": ["a cosa stai pensando", "tu che ne pensi", "secondo te ho fatto bene", "cosa pensi di me", "che ti passa per la testa"],
 "litigio": ["ho litigato con mia madre", "abbiamo discusso di brutto", "il mio capo mi ha trattata male", "la mia amica non mi parla piu", "ci siamo urlati contro"],
 "critica": ["non hai capito niente", "ma che c entra", "rispondi a caso", "ripeti sempre le stesse cose", "non intendevo quello"],
 "ora": ["che ore sono", "che giorno e oggi", "mi dici l ora", "in che mese siamo", "che ore si sono fatte"],
 "ok": ["ok", "va bene", "capito", "ah ecco", "d accordo"],
 "risata": ["ahahah", "haha che scemo", "mi fai morire dal ridere", "lol", "ahah troppo forte"],
 "boh": ["boh", "non lo so", "mah chissa", "non saprei proprio", "non ne ho idea"],
 "stanchezza": ["sono stanchissima oggi", "ho dormito tre ore", "non mi reggo in piedi"],
 "tristezza": ["oggi mi sento giu", "ho voglia di piangere", "e una giornata storta"],
 "solitudine": ["mi sento sola", "non ho nessuno con cui parlare", "stasera sono da sola"],
 "rabbia": ["sono furiosa", "che nervi", "mi hanno fatto arrabbiare"],
 "ansia": ["ho l ansia per domani", "sono agitata", "ho paura che vada male"],
 "felicita": ["sono felice", "che bella giornata", "mi sento benissimo"],
 "successo": ["ho passato l esame", "mi hanno presa", "ce l ho fatta"],
 "affetto": ["ti voglio bene", "mi manchi", "sei il mio preferito"],
 "complimento": ["sei bellissimo", "sei carino", "sei proprio bravo"],
 "grazie": ["grazie mille", "ti ringrazio", "grazie davvero"],
 "scusa": ["scusami", "mi dispiace", "perdonami"],
 "noia": ["mi annoio", "che noia", "non so che fare"],
 "lavoro": ["ho una riunione", "troppo lavoro oggi", "il mio capo"],
 "fame": ["ho fame", "che si mangia stasera", "vado a pranzo"],
 "notte": ["buonanotte", "vado a dormire", "vado a letto"],
 "congedo": ["devo andare", "a dopo", "ci sentiamo piu tardi"],
 "insulto": ["sei stupido", "sei inutile", "fai schifo"],
 "chi_sei": ["chi sei", "quanti anni hai", "sei un robot", "da dove vieni"],
 "ricordi": ["cosa ricordi di me", "cosa hai imparato", "ti ricordi di me"],
 "capacita": ["cosa sai fare", "cosa puoi fare per me", "come mi puoi aiutare"],
 "malessere": ["ho mal di testa", "ho la febbre", "non mi sento bene"],
 "meteo": ["che tempo fa domani", "piove oggi", "fa freddo fuori"],
 "ridere": ["raccontami una barzelletta", "fammi ridere", "dimmi una battuta"],
 "consiglio": ["mi dai un consiglio", "cosa faresti tu", "aiutami a decidere"],
 "si": ["si", "certo che si", "esatto"],
 "no": ["no", "assolutamente no", "per niente"],
}
ESAME.update({
 "sonno": ["non riesco proprio a dormire", "sono le quattro e sono sveglia", "ho dormito malissimo stanotte"],
 "sogno": ["ho fatto un sogno stranissimo", "stanotte un incubo terribile", "ho sognato il mare"],
 "uscita": ["stasera vado al cinema con luca", "esco a cena con le ragazze", "vado a un aperitivo"],
 "viaggio": ["domani parto per milano", "sto facendo la valigia", "sono sul treno"],
 "allenamento": ["oggi palestra fatta", "sono andata a correre al parco", "ho fatto un ora di yoga"],
 "faccende": ["devo pulire tutta la casa", "sto facendo il bucato", "devo andare a fare la spesa"],
 "animale_mio": ["il mio gatto mi ha graffiato", "devo portare il cane dal veterinario", "la mia gatta dorme sempre"],
 "studio": ["domani ho un esame difficile", "devo studiare tutto il pomeriggio", "sto scrivendo la tesi"],
 "fretta": ["sono in super ritardo", "scusa sono di corsa", "ho un sacco di cose da fare oggi"],
 "regalo": ["che regalo posso fare a mia madre", "mi hanno regalato un libro", "ho un pensiero per te"],
 "schermo": ["sto guardando una serie bellissima", "ascolto musica in cuffia", "sto leggendo un romanzo"],
 "rapporto": ["sei arrabbiato con me adesso", "mi hai perdonato", "siamo ancora amici"],
})
ESAME.update({  # lezione 3: scritte prima di guardare il cervello
 "novita_mie": ["indovina cosa mi e successo stamattina", "devo raccontarti una cosa assurda", "non ci crederai mai"],
 "aspetto": ["mi sono fatta la frangia", "secondo te mi sta bene il rossetto rosso", "oggi mi vedo bruttissima"],
 "sfogo": ["ho bisogno di sfogarmi un attimo", "lasciami lamentare cinque minuti", "ascoltami e basta"],
})
ESAME["cosa_fai"] += ["che combini di bello stasera"]
ESAME["fame"] += ["stasera ordino giapponese"]
ESAME["uscita"] += ["sabato vado a ballare"]
ESAME.update({"altro": ["mia madre mi ha chiamata", "ho sentito mio fratello al telefono", "la mia amica mi ha mandato una foto"]})  # lezione 4
ESAME.update({  # lezione 5: scritte prima di guardare il cervello
 "soldi": ["sono rimasta senza un euro", "mi e arrivata una bolletta altissima"],
 "guasto": ["mi si e rotto il telefono", "il wifi non funziona da stamattina"],
 "propositi": ["da lunedi cambio vita", "ho scritto la lista dei buoni propositi"],
})
ESAME["faccende"] += ["devo stirare una montagna di panni"]
ESAME["sonno"] += ["mi sono addormentata sul divano"]
ESAME["viaggio"] += ["sono in aeroporto"]
