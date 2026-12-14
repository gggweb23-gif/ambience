# Passaggio alla chat «BRAND SOCIAL E LIBRI» (14 dic 2026)

Documento di consegna: tutto quello che serve per continuare nella chat dedicata a ebook, libri Amazon, brand social e alla piattaforma «trend social». Il mondo YouTube resta nell'altra chat.

## 1. I due mondi
- **YouTube**: canali con video lunghi (MULTICHANNEL ENGINE, RADAR, 50-50). Oggi fermi; canale KAO Psicologia fermo dall'8 dic. NON si tocca da qui.
- **Brand social e libri**: vendere ebook e libri. Fonte = virali dei social (Apify), mai i video YouTube.

## 2. I 5 brand
| Brand | Macro categoria | Ebook | Stato |
|---|---|---|---|
| KAO PSICOLOGIA | psicologia (amore, relazioni, autostima) | 16 su Gumroad + sito kaopsicologia.it | social attivi, sponsorizzata 10 €/g fino al 22 dic |
| VALERIA FITNESS | fitness/dimagrire | 3 + pacchetto (valeria_cammina_dimagrisci, valeria_flessibile_21_giorni, valeria_pilates_casa; riserva valeria_dimagrire_casa_15) | social attivi, sponsorizzata 10 €/g fino al 22 dic |
| MASSIMO LAVORO | lavoro/carriera | 3 + pacchetto (massimo_colloquio_perfetto, massimo_cv_ti_fa_chiamare, massimo_lavoro_da_casa) | social attivi, sponsorizzate in pausa |
| AUGUSTO MINDSET | mindset/filosofia stoica | 3 scritti (augusto_dieci_abitudini, augusto_disciplina_motivazione, augusto_non_mollare) | non su Gumroad |
| LORENZO SOLDI | soldi/risparmio | 3 scritti (lorenzo_numero_liberta, lorenzo_stessi_soldi_due_vite, lorenzo_primi_1000_euro) | non su Gumroad |

Ebook cifrati in `privato/ebook/<nome>.tar.enc` (chiave: la inserisce Giorgio). Kit KDP KAO cifrati in `privato/kdp/`.
Elenco ebook per brand: `strategia/libreria_lancio.json`. Stile di ogni brand: `brand/<brand>/ebook.json` e `BRAND_BOOK.md`.

## 3. Linea libri Amazon KDP
- 2 titoli a settimana (massimo Amazon per formato), ebook Kindle + cartaceo, caricamento il lunedì (Giorgio clicca Pubblica).
- **Ordine**: libro «E-commerce: il margine prima del fatturato» → 2 libri VALERIA (settimana dal 21 dic) → AUGUSTO → LORENZO → MASSIMO → coda KAO (`strategia/kdp_coda.json`: 4 pubblicati, 6 da caricare).
- **Fase 1, macchina dei virali SPENTA** finché non escono questi libri (si parte dagli ebook già scritti). **Fase 2**: ricerca virali (quanti per argomento), 1 video più virale a settimana → 2 ebook con 2 angoli diversi sullo stesso pain.
- **Metodo titolo**: pain del virale → angolo d'attacco che NON compare nei primi 20-25 bestseller (mai copiare un titolo che vende: si arriva secondi) → parola più cercata su Google Ads nel titolo, altre nel sottotitolo, 7 caselle KDP, descrizione.
- **Copertine**: stile grafico dei bestseller della categoria, persone vere, AUGUSTO con i busti degli stoici.
- **Controlli prima di caricare**: angolo assente nei bestseller; titolo non simile a un bestseller; parola più cercata nel titolo; copertina nello stile vincente e leggibile a 150 px; il libro risolve ciò che chiedono le recensioni negative dei concorrenti; mai due nostri libri con lo stesso angolo; numeri in copertina (es. 30 minuti, 28 giorni) coerenti con il contenuto.
- **Promozione a basso costo**: più titoli/angoli; reel e post dei brand; KDP Select 5 giorni gratis ogni 90; Countdown Deal 0,99 € al lancio; collana per brand + pagina finale «altri libri» e pacchetto Gumroad; Pinterest (fitness, soldi); Amazon Ads 3-5 €/g SOLO sui libri che già vendono, poi costanti; Amazon Attribution per le sponsorizzate Meta. Mai recensioni comprate.

