#!/usr/bin/env python3
"""EBOOK DAI VIDEO (1 dic 2026, Giorgio): per un video del canale nasce un ebook PDF ORIGINALE sullo stesso tema
(mai la trascrizione del video: KAO traduce un competitor, l'ebook va scritto da zero), da vendere sul negozio digitale.
- testo: Claude (piano + un capitolo per chiamata), italiano, esempi italiani, un esercizio pratico per capitolo
- immagini: copertina + 3 illustrazioni con il personaggio del canale (fal nano-banana-2/edit, dalla copertina del video)
- impaginazione: HTML -> PDF A5 (Playwright)
Uscita in /tmp/ebook (il workflow la cifra: il repository e' pubblico e l'ebook e' un prodotto in vendita).
Variabili: TITOLO_VIDEO, RIF (immagine di riferimento del personaggio), CANALE, LINK_CANALE,
TIPO (CAMBIAMENTO | APPROFONDIMENTO), VIDEO_ID (+ YT_* per leggere la descrizione e i capitoli del video)"""
import base64, glob, html, json, os, re, subprocess, sys, time, urllib.request

E = os.environ.get
for _k, _v in json.loads(os.environ.get('OPZIONI') or '{}').items():   # opzioni facoltative passate in un solo campo
    os.environ[_k] = str(_v)
OUT = '/tmp/ebook'; os.makedirs(OUT, exist_ok=True)
MODELLO = E('MODELLO_TESTO') or 'claude-sonnet-5-5'
spesa = []
log = lambda *a: print(time.strftime('%H:%M:%S'), *a, flush=True)


# 1 dic 2026 (Giorgio): non tutto e' un problema. Due tipi di ebook:
# CAMBIAMENTO = chi guarda vuole cambiare o migliorare qualcosa -> manuale dal punto A al punto B, con tempi ed esercizi
# APPROFONDIMENTO = il video racconta un tratto bello o neutro, un dato di fatto (chi ama i gatti, chi ama stare a casa, perche' si resta in
# amori sbagliati): l'ebook riprende GLI ARGOMENTI DEL VIDEO e li approfondisce, spiega il perche', senza toni da cura
TIPO = (E('TIPO') or 'AUTO').upper()
AP = TIPO.startswith('APPROF')
VID_TXT = ''
TESTO_VIDEO = ''
if E('VIDEO_ID') and E('YT_CLIENT_ID'):
    try:
        import urllib.parse
        _tk = json.load(urllib.request.urlopen(urllib.request.Request('https://oauth2.googleapis.com/token', data=urllib.parse.urlencode({
            'client_id': E('YT_CLIENT_ID'), 'client_secret': E('YT_CLIENT_SECRET'), 'refresh_token': E('YT_REFRESH_TOKEN_KAO'),
            'grant_type': 'refresh_token'}).encode()), timeout=60))['access_token']
        _v = json.load(urllib.request.urlopen(urllib.request.Request('https://www.googleapis.com/youtube/v3/videos?part=snippet&id=' + E('VIDEO_ID'),
                                                                     headers={'Authorization': 'Bearer ' + _tk}), timeout=60))
        VID_TXT = re.sub(r'https?://\S+', '', _v['items'][0]['snippet'].get('description', ''))[:6000]
        log('descrizione del video letta:', len(VID_TXT), 'caratteri')
        # 1 dic (Giorgio): va letto il TESTO del video (sottotitoli) per capire se parla di qualcosa da cambiare o di un tema da approfondire
        _H = {'Authorization': 'Bearer ' + _tk}
        _cs = json.load(urllib.request.urlopen(urllib.request.Request('https://www.googleapis.com/youtube/v3/captions?part=snippet&videoId=' + E('VIDEO_ID'), headers=_H), timeout=60)).get('items', [])
        _cs.sort(key=lambda c: (c['snippet'].get('language', '')[:2] != 'it', c['snippet'].get('trackKind') == 'asr'))
        for _c in _cs:
            try:
                _srt = urllib.request.urlopen(urllib.request.Request(f"https://www.googleapis.com/youtube/v3/captions/{_c['id']}?tfmt=srt", headers=_H), timeout=60).read().decode('utf-8', 'ignore')
                TESTO_VIDEO = ' '.join(r for r in _srt.splitlines() if r.strip() and not r.strip().isdigit() and '-->' not in r)
                log('testo del video letto dai sottotitoli:', len(TESTO_VIDEO), 'caratteri'); break
            except Exception as e:
                log('sottotitoli non scaricati:', str(e)[:60])
    except Exception as e:
        log('descrizione del video non letta:', str(e)[:80])


