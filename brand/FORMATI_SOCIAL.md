# Formati social LIBRERIA – fissi per tutti i brand (4 dic 2026)

Regola di Giorgio: **sempre la stessa impostazione**, coerenza di font, colori e comunicazione su tutti i brand. Cambiano solo colori, personaggio, voce e musica del brand; la struttura no. Mai inventare.

## Il giorno (1 contenuto virale, 4 uscite)
- **09:00 Carosello A** e **17:00 Carosello B**: stesso contenuto virale, due angoli diversi.
- **13:00 Reel parlato**: voce del personaggio + scene in movimento (mai loop, mai fermo immagine), scritte che seguono la voce.
- **20:00 Reel «pinguino»**: personaggio fermo, titolo e righe che compaiono quando la voce le dice.
- Storie: ricondivisione di ogni uscita con il link all'ebook.
- Prima di scrivere: il **cuore** del contenuto virale (perché ha funzionato) e il **tipo**: DOLORE (punto A → punto B, l'ebook porta a B) oppure APPROFONDIMENTO (si spiega il perché, nessun dolore inventato).

## Carosello (1080×1350, 5 slide)
1. **Copertina**: scena illustrata in alto, occhiello `NOME BRAND` (Montserrat 600, maiuscolo spaziato, colore oro/accento), titolo Playfair Display 700 con seconda parte in corsivo colore primario, sottotitolo (risultato B o cosa scopri), pulsante «SCORRI →».
2-4. **Un consiglio per slide**: numero nel cerchio colore primario, titolo Anton maiuscolo con la parte finale in colore primario (mai parole ripetute), testo Montserrat max 26 parole, il personaggio in una posa della libreria del brand.
5. **Finale (sempre uguale)**: copertina dell'ebook, occhiello «L'EBOOK COMPLETO», titolo dell'ebook (Playfair, seconda parte in corsivo colore primario), **un solo pulsante** «SCRIVI "EBOOK" NEI COMMENTI», sotto «e ti mando il link in privato».

## Reel (1080×1920)
- Scritte: Anton maiuscolo, colore primario su riquadro bianco; finale: copertina dell'ebook + «SCRIVI "EBOOK" NEI COMMENTI».
- **Banda in fondo sempre presente**: colore primario, a sinistra `NOME BRAND` intero (Anton bianco), a destra il payoff (bianco).
- Voce del brand a -14 LUFS; musica del brand bassa (8-10%), coerente con l'argomento.
- Reel pinguino: fondo carta del brand con cornice sottile, titolo Anton maiuscolo colore primario, righe Anton colore inchiostro con numero colore primario, ultima riga pulsante colore primario «Scrivi "EBOOK" nei commenti».

## Sempre
- Nome intero del brand + payoff in ogni contenuto. Una sola CTA: «scrivi EBOOK nei commenti» (il link arriva in privato).
- Immagini coerenti con il punto B del cliente, personaggio identico, mai mani o corpi deformi (controllo automatico).
- Social e YouTube sono due binari separati: nei contenuti e nelle landing dei social si parla di «post» o «contenuto», mai di YouTube.

## Immagine del profilo (9 dic 2026, tutti i brand, anche i futuri)
- Ogni brand ha la sua immagine del profilo: cerchio nel colore primario (KAO su carta), anello nel colore di accento, personaggio a mezzo busto in posa «saluta», nessuna scritta.
- Si crea con `python3 strumenti/avatar_brand.py <brand>` (aggiungere il brand nel dizionario BRAND) → `brand/<brand>/avatar.png`.
- Va caricata su Gumroad (Profile → Avatar) **prima** di condividere il negozio: è l'immagine che compare nell'anteprima del link su WhatsApp, Facebook, ecc. Mai lasciare l'avatar predefinito di Gumroad.

## Immagini delle sponsorizzate (regola fissa, 9 dic 2026, Giorgio, per tutti i brand presenti e futuri)
- Mai il prezzo («9,99 €») e mai «Compra adesso» nell'immagine né nel testo/titolo dell'inserzione: il prezzo si vede solo sulla pagina dell'ebook.
- La copertina dell'ebook occupa il massimo spazio possibile; sopra solo barra del brand e titolo.
- Pulsante dell'inserzione: «Scopri di più». Sull'immagine, sotto l'ebook, sempre il pulsante grande «Clicca qui e ricevi l'ebook →» nel colore del brand (9 dic 2026).
- Formati: 1080×1080 per feed, 1080×1920 per storie e reel; tutto deve restare visibile da telefono.
- Generatore: strumenti/sponsorizzate/crea_senza_prezzo.py (immagini in annunci/senza_prezzo/).
- Mai il nome di Giorgio in nessun contenuto pubblico.

## Post e reel organici (9 dic 2026, Giorgio)
- Banda fissa «Scrivi EBOOK nei commenti» grande e ben leggibile (stessa per tutti i brand, colori del brand book).
- Reel 9:16: Instagram e Facebook nel feed tagliano sopra e sotto; tutto (nome, frase, personaggio, copertina, banda) sta tra y 300 e 1600.
- Reel: 15 s pieni, voce in un'unica registrazione stabile (niente pezzi staccati che fanno balbettare la voce).

## Prezzi Gumroad (9 dic 2026, Giorgio: «un cliente non può pagare di più di quello che diciamo»)
- Il cliente italiano deve pagare in cassa esattamente il prezzo pubblicizzato, IVA compresa: 9,99 / 24,99 / 39,99 €.
- Prezzo di base su Gumroad: 9,60 / 24,02 / 38,45 € (Gumroad aggiunge l'IVA ebook 4%, arrotondata per eccesso).
- Ogni prodotto deve avere spuntato «Mark product as e-publication for VAT purposes» (l'API non lo imposta: va fatto a mano), altrimenti l'IVA è 22%.
- Sulle pagine il prezzo è scritto fisso (niente data-gumroad-field="price", che mostrerebbe il prezzo senza IVA).
- Carrello pulito: niente mancia, niente prodotti consigliati, upsell in pausa; il pacchetto si propone solo nella pagina di vendita.
- Prima di mandare traffico: aprire il carrello in finestra privata e controllare che Total = prezzo scritto.

## Foto di persone (11 dic 2026, Giorgio)
- I volti si vedono sempre interi: mai teste o facce tagliate dal ritaglio. Il ritaglio segue i volti (strumenti/esempi_umani.py, funzione copri).

## Stile «persone vere» (11 dic 2026, Giorgio: tutto coordinato, niente più cartone)
- Sponsorizzate, post e copertine degli ebook con foto realistiche di persone; l'interno degli ebook resta com'e'.
- Copertine ebook: stesso impianto (titolo, numeri, sigillo), cambia solo il riquadro immagine (strumenti/copertine_persone.py).
- Post immagine delle 17:00: MAI domande aperte (la gente non si espone nei commenti). Struttura chiusa:
  1) situazione/dolore con un'emozione, 2) foto della persona, 3) «Cosa fare»: come comportarsi, 4) banda «Scrivi EBOOK nei commenti
  e ti mando in privato come migliorare <tema>». Niente scritte tra parentesi. Sempre dentro il grande tema del brand.
- Foto: le persone possono cambiare ogni volta; volto ben visibile e mai tagliato, al massimo mezzo busto;
  l'espressione sempre in linea con l'emozione del messaggio (dolore = viso preoccupato/ferito, risultato = sereno).
- Carosello 5 slide (copertina, 3 consigli, ebook); reel 15 s con video veri (Pexels), voce del brand.