## 4. Analisi bestseller Amazon (14 dic, Apify junglee/amazon-crawler)
Dati in `strategia/amazon_bestseller/<brand>.json`, provini copertine `<brand>.jpg`.
- **VALERIA**: vince colore pieno acceso, titolo enorme condensato, donna vera in movimento all'aperto, bollini «28 giorni / 10 minuti», benefici in elenco. Occupati: diete con nome (Mozzi, glucosio, termodinamica), Tai Chi per dimagrire (~10 libri), camminata metabolica. **Nostro angolo**: «Camminare fa dimagrire (se sai come farlo) – la camminata che sgonfia la pancia, 30 minuti, senza diete».
- **MASSIMO**: blu notte, titolo bianco/giallo condensato, volto vero grande; mercato con poche recensioni = spazio libero. Occupati: segreti dell'azienda (Le faremo sapere), CV con l'AI, guide generiche. **Nostro angolo**: «I primi 6 secondi del tuo curriculum vitae».
- **LORENZO**: fondo pieno forte (giallo, viola, rosso, oro), titolo enorme, un oggetto simbolo, autore piccolo in basso. Occupati: classici (Padre ricco, Babilonia, Psicologia dei soldi), diari del risparmio, Kakebo. **Nostro angolo**: «Il numero della libertà – quanto ti serve davvero per vivere senza l'ansia dei soldi».
- **AUGUSTO**: busti e ritratti classici su fondo scuro, oro e marmo. Occupati: testi originali (Pensieri, Lettere a Lucilio), Atomic Habits, «diventare stoici». **Nostro angolo**: gli stoici applicati alla disciplina di ogni giorno, con un piano pratico.

## 5. Copertine fatte
- Bozze v2 KDP (stile bestseller): `annunci/copertine_kdp/valeria_cammina_dimagrisci.jpg`, `massimo_cv_ti_fa_chiamare.jpg`, `lorenzo_numero_liberta.jpg` (1600×2560). In attesa dell'ok di Giorgio, poi formato KDP ebook + cartaceo.
- Copertine Gumroad con persone vere (11 dic): `annunci/copertine_persone/` (KAO, VALERIA, MASSIMO). Foto: `*_foto.jpg` (riusabili gratis).
- AUGUSTO stoici: workflow pronto, NON ancora lanciato (serve la chiave degli ebook, la inserisce Giorgio).
- LORENZO: copertina tipografica (0 $); versione con persona vera ~0,035 $ a foto, serve ok.

