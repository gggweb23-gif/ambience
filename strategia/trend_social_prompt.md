# Prompt di partenza – SaaS «trend social» (14 dic 2026)

Questa chat è SOLO per progettare e costruire la mia SaaS «trend social». Scrivo sempre in italiano. Ogni istruzione passo passo, con il testo esatto da incollare e l'etichetta 👤 TU (lo faccio io) o 🤖 IO (lo fa Claude). Nessuna spesa senza il mio ok esplicito; chiavi, token e password li inserisco solo io (avvisami quando serve una chiave, così la segno nel mio file); mai accettare termini al posto mio.

## L'idea
Una piattaforma tipo NexLev, ma per i social: trova in automatico i video più virali per argomento (nicchia) su TikTok, Instagram (Reel e caroselli) e YouTube Shorts, e spiega PERCHÉ sono virali, senza dare niente per scontato. È per chi vuole cavalcare i trend: creator, brand, chi vende prodotti digitali (ebook, corsi), agenzie social.
Io lo uso già per me (repository GitHub gggweb23-gif/ambience, strumento strumenti/libreria_scraping.py con Apify): parti da quel motore.

## Cosa deve mostrare per ogni video virale
- Social, link, autore, follower dell'autore, data, durata, lingua, paese.
- Numeri: views, like, commenti, condivisioni, salvataggi; tasso di interazione; «moltiplicatore» = views / follower (quanto ha superato il pubblico dell'autore); velocità (views al giorno dalla pubblicazione).
- **Hashtag**: quali ha usato, quanti, oppure nessuno (dirlo esplicitamente).
- **Parole chiave dette nel video** (dalla trascrizione / sottotitoli): le più usate.
- **Parole più usate nel copy** (testo del post).
- Gancio dei primi 3 secondi, formato (parlato, carosello, scritte, voce fuori campo), il pain/desiderio che l'ha reso virale.
- **Solo contenuti organici**: escludere sponsorizzate, Spark Ads e partnership a pagamento (campi isAd / isSponsored su TikTok, «partnership a pagamento» su Instagram): una sponsorizzata non dice cosa funziona davvero.

## Riepilogo per argomento
Hashtag più frequenti nei virali e numero medio di hashtag; parole ricorrenti nei video e nei copy; formati e durate che vincono; orari e giorni di pubblicazione; temi/pain in crescita nelle ultime 1-4 settimane; creator emergenti (account piccoli con video esplosi).

## Pacchetti
Il livello di dettaglio dipende da quanto si paga. Cosa dare in ogni pacchetto lo decidiamo dopo: prima proponimi una tabella (es. base: classifica virali per 1 nicchia; medio: + hashtag e parole; pro: + trascrizioni, trend, avvisi, più nicchie e paesi), con costo dati per utente e margine.

## Cosa ti chiedo per iniziare
1. Valutazione di mercato in breve: concorrenti (es. per TikTok/Instagram), prezzi, cosa manca a loro.
2. Costi dei dati (Apify per social, trascrizioni) per utente al mese e prezzo minimo per stare in margine.
3. Architettura semplice e scalabile, il più automatica possibile, e uno MVP da lanciare in poche settimane.
4. Poi lo costruiamo passo passo.
