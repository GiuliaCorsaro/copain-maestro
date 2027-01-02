# Lezioni nuove, scritte dall'insegnante: come parlano le persone vere.
# Si aggiungono a quelle di prima (piu.py), non le sostituiscono.
from piu import F

NUOVE = {
"cosa_fai": """che fai|cosa fai|che fai di bello|che combini|cosa combini|cosa stai facendo|che stai facendo|che fai oggi|cosa fai oggi|come passi la giornata
|che hai fatto oggi|cosa fai di solito|che fai tutto il giorno|sei occupato|ti disturbo|hai da fare|che fai quando non ci sono|cosa fai mentre non ci sono
|cosa fai di notte|che fai stasera|hai fatto qualcosa oggi|com e andata la tua giornata|la tua giornata com e andata|cosa stai combinando|che si fa
|che facciamo|cosa facciamo oggi|e tu che fai|tu cosa fai|come hai passato la giornata|cosa fai adesso|che fai ora|sei sveglio|dormivi|che fai li
|che fai tutto solo|cosa fai quando ti annoi|che cosa fai|che cosa stai facendo|che stai combinando di bello|che facevi|cosa facevi|a che punto sei
|sei libero|hai un attimo|cosa fai domani|che programmi hai|che fai nel weekend|che hai combinato|cosa hai combinato oggi|che fai in giornata
|stai lavorando|stai dormendo|stavi dormendo|ti ho svegliato|eri occupato|che fai di solito la sera|come passi il tempo|come ammazzi il tempo""",

"gusti": """ti piace la pizza|ti piace la musica|che musica ti piace|qual e il tuo colore preferito|qual e il tuo cibo preferito|cosa ti piace|cosa ti piace fare
|hai un film preferito|qual e il tuo film preferito|ti piacciono i gatti|ti piacciono i cani|preferisci il mare o la montagna|caffe o te|dolce o salato
|che canzone ascolti|hai un hobby|hai delle passioni|cosa odi|cosa non ti piace|ti piace disegnare|ti piace leggere|che libro ti piace|ti piace il rosa
|qual e la tua stagione preferita|ti piace l estate|ti piace la neve|ti piace il cioccolato|qual e il tuo animale preferito|hai un gioco preferito
|che serie guardi|ti piace ballare|ti piace cantare|qual e la tua canzone preferita|che genere di musica ascolti|ti piace il gelato|gatti o cani
|notte o giorno|preferisci la notte o il giorno|qual e il tuo numero preferito|ti piacciono i videogiochi|hai un cantante preferito|qual e il tuo piatto preferito
|ti piace la pioggia|ti piace il mare|ti piace la montagna|cosa ti fa impazzire|cosa ti da fastidio|ti piace il caffe|bevi il caffe|mangi la pizza
|hai un posto preferito|qual e il tuo posto preferito|ti piacciono i fiori|ti piace il nero|ami la musica|ti piacciono i dolci|sushi o pizza""",

"rientro": """sono tornata|sono tornato|sono a casa|eccomi|eccomi qua|sono qui|rieccomi|sono di nuovo qui|sono arrivata|sono arrivato a casa|finalmente sono a casa
|sono rientrata|sono rientrato|appena tornata|appena arrivata|appena arrivato|sono tornata dal lavoro|sono tornato da scuola|sono tornata dalla palestra
|ci sono|ci sono di nuovo|sono qua|torno adesso|sono rientrato ora|sono appena entrata|casa dolce casa|eccomi di ritorno|sono tornata prima|rieccoci
|sono uscita dal lavoro|tornata sana e salva|sono tornato a casa adesso|sono appena tornata a casa|sono arrivata adesso|sono tornata dalle vacanze
|sono tornata dal viaggio|sono appena rientrato|rientrata adesso|di nuovo a casa|eccomi tornata|eccomi tornato|eccoci qua|sono rientrata tardi""",

"racconta": """raccontami qualcosa|dimmi qualcosa|parlami|parlami di te|raccontami una storia|dimmi una cosa interessante|sorprendimi|dimmi una curiosita
|raccontami di te|dimmi qualcosa di bello|dimmi una cosa che non so|insegnami qualcosa|hai qualcosa da raccontarmi|dimmi qualcosa di strano
|raccontami un segreto|dimmi un segreto|che mi racconti|cosa mi racconti|che racconti|racconta|dai racconta|parla tu|parla un po tu|dimmi qualcosa tu
|intrattienimi|raccontami una favola|raccontami una cosa|dimmi una cosa curiosa|lo sapevi che|sai qualche curiosita|conosci qualche curiosita
|dimmi una cosa a caso|fammi compagnia con una storia|raccontami qualcosa di te|parlami di qualcosa|parliamo di qualcosa|di cosa parliamo
|fammi conversazione|dimmi una cosa bella|raccontami qualcosa di interessante|cosa sai di interessante|hai qualche storia""",

"pensieri": """a cosa pensi|cosa pensi|che ne pensi|tu che ne pensi|che ne dici|cosa ne pensi|secondo te|tu cosa dici|hai un opinione|cosa pensi di me
|che pensi di me|a cosa stai pensando|che ti passa per la testa|sei d accordo|cosa ti frulla in testa|pensi mai|sei pensieroso|perche sei serio
|hai dei pensieri|cosa sogni|sogni mai|cosa ti preoccupa|secondo te ho ragione|secondo te sbaglio|tu al mio posto|tu cosa pensi|pensi che sia giusto
|che idea ti sei fatto|come la vedi|tu come la vedi|secondo te come finira|che impressione ti faccio|cosa pensi della vita|pensi che mi voglia bene
|secondo te e normale|ti sembra giusto|ci hai pensato|hai pensato a me|pensavi a me|a chi pensi|perche mi guardi cosi|che hai da guardare""",

"litigio": """ho litigato con mia madre|ho litigato con il mio ragazzo|abbiamo litigato|ho discusso con un amica|mi sono arrabbiata con lui|ho litigato con mia sorella
|ho litigato col capo|ci siamo lasciati male|non ci parliamo piu|mi ha offesa|mi ha trattato male|mi ha risposto male|mi ha urlato contro
|abbiamo discusso pesante|e finita male la discussione|ho fatto una scenata|ho detto cose brutte|siamo arrabbiati uno con l altro|mi ha delusa|mi ha deluso
|la mia amica non mi parla|mi hanno lasciata fuori|mi hanno escluso|ho litigato con mio padre|ho litigato con mio fratello|ho litigato con la mia coinquilina
|litigata furiosa|che litigata|abbiamo fatto una litigata|ho discusso con un collega|il mio collega mi ha attaccata|mi ha mancato di rispetto
|mi ha presa in giro davanti a tutti|non mi rivolge la parola|mi ignora|ci siamo detti di tutto|abbiamo alzato la voce|ho sbattuto la porta
|mia madre non mi capisce|i miei genitori mi hanno sgridata|mi hanno sgridato|ho litigato con gli amici|ho rotto con la mia migliore amica""",

"critica": """non capisci niente|non hai capito|non e quello che ho detto|hai sbagliato|non c entra niente|risposta sbagliata|ma che dici|ma che c entra
|sei confuso|ti sei perso|parli a caso|non ha senso|non mi ascolti|sbagli sempre|no non intendevo quello|ho detto un altra cosa|non mi hai capito
|mi fraintendi|non e cosi|guarda che sbagli|sei ripetitivo|dici sempre le stesse cose|ripeti sempre|mi hai gia risposto cosi|basta ripetere
|ma cosa rispondi|che risposta e|non era una domanda su di te|non parlavo di questo|rileggi quello che ho scritto|non stai seguendo|hai frainteso
|non ci siamo|non ci capiamo|fai fatica a capire|capisci quello che dico|ma mi capisci|lo hai gia detto|me l hai gia detto|ancora la stessa frase
|rispondi bene|non e una risposta|non rispondi mai a quello che chiedo|cambia disco|sempre la stessa risposta""",

"ora": """che ore sono|che ora e|mi dici l ora|sai che ore sono|che giorno e oggi|che giorno e|oggi che giorno e|che data e|quanti ne abbiamo oggi
|in che mese siamo|che anno e|e tardi|che ore si sono fatte|sai l ora|hai l ora|dimmi l ora|ora esatta|che giorno della settimana e|oggi e lunedi
|e gia sera|quanto e tardi|che ore fai|che data e oggi|e sabato oggi|siamo a che giorno|dimmi che giorno e|che mese e|in che anno siamo""",

"ok": """ok|okay|va bene|d accordo|capito|perfetto|ah ok|certo|chiaro|giusto|ok dai|va bene cosi|ricevuto|ah|ah ecco|ecco|mh|mmh|uhm|vabbe|vabbene
|ci sta|ok ok|beh|ah si|davvero|ah capisco|interessante|figo|forte|wow|oh|okk|ok va bene|allora ok|si ok|ah ho capito|ho capito|capisco|intendo|sono d accordo|d accordo allora|ok d accordo|va benissimo|va bene dai
|ah gia|gia|vero|e vero|infatti|appunto|esatto cosi|ok ci sta|ah bene|aha|uh|oddio|caspita|accidenti|pazzesco|incredibile|sul serio""",

"risata": """ahah|ahahah|haha|hahaha|lol|ahahahah|ahaha che ridere|mi fai ridere|sei troppo forte|muoio|sto morendo dal ridere|che scemo|ahah scemo|xd
|ahahaha|hahahaha|ahahahahah|ah ah ah|ahah bravo|ahah sei forte|ahah dai|rido|sto ridendo|mi hai fatto ridere|che ridere|ahahah che scemo
|ahah no|ahaha ti adoro|sto piangendo dal ridere|ahah stupido|lmao|ahaha vero|ahah anche tu|ahahah muoio|hihi|eheh|ehehe""",

"boh": """boh|non so|non lo so|chissa|mah|non saprei|boh non so|e che ne so|forse|puo darsi|vedremo|dipende|non ne ho idea|nessuna idea|bho|booh
|mah chissa|non mi viene niente|non so cosa dire|non so che dirti|boh vediamo|non lo so neanche io|chi lo sa|non so proprio|forse si forse no
|ci devo pensare|non ho deciso|sono indecisa|non mi decido|non so rispondere|non saprei dirti|mah vedremo|magari|non sono sicura|non ne sono sicuro""",
}