## 6. Il motore (strumenti e workflow)
| Fase | Strumento | Workflow | Costo |
|---|---|---|---|
| Virali social | `strumenti/libreria_scraping.py` (Apify TikTok/Instagram + YouTube Shorts) → `strategia/libreria_temi.json` (codici: kao, balzo=VALERIA, volo=MASSIMO, sofo=AUGUSTO, saggio=LORENZO) | libreria_scraping.yml | budget Apify per brand, con ok |
| Volumi Google Ads | `strumenti/libreria_volumi.py` (Apify adyg/keyword-search-volume) → `strategia/libreria_volumi.json` | libreria_volumi.yml | ~0,004 $/parola + 0,15 $ |
| Schede settimanali libro (pain, angolo, titolo, sottotitolo, 7 parole KDP, descrizione, capitoli) | `strumenti/kdp_settimana.py` | kdp_settimana.yml (solo a mano, `spesa=si` dopo ok) | ~0,47 $/libro |
| Bestseller Amazon | `strumenti/amazon_bestseller.py` (Apify junglee/amazon-crawler; `solo_fogli=1` rifà i provini gratis) | amazon_bestseller.yml | ~0,05 $/ricerca |
| Copertine persone vere | `strumenti/copertine_persone.py` (fal.ai Seedream) | copertine_persone.yml | ~0,035 $/foto |
| Copertine stoici | `strumenti/copertine_stoici.py` (Wikimedia, solo pubblico dominio) | copertine_stoici.yml (input chiave) | 0 $ |
| Kit KDP da PDF (copertina ebook/cartaceo, EPUB) | `strumenti/kdp_da_pdf/` (kit.py, copertine.py, epub.py, numeri.py), `strumenti/kdp_kit.py` | — | 0 $ |
| Ordine coda KDP | `strumenti/kdp_ordina.py` | kdp_ordina.yml | 0 $ |
| Vendite → Meta | `strumenti/meta_capi.py` (Gumroad → Conversions API, ogni ora) | meta_capi.yml | 0 $ |
| Uscite social | `strumenti/social_frasi.py`, `social_reel_frase.py` | social_frasi.yml, social_reel_frase.yml (09:00, 17:00, 21:00; finestre orarie; lancio esatto da cron-job.org) | 0 $ |
| Gumroad API | `/mnt/user-data/outputs/gr/gr.py` (token locali kao, massimo, valeria) | — | — |

Strategia: `strategia/kdp_strategia.md`. Infografiche (artefatti): «Strategia libri KDP» e «Strategia brand social».

## 7. Sponsorizzate e vendite (14 dic)
- Solo KAO e VALERIA, 10 €/g ciascuno fino al 22 dic (200 €), regole Meta tetto 9,50 €. MASSIMO in pausa.
- KAO: test A/B landing Gumroad lunga contro sito /scegli/ (13→22 dic), risultato il 19 dic; controllo campagne il 17 dic.
- 1 nov–12 dic: 80,46 € spesi, 3 vendite. 13 dic: 1 VALERIA, 1 KAO (dal sito /scegli/).
- Upsell Gumroad attivo su KAO e VALERIA (14 dic). In attesa di ok: altri 8 upsell KAO, test prezzo 12,99 € VALERIA, retargeting 2 €/g, email dopo l'acquisto.

## 8. Piattaforma «trend social» (idea SaaS, da sviluppare)
Come NexLev ma per i social: trova in automatico i video più virali per nicchia/argomento e per social (TikTok, Instagram, Shorts), con filtro di periodo (7, 15, 30 giorni), per chi vuole sapere quale trend cavalcare.
- Esistono: TrendTok, Pentos (da 99 $/mese), Exploding Topics (web), Tokboard: quasi solo TikTok, in inglese, poco per nicchia.
- Nostro vantaggio: multi-social, mercato italiano/europeo per nicchia e periodo, e in più il **pain** dietro ogni video virale (perché funziona e cosa vende).
- Motore già pronto: `libreria_scraping.py` (Apify). Limite: costo Apify per contenuto letto → il prezzo dell'abbonamento deve coprirlo.

## 9. Decisioni aperte
1. Ok alle copertine v2 (VALERIA, MASSIMO, LORENZO).
2. Ok spesa ricerca schede settimanali (~1 $/settimana).
3. Chiave ebook per le copertine AUGUSTO.
4. Persona vera per LORENZO (~0,11 $) o tipografica.
5. Fase 2: budget Apify per aggiornare i virali.
6. Piattaforma trend social: valutazione (mercato, prezzi, costi Apify).

## 10. Regole fisse
Nessuna spesa senza ok; chiavi/password solo Giorgio (avvisarlo per il suo file delle chiavi); mai accettare termini; cancellazioni solo con conferma; nessuna modifica non richiesta; repo pubblico, mai segreti; avvisi solo in chat; istruzioni con 👤 TU / 🤖 IO; nome intero del brand, mai il nome di Giorgio; persone vere; una sola CTA «Compra adesso»; obiettivo vendere.
