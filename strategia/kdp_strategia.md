# Linea libri Amazon KDP – strategia (14 dic 2026, Giorgio)

**Obiettivo:** ogni settimana 2 titoli nuovi su Amazon (ebook Kindle + cartaceo), il massimo che Amazon permette per formato.

## Il metodo: dal pain virale al libro trovato su Amazon
1. **Virale** – il contenuto con più views/condivisioni/salvataggi della nicchia (scraping TikTok, Instagram, YouTube Shorts: `libreria_scraping.py`).
2. **Pain** – quale problema ha reso virale il video e cosa vuole ottenere chi lo guarda.
3. **Parole Google Ads** – frasi reali (Google Suggest) + volumi mensili Italia dal Keyword Planner (Apify).
4. **Titolo** con la frase più cercata del pain; **sottotitolo** con la 2ª e 3ª; **7 caselle KDP** con le altre più cercate; **descrizione** con le parole dentro.
5. **Libro** = soluzione del pain (capitoli = pezzi del problema risolti), mai promesse estreme.
6. **Copertina** con persone vere (AUGUSTO: busti veri degli stoici, pubblico dominio).
7. **Caricamento** il lunedì (2 titoli), poi controllo vendite e posizione per parola chiave.

## Ordine dei brand
Prima VALERIA FITNESS → MASSIMO LAVORO → AUGUSTO MINDSET → LORENZO SOLDI; la coda KAO (6 libri pronti) dopo i nuovi brand.
Per ogni brand prima i 3 ebook già scritti (nati dai virali, costo di scrittura zero), poi i nuovi virali.

## Strumenti
- `strumenti/kdp_settimana.py` + workflow «Libri KDP - schede della settimana»: pain, parole Google Ads, titolo, sottotitolo, 7 parole chiave, descrizione, capitoli. Uscita `strategia/kdp_settimana/<lunedì>.md`.
- `strumenti/copertine_stoici.py` + workflow «Copertine AUGUSTO con gli stoici» (gratis).
- `strumenti/copertine_persone.py` (persone vere, già fatte per VALERIA e MASSIMO l'11 dic).
- `strumenti/kdp_da_pdf/` (kit KDP: copertina ebook/cartaceo, EPUB), `strumenti/kdp_ordina.py`.

## Costi stimati (da approvare)
- Ricerca pain + parole Google Ads: ~0,45 $ a libro (Apify) + ~0,02 $ (Claude) → ~1 $ a settimana.
- Copertine: AUGUSTO 0 $; LORENZO ~0,035 $ a foto; VALERIA/MASSIMO già fatte.
- Aggiornare lo scraping dei virali: budget Apify per brand, da decidere.

## Aggiornamento 14 dic 2026, notte (Giorgio)
- Copertine: stile grafico dei bestseller Amazon della categoria (Apify junglee/amazon-crawler, `strumenti/amazon_bestseller.py`, provini in `strategia/amazon_bestseller/`).
- Titoli: MAI copiare un titolo che vende (si arriva secondi). Stesso pain, angolo d'attacco nuovo che non compare nei primi 20-25 bestseller, scritto con le parole piu' cercate su Google Ads.
- Fase 1 (macchina dei virali spenta): settimana prossima 2 libri VALERIA, poi AUGUSTO, poi LORENZO, poi MASSIMO; poi coda KAO.
- Fase 2: ricerca virali (quanti per argomento); 1 video, il piu' virale, a settimana -> 2 ebook con 2 angoli diversi.
- Pubblicita' Amazon solo sui libri che vendono gia', poi costante (dal caso studio Partnerkin).
- Copertine bozza v2: `annunci/copertine_kdp/`.

## Decisioni 14 dic 2026, mattina (Giorgio)
- Copertine v2 approvate: VALERIA «Camminare fa dimagrire», MASSIMO «I primi 6 secondi del tuo curriculum vitae», LORENZO «Il numero della libertà» (titoli fissati in `strategia/kdp_titoli_approvati.json`).
- Secondo libro VALERIA (settimana dal 21 dic): **Pilates in casa** (`valeria_pilates_casa`).
- **Niente KDP Select**: gli ebook si vendono anche fuori da Amazon (Gumroad e altri). Niente 5 giorni gratis né Countdown Deal; restano cartaceo, prezzo di lancio, Amazon Ads sui libri che vendono.
- Ok alla spesa ~1 $ a settimana per le schede (pain + parole Google Ads).
- Analisi bestseller sempre SULL'ARGOMENTO del libro: si tolgono romanzi e libri fuori tema (filtro `ARGOMENTO` in `strumenti/amazon_bestseller.py`); per il pilates ricerca dedicata.
- Copertine di tutti i brand: stile dei bestseller dell'argomento senza copiare, caratteri chiari leggibilissimi su telefono e su ogni dispositivo, in linea con l'argomento, **tutto centrato**.