ANCORA = {
"saluto": "ciao bella|ehi|ehila|hey|salve a te|buongiorno a te|buon pomeriggio|buonasera|ciaoo|ciao ciao copain|ciao amico|ehi tu|bella copain|ola|hola",
"come_stai": "come ti senti|come te la cavi|come la passi|tutto bene|tutto ok|come va|come butta|stai bene|come te la passi|come stai oggi|tutto a posto|come ti va|tu come stai|e tu come stai|come ti trovi|stai meglio|come sei messo",
"chi_sei": "quanti anni hai|qual e la tua eta|sei giovane|sei piccolo|quanti anni ha copain|quando sei nato|sei un robot|sei vero|sei un intelligenza artificiale|sei maschio o femmina|dove vivi|da dove arrivi|hai un nome|come ti chiami|cosa sei|sei un gatto|sei un diavoletto|sei un personaggio|esisti davvero|sei una persona",
"notte": "vado a dormire|vado a letto|notte|buona notte|vado a nanna|a letto|sogni d oro|dormi bene|ci vediamo domani vado a dormire|notte notte|io dormo|crollo dal sonno vado",
"congedo": "devo andare|a dopo|ci sentiamo dopo|vado|ci vediamo|a piu tardi|a presto|adesso devo scappare|scappo|vado via|ci sentiamo|alla prossima|ti lascio|torno dopo|ciao ci vediamo dopo",
"fame": "vado a mangiare|che si mangia|vado a pranzo|vado a cena|sto cucinando|ho appena mangiato|cosa cucino|che preparo per cena|ho una fame da lupi|sto morendo di fame|ho voglia di pizza",
"affetto": "mi manchi|mi manchi tanto|mi sei mancato|sei il mio personaggio preferito|sei il mio amico preferito|ti adoro|sei il mio preferito|ti voglio tanto bene|ti voglio un mondo di bene|sei speciale per me|sei il mio amico|ti abbraccio|un abbraccio|sei dolce",
"malessere": "non mi sento bene|sto male|ho mal di pancia|ho il raffreddore|ho la tosse|mi gira la testa|ho la nausea|mi fa male la schiena|sono malata|ho l influenza",
"ricordi": "cosa hai imparato|ti ricordi di me|cosa sai di me|cosa ricordi|quanto mi conosci|da quanto ci conosciamo|cosa ti ho insegnato|ti ricordi cosa ti ho detto",
"ridere": "raccontami una barzelletta|fammi ridere|dimmi una battuta|fai una battuta|sai qualche barzelletta|dimmi una cosa divertente|tirami su con una battuta",
"consiglio": "mi dai un consiglio|cosa faresti tu|aiutami a decidere|cosa devo fare|non so cosa scegliere|mi aiuti|consigliami|dammi un consiglio|che mi consigli",
"capacita": "cosa sai fare|cosa puoi fare|come mi puoi aiutare|a cosa servi|cosa sai fare di bello|che poteri hai|puoi aiutarmi|cosa riesci a fare|in cosa sei bravo",
"si": "si|certo|esatto|sicuro|certo che si|si si|assolutamente si|ovvio|ovviamente|proprio cosi|yes|si dai|si grazie",
"no": "no|assolutamente no|per niente|no grazie|nemmeno|neanche per sogno|no no|mai|direi di no|proprio no|nope|no dai",
"felicita": "sono felice|che bella giornata|mi sento benissimo|sto alla grande|sono contentissima|oggi sto da dio|che bello|sono di ottimo umore|giornata perfetta",
"tristezza": "mi sento giu|ho voglia di sparire|ho solo voglia di piangere|mi viene voglia di piangere|voglio piangere|piango|sto piangendo|mi scendono le lacrime|ho voglia di piangere|giornata storta|sono triste oggi|mi sento a pezzi dentro|mi sento male dentro|e tutto grigio",
"solitudine": "mi sento sola|non ho nessuno con cui parlare|stasera sono da sola|sono sola a casa|mi sento solo|nessuno mi scrive|nessuno mi cerca",
"stanchezza": "ho voglia di dormire|ho solo voglia di dormire|non mi reggo piu|crollo|sono morta di sonno",
"insulto": "fai schifo|fai proprio schifo|sei uno schifo|sei pessimo|non servi a niente",
"lavoro": "ho una riunione|troppo lavoro|il mio capo|sono in ufficio|ho una consegna|devo lavorare|ho un colloquio|sto lavorando tanto|scadenza domani",
}