def claude(prompt, max_tokens=9000, _vuoto=False):
    if SOC:   # 4 dic (Giorgio): social e YouTube sono due linee separate, l'ebook social non cita mai video o YouTube
        prompt = prompt.replace('sul tema del video YouTube', 'sul tema di un contenuto social molto seguito') + (
            "\nIMPORTANTE: questo ebook nasce da un contenuto social. Nei testi non citare MAI video, YouTube, canali, 'nel video' o 'chi ha visto il video': "
            "parla solo a chi legge e del tema.")
    req = urllib.request.Request('https://api.anthropic.com/v1/messages', method='POST', data=json.dumps({
        'model': MODELLO, 'max_tokens': max_tokens, 'messages': [{'role': 'user', 'content': prompt}]}).encode(),
        headers={'x-api-key': E('ANTHROPIC_API_KEY', ''), 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    j = json.loads(urllib.request.urlopen(req, timeout=600).read())
    u = j.get('usage') or {}
    d = u.get('input_tokens', 0) * 3e-6 + u.get('output_tokens', 0) * 15e-6
    spesa.append(['testo Claude', MODELLO, round(d, 4)]); log(f'Claude {d:.3f} $')
    t = ''.join(b.get('text', '') for b in j['content'] if b.get('type') == 'text')
    if not t.strip() and not _vuoto:   # 5 dic: con pochi token il modello a volte non scrive nulla: si riprova con piu' spazio
        log('risposta vuota, riprovo', j.get('stop_reason'))
        return claude(prompt, max(4000, max_tokens * 4), True)
    return t


def fal(ep, dati, attesa=600):
    hd = {'Authorization': 'Key ' + E('FAL_KEY', ''), 'Content-Type': 'application/json'}
    r = lambda u, d=None: json.load(urllib.request.urlopen(urllib.request.Request(u, data=json.dumps(d).encode() if d is not None else None, headers=hd), timeout=120))
    inv = r('https://queue.fal.run/' + ep, dati)
    for _ in range(attesa // 3):
        time.sleep(3)
        st = r(inv['status_url']).get('status')
        if st == 'COMPLETED':
            return r(inv['response_url'])
        if st in ('FAILED', 'ERROR'):
            raise RuntimeError(ep)
    raise TimeoutError(ep)


TIT = E('TITOLO_VIDEO', '')
# 4 dic 2026 (Giorgio): linea LIBRERIA, un ebook al giorno per ogni brand. BRAND=<cartella in brand/> cambia esperto, ambito, personaggio, colori e testi finali;
# senza BRAND resta tutto come KAO.
BR = json.load(open(f"brand/{E('BRAND')}/ebook.json")) if E('BRAND') else {}
SOC = bool(BR) or (E('SOCIALE') or '').upper() == 'SI'   # 4 dic (Giorgio): ebook della linea social (anche KAO): mai YouTube
ESP = BR.get('esperto', 'uno psicologo professionista italiano')
AMB = BR.get('ambito', 'della psicologia')
LIM = (' ' + BR['limite']) if BR.get('limite') else ''

# 1 dic (Giorgio): FONDAMENTALE per la credibilita' e le vendite: prima di tutto si legge il testo del video e si decide il tipo.
# Un tema bello o un dato di fatto venduto come problema fa perdere credibilita'. TIPO=AUTO (o vuoto) -> decide Claude dal testo.
if TIPO in ('', 'AUTO') and (TESTO_VIDEO or VID_TXT):
    _d = claude(f"""Sei uno psicologo professionista. Leggi il testo di questo video di psicologia (titolo: "{E('TITOLO_VIDEO', '')}") e decidi di che tipo e'.
CAMBIAMENTO = il video parla di qualcosa che chi guarda vive come un peso e vuole cambiare o migliorare (es. accumulo, litigi, genitori narcisisti, riaccendere l'intimita').
APPROFONDIMENTO = il video racconta un tratto bello o neutro, un dato di fatto, e spiega perche' accade (es. chi ama i gatti, chi ama stare a casa, perche' si resta in matrimoni senza amore): chi guarda vuole capire, non risolvere.
Rispondi SOLO con una riga: CAMBIAMENTO o APPROFONDIMENTO, poi due punti e il motivo in 1 frase.
TESTO:
{(TESTO_VIDEO or VID_TXT)[:15000]}""", 300)
    TIPO = 'APPROFONDIMENTO' if _d.strip().upper().startswith('APPROF') else 'CAMBIAMENTO'
    log('TIPO deciso dal testo del video:', _d.strip()[:200])
TIPO = 'CAMBIAMENTO' if TIPO in ('', 'AUTO') else TIPO
AP = TIPO.startswith('APPROF')
# il testo del video guida gli argomenti dei capitoli (riscritti da zero, mai copiati)
if TESTO_VIDEO:
    VID_TXT = (VID_TXT + '\nTESTO DEL VIDEO (solo per capire gli argomenti, non copiarlo):\n' + TESTO_VIDEO[:12000])
CAN = E('CANALE') or 'KAO Psicologia'
# payoff del brand (4 dic 2026, Giorgio: stesso payoff ovunque, anche negli ebook)
PAYOFF = E('PAYOFF') or ("Psicologia dell'amore, relazioni e autostima" if CAN == 'KAO Psicologia' else '')

PARTE_CAMB = ('IMPORTANTE: l\'ultimo capitolo (l\'8) e\' dedicato a chi invece ne soffre e vuole cambiare: spiega con delicatezza come riconoscere quando diventa un peso, '
              'passi pratici per migliorare e quando rivolgersi a un professionista; il suo riquadro e\' un esercizio pratico.\n') if (E('PARTE_CAMBIAMENTO') or '').upper() == 'SI' else ''
PROMPT_AP = f"""Sei {ESP} che scrive divulgazione, chiaro, caldo e curioso. Devi progettare un ebook ORIGINALE di APPROFONDIMENTO
(circa 35 pagine A5, 9.000-10.000 parole) sul tema del video YouTube: "{TIT}".
Il video NON parla di un problema: racconta un tratto bello o neutro, un dato di fatto, e spiega perche' accade. L'ebook va sulla stessa linea:
riprende GLI ARGOMENTI DEL VIDEO (qui sotto la sua descrizione, con i capitoli se ci sono) e li approfondisce, uno per capitolo, spiegando il PERCHE'
con la psicologia e con esempi di vita, per chi si riconosce in quel tratto e vuole capirsi meglio e goderselo ancora di piu'.
Mai toni da cura: niente "problema", "risolvere", "guarire", "cambiare", "punto A e punto B", niente tempi da risultato forzati.
Regole: italiano semplice, esempi di vita italiana (nomi come Marco, Giulia, Andrea), basato su idee riconosciute {AMB}
(cita concetti e studiosi solo se ne sei certo, senza inventare dati, numeri o citazioni), tono rispettoso e valorizzante, niente diagnosi.{LIM}
Se un argomento tocca anche un lato doloroso (es. relazioni che fanno male), spiegalo con delicatezza e indica quando e' utile un professionista.
{PARTE_CAMB}DESCRIZIONE DEL VIDEO:
{VID_TXT or '(non disponibile: parti dal titolo)'}
Rispondi SOLO con JSON: {{"titolo": "cosa scopre o si gode chi legge, max 6 parole, chiaro e invitante, senza toni da cura (es. «Il bello di stare a casa», «Perche' restiamo in amori sbagliati»)", "sottotitolo": "approfondisce il titolo, max 16 parole, su 2 righe, frase fluida: cosa scopri + cosa capisci di te + cosa ti godi o scegli meglio; NON ripetere numeri di capitoli o giorni", "promessa": "2 frasi: cosa scoprira' il lettore e come si sentira' dopo",
"capitoli": [{{"titolo": "un argomento del video, formulato come una scoperta (es. «Perche' il silenzio ti ricarica»)", "contenuto": "cosa spiega in 3-4 righe", "esercizio": "idea di una breve riflessione o attivita' di scoperta di se' (10 minuti)"}}] (8 capitoli, che seguono gli argomenti del video),
"illustrazioni": ["3 descrizioni in inglese di scene serene e positive da illustrare, ciascuna con il personaggio che vive un momento legato a un capitolo; 4 dic (Giorgio): scene EMOTIVE e coerenti con il testo del capitolo e il titolo, ogni volta una posa e una situazione diversa (seduto, in ginocchio, che cammina, abbracciato, con il partner, con amici o famiglia, primo piano), mai statico, il personaggio UNA sola volta per scena, nessuna scritta"]}}
Dentro i testi non usare mai le virgolette doppie ": usa «»."""
piano = claude(PROMPT_AP, 6000) if AP else claude(f"""Sei {ESP} che scrive divulgazione, chiaro, caldo e concreto. Devi progettare un ebook ORIGINALE
(circa 35 pagine A5, 9.000-10.000 parole) sul tema del video YouTube: "{TIT}".
Non riassumere il video: scrivi un libro nuovo, piu' profondo e utile, per chi si riconosce nel tema e per chi vive accanto a queste persone.
Parti dagli argomenti del video (qui sotto descrizione e testo) e portali dal perche' al come.
VIDEO:
{VID_TXT or '(non disponibile: parti dal titolo)'}
Regole: italiano semplice, esempi di vita italiana (nomi come Marco, Giulia, Andrea; famiglia, lavoro, casa), basato su idee riconosciute {AMB}
(cita concetti e studiosi solo se ne sei certo, senza inventare dati, numeri o citazioni), tono rispettoso, mai giudicante, niente diagnosi.{LIM}
Se il tema tocca un disturbo vero, spiega con delicatezza quando e' il caso di rivolgersi a un professionista.
1 dic (Giorgio): non chiamarlo mai "problema" (per molti non lo e', lo fanno perche' li fa stare meglio): parla di "questa abitudine", "cio' che vuoi cambiare", "da dove sei oggi a dove vuoi arrivare"; chi compra vuole cambiare quella parte di se'.
1 dic (Giorgio): PRIMA capisci il TIPO di video. CAMBIAMENTO = qualcosa che chi guarda vuole cambiare o migliorare (accumulo, litigi,
genitori narcisisti, riaccendere l'intimita'): vale lo schema dal punto A al punto B qui sotto, con tempi e numeri. APPROFONDIMENTO = un tratto
bello o neutro o un racconto (chi ama i gatti, chi ama stare a casa, le dinamiche dei matrimoni senza amore): niente da risolvere, il manuale
spiega il PERCHE' e aiuta a viverlo meglio o a capirlo; titolo = cosa scopre o si gode chi legge (es. «Il bello di stare a casa», «Perche'
restiamo in amori sbagliati»), senza tempi forzati e senza toni da cura. Mai parole d'ansia nel titolo (es. «allerta»).
1 dic (Giorgio): chi compra non cerca un libro per passare il tempo, compra un MIGLIORAMENTO: passare dal punto A (il problema di chi ha visto il video)
al punto B (il risultato concreto). Il titolo dice COSA OTTIENE il lettore (il punto B), in modo concreto e desiderabile, non poetico ne' astratto;
il sottotitolo approfondisce il titolo descrivendo meglio il risultato (senza ripetere capitoli, esercizi o giorni, gia' in copertina), il libro poi spiega il COME. Quando possibile metti NUMERI e TEMPI
(es. 'in 2 settimane', '7 giorni', '8 esercizi'): chi soffre vuole sapere entro quando vedra' i primi risultati. I titoli dei capitoli sono tappe verso il risultato.
Rispondi SOLO con JSON: {{"titolo": "il risultato che ottiene il lettore (punto B), max 6 parole, concreto e positivo", "sottotitolo": "approfondisce il titolo: descrive il punto B, cio' che il lettore ottiene (da ... a ...), max 14 parole, su 2 righe; parla a CHI COMPRA e al suo risultato personale; cita partner, genitori o familiari SOLO se il problema riguarda proprio loro (es. coppia, genitori), altrimenti no (chi compra puo' vivere da solo); frase fluida con lo schema: cosa fai + il blocco che togli + il risultato che senti (es. «Lascia andare cio' che non ti serve, senza sensi di colpa, e torna a respirare in casa tua»), niente elenchi di cose simili; NON ripetere numeri di capitoli, esercizi o giorni, sono gia' nei riquadri della copertina", "promessa": "2 frasi: da dove parte il lettore e dove arriva",
"capitoli": [{{"titolo": "una tappa verso il risultato, formulata come conquista", "contenuto": "cosa spiega e cosa ottiene il lettore in 3-4 righe", "esercizio": "idea dell'esercizio pratico"}}] (8 capitoli),
"scena_copertina": "6 dic (Giorgio): 1 descrizione in inglese della scena di COPERTINA: il personaggio mentre FA l'azione piu' coerente con il titolo (es. cammina a passo svelto in un parco, fa uno stretching della schiena sul tappetino, esercizio di pilates, colloquio di lavoro sorridente), mostrato quando il risultato e' gia' raggiunto (in forma, sereno, sicuro, bello), posa dinamica e specifica dell'ebook, MAI in piedi fermo con le mani sui fianchi, ambiente coerente, personaggio grande e una sola volta",
"illustrazioni": ["3 descrizioni in inglese di scene da illustrare, ciascuna con il personaggio che fa qualcosa legato a un capitolo; 4 dic (Giorgio): scene EMOTIVE e coerenti con il testo del capitolo e il titolo, ogni volta una posa e una situazione diversa (seduto, in ginocchio, che cammina, abbracciato, con il partner, con amici o famiglia, primo piano), mai statico, il personaggio UNA sola volta per scena, nessuna scritta"]}}
Dentro i testi non usare mai le virgolette doppie ": usa «».""", 6000)
def _json(t):
    return json.loads(t[t.find('{'): t.rfind('}') + 1])
try:
    P = _json(piano)
except Exception as e:  # testo con virgolette non valide: chiedo di riscriverlo come JSON valido (costo minimo)
    log('piano JSON non valido, lo faccio correggere:', str(e)[:80])
    P = _json(claude('Correggi questo testo in JSON valido (usa le virgolette «» dentro i testi, mai "), rispondi SOLO con il JSON:\n' + piano, 6000))
if E('TITOLO_EBOOK'):
    P['titolo'] = E('TITOLO_EBOOK')   # 1 dic (Giorgio): titolo scelto da lui
# 5 dic (Giorgio: «focus, chiarezza»): il titolo deve far capire SUBITO il problema concreto che risolve (chi lo vede tra 1000 messaggi);
# mai concetti astratti tipo «Il tuo numero di liberta'». Si salta solo se lui ha fissato il titolo (TITOLO_FISSO=SI)
if E('TITOLO_FISSO', '').upper() != 'SI':
    _v = claude('Titolo di un ebook da 9,99 € che verra\' pubblicizzato sui social: «' + P['titolo'] + '». Sottotitolo: «' + P.get('sottotitolo', '') + '». '
                'Promessa: ' + str(P.get('promessa', ''))[:400] + '\nREGOLA: chi legge SOLO il titolo, in mezzo a mille altri messaggi, deve capire subito la situazione concreta '
                '(il problema che vive o il risultato che vuole) e di cosa parla (soldi, lavoro, corpo, relazioni...). Vietate metafore e concetti astratti '
                '(es. «Il tuo numero di liberta\'» NO -> «Quanti soldi ti servono per essere libero» SI). Massimo 6 parole, in italiano naturale. '
                'VIETATO cambiare argomento: il titolo viene da un contenuto virale che ha funzionato, si resta ESATTAMENTE sul suo tema e sulle sue parole chiave, '
                'si rende solo piu\' chiaro. Nel dubbio rispondi OK. '
                'Se il titolo rispetta la regola rispondi solo OK, altrimenti rispondi SOLO con il titolo nuovo.', 2000).strip().strip('«»"').rstrip('.')
    if _v and _v.upper() != 'OK' and len(_v.split()) <= 9:
        log('titolo poco chiaro, cambiato:', P['titolo'], '->', _v); P['titolo'] = _v
log('piano:', P['titolo'])

REG_CAP = ("Il riquadro finale e' una breve riflessione o attivita' di scoperta di se' (10 minuti) legata all'argomento: aiuta il lettore a riconoscersi "
           "e a godersi ancora di piu' questo suo modo di essere. Apri il capitolo con una scena o una domanda in cui il lettore si riconosce, poi spiega "
           "il perche' con la psicologia e con esempi. Mai toni da cura: non parlare di problemi da risolvere o di cambiare, e' un tratto da capire e valorizzare."
           if AP else "L'esercizio e' la parte che il lettore paga: deve essere concreto, fattibile in 10-20 minuti, legato al miglioramento del tema del capitolo, "
           "con un risultato che si nota. Apri il capitolo dicendo in 1-2 frasi cosa otterra' il lettore alla fine (il passo avanti concreto).")
BOX = '### Riflessione' if AP else '### Esercizio'
capitoli = []
for i, c in enumerate(P['capitoli'], 1):
    t = claude(f"""Stai scrivendo il capitolo {i} di 8 dell'ebook italiano "{P['titolo']}" ({P['sottotitolo']}), tema: "{TIT}".
Indice completo: {json.dumps([x['titolo'] for x in P['capitoli']], ensure_ascii=False)}.
Capitolo {i}: "{c['titolo']}" - {c['contenuto']}. {BOX[4:]}: {c['esercizio']}.
Quando nomini il libro chiamalo sempre "ebook" (questo ebook, nell'ebook), mai "manuale" o "guida" (2 dic, Giorgio: linguaggio unico).
{REG_CAP} Scrivi 1.100-1.300 parole, testo originale (mai la trascrizione di un video), italiano semplice e caldo, seconda persona (tu), esempi di vita italiana,
nessun dato o citazione inventati. Formato: paragrafi separati da una riga vuota; sottotitoli che iniziano con "## " (2 o 3 nel capitolo);
alla fine un riquadro che inizia con "{BOX}" con istruzioni pratiche numerate (righe che iniziano con "1. ", "2. "...),
poi una riga "### In breve" con 3 punti (righe che iniziano con "- "). Niente titolo del capitolo in cima, niente altro testo fuori dal capitolo.""", 4500)
    capitoli.append((c['titolo'], t.strip())); log('capitolo', i)

P7A = (f"una piccola attivita' di scoperta di se' al giorno (10-15 minuti), piacevole, che riprende i capitoli ({json.dumps([x['titolo'] for x in P['capitoli']], ensure_ascii=False)}) "
       "e aiuta a conoscersi meglio e a godersi ancora di piu' questo tratto (niente toni da cura)." if AP else
       f"un esercizio pratico al giorno (10-20 minuti), in progressione, che riprende i capitoli ({json.dumps([x['titolo'] for x in P['capitoli']], ensure_ascii=False)})\ne porta a un miglioramento concreto e visibile.")
P7B = "scoperte realistiche su di se' e su come vivere meglio questo tratto, senza promesse esagerate." if AP else 'cambiamenti realistici e concreti, senza promesse esagerate.'
# 1 dic (Giorgio): esercizi sempre al centro -> in fondo un piano pratico di 7 giorni che mette insieme gli esercizi
piano7 = claude(f"""Per l'ebook italiano "{P['titolo']}" sul tema "{TIT}" scrivi la sezione finale "Il tuo piano di 7 giorni":
{P7A} Formato: una breve introduzione (2 frasi), poi per ogni giorno una riga "## Giorno N - titolo"
seguita da istruzioni numerate (righe "1. ", "2. ") e una riga "- Come capisci che funziona: ...".
In fondo una riga "### Cosa aspettarti e quando" con 3 punti (righe "- "): "Dopo 3 giorni: ...", "Dopo 7 giorni: ...", "Dopo 30 giorni (se continui): ...",
{P7B} Italiano semplice, tu, niente altro testo.""", 8000)
if len(re.findall(r'^## Giorno \d', piano7, flags=re.M)) < 7 or 'aspettarti' not in piano7.lower():
    sys.exit('piano di 7 giorni incompleto: ebook non generato')
capitoli.append(('Il tuo piano di 7 giorni', piano7.strip()))

# immagini: copertina verticale + 3 illustrazioni, sempre lo stesso personaggio del canale
rif = 'data:image/jpeg;base64,' + base64.b64encode(open(E('RIF'), 'rb').read()).decode()
RIF_KAO = base64.b64encode(open(E('RIF'), 'rb').read()).decode()   # 3 dic: confronto del personaggio nel controllo
# 1 dic (Giorgio): illustrazioni in ogni ebook di ogni canale (piu' piacevole, meno impegnativo): il personaggio/stile cambia per canale con PERSONAGGIO
STILE = (E('PERSONAGGIO') or 'Same character as in the reference image: bald round-headed cartoon man with a magenta long-sleeve sweater and black trousers, EXACTLY the same proportions as the reference (3 dic, Giorgio: never taller, never shorter, never a longer neck: SHORT neck as in the reference, same head size, same body height and build, never chibi), '
         'thick clean black outlines, same 2D cartoon style as the reference. Vivid, saturated, warm colors with strong contrast and character, crisp sharp lines, '
         'bright daylight; never washed-out, faded, blurry or pale pastel (1 dic, Giorgio). Clean and professional psychology/wellbeing book, emotionally strong.') + ' Exactly two arms, two hands, no text, no letters, no watermark. '
if BR:
    STILE = (f"Same character as in the reference image: {BR['personaggio']}. EXACTLY the same design, proportions, head size, colors and outfit as the reference "
             "(never taller, never shorter, never a longer neck, never chibi), thick clean black outlines, same 2D hand-drawn cartoon style as the reference. "
             "Vivid, saturated, warm colors with strong contrast, crisp sharp lines, bright daylight; never washed-out or blurry. Clean and professional book illustration, emotionally strong. "
             "The WHOLE scene (background, buildings, objects and any other people) is drawn in the same 2D hand-drawn cartoon style with thick black outlines: never photographic, never realistic, no motion blur. "
             "Exactly two arms, two hands, no text, no letters, no watermark. ")
CTRL = BR.get('controllo', 'bald round head, magenta sweater')
CTRL_N = ('the ' + BR['controllo']) if BR else 'the bald magenta character'
def difetti(file, modello='claude-haiku-4-5-20251001'):
    """3 dic 2026 (Giorgio: mai difetti anatomici): Claude guarda l'immagine e dice se ci sono corpi senza testa, teste staccate,
    personaggio doppio, braccia/mani/gambe in piu' o in meno, oggetti deformi, scritte. Ritorna '' se va bene, altrimenti il difetto."""
    try:
        b64 = base64.b64encode(open(file, 'rb').read()).decode()
        req = urllib.request.Request('https://api.anthropic.com/v1/messages', method='POST', data=json.dumps({
            'model': modello, 'max_tokens': 1500, 'messages': [{'role': 'user', 'content': [
                {'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/jpeg', 'data': RIF_KAO}},
                {'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/jpeg', 'data': b64}},
                {'type': 'text', 'text': f'Image 1 is the reference of the channel character ({CTRL}). Image 2 is a new cartoon book illustration. '
                 'Strict quality check of image 2. Check IN THIS ORDER and answer DIFETTO: <short reason> at the first problem, otherwise OK. '
                 f'0) Is {CTRL_N} clearly present in image 2, drawn in the same 2D cartoon style with thick black outlines as image 1? (character missing, or a realistic / painted / different drawing style = DIFETTO) '
                 f'1) Is {CTRL_N} drawn MORE THAN ONCE in image 2? (two or more of them = DIFETTO) '
                 '2) Any readable text, letters, words, numbers or titles anywhere, in ANY language (book covers, signs, screens, calendars, papers, labels), or any logo / brand mark? = DIFETTO '
                 '3) A body without head, a floating or detached head, extra or missing arms/hands/legs/fingers, merged bodies, deformed faces or objects = DIFETTO '
                 f'4) {CTRL_N[0].upper() + CTRL_N[1:]} clearly off model compared to image 1: a clearly longer thin visible neck, or a clearly stretched/elongated body = DIFETTO. '
                 'The POSE is free and expected to differ from image 1: sitting, kneeling, walking, hugging, close-up or with other people are all correct; '
                 'judge proportions relative to that pose, and do NOT flag pose, framing, size in the scene, head size or drawing detail.'}]}]}).encode(),
            headers={'x-api-key': E('ANTHROPIC_API_KEY', ''), 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
        j = json.loads(urllib.request.urlopen(req, timeout=120).read())
        u = j.get('usage') or {}
        spesa.append(['controllo immagine', 'haiku', round(u.get('input_tokens', 0) * 1e-6 + u.get('output_tokens', 0) * 5e-6, 4)])
        r = ''.join(x.get('text', '') for x in j['content'] if x.get('type') == 'text').strip()
        return r if re.search(r'DIFETT[OI]\W{0,4}:', r.upper()) else ''   # 5 dic: Haiku a volte risponde in markdown («# Quality Check… **OK**»)
    except Exception as e:
        log('controllo immagine non riuscito', str(e)[:80]); return ''


PROBLEMI = []   # 5 dic (Giorgio: «la gente paga, deve essere tutto perfetto»): se resta un difetto l'ebook NON esce
def immagine(prompt, nome, ar):
    d = ''
    prompt += (' Absolutely no text, letters, numbers, words or logos anywhere in the image. Do NOT draw calendars, clocks, phone or computer screens, '
               'signs, posters, labels or book covers with titles (they always end up with writing on them).')   # 5 dic: «21 days», «Day 28» sui calendari
    for _ in range(int(E('TENTATIVI') or 3)):   # 3 dic: fino a 3 tentativi se il controllo trova un difetto (TENTATIVI per stare nel budget)
        try:
            r = fal('fal-ai/nano-banana-2/edit', {'prompt': STILE + prompt, 'image_urls': [rif], 'aspect_ratio': ar, 'resolution': '2K',
                                                  'output_format': 'jpeg', 'num_images': 1})
            urllib.request.urlretrieve(r['images'][0]['url'], f'{OUT}/{nome}.jpg'); spesa.append(['immagine', nome, 0.12])
            d = difetti(f'{OUT}/{nome}.jpg', 'claude-sonnet-5-5' if nome == 'copertina' else 'claude-haiku-4-5-20251001')   # 5 dic: in copertina Haiku non vede le scritte piccole
            if not d:
                return True
            log('immagine con difetto, la rifaccio:', nome, d[:120])
        except Exception as e:
            log('immagine non riuscita', nome, str(e)[:80])
    if d:
        PROBLEMI.append(f'immagine {nome}: {d[:150]}')
    return os.path.exists(f'{OUT}/{nome}.jpg')
# 1 dic (Giorgio, soluzione B): copertina = stessa scena della miniatura del video ma a problema risolto ("il dopo"), senza la sua scritta
MV = f'{OUT}/miniatura_video.jpg'
if E('VIDEO_ID'):
    for q in ('maxresdefault', 'hqdefault'):
        try:
            urllib.request.urlretrieve(f"https://i.ytimg.com/vi/{E('VIDEO_ID')}/{q}.jpg", MV); break
        except Exception:
            pass
DOPO = ('Same character, same room, same drawing style and same colors as the reference image (a frame from a YouTube video thumbnail). The image must show the EMOTIONAL STATE of the reader once the result is reached (point B), with a clear visual metaphor of the theme understandable at a glance, character large, vivid saturated colors, no bench, no generic scene. Show the POSITIVE OUTCOME after reading a practical self-help manual about: "{t}". The problem shown in the reference is now solved: the place is tidy, calm and spacious, the character looks relieved and serene with a gentle smile, keeping only one meaningful object. Bright, airy, clean look: light pastel palette, soft daylight, lots of white and cream, nothing dark or heavy. REMOVE every text, letter, caption box, frame and logo from the reference. No text at all. Exactly two arms, two hands. Composition centered, main subject in the middle (it will be cropped into an arch shape).')
DOPO_AP = ('Same character, same room, same drawing style and same colors as the reference image (a frame from a YouTube video thumbnail). '
           'Show a bright, serene, happy moment that celebrates the theme: "{t}". Nothing to fix, no problem shown: the character enjoys it, relaxed, gentle smile. '
           'Brighter, airier daylight, light pastel tones. No text, no letters, no logos.')
if os.path.exists(MV):
    _r = rif; rif = 'data:image/jpeg;base64,' + base64.b64encode(open(MV, 'rb').read()).decode()
    _pc = E('PROMPT_COPERTINA')
    _st = ('Same character as the reference image, exactly on model: bald round head, MAGENTA long-sleeve sweater, BLACK trousers, thick clean black outlines, same 2D cartoon style, '
           'EXACTLY the same proportions as the reference character: SHORT neck, same head size, same height and build (never taller, never a longer neck, never chibi). Vivid, saturated, warm colors with strong contrast, crisp lines, bright daylight. '
           'The image shows the emotional state of point B with a clear metaphor. Scene: ')
    if _pc:
        _s0 = STILE; STILE = ''; immagine(_st + _pc + ' Exactly two arms, two hands. No text, no letters, no logos.', 'copertina', '4:3'); STILE = _s0
    else:
        immagine((DOPO_AP if AP else DOPO).format(t=TIT), 'copertina', '4:3')
    rif = _r
else:
    # 6 dic (Giorgio): collana, non copie: in copertina il personaggio FA l'azione del titolo, a risultato raggiunto, mai la stessa posa in piedi
    _sc = P.get('scena_copertina') or f'the character actively doing the main activity of this book ({TIT}), result already reached, dynamic pose'
    immagine(f'Book cover illustration, centered composition, character large. Scene: {_sc}. The character looks fit, happy and confident (result reached). '
             'Dynamic, specific pose for this book: NEVER standing still facing the viewer, NEVER hands on hips.', 'copertina', '4:3')
for k, d in enumerate(P['illustrazioni'][:3], 1):
    immagine(d, f'illustrazione_{k}', '4:3')


def corpo(t):
    out, lista, tipo = [], [], None
    def chiudi():
        nonlocal lista, tipo
        if lista:
            out.append(f'<{tipo}>' + ''.join(f'<li>{x}</li>' for x in lista) + f'</{tipo}>'); lista = []; tipo = None
    box = False
    for r in t.split('\n'):
        r = r.strip()
        if not r:
            chiudi(); continue
        e = html.escape(r)
        e = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', e)
        e = re.sub(r'(?<![\w*])\*(?!\s)([^*]+?)(?<!\s)\*(?![\w*])', r'<i>\1</i>', e)   # 2 dic: *corsivo* markdown -> corsivo vero (mai asterischi nel libro)
        if r.startswith('### '):
            chiudi()
            if box: out.append('</div>')
            out.append(f'<div class="box"><h4>{e[4:]}</h4>'); box = True
        elif r.startswith('## '):
            chiudi(); out.append(f'<h3>{e[3:]}</h3>')
        elif re.match(r'^\d+\. ', r):
            if tipo != 'ol': chiudi(); tipo = 'ol'
            lista.append(re.sub(r'^\d+\. ', '', e))
        elif r.startswith('- '):
            if tipo != 'ul': chiudi(); tipo = 'ul'
            lista.append(e[2:])
        else:
            chiudi(); out.append(f'<p>{e}</p>')
    chiudi()
    if box: out.append('</div>')
    return '\n'.join(out)


anton = os.path.abspath('ctr_test/Anton.ttf')
ill = {3: 'illustrazione_1', 5: 'illustrazione_2', 7: 'illustrazione_3'}
cap_html = ''
for i, (titolo, testo) in enumerate(capitoli, 1):
    im = f'<img class="ill" src="file://{OUT}/{ill[i]}.jpg">' if i in ill and os.path.exists(f'{OUT}/{ill[i]}.jpg') else ''
    cap_html += f'<section class="cap"><div class="num">Capitolo {i}</div><h2>{html.escape(titolo)}</h2>{im}{corpo(testo)}</section>'
indice = ''.join(f'<li><span>{i}.</span> {html.escape(t)}</li>' for i, (t, _) in enumerate(capitoli, 1))
cop = f'file://{OUT}/copertina.jpg'
FN = os.path.abspath('node_modules/@fontsource')
FONTI = ''.join(f"@font-face{{font-family:{a};font-weight:{w};font-style:{st};src:url(file://{FN}/{d}/files/{d}-latin-{w}-{st}.woff2)}}"
                for a, d, w, st in (('PF', 'playfair-display', 700, 'normal'), ('PF', 'playfair-display', 400, 'italic'), ('MS', 'montserrat', 300, 'normal'), ('MS', 'montserrat', 600, 'normal'),
                                      ('Literata', 'literata', 400, 'normal'), ('Literata', 'literata', 600, 'normal'), ('Literata', 'literata', 400, 'italic'), ('Literata', 'literata', 600, 'italic')))
P['titolo'] = P['titolo'] if E('TITOLO_EBOOK') else P['titolo'][:1] + ' '.join(w if w.isupper() and len(w) > 1 else w.lower() for w in P['titolo'][1:].split(' '))  # solo la prima maiuscola
_t = P['titolo'].split(',', 1) if ',' in P['titolo'] else P['titolo'].rsplit(' ', 2)[0:1] + [' '.join(P['titolo'].split()[-2:])] if len(P['titolo'].split()) > 3 else [P['titolo']]
N_CAP = len(P['capitoli'])   # 1 dic (Giorgio): capitoli ed esercizi sempre in evidenza in copertina
def _divid(t):  # titolo su 2 righe: seconda riga in corsivo magenta; la virgola solo se c'e' davvero
    if '|' in t:   # 4 dic: punto di a capo scelto a mano (es. «Il metodo|delle 3 buste»)
        a, b = t.split('|', 1); return html.escape(a.strip()) + '<br><i>' + html.escape(b.strip()) + '</i>'
    if '«' in t and t.index('«') > 3:
        i = t.index('«'); return html.escape(t[:i].strip()) + '<br><i>' + html.escape(t[i:].strip()) + '</i>'
    if ':' in t:   # 5 dic: «Lavoro da casa: le piattaforme serie» si spezza dopo i due punti
        a, b = t.split(':', 1); return html.escape(a.strip()) + ':<br><i>' + html.escape(b.strip()) + '</i>'
    if ',' in t:
        a, b = t.split(',', 1); return html.escape(a.strip()) + ',<br><i>' + html.escape(b.strip()) + '</i>'
    m = None
    for m in re.finditer(r' (in|entro|per|senza|con|da|dopo) ', t):
        pass
    if m and m.start() > 3:
        return html.escape(t[:m.start()]) + '<br><i>' + html.escape(t[m.start() + 1:]) + '</i>'
    w = t.split()
    if len(w) > 3:
        return html.escape(' '.join(w[:-2])) + '<br><i>' + html.escape(' '.join(w[-2:])) + '</i>'
    if len(w) >= 2:   # 5 dic (Giorgio): sempre la seconda parte in corsivo colorato, come da brand book (anche titoli di 2-3 parole)
        return html.escape(' '.join(w[:-1])) + '<br><i>' + html.escape(w[-1]) + '</i>'
    return html.escape(t)
TIT_COP = _divid(P['titolo'])
P['titolo'] = P['titolo'].replace('|', ' ').replace('  ', ' ')
PERCORSO = ("<li><b>Giorni 1-7:</b> leggi un capitolo al giorno (circa 20 minuti) e fai la sua riflessione.</li>\n"
            "<li><b>Giorni 8-14:</b> segui il piano di 7 giorni in fondo al libro, una piccola attività al giorno.</li>\n"
            "<li><b>Dopo 2 settimane:</b> rileggi i tuoi appunti: guarda quante cose hai scoperto di te.</li>\n"
            "<li><b>Dopo 30 giorni:</b> rifai la riflessione del capitolo 1 e confronta: ti accorgerai di quanto ti conosci meglio.</li>") if AP else (
            "<li><b>Giorni 1-7:</b> leggi un capitolo al giorno (circa 20 minuti) e fai il suo esercizio.</li>\n"
            "<li><b>Giorni 8-14:</b> segui il Piano di 7 giorni in fondo al libro, un esercizio al giorno (10-20 minuti).</li>\n"
            "<li><b>Dopo 2 settimane:</b> rileggi gli appunti degli esercizi e guarda cosa è già cambiato.</li>\n"
            "<li><b>Dopo 30 giorni:</b> rifai l'esercizio del capitolo 1 e confronta: è il momento di vedere il cambiamento più grande.</li>")
HTML = f"""<!doctype html><html lang="it"><head><meta charset="utf-8">
<style>
@font-face{{font-family:Anton;src:url(file://{anton})}}
{FONTI}
@page{{size:A5;margin:18mm 16mm 20mm}} @page:first{{margin:0}}
body{{font-family:Literata,Georgia,serif;font-size:10.6pt;line-height:1.62;color:#222}}
.cover{{width:148mm;height:210mm;position:relative;overflow:hidden;background:#f7efe3;page-break-after:always}}
.cover .img{{position:absolute;left:0;right:0;bottom:0;height:150mm;background:url('{cop}') center 78%/cover}}
.cover .img:before{{content:"";position:absolute;inset:0;background:linear-gradient(#f7efe3 0%,rgba(247,239,227,0) 28%)}}
.cover .top{{position:absolute;top:13mm;left:12mm;right:12mm;text-align:center}}
.cover .marchio{{font-family:MS;font-weight:600;font-size:7.5pt;letter-spacing:4px;color:#C2129F}}
.cover .linea{{width:22mm;height:0.5mm;background:#C2129F;margin:4mm auto}}
.cover h1{{font-family:PF;font-weight:700;font-size:27pt;line-height:1.08;color:#1f1a17;margin:0}}
.cover h1 i{{font-weight:400;color:#C2129F}}
.cover .sub{{font-family:MS;font-weight:300;font-size:8.6pt;line-height:1.5;color:#4a423c;margin:4mm auto 0;max-width:108mm}}
.cover .pill{{display:flex;flex-wrap:nowrap;justify-content:center;gap:1.8mm;margin:5mm -4mm 0}}
.cover .pill span{{background:#C2129F;color:#fff;font-family:MS;font-weight:600;font-size:6.6pt;letter-spacing:0.6px;padding:1.6mm 2.6mm;border-radius:10mm;white-space:nowrap}}
.cover .sigillo{{position:absolute;top:84mm;right:7mm;width:30mm;height:30mm;border-radius:50%;background:#1f1a17;color:#f7efe3;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;font-family:MS;font-weight:600;font-size:6.6pt;letter-spacing:1px;line-height:1.25;border:1.2mm solid #C2129F;transform:rotate(-8deg);box-shadow:0 1mm 3mm rgba(0,0,0,.3)}}
.cover .sigillo b{{font-family:PF;font-size:15pt;letter-spacing:0;color:#ff5ad9;display:block}}
.cover .piede{{position:absolute;bottom:0;left:0;right:0;height:13mm;background:#1f1a17;color:#f7efe3;font-family:MS;font-weight:600;font-size:7.5pt;letter-spacing:4px;display:flex;align-items:center;justify-content:center}}
h2{{font-family:Anton;font-weight:normal;color:#E010C8;font-size:22pt;line-height:1.1;margin:2mm 0 5mm}}
h3{{font-size:12pt;margin:6mm 0 2mm;color:#111;break-after:avoid;page-break-after:avoid}}h2,h4{{break-after:avoid;page-break-after:avoid}}p,li{{orphans:3;widows:3}}
.num{{font-family:Anton;color:#999;letter-spacing:2px;font-size:10pt;text-transform:uppercase}}
.cap{{page-break-before:always}}
p{{margin:0 0 3mm;text-align:justify;hyphens:auto}}
.box{{background:#fdf0fa;border-left:2mm solid #E010C8;border-radius:2mm;padding:3mm 4mm;margin:5mm 0;page-break-inside:avoid}}
.box h4{{font-family:Anton;font-weight:normal;color:#E010C8;font-size:13pt;margin:0 0 2mm}}
img.ill{{width:100%;border-radius:3mm;margin:0 0 5mm}}
.indice li{{list-style:none;margin:2mm 0;font-size:11pt}} .indice span{{color:#E010C8;font-family:Anton;margin-right:2mm}}
.pag{{page-break-before:always}} .piccolo{{font-size:8.5pt;color:#666}}
</style></head><body>
<div class="cover"><div class="img"></div><div class="top"><div class="marchio">{html.escape(CAN.upper())} · EBOOK</div><div class="linea"></div>
<h1>{TIT_COP}</h1><div class="sub">{html.escape(P['sottotitolo'])}</div><div class="pill"><span>EBOOK · {N_CAP} CAPITOLI</span><span>{N_CAP} ESERCIZI PRATICI</span><span>PRIMI RISULTATI IN 2 SETTIMANE</span></div></div>
<div class="sigillo">EBOOK<b>PRATICO</b>NON SOLO<br>DA LEGGERE</div><div class="piede">UN EBOOK PER MIGLIORARE, PASSO DOPO PASSO</div></div>
<section><h2>Indice</h2><ul class="indice">{indice}</ul><p style="margin-top:6mm"><i>{html.escape(P['promessa'])}</i></p>
<div class="box"><h4>Il tuo percorso, con i tempi</h4><ol>
{PERCORSO}</ol></div></section>
{cap_html}
<section class="pag"><h2>Prima di salutarci</h2><p>Questo libro nasce dal canale YouTube {html.escape(CAN)}: se ti è stato utile, lì trovi ogni giorno un nuovo video su come funziona la nostra mente.</p>
{('<p>' + html.escape(E('LINK_CANALE')) + '</p>') if E('LINK_CANALE') else ''}
{('<p><b>' + html.escape(CAN) + '</b> · ' + html.escape(PAYOFF) + '</p>') if PAYOFF else ''}
<p class="piccolo">Questo ebook ha scopo divulgativo e non sostituisce il parere di uno psicologo o di un medico. Se ti riconosci in una sofferenza che dura nel tempo, parlane con un professionista.<br>
© {time.strftime('%Y')} {html.escape(CAN)}. Tutti i diritti riservati. Vietata la riproduzione e la condivisione del file.</p></section>
</body></html>"""
if SOC:
    HTML = HTML.replace(f"<p>Questo libro nasce dal canale YouTube {html.escape(CAN)}: se ti è stato utile, lì trovi ogni giorno un nuovo video su come funziona la nostra mente.</p>",
                        f"<p>Questo ebook nasce dai contenuti di {html.escape(CAN)} su Instagram, Facebook e TikTok: se ti è stato utile, lì trovi ogni giorno nuovi consigli pratici.</p>")
    HTML = HTML.replace(('<p>' + html.escape(E('LINK_CANALE')) + '</p>') if E('LINK_CANALE') else '\0', '')
if BR:
    _c = BR['colori']
    HTML = HTML.replace("Questo ebook ha scopo divulgativo e non sostituisce il parere di uno psicologo o di un medico. Se ti riconosci in una sofferenza che dura nel tempo, parlane con un professionista.", html.escape(BR['nota']))
    for a, b in {'#C2129F': _c['primario'], '#E010C8': _c['primario'], '#ff5ad9': _c['accento'], '#fdf0fa': _c['box'], '#f7efe3': _c['fondo'], '#1f1a17': _c['ink']}.items():
        HTML = HTML.replace(a, b)
open(f'{OUT}/ebook.html', 'w').write(HTML)
subprocess.run(['node', '-e', f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://{OUT}/ebook.html',{{waitUntil:'networkidle'}});await p.pdf({{path:'{OUT}/ebook.pdf',format:'A5',printBackground:true,preferCSSPageSize:true}});await b.close();}})()"""], check=True)
# 1 dic (Giorgio): copertina fissa "Avorio editoriale" (versione B) per tutti gli ebook della linea: pagina a parte, poi unita al libro
from etichette_ebook import ETICHETTE
cb = open('strumenti/modelli/copertina_ebook_b.html').read()
for k, v in {'{{FONTI}}': FONTI, '{{IMG}}': cop, '{{VIDEO}}': html.escape(TIT), '{{TITOLO}}': TIT_COP, '{{SOTTOTITOLO}}': html.escape(P['sottotitolo']),
             '{{CANALE}}': html.escape(CAN.upper()), '{{N}}': str(N_CAP), **ETICHETTE(AP)}.items():
    cb = cb.replace(k, v)
if BR:
    _c = BR['colori']
    for a, b in {'#C0177F': _c['primario'], '#c9a24a': _c['accento'], '#9b7a35': _c['accento2'], '#e3d3a8': _c['tenue'], '#fdfbf7': _c['fondo'], '#1f1a17': _c['ink'], '#ead7ee': _c['box'], '#4a423c': _c['ink']}.items():
        cb = cb.replace(a, b)
if SOC:   # 5 dic (Giorgio): sui social niente «dal video»: in basso la promessa concreta, mai la ripetizione del titolo
    _ott = claude('Riassumi in UNA frase di massimo 14 parole il risultato concreto che ottiene chi legge questo ebook (niente punto finale, tono positivo, seconda persona): '
                  + (P.get('promessa') or P['sottotitolo']), 2000).strip().strip('«»"').rstrip('.') or P['sottotitolo'].rstrip('.')
    cb = cb.replace("L'APPROFONDIMENTO DEL VIDEO SU YOUTUBE", 'COSA OTTIENI').replace(f'«{html.escape(TIT)}»', html.escape(_ott))
if PAYOFF:   # 5 dic (Giorgio): nome intero + payoff SEMPRE, anche in copertina
    cb = cb.replace(f'<div class="m">{html.escape(CAN.upper())}</div>',
                    f'<div class="m">{html.escape(CAN.upper())}<span style="display:block;letter-spacing:.02em;font-size:6.6pt;margin-top:1.2mm;text-transform:none;opacity:.85">{html.escape(PAYOFF)}</span></div>', 1)
open(f'{OUT}/copertina.html', 'w').write(cb)
subprocess.run(['node', '-e', f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://{OUT}/copertina.html',{{waitUntil:'networkidle'}});await p.waitForSelector('body[data-ok]',{{timeout:8000}}).catch(()=>{{}});await p.pdf({{path:'{OUT}/copertina.pdf',format:'A5',printBackground:true,preferCSSPageSize:true,pageRanges:'1'}});await b.close();}})()"""], check=True)
subprocess.run(f"cd {OUT} && qpdf --warning-exit-0 --object-streams=generate --empty --pages copertina.pdf ebook.pdf 2-z -- libro.pdf && mv libro.pdf ebook.pdf", shell=True, check=True)
# 5 dic (Giorgio): CONTROLLO FINALE obbligatorio. Copertina e pagine si guardano come le vede il cliente; un solo errore = l'ebook non esce
if PAYOFF and PAYOFF not in html.unescape(cb):
    PROBLEMI.append('copertina senza payoff')
if '<i>' not in TIT_COP:
    PROBLEMI.append('titolo senza seconda parte in corsivo')
_testo = re.sub(r'<[^>]+>', ' ', re.sub(r'(?s)<style.*?</style>|<script.*?</script>|/\*.*?\*/|<!--.*?-->', ' ', cb + HTML))   # solo il testo che legge il cliente (non CSS/commenti)
_yt = re.findall(r'.{0,50}(?:youtube|questo video|nel video|guarda il video|iscriviti al canale).{0,50}', _testo, re.I)
if SOC and _yt:
    PROBLEMI.append('ebook social che cita YouTube o il video: ' + ' / '.join(x.strip() for x in _yt[:3]))
try:
    subprocess.run(f"cd {OUT} && pdftoppm -r 70 -jpeg -f 1 -l 1 ebook.pdf q_cop && pdftoppm -r 60 -jpeg -f 3 -l 4 ebook.pdf q_pag", shell=True, check=True)
    imgs = sorted(glob.glob(f'{OUT}/q_*.jpg'))
    cont = [{'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/jpeg', 'data': base64.b64encode(open(f, 'rb').read()).decode()}} for f in imgs]
    cont.append({'type': 'text', 'text': f'Sei il controllo qualita\' di un ebook a pagamento ({CAN}, payoff «{PAYOFF}»). La prima immagine e\' la copertina, le altre pagine interne. '
                 'Controlla: testi in italiano corretto e senza errori; nessuna parola in inglese; nessun testo tagliato o sovrapposto; titolo chiaro; '
                 'nessuna ripetizione inutile; illustrazioni senza scritte, loghi o difetti (mani, volti, corpi); impaginazione pulita e professionale. '
                 'SONO SCELTE DI DESIGN VOLUTE, NON difetti (non segnalarle): la parola «ebook» (anche ripetuta), il bollino rotondo che copre un angolo dell\'illustrazione, '
                 'il nome del brand con il suo payoff in alto (vale per tutti gli ebook del brand, anche se il tema e\' diverso), i 3 riquadri numerici, '
                 'i «primi risultati» in un tempo piu\' breve della durata del percorso (es. 2 settimane dentro un piano di 21 o 30 giorni), '
                 'parole entrate nell\'italiano (smart working, freelance, online, app, ETF), lo stile semplice a cartone del personaggio (es. KAO calvo con viso semplice), '
                 'scelte di font. Segnala SOLO errori veri che un cliente pagante noterebbe: scritte o lettere dentro le illustrazioni, sezioni vuote, testo tagliato o '
                 'sovrapposto a altro testo, errori di italiano, frasi in inglese, numeri che si contraddicono davvero, corpi/mani/volti deformi. '
                 'Rispondi SOLO con OK oppure con DIFETTI: elenco breve dei problemi trovati.'})
    _r = ''
    for _t in range(3):   # 5 dic: risposta vuota = si riprova (mai approvare senza aver letto un esito)
        req = urllib.request.Request('https://api.anthropic.com/v1/messages', method='POST', data=json.dumps({'model': 'claude-sonnet-5-5', 'max_tokens': 3000,
              'messages': [{'role': 'user', 'content': cont}]}).encode(),
              headers={'x-api-key': E('ANTHROPIC_API_KEY', ''), 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
        _j = json.loads(urllib.request.urlopen(req, timeout=180).read())
        _r = ''.join(x.get('text', '') for x in _j['content'] if x.get('type') == 'text').strip()
        if _r:
            break
        log('controllo finale vuoto, riprovo', _j.get('stop_reason'), [x.get('type') for x in _j['content']])
    log('CONTROLLO FINALE:', _r[:600])
    if not _r or re.search(r'DIFETT[OI]\W{0,4}:', _r.upper()):
        PROBLEMI.append('controllo finale: ' + _r[:300])
    for f in imgs: os.remove(f)
except Exception as e:
    PROBLEMI.append('controllo finale non eseguito: ' + str(e)[:100])
if PROBLEMI:
    json.dump({'esito': 'DA RIVEDERE', 'problemi': PROBLEMI}, open(f'{OUT}/scheda.json', 'w'), ensure_ascii=False, indent=1)
    log('EBOOK BLOCCATO (non esce):', ' | '.join(PROBLEMI)); sys.exit(1)
pag = subprocess.run(['pdfinfo', f'{OUT}/ebook.pdf'], capture_output=True, text=True).stdout
json.dump({'tipo': 'APPROFONDIMENTO' if AP else 'CAMBIAMENTO', 'titolo': P['titolo'], 'sottotitolo': P['sottotitolo'], 'promessa': P['promessa'], 'video': TIT, 'spesa': spesa,
           'totale_dollari': round(sum(x[2] for x in spesa), 2), 'pagine': re.search(r'Pages:\s+(\d+)', pag).group(1) if 'Pages' in pag else '?'},
          open(f'{OUT}/scheda.json', 'w'), ensure_ascii=False, indent=1)
log('EBOOK PRONTO', P['titolo'], '| pagine', re.search(r'Pages:\s+(\d+)', pag).group(1) if 'Pages' in pag else '?', '| spesa $', round(sum(x[2] for x in spesa), 2))
