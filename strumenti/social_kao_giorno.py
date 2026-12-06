#!/usr/bin/env python3
"""SOCIAL KAO DEL GIORNO DOPO (4 dic 2026, Giorgio): sui social KAO ha una strategia DIVERSA da YouTube.
- Argomenti: dai Reel/post piu' virali al mondo della nicchia psicologia (scraping strategia/libreria_temi.json, kao),
  mai dai video YouTube; un contenuto virale si usa una volta sola (social/usati_kao.json).
- Ebook: NON se ne crea uno nuovo: si aggancia il piu' affine tra quelli gia' fatti per YouTube (catalogo del sito kaopsicologia.it).
- Immagini: stile bello (scena nuova con KAO identico al personaggio del canale, controllata da Claude: difetti = si rifa'),
  2 scene nuove al giorno (piano B approvato il 4 dic). Niente piu' «post immagine» (stile bocciato).
- 4 dic sera (Giorgio, confermato): OGNI GIORNO UN SOLO contenuto virale (il piu' virale non ancora usato), approfondito in 4 uscite:
  09:00 carosello (angolo 1) · 13:00 Reel parlato con voce (scene in movimento) · 17:00 carosello (angolo 2) · 20:00 Reel «pinguino» (KAO fermo, righe che compaiono, voce).
  Il giorno dopo un altro contenuto virale. Voce di KAO (quella del canale), volume -14 LUFS, musica morbida (malinconia), nome intero del brand + payoff.
Env: ANTHROPIC_API_KEY, FAL_KEY, GH_TOKEN, GIORNO (YYYY-MM-DD, vuoto = domani), SOSTITUISCI (SI = salta cio' che e' gia' in coda per quel giorno)."""
import base64, datetime as dt, glob, html, json, os, random, re, subprocess, sys, time, urllib.request
from zoneinfo import ZoneInfo

E = os.environ.get
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = E('GITHUB_REPOSITORY', 'gggweb23-gif/ambience')
ROMA = ZoneInfo('Europe/Rome')
_ora = dt.datetime.now(ROMA)   # 6 dic: GitHub ha fatto partire il giro delle 19:13 alle 00:59 -> ha preparato il 7 e saltato il 6. Dopo mezzanotte (prima delle 6) si prepara OGGI
GIORNO = (E('GIORNO') or '').strip() or (_ora + dt.timedelta(days=0 if _ora.hour < 6 else 1)).strftime('%Y-%m-%d')
G = GIORNO.replace('-', '')
OUT = f'{R}/social/out'; os.makedirs(OUT, exist_ok=True)
CODA_F = f'{R}/social/coda_kao.json'; USATI_F = f'{R}/social/usati_kao.json'
spesa = []
log = lambda *a: print(time.strftime('%H:%M:%S'), *a, flush=True)