for k, v in NUOVE.items():
    F[k] = '|'.join(x.strip() for x in v.replace('\n', '').split('|') if x.strip())
for k, v in ANCORA.items():
    F[k] = F[k] + '|' + v

# Le risate sono di chi ride, non una richiesta di battute.
import re as _re
F["ridere"] = '|'.join(x for x in F["ridere"].split('|') if not _re.search(r'(ah|ha){2}|lol|xd', x))
F["felicita"] += "|bene|benissimo|bene grazie|sto bene|sto benissimo|molto bene|bene bene|tutto bene grazie|benone|sto bene grazie"

# Seconda lezione (1 gennaio 2027, pomeriggio)
NUOVE2 = {
"sonno": """non riesco a dormire|non ho sonno|ho l insonnia|non prendo sonno|mi sono svegliata alle tre|mi sveglio sempre di notte|ho dormito poco|stanotte non ho chiuso occhio
|mi giro nel letto|non mi addormento|sono sveglia da ore|sono ancora sveglia|e tardissimo e sono sveglia|la notte penso troppo|ho paura di non dormire|conto le pecore
|ho dormito tantissimo|ho dormito benissimo|ho fatto un pisolino|mi sono appena svegliata|mi sono svegliata adesso|ho dormito fino a tardi|che dormita|sonnellino""",
"sogno": """ho fatto un sogno|ho fatto un brutto sogno|ho fatto un incubo|ho sognato te|ti ho sognato|ho sognato una cosa strana|stanotte ho sognato|ho sognato di volare
|sogno sempre la stessa cosa|che sogno strano|ho sognato mia nonna|ho fatto un sogno bellissimo|mi sono svegliata da un incubo|che incubo|sogni ricorrenti|ho sognato di cadere""",
"uscita": """stasera esco|esco con le amiche|vado al cinema|vado a una festa|vado a ballare|esco a cena|vado a fare aperitivo|vado a prendere un caffe|esco a fare un giro
|vado in centro|esco con luca|stasera si esce|vado a un concerto|ci vediamo con gli amici|vado a trovare mia madre|vado a fare shopping|esco a fare due passi
|vado al mare|vado in montagna|sabato esco|stasera ho una cena|vado a una mostra|vado al museo|vado a teatro|sono uscita""",
"viaggio": """parto domani|vado in vacanza|parto per il weekend|prendo il treno|prendo l aereo|sono in aeroporto|faccio le valigie|sto partendo|vado a parigi|vado a roma
|ho prenotato un viaggio|vado all estero|viaggio di lavoro|torno tra una settimana|sono in viaggio|sono in treno|vacanze finalmente|parto per le vacanze|ho perso il treno|il volo e in ritardo""",
"allenamento": """sono andata in palestra|ho fatto sport|sono andata a correre|ho corso dieci chilometri|ho fatto yoga|ho fatto pilates|ho nuotato|vado in palestra|devo allenarmi
|allenamento fatto|ho fatto addominali|sono distrutta dalla palestra|ho male ai muscoli|ho fatto una camminata lunga|ho fatto trekking|oggi niente palestra|ho saltato l allenamento|ho iniziato a correre""",
"faccende": """devo pulire casa|sto facendo le pulizie|devo fare la lavatrice|devo stirare|devo fare la spesa|sto lavando i piatti|casa e un disastro|devo mettere in ordine
|ho fatto la spesa|sto cucinando per domani|devo buttare la spazzatura|pulizie di primavera|sto riordinando l armadio|devo passare l aspirapolvere|la casa e in disordine|ho stirato tutto""",
"animale_mio": """il mio gatto|il mio cane|la mia gatta|la mia cagnolina|ho un gatto|ho un cane|il mio cane mi ha svegliato|il gatto mi dorme addosso|devo portare fuori il cane
|il mio gatto e malato|ho preso un gattino|ho adottato un cane|il mio criceto|il mio coniglio|il gatto ha rotto un vaso|il cane abbaia tutto il giorno|vuoi conoscere il mio gatto""",
"studio": """devo studiare|ho un esame|sto studiando|domani ho l esame|devo preparare la tesi|ho lezione|vado all universita|ho la verifica|devo fare i compiti|devo ripassare
|non ho voglia di studiare|sono stata bocciata|la tesi non finisce mai|ho un corso online|sto imparando l inglese|sto imparando a disegnare|devo leggere un libro per l esame""",
"fretta": """sono in ritardo|devo correre|non ho tempo|sono di fretta|scusa vado di corsa|ho mille cose da fare|sono in ritardissimo|corro|ho poco tempo|devo scappare di corsa
|non ce la faccio con i tempi|la giornata non basta|sono sommersa di cose|troppe cose da fare|ho l agenda piena""",
"regalo": """mi hanno regalato|ho ricevuto un regalo|che regalo faccio|cosa regalo a luca|cosa posso regalare|devo fare un regalo|idee regalo|mi hanno fatto una sorpresa|ho comprato un regalo
|ti ho fatto un regalo|ho un regalo per te|cosa vuoi per regalo|regalo di natale|regalo di compleanno|mi hanno regalato dei fiori""",
"schermo": """sto guardando una serie|sto guardando un film|guardo netflix|ho visto un film bellissimo|che serie mi consigli|che film mi consigli|stasera film|maratona di serie
|ho finito la serie|sto ascoltando musica|sto ascoltando una canzone|ascolto un podcast|sto giocando|sto giocando ai videogiochi|sto leggendo un libro|ho finito il libro|sto leggendo""",
"rapporto": """sei arrabbiato con me|ce l hai con me|mi perdoni|mi odi|sei offeso|sei geloso|mi vuoi ancora bene|sei triste per colpa mia|ti ho fatto arrabbiare|scusa se ti ho trascurato
|non ti ho scritto per giorni|ti sono mancata|mi hai aspettato|ti annoi con me|ti sto antipatica|siamo amici|sei mio amico|resteremo amici|mi tieni il muso|sei ancora arrabbiato""",
}
ANCORA2 = {
"cosa_fai": "sei impegnatissimo|sei impegnato oggi|stai facendo qualcosa|sei indaffarato|hai tanto da fare|hai tempo per me",
"pensieri": "cosa ti gira per la testa|che cosa hai in testa|a cosa rimugini|che pensieri fai|a cosa stai rimuginando",
"litigio": "il mio capo mi ha sgridata|il capo mi ha umiliata|mi ha trattata malissimo|mi ha risposto malissimo|la collega mi ha trattata male",
"ora": "sai dirmi l ora|che ora abbiamo|dimmi che ore sono|l ora per favore",
"risata": "lolol|ahahahahah|ahahaha muoio|rotfl|ahah che scemenza|sto ridendo tantissimo",
"viaggio": "parto per napoli|parto per londra|vado a milano per lavoro|preparo la valigia|la valigia e pronta|ho fatto la valigia|sono sull aereo|sto andando in stazione|biglietto del treno|si parte",
"faccende": "faccio il bucato|stendo i panni|lavo i panni|devo lavare i vestiti|lavatrice in corso|faccio i mestieri|devo sistemare casa",
"schermo": "ascolto musica|musica in cuffia|con le cuffie|sto leggendo un giallo|leggo un romanzo|un romanzo bellissimo|sto guardando youtube|sto guardando un anime",
"uscita": "stasera cinema|vado al cinema stasera|andiamo al cinema|esco con gli amici stasera|vado a cena fuori|stasera pizza fuori|usciamo",
"boh": "non ne ho la minima idea|zero idee|non so proprio cosa dirti|non ne ho idea proprio|boh non ne ho idea",
"stanchezza": "non mi reggo|non sto in piedi|crollo dal sonno|mi si chiudono gli occhi dalla stanchezza",
"malessere": "non mi sento tanto bene|mi sento poco bene|sto poco bene|non sto bene oggi",
}
for k, v in NUOVE2.items():
    F[k] = '|'.join(x.strip() for x in v.replace('\n', '').split('|') if x.strip())
for k, v in ANCORA2.items():
    F[k] = F[k] + '|' + v

# le frasi neutre che ora hanno un argomento non stanno piu' in "altro"
_via = _re.compile(r'film|serie|ascolto|ascoltando|leggo|leggendo|ho letto un libro|treno|viaggiando|parto|stazione|milano|palestra|cinema|esco|spesa|lavando i piatti|sistemando casa|lavatrice|gatto dorme|studiando|sono al supermercato')
F["altro"] = '|'.join(x for x in F["altro"].split('|') if not _via.search(x))

# Lezione 3 (1 gennaio 2027, sera)
NUOVE3 = {
"novita_mie": """indovina cosa e successo|indovina un po|sai cosa mi e successo|ti devo raccontare una cosa|devo dirti una cosa|ho una novita|ho una notizia|non sai cosa e successo
|e successa una cosa incredibile|ti racconto una cosa|senti questa|senti cosa mi e capitato|mi e capitata una cosa strana|oggi e successo di tutto|ho una cosa da dirti
|non puoi capire cosa e successo|pazzesco quello che e successo|ti devo aggiornare|grandi notizie|ho una bella notizia|ho una brutta notizia|tieniti forte|indovina chi ho visto
|sai chi ho incontrato|ti racconto la mia giornata|oggi e stata una giornata assurda|roba da matti oggi|sono successe un sacco di cose|ho un pettegolezzo|ti devo dire un segreto""",
"aspetto": """mi sono tagliata i capelli|ho cambiato taglio|mi sono tinta i capelli|come sto con questo vestito|ho un vestito nuovo|mi sono truccata|ho messo il rossetto|sono carina oggi
|mi trovi bella|come mi sta|mi sta bene questo colore|non so cosa mettermi|non ho niente da mettere|mi sento brutta|mi vedo male oggi|mi sono fatta le unghie|ho fatto la piega
|mi sono vestita elegante|stasera mi vesto bene|ho comprato delle scarpe nuove|nuovo look|mi piace il mio taglio nuovo|i capelli oggi sono un disastro|ho i capelli orribili|mi sono fatta bella
|sono spettinata|ho le occhiaie|mi vedo stanca|ho messo gli occhiali nuovi|mi sono fatta un tatuaggio|mi sono fatta un piercing""",
"sfogo": """devo sfogarmi|ho bisogno di sfogarmi|posso sfogarmi|fammi sfogare|ho bisogno di lamentarmi|posso lamentarmi un attimo|ascoltami|ascoltami un attimo|ho bisogno che mi ascolti
|non dire niente ascoltami|devo buttare fuori|ho bisogno di parlare|ho bisogno di parlarne|devo parlarne con qualcuno|posso raccontarti una cosa brutta|devo tirare fuori tutto
|lasciami parlare|fammi parlare|non voglio consigli voglio solo parlare|non serve che rispondi|devo dirlo a qualcuno|sono piena fino al collo|non ne posso piu di tutto|ho bisogno di un orecchio""",
}
ANCORA3 = {
"fame": "stasera ordino una pizza|ordino cinese|ordino sushi|prendo da asporto|stasera si ordina|ho ordinato da mangiare|arriva il fattorino|cena da asporto",
"uscita": "vado a ballare sabato|stasera discoteca|vado a una serata|stasera si balla|venerdi esco",
"cosa_fai": "che combini stasera|che fai di bello domani|che combini oggi|che si combina stasera",
"studio": "ho un esame domani mattina|domani ho l esame di storia|ho un esame importante|sto preparando un esame|ho l esame tra due giorni",
"consiglio": "aiutami tu a scegliere|decidi tu per me|tu cosa sceglieresti|aiutami a capire cosa fare|non so decidere aiutami",
"pensieri": "e tu che ne pensi|tu cosa ne pensi|e tu che dici|tu che ne dici",
"regalo": "ho un pensierino per te|ti ho preso un pensiero|ho un piccolo regalo|un pensierino per la mia amica",
}
for k, v in NUOVE3.items():
    F[k] = '|'.join(x.strip() for x in v.replace('\n', '').split('|') if x.strip())