def claude(prompt, max_tokens=12000, modello='claude-sonnet-5-5'):
    req = urllib.request.Request('https://api.anthropic.com/v1/messages', method='POST', data=json.dumps({
        'model': E('MODELLO') or modello, 'max_tokens': max_tokens, 'messages': [{'role': 'user', 'content': prompt}]}).encode(),
        headers={'x-api-key': E('ANTHROPIC_API_KEY', ''), 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    j = json.loads(urllib.request.urlopen(req, timeout=300).read()); u = j.get('usage') or {}
    spesa.append(['testi Claude', round(u.get('input_tokens', 0) * 3e-6 + u.get('output_tokens', 0) * 15e-6, 3)])
    return ''.join(x.get('text', '') for x in j['content'] if x.get('type') == 'text')


def fal(ep, d):
    h = {'Authorization': 'Key ' + E('FAL_KEY', ''), 'Content-Type': 'application/json'}
    rq = lambda u, x=None: json.load(urllib.request.urlopen(urllib.request.Request(u, data=json.dumps(x).encode() if x is not None else None, headers=h), timeout=120))
    inv = rq('https://queue.fal.run/' + ep, d)
    for _ in range(200):
        time.sleep(3)
        if rq(inv['status_url']).get('status') == 'COMPLETED':
            return rq(inv['response_url'])
    raise TimeoutError(ep)


# ---------------------------------------------------------------- 1) materiale: virali non ancora usati + catalogo ebook
usati = json.load(open(USATI_F)) if os.path.exists(USATI_F) else []
cont = json.load(open(f'{R}/strategia/libreria_temi.json'))['categorie']['kao']['contenuti']
cont = [c for c in sorted(cont, key=lambda x: -x['punteggio']) if c['link'] not in usati and len((c.get('testo') or '').strip()) > 15][:60]
if E('FONTE'):   # rifare lo stesso giorno sullo stesso contenuto virale
    cont = [c for c in json.load(open(f'{R}/strategia/libreria_temi.json'))['categorie']['kao']['contenuti'] if c['link'] == E('FONTE').strip()] or cont
cand = [{'link': c['link'], 'dove': c['piattaforma'], 'views': c['views'], 'salvataggi': c.get('salvataggi', 0), 'testo': (c.get('testo') or '')[:400]} for c in cont]
cat = json.load(urllib.request.urlopen('https://raw.githubusercontent.com/gggweb23-gif/kaopsicologia-sito/main/dati/ebook.json', timeout=60))
ebook = [{'slug': x['slug'], 'titolo': x['titolo'], 'video': x['video'], 'argomento': x.get('argomento', ''), 'nome': x['nome'], 'link': x['link']} for x in cat]
cat_t = {x['slug']: x.get('t') or {} for x in cat}
pose = sorted(os.path.basename(p)[:-4] for p in glob.glob(f'{R}/personaggi/kao/pose_belle/*.png'))   # 4 dic: KAO «bello», mai le pose vecchie
coda = json.load(open(CODA_F)) if os.path.exists(CODA_F) else []
recenti = [x.get('gancio', '') for x in coda[-30:]]

prompt = f"""Sei il social media editor di KAO PSICOLOGIA (payoff: «Psicologia dell'amore, relazioni e autostima»), personaggio KAO: omino calvo con la maglia fucsia.
Sui social KAO PSICOLOGIA prende i contenuti PIU' VIRALI AL MONDO della psicologia (in qualsiasi lingua) e li riscrive in italiano con parole nostre
(tema e angolo che hanno funzionato, MAI traduzione parola per parola). Obiettivo: vendere l'ebook collegato.

CONTENUTI VIRALI DISPONIBILI (ordinati per viralita', i primi sono i migliori):
{json.dumps(cand, ensure_ascii=False)}

EBOOK GIA' PRONTI (non se ne creano di nuovi: scegli il PIU' AFFINE al tema, quello che chi ha amato il contenuto vorrebbe davvero leggere):
{json.dumps([{k: v for k, v in x.items() if k in ('slug', 'titolo', 'video', 'argomento')} for x in ebook], ensure_ascii=False)}

GANCI GIA' USATI DI RECENTE (non ripeterli): {json.dumps(recenti, ensure_ascii=False)}

Scegli UN SOLO contenuto virale, il piu' virale in tema amore, coppia, relazioni, famiglia, autostima, emozioni (scarta comicita', meme, AI, lutto, fuori tema).
PRIMA DI SCRIVERE capisci (4 dic, Giorgio):
- il CUORE del contenuto virale: perche' ha funzionato, quale emozione o bisogno ha toccato (e' li' che ci concentriamo);
- il TIPO: DOLORE (la persona vuole passare da un punto A che fa male a un punto B: titoli e sottotitoli parlano al suo dolore e promettono il risultato B,
  l'ebook e' cio' che la aiuta a fare il viaggio da A a B) oppure APPROFONDIMENTO (non c'e' nulla da risolvere, es. chi ama i gatti: si spiega PERCHE' succede,
  con curiosita', mai inventare un dolore). Serve finezza: scegli il tipo giusto e usa le parole giuste per quel tipo.
Ogni titolo deve colpire e far capire subito di cosa parliamo e cosa ci guadagna chi legge.
CHIAREZZA (5 dic, Giorgio: «Nessuno vede quanto porti» non si capisce: porti cosa? quale peso?): ogni titolo deve nominare il SOGGETTO CONCRETO
e la situazione reale, capibile in 1 secondo da chi scorre, senza contesto. Mai metafore vaghe o parole generiche (peso, porti, tutto, qualcosa, dentro,
nessuno vede) se non dici esattamente COSA: nomina la persona e la situazione (es. «Fai tutto tu in famiglia e nessuno se ne accorge»,
«Sempre forte per gli altri, stanco per te», «Ti chiedono aiuto ma nessuno chiede come stai»). Chi legge deve pensare subito «parla di me».
Domani KAO ne parla 4 volte, ogni volta con un angolo diverso (mai ripetere le stesse frasi). Regole (brand book):
- tu al lettore, frasi brevi, parole semplici, positivo e incuriosente, mai colpevolizzante, niente diagnosi; mai «problema», «manuale», «guida»;
- ganci forti e specifici, numeri quando possibile; niente punto finale nei titoli; niente emoji nei testi delle immagini;
- le 2 scene: illustrazioni in cui KAO vive il tema in modo emotivo e chiaro (metafora capibile subito), con persone/oggetti/ambiente, mai statiche,
  sempre COERENTI con il punto B che il lettore vuole raggiungere (mai il contrario dell'obiettivo); le due scene diverse tra loro;
- i testi da dire a voce: naturali, caldi, da psicologo che parla a un amico, si chiudono SEMPRE con «Scrivi EBOOK nei commenti e ti mando il link» (EBOOK senza virgolette).

Rispondi SOLO con JSON:
{{"fonte": "link del contenuto virale scelto", "perche_virale": "1 frase: il cuore del contenuto e perche' ha funzionato", "tipo": "DOLORE oppure APPROFONDIMENTO",
  "punto_A": "come si sente/cosa vive oggi chi legge (solo se DOLORE)", "punto_B": "il risultato che vuole (DOLORE) o la scoperta che fara' (APPROFONDIMENTO)",
  "tema": "il tema in 6-10 parole", "ebook_slug": "slug dell'ebook piu' affine (quello che aiuta davvero ad arrivare al punto B)",
  "scene": ["English prompt 40-70 words, scene 1", "English prompt 40-70 words, scene 2 (different place/moment)"],
  "carosello1": {{"occhiello": "KAO PSICOLOGIA", "titolo1": "max 4 parole", "titolo2": "max 4 parole (corsivo)", "sotto": "max 14 parole: per DOLORE il risultato B che ottieni, per APPROFONDIMENTO cosa scoprirai",
     "consigli": [{{"titolo": "max 5 parole", "evidenza": "max 3 parole che CONTINUANO il titolo (mai ripetute)", "testo": "max 26 parole", "posa": "una di {pose}"}}, x3],
     "finale1": "", "finale2": ""}},
  "carosello2": {{...stessa struttura, angolo diverso (es. segnali per riconoscerlo / cosa fare / frasi da dire)...}},
  "reel_parlato": {{"voce": "testo detto da KAO, 45-60 parole, 4 frasi: gancio, due spiegazioni, chiamata all'ebook",
     "scritte": ["MAIUSCOLO max 6 parole per la frase 1", "per la frase 2", "per la frase 3", "SCRIVI \"EBOOK\" NEI COMMENTI"]}},
  "pinguino": {{"titolo": "max 9 parole, stile «Come ... (in 3 passi)»", "voce": "testo detto da KAO, 45-60 parole: introduce il titolo, dice i 3 punti in ordine, chiude con l'ebook",
     "righe": ["punto 1, max 7 parole", "punto 2", "punto 3", "Il resto nell'ebook: max 6 parole"]}},
  "commento": "primo commento: una domanda al lettore + «Scrivi EBOOK e ti mando il link in privato 👉» (max 25 parole)"}}"""
prompt += "\nIMPORTANTE: JSON valido; dentro i testi non usare mai le virgolette doppie (usa « » oppure gli apici singoli)."
for prova in range(3):   # se il JSON arriva rotto si richiede (mai pubblicare a meta')
    t = claude(prompt)
    grezzo = t[t.find('{'):t.rfind('}') + 1]
    try:
        x = json.loads(grezzo)
        if all(k in x for k in ('carosello1', 'carosello2', 'reel_parlato', 'pinguino', 'scene')): break
        log('JSON incompleto, riprovo'); continue
    except json.JSONDecodeError as e:
        try:   # di solito sono virgolette dentro i testi («Scrivi "EBOOK"»): si ripara senza rifare la richiesta
            from json_repair import repair_json
            x = json.loads(repair_json(grezzo))
            if all(k in x for k in ('carosello1', 'carosello2', 'reel_parlato', 'pinguino', 'scene')):
                log('JSON riparato'); break
            log('JSON riparato ma incompleto, riprovo')
        except Exception:
            log('JSON non valido, riprovo', str(e)[:80])
else:
    sys.exit('testi non validi dopo 3 tentativi')
# 5 dic (Giorgio): controllo chiarezza dei titoli prima di produrre (si rifanno quelli vaghi)
def _titoli(x):
    return {'carosello1': f"{x['carosello1']['titolo1']} {x['carosello1']['titolo2']}", 'carosello2': f"{x['carosello2']['titolo1']} {x['carosello2']['titolo2']}",
            'reel': x['reel_parlato']['scritte'][0], 'pinguino': x['pinguino']['titolo']}
for _g in range(2):
    _c = claude('Sei un esperto di social. Per ognuno di questi titoli di post (pubblico italiano, psicologia) rispondi se chi scorre il feed capisce in 1 secondo, '
                'senza contesto, DI CHE SITUAZIONE CONCRETA si parla (soggetto chiaro, niente metafore vaghe tipo «quanto porti», «il peso», «quello che hai dentro»). '
                'Rispondi SOLO JSON {"chiave": "OK" oppure "una versione chiara, stessa lunghezza, stesso tema"}:\n' + json.dumps(_titoli(x), ensure_ascii=False))
    try:
        _v = json.loads(_c[_c.find('{'):_c.rfind('}') + 1])
    except Exception:
        break
    _cambi = {k: v for k, v in _v.items() if isinstance(v, str) and v.strip().upper() != 'OK'}
    if not _cambi:
        break
    log('titoli poco chiari, riscritti:', _cambi)
    for k, v in _cambi.items():
        v = v.strip().rstrip('.')
        if k in ('carosello1', 'carosello2'):
            w = v.split(); m = max(1, len(w) // 2)
            x[k]['titolo1'], x[k]['titolo2'] = ' '.join(w[:m]), ' '.join(w[m:])
        elif k == 'reel':
            x['reel_parlato']['scritte'][0] = v
        elif k == 'pinguino':
            x['pinguino']['titolo'] = v
log('TEMA:', x['tema'], '| tipo', x.get('tipo'), '| cuore:', x.get('perche_virale'), '| A:', x.get('punto_A'), '| B:', x.get('punto_B'), '| fonte', x['fonte'], '| ebook', x['ebook_slug'])

# ---------------------------------------------------------------- 2) scene (KAO identico, controllo difetti)
RIF = 'https://raw.githubusercontent.com/gggweb23-gif/ambience/main/personaggi/kao/rif_bello.jpg'
RIF_B64 = base64.b64encode(open(f'{R}/kao_copertine/riferimento_kao.jpg', 'rb').read()).decode()   # KAO pulito, intero, per il controllo
STILE = ("Same character as in the reference image: KAO, bald round-headed cartoon man with peach skin, simple face with small black oval eyes, magenta long-sleeve sweater, "
         "black trousers, EXACTLY the same proportions as the reference (never taller, never shorter, SHORT neck, same head size, never chibi), thick clean black outlines, "
         "same polished 2D cartoon style as the reference with soft shading. The WHOLE scene is drawn in the same 2D cartoon style. Vivid, warm, saturated colors, crisp lines, "
         "beautiful and emotional, high quality illustration. KAO appears only once. Exactly two arms, two hands. ABSOLUTELY NO text, words or letters anywhere (not on balloons, signs, books, screens, mugs or clothes), no watermark. Vertical composition: KAO and the main action in the CENTRE of the frame, head fully visible with space above it. Scene: ")


def difetti(f):
    b64 = base64.b64encode(open(f, 'rb').read()).decode()
    req = urllib.request.Request('https://api.anthropic.com/v1/messages', method='POST', data=json.dumps({
        'model': 'claude-haiku-4-5-20251001', 'max_tokens': 150, 'messages': [{'role': 'user', 'content': [
            {'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/jpeg', 'data': RIF_B64}},
            {'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/jpeg', 'data': b64}},
            {'type': 'text', 'text': 'Image 1 is the reference of the character KAO (bald round head, peach skin, magenta sweater, black trousers). Image 2 is a new 2D cartoon illustration '
             'where KAO may be shown in any pose, size, framing or angle, also partly (e.g. from the waist up) and with other people. '
             'Your reply must be ONE line: either OK, or DIFETTO: <reason>. DIFETTO only for: 0) no bald magenta-sweater character at all; 1) KAO drawn more than once; '
             '2) ANY readable word, letter or writing anywhere, even small (balloons, signs, books, mugs); 3) body without head, extra/missing arms, hands, legs, deformed faces or objects; '
             '4) KAO off model (long neck, stretched body). Pose, framing and size in the scene are free.'}]}]}).encode(),
        headers={'x-api-key': E('ANTHROPIC_API_KEY', ''), 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    try:
        j = json.loads(urllib.request.urlopen(req, timeout=120).read())
        r = ''.join(x.get('text', '') for x in j['content'] if x.get('type') == 'text').strip()
        return r if 'DIFETTO' in r.upper() else ''
    except Exception as e:
        log('controllo non riuscito', str(e)[:80]); return ''


def scena(prompt, nome):
    for k in range(3):
        r = fal('fal-ai/nano-banana-2/edit', {'prompt': STILE + prompt, 'image_urls': [RIF], 'aspect_ratio': '9:16', 'resolution': '2K', 'output_format': 'jpeg', 'num_images': 1})
        f = f'{OUT}/{nome}.jpg'; urllib.request.urlretrieve(r['images'][0]['url'], f); spesa.append(['scena', 0.12])
        d = difetti(f)
        if not d:
            return f
        log('  scena scartata:', d[:120])
    sys.exit('scena con difetti anche al terzo tentativo: niente pubblicazione sbagliata')


def carica(f):
    subprocess.run(['gh', 'release', 'upload', 'social', f, '--clobber', '-R', REPO], check=True)


# ---------------------------------------------------------------- 3) voce, Reel, caroselli, coda
VOCE_KAO = 'glnsgBC77wt5zOYU0szz'   # la voce del canale KAO (4 dic, Giorgio: «per Kao usa la voce di Kao»)
EK = E('ELEVENLABS_API_KEY', ''); F_AN = f'{R}/ctr_test/Anton.ttf'
MUS = sorted(glob.glob(f'{R}/libreria_musica/malinconia_*.mp3'))   # psicologia: musica morbida e delicata
BRAND, PAYOFF = 'KAO PSICOLOGIA', "Psicologia dell'amore, relazioni e autostima"


def voce(testo, nome):
    req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOCE_KAO}/with-timestamps?output_format=mp3_44100_128', method='POST',
                                 data=json.dumps({'text': testo, 'model_id': 'eleven_multilingual_v2'}).encode(), headers={'xi-api-key': EK, 'Content-Type': 'application/json'})
    j = json.loads(urllib.request.urlopen(req, timeout=300).read())
    open(f'{OUT}/{nome}_g.mp3', 'wb').write(base64.b64decode(j['audio_base64']))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{OUT}/{nome}_g.mp3', '-af', 'loudnorm=I=-14:TP=-1.0:LRA=11', '-ar', '44100', f'{OUT}/{nome}.mp3'], check=True)
    a = j['alignment']; car = ''.join(a['characters'])
    return f'{OUT}/{nome}.mp3', car, a['character_start_times_seconds'], a['character_end_times_seconds'][-1]


def inizio(car, tempi, pezzo):
    i = car.find(pezzo[:25]); return tempi[i] if i >= 0 else None


def esc(t):
    return t.replace(':', '\\:').replace("'", '\u2019').replace('"', '\\"')


def scritta(t, a, b, y=300, size=66):
    return ','.join(f"drawtext=fontfile={F_AN}:text='{esc(r)}':fontsize={size}:fontcolor=0xC0177F:box=1:boxcolor=white@0.97:boxborderw=24:"
                    f"x=(w-text_w)/2:y={y + i * (size + 50)}:enable='between(t,{a:.2f},{b:.2f})'" for i, r in enumerate(t.split('|')))


def banda(fine):
    return (f"drawbox=x=0:y=ih-110:w=iw:h=110:color=0xC0177F@1:t=fill,drawtext=fontfile={F_AN}:text='{BRAND}':fontsize=44:fontcolor=white:x=50:y=h-80,"
            f"drawtext=fontfile={F_AN}:text='{esc(PAYOFF)}':fontsize=30:fontcolor=white:x=w-text_w-50:y=h-72")


def clip(img, nome, movimento):
    """Scena in movimento (Wan 2.2 turbo 720p, 0,10 $); se non riesce resta l'immagine con le scritte."""
    try:
        d = 'data:image/jpeg;base64,' + base64.b64encode(open(img, 'rb').read()).decode()
        r = fal('fal-ai/wan/v2.2-a14b/image-to-video/turbo', {'prompt': movimento, 'image_url': d, 'resolution': '720p', 'aspect_ratio': '9:16', 'acceleration': 'regular'})
        f = f'{OUT}/{nome}.mp4'; urllib.request.urlretrieve(r['video']['url'], f); spesa.append(['clip', 0.10]); return f
    except Exception as e:
        log('clip non riuscita, uso l\'immagine', str(e)[:80]); return None


def reel_parlato(rp, scene, cop, uscita):
    mp3, car, ts, dur = voce(rp['voce'], 'voce_parlato')
    frasi = [f.strip() for f in re.split(r'(?<=[.!?])\s+', rp['voce']) if f.strip()]
    t0 = [inizio(car, ts, f) or 0 for f in frasi] + [dur]
    fine = dur + 2.5; meta = (t0[2] if len(t0) > 3 else dur / 2)
    # 4 dic (Giorgio: «immagini che si fermano, frame che si ripetono»): mai loop, mai fermo immagine. Si fanno tante clip DIVERSE quante servono
    # (ognuna ~5 s, rallentata al massimo fino al 70% per riempire il suo pezzo), alternando le due scene con movimenti diversi.
    movimenti = ['the characters move naturally and expressively, slow camera push in, warm light, smooth 2D cartoon animation',
                 'gentle camera pan across the scene, characters gesture and react, smooth 2D cartoon animation',
                 'slow camera pull back revealing the scene, characters smile and interact, smooth 2D cartoon animation',
                 'close-up feeling, subtle head and hand movements, soft light changes, smooth 2D cartoon animation']
    n_cl = max(2, min(4, -(-int(dur * 10) // 55)))   # una clip ogni ~5,5 s di voce
    pezzo = dur / n_cl
    inp, fl = [], []
    for i in range(n_cl):
        sc = scene[i % len(scene)]; cl = clip(sc, f'clip{i}', movimenti[i % len(movimenti)])
        if cl:
            lento = min(1 / 0.7, max(1.0, pezzo / 5.0))
            inp += ['-i', cl]; fl.append(f"[{i}:v]setpts=PTS*{lento:.3f},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30,"
                                         f"tpad=stop_mode=clone:stop_duration=1,trim=0:{pezzo:.2f},setpts=PTS-STARTPTS[v{i}]")
        else:   # riserva: l'immagine con un lento zoom (mai ferma)
            inp += ['-framerate', '30', '-loop', '1', '-t', f'{pezzo:.2f}', '-i', sc]
            fl.append(f"[{i}:v]scale=1188:2112:force_original_aspect_ratio=increase,crop=1188:2112,zoompan=z='1+0.0008*on':d=1:s=1080x1920:fps=30,setsar=1[v{i}]")
    inp += ['-loop', '1', '-t', '2.5', '-i', cop, '-i', mp3, '-i', random.choice(MUS)]
    fl.append(f"[{n_cl}:v]scale=-2:1250,pad=1080:1920:(ow-iw)/2:140:color=0xF7F4EF,fps=30,setsar=1[v{n_cl}]")
    fl.append(''.join(f'[v{i}]' for i in range(n_cl + 1)) + f'concat=n={n_cl + 1}:v=1:a=0[vc]')
    sc_ = [scritta(rp['scritte'][k].replace('|', ' ') if k < 3 else 'SCRIVI "EBOOK"|NEI COMMENTI', t0[min(k, len(t0) - 2)], (t0[k + 1] if k < 3 and k + 1 < len(t0) else fine),
                   y=300 if k < 3 else 1480) for k in range(4)]
    fl.append('[vc]' + ','.join(sc_) + ',' + banda(fine) + ',format=yuv420p[v]')
    fl.append(f'[{n_cl + 1}:a]apad[vo];[{n_cl + 2}:a]atrim=0:{fine:.2f},volume=0.08,afade=t=out:st={fine - 1.5:.2f}:d=1.5[mu];[vo][mu]amix=inputs=2:duration=first:normalize=0[a]')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *inp, '-filter_complex', ';'.join(fl), '-map', '[v]', '-map', '[a]', '-t', f'{fine:.2f}',
                    '-c:v', 'libx264', '-crf', '19', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', uscita], check=True)


def reel_pinguino(pg, uscita):
    mp3, car, ts, dur = voce(pg['voce'], 'voce_pinguino')
    # le righe compaiono quando la voce le dice (si cerca l'inizio di ogni punto nel testo detto)
    chiavi = [r.split(':')[0][:18] for r in pg['righe']]
    tt = []
    for k in chiavi:
        v = inizio(car.lower(), ts, k.lower()); tt.append(v)
    passo = dur / 5
    tt = [v if v is not None else passo * (i + 1) for i, v in enumerate(tt)]
    tempi = [0] + tt + [dur - 3.5, dur + 2.0]
    tempi = [max(tempi[i], tempi[i - 1] + 0.6) if i else 0 for i in range(len(tempi))]
    posa = f"{R}/personaggi/kao/pose_belle/{random.choice(['spiega', 'indica', 'pollice', 'cuore'])}.png"
    FN = f'{R}/node_modules/@fontsource'
    FF = ''.join(f"@font-face{{font-family:{a};font-weight:{w};font-style:{st};src:url(file://{FN}/{d}/files/{d}-latin-{w}-{st}.woff2)}}"
                 for a, d, w, st in (('PF', 'playfair-display', 700, 'normal'), ('MS', 'montserrat', 600, 'normal'))) + f"@font-face{{font-family:AN;src:url(file://{F_AN})}}"
    righe = [f'<b>{i + 1}.</b> {html.escape(r)}' for i, r in enumerate(pg['righe'][:3])] + [f'📚 {html.escape(pg["righe"][3])}', '<span>Scrivi "EBOOK" nei commenti</span>']
    js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});"
    n = len(righe) + 1
    for k in range(n):
        h = f"""<!doctype html><meta charset=utf-8><style>{FF}*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1920px;background:#F7F4EF;position:relative;overflow:hidden;font-family:MS;color:#24201D}}
.cor{{position:absolute;inset:28px;border:2px solid #B8892F;border-radius:6px}}h1{{font-family:AN;font-weight:400;font-size:88px;line-height:1.07;text-align:center;margin:0 70px;padding-top:190px;color:#C0177F;text-transform:uppercase}}
ol{{list-style:none;margin:80px 0 0 80px;width:620px}}li{{font-family:AN;font-size:58px;line-height:1.15;margin-bottom:40px;color:#24201D}}li b{{color:#C0177F;font-weight:400}}
li span{{background:#C0177F;color:#fff;padding:8px 22px;border-radius:12px;display:inline-block}}img{{position:absolute;right:10px;bottom:150px;height:900px}}
.band{{position:absolute;left:0;right:0;bottom:0;height:110px;background:#C0177F;color:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 50px}}
.band b{{font-family:AN;font-weight:400;font-size:44px}}.band i{{font-style:normal;font-size:28px;font-weight:600}}</style><div class=cor></div>
<h1>{html.escape(pg['titolo'])}</h1><ol>{''.join(f'<li style="visibility:{"visible" if i < k else "hidden"}">{r}</li>' for i, r in enumerate(righe))}</ol>
<img src="file://{posa}"><div class=band><b>{BRAND}</b><i>{html.escape(PAYOFF)}</i></div>"""
        open(f'{OUT}/pg{k}.html', 'w').write(h); js += f"await p.goto('file://{OUT}/pg{k}.html');await p.waitForTimeout(300);await p.screenshot({{path:'{OUT}/pg{k}.png'}});"
    subprocess.run(['node', '-e', js + 'await b.close();})()'], check=True)
    inp, fl = [], []
    for k in range(n):
        inp += ['-loop', '1', '-t', f'{max(.6, tempi[k + 1] - tempi[k]):.2f}', '-i', f'{OUT}/pg{k}.png']; fl.append(f'[{k}:v]fps=30,setsar=1[v{k}]')
    fine = sum(max(.6, tempi[k + 1] - tempi[k]) for k in range(n))
    inp += ['-i', mp3, '-i', random.choice(MUS)]
    fl.append(''.join(f'[v{k}]' for k in range(n)) + f'concat=n={n}:v=1:a=0,format=yuv420p[v]')
    fl.append(f'[{n}:a]apad[vo];[{n + 1}:a]atrim=0:{fine:.2f},volume=0.08,afade=t=out:st={fine - 1.5:.2f}:d=1.5[mu];[vo][mu]amix=inputs=2:duration=first:normalize=0[a]')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *inp, '-filter_complex', ';'.join(fl), '-map', '[v]', '-map', '[a]', '-t', f'{fine:.2f}',
                    '-c:v', 'libx264', '-crf', '19', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', uscita], check=True)


if (E('SOSTITUISCI') or '').upper() == 'SI':
    for c in coda:
        if c.get('dopo', '').startswith(GIORNO) and not c.get('ig') and c.get('tipo') in ('reel', 'carosello', 'immagine'):
            c['tipo'] = 'saltato'; c['nota'] = '4 dic: sostituito (un solo contenuto virale al giorno)'
eb = next((b for b in ebook if b['slug'] == x['ebook_slug']), ebook[-1])
cop = (sorted(glob.glob(f"{R}/kao_copertine/ebook/{eb['nome']}_copertina*.jpg")) or [None])[0]
if not cop:
    sys.exit(f"copertina dell'ebook {eb['nome']} non trovata")
scene = [scena(p, f'kao_scena_{G}_{i + 1}') for i, p in enumerate(x['scene'][:2])]
base = {'video_lungo': '', 'tema': x['tema'], 'fonte_virale': x['fonte'], 'ebook': eb['link'], 'commento': x['commento'], 'ig': '', 'fb': ''}
for i, (chiave, ora) in enumerate((('carosello1', '09:00'), ('carosello2', '17:00'))):
    pref = f'{OUT}/kao_car_{G}_{i + 1}'
    for c in x[chiave]['consigli']:
        if c.get('posa') not in pose: c['posa'] = random.choice(pose)
        ev = (c.get('evidenza') or '').strip()   # 4 dic: il titolo non deve ripetere le parole in evidenza («AMATO SENTIRTI AMATO»)
        if ev and c['titolo'].lower().rstrip(' .!?').endswith(ev.lower().rstrip(' .!?')):
            c['titolo'] = c['titolo'][:len(c['titolo'].rstrip(' .!?')) - len(ev.rstrip(' .!?'))].rstrip()
        elif ev and ev.lower() in c['titolo'].lower():
            c['evidenza'] = ''
        c['posa'] = f"{R}/personaggi/kao/pose_belle/{c['posa']}.png"
    # 4 dic (Giorgio: «sempre la stessa impostazione»): l'ultima slide e' fissa per tutti i brand: L'EBOOK COMPLETO, titolo dell'ebook, un solo pulsante
    tt = cat_t.get(eb['slug']) or {}
    x[chiave]['finale1'] = tt.get('titolo1') or eb['titolo']; x[chiave]['finale2'] = tt.get('titolo2') or ''
    spc = dict(x[chiave], brand='kao', scena=scene[i], copertina=cop, uscita_prefisso=pref, fonti=f'{R}/node_modules/@fontsource')
    json.dump(spc, open(f'{OUT}/spc{i}.json', 'w'), ensure_ascii=False)
    subprocess.run(['python3', f'{R}/strumenti/carosello.py', f'{OUT}/spc{i}.json'], check=True)
    files = [f'{pref}_{k}.jpg' for k in range(1, 6)]
    for f in files: carica(f)
    coda.append(dict(base, tipo='carosello', files=[os.path.basename(f) for f in files], file=os.path.basename(files[0]),
                     gancio=f"{x[chiave]['titolo1']} {x[chiave]['titolo2']}", dopo=f'{GIORNO} {ora}'))
r1 = f'{OUT}/kao_parlato_{G}.mp4'; reel_parlato(x['reel_parlato'], scene, cop, r1); carica(r1)
coda.append(dict(base, tipo='reel', file=os.path.basename(r1), gancio=x['reel_parlato']['scritte'][0], titolo=x['reel_parlato']['scritte'][0].capitalize(), dopo=f'{GIORNO} 13:00'))
r2 = f'{OUT}/kao_pinguino_{G}.mp4'; reel_pinguino(x['pinguino'], r2); carica(r2)
coda.append(dict(base, tipo='reel', file=os.path.basename(r2), gancio=x['pinguino']['titolo'].upper(), titolo=x['pinguino']['titolo'], dopo=f'{GIORNO} 20:00'))
usati.append(x['fonte'])
log('PRONTO', GIORNO, '| tema', x['tema'], '| ebook', eb['titolo'])
if (E('SOSTITUISCI') or '').upper() == 'SI':   # 5 dic: rifacendo oggi, cio' che e' gia' passato non si ripubblica
    _ora = dt.datetime.now(ZoneInfo('Europe/Rome')).strftime('%Y-%m-%d %H:%M')
    for c in coda:
        if c.get('dopo', '') <= _ora and not c.get('ig') and c.get('tipo') in ('reel', 'carosello') and c.get('tema') == x['tema']:
            c['tipo'] = 'saltato'; c['nota'] = 'rifatto in giornata: orario gia passato'
json.dump(coda, open(CODA_F, 'w'), ensure_ascii=False, indent=1)
json.dump(usati, open(USATI_F, 'w'), ensure_ascii=False, indent=1)
print('SPESA $', round(sum(s[-1] for s in spesa), 2), spesa)