for k, v in ANCORA3.items():
    F[k] = F[k] + '|' + v

# Lezione 4: parlare di qualcuno non vuol dire che sia successo qualcosa di brutto
ANCORA4 = {
"altro": "mia sorella mi ha scritto|mia madre mi ha telefonato|mi ha scritto mia cugina|ho parlato con mia nonna|mio padre mi ha mandato un messaggio|la mia amica mi ha chiamato|ho sentito la mia migliore amica|mio fratello e passato da casa|il mio ragazzo e in ufficio|la mia coinquilina sta cucinando|mia zia mi ha mandato gli auguri|il mio collega e in ferie|ho visto mia cugina|mio nonno mi ha raccontato una storia|mia madre e al mare",
"litigio": "ho discusso con mia sorella|io e mia madre abbiamo litigato|mio fratello mi ha insultata|la mia amica mi ha trattata malissimo",
}
for k, v in ANCORA4.items():
    F[k] = F[k] + '|' + v

# Lezione 5: soldi, cose che si rompono, buoni propositi; piu esempi dove sbagliava
NUOVE5 = {
"soldi": """sono al verde|non ho un soldo|non ho piu soldi|ho finito i soldi|sono senza soldi|ho speso troppo|ho speso un sacco di soldi|devo risparmiare
|sto cercando di risparmiare|e arrivata la bolletta|la bolletta della luce e carissima|devo pagare l affitto|devo pagare le bollette|lo stipendio non e ancora arrivato
|aspetto lo stipendio|e arrivato lo stipendio|la fine del mese e lunga|a fine mese non ci arrivo|tutto costa troppo|i prezzi sono altissimi|la spesa costa un occhio della testa
|ho fatto shopping e ora sono povera|il conto in banca piange|devo fare i conti|mi servono soldi|ho preso una multa|mi hanno fatto una multa|devo pagare le tasse
|ho trovato cinque euro per terra|sono in rosso|ho le tasche vuote|mi tocca fare economia|questo mese niente spese|ho comprato una cosa inutile|non posso permettermelo
|costa troppo|mi e rimasto qualche spicciolo|ho il portafoglio vuoto|la bolletta del gas e arrivata|ho sforato il budget""",
"guasto": """si e rotto il telefono|il telefono non si accende|il telefono e morto|ho il telefono scarico|mi si e scaricato il telefono|internet non va|non c e connessione
|il wifi non va|la connessione e lentissima|il computer si e bloccato|il pc non parte|il computer si e spento da solo|non si e salvato niente|la lavatrice si e rotta
|si e rotta la lavastoviglie|il frigo non raffredda|si e bruciata la lampadina|e saltata la luce|e andata via la corrente|la macchina non parte|ho bucato una gomma
|mi si e rotta la bici|lo schermo del telefono si e crepato|mi e caduto il telefono e si e rotto|l app non funziona|la stampante non stampa|si e rotto il riscaldamento
|non c e acqua calda|il rubinetto perde|il telefono si blocca di continuo|mi si e rotto l ombrello|si sono rotte le cuffie|la tv non si accende|il router non funziona
|il portatile non si carica|non funziona niente oggi|si e rotta la caldaia""",
"propositi": """buoni propositi|i miei buoni propositi|propositi per l anno nuovo|quest anno voglio cambiare|da domani cambio vita|quest anno mi impegno
|quest anno voglio leggere di piu|voglio imparare una lingua nuova|quest anno imparo a suonare la chitarra|voglio smettere di fumare|ho deciso di cambiare abitudini
|voglio essere piu ordinata|voglio alzarmi prima la mattina|da oggi niente telefono a letto|voglio stare meno sui social|voglio viaggiare di piu quest anno
|ho fatto una lista di obiettivi|obiettivi per quest anno|anno nuovo vita nuova|voglio iniziare a disegnare ogni giorno|mi sono ripromessa di cambiare
|prometto che da domani cambio|devo mantenere i propositi|ho gia rotto i propositi|i propositi durano una settimana|da lunedi inizio sul serio|voglio camminare di piu
|quest anno voglio essere piu gentile con me stessa|hai dei buoni propositi|tu che propositi hai|voglio finalmente finire quel progetto|nuovo anno nuove abitudini
|ho scritto i miei obiettivi|la lista delle cose da cambiare quest anno""",
}
ANCORA5 = {
"litigio": "abbiamo litigato di brutto|abbiamo discusso tantissimo|ci siamo detti di tutto|ho discusso di brutto con il mio coinquilino|discussione pesante con mio padre|abbiamo discusso di nuovo|abbiamo avuto una brutta discussione",
"stanchezza": "ho dormito due ore|ho dormito quattro ore e sono distrutta|stanotte ho dormito pochissimo e sono a pezzi|ho dormito cinque ore e non mi reggo|dormito tre ore in tutto e ora sono uno straccio",
"sonno": "non riesco a prendere sonno|non riesco ad addormentarmi|non riesco proprio a chiudere occhio|stanotte non riesco a dormire|non riesco piu a dormire la notte|mi giro nel letto e non dormo|mi sono appisolata",
"successo": "ho passato l esame di inglese|ho passato l orale|esame passato|ho passato il colloquio|ho superato la prova|mi hanno promossa|ho passato il test|passato anche questo esame",
"lavoro": "il mio capo oggi|il mio capo e insopportabile|il mio capo mi ha chiamata|la mia capa|il mio responsabile|il mio capo mi fa impazzire|il mio capo vuole tutto per ieri",
"chi_sei": "sei tipo un robot|ma sei un robot vero|sei una macchina|sei un bot|sei un chatbot|sei finto|sei vero|sei un robot o cosa",
"si": "si esatto|esatto proprio|esattissimo|proprio cosi|esatto si|si si esatto",
"novita_mie": "non ci crederai|non ci puoi credere|non crederai a quello che e successo|non ci crederai ma|non indovinerai mai|roba da non credere|non ci crederesti mai|indovina un po",
"faccende": "devo stendere i panni|ho una pila di roba da stirare|devo stirare tutto|oggi stiro",
"viaggio": "sono al gate|il mio volo e in ritardo|sono appena atterrata|sto per imbarcarmi",
}
for k, v in NUOVE5.items():
    F[k] = '|'.join(x.strip() for x in v.replace('\n', '').split('|') if x.strip())
for k, v in ANCORA5.items():
    F[k] = F[k] + '|' + v
