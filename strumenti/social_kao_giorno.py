#!/usr/bin/env python3
"""SOCIAL KAO DEL GIORNO DOPO (4 dic 2026, Giorgio): sui social KAO ha una strategia DIVERSA da YouTube.
- Argomenti: dai Reel/post piu' virali al mondo della nicchia psicologia (scraping strategia/libreria_temi.json, kao),
  mai dai video YouTube; un contenuto virale si usa una volta sola (social/usati_kao.json).
- Ebook: NON se ne crea uno nuovo: si aggancia il piu' affine tra quelli gia' fatti per YouTube (catalogo del sito kaopsicologia.it).
- Immagini: stile bello (scena nuova con KAO identico al personaggio del canale, controllata da Claude: difetti = si rifa'),
  2 scene nuove al giorno (piano B approvato il 4 dic). Niente piu' «post immagine» (stile bocciato).
- Piano del giorno: 09:00 carosello A, 13:00 Reel B, 17:00 carosello B, 20:00 Reel A (+ Storie e primo commento da social_pubblica.py).
Env: ANTHROPIC_API_KEY, FAL_KEY, GH_TOKEN, GIORNO (YYYY-MM-DD, vuoto = domani), SOSTITUISCI (SI = salta cio' che e' gia' in coda per quel giorno)."""
import base64, datetime as dt, glob, json, os, random, subprocess, sys, time, urllib.request
from zoneinfo import ZoneInfo

E = os.environ.get
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = E('GITHUB_REPOSITORY', 'gggweb23-gif/ambience')
ROMA = ZoneInfo('Europe/Rome')
GIORNO = (E('GIORNO') or '').strip() or (dt.datetime.now(ROMA) + dt.timedelta(days=1)).strftime('%Y-%m-%d')
G = GIORNO.replace('-', '')
OUT = f'{R}/social/out'; os.makedirs(OUT, exist_ok=True)
CODA_F = f'{R}/social/coda_kao.json'; USATI_F = f'{R}/social/usati_kao.json'
spesa = []
log = lambda *a: print(time.strftime('%H:%M:%S'), *a, flush=True)


def claude(prompt, max_tokens=6000, modello='claude-sonnet-5-5'):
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
cand = [{'link': c['link'], 'dove': c['piattaforma'], 'views': c['views'], 'salvataggi': c.get('salvataggi', 0), 'testo': (c.get('testo') or '')[:400]} for c in cont]
cat = json.load(urllib.request.urlopen('https://raw.githubusercontent.com/gggweb23-gif/kaopsicologia-sito/main/dati/ebook.json', timeout=60))
ebook = [{'slug': x['slug'], 'titolo': x['titolo'], 'video': x['video'], 'argomento': x.get('argomento', ''), 'nome': x['nome'], 'link': x['link']} for x in cat]
pose = sorted(os.path.basename(p)[:-4] for p in glob.glob(f'{R}/personaggi/kao/pose/*.png'))
coda = json.load(open(CODA_F)) if os.path.exists(CODA_F) else []
recenti = [x.get('gancio', '') for x in coda[-30:]]

prompt = f"""Sei il social media editor di KAO Psicologia (payoff: «Psicologia dell'amore, relazioni e autostima»), personaggio KAO: omino calvo con la maglia fucsia.
Sui social KAO pubblica contenuti ispirati ai contenuti PIU' VIRALI AL MONDO della nicchia psicologia (in qualsiasi lingua), riscritti in italiano con parole nostre
(si prende il tema e l'angolo che ha funzionato, MAI la traduzione parola per parola). Obiettivo: vendere l'ebook collegato.

CONTENUTI VIRALI DISPONIBILI (ordinati per viralita', i primi sono i migliori):
{json.dumps(cand, ensure_ascii=False)}

EBOOK GIA' PRONTI (non se ne creano di nuovi: per ogni tema scegli il PIU' AFFINE, quello che chi ha amato il post vorrebbe davvero leggere):
{json.dumps([{k: v for k, v in x.items() if k in ('slug', 'titolo', 'video', 'argomento')} for x in ebook], ensure_ascii=False)}

GANCI GIA' USATI DI RECENTE (non ripeterli): {json.dumps(recenti, ensure_ascii=False)}

Scegli i 2 contenuti virali migliori per domani: in tema amore, coppia, relazioni, famiglia, autostima, emozioni (scarta comicita', meme, AI, lutto,
contenuti offensivi o fuori tema) e diversi tra loro. Per ciascuno prepara un Reel e un carosello. Regole di scrittura (brand book KAO):
- tu al lettore, frasi brevi, parole semplici, positivo e incuriosente, mai colpevolizzante, niente diagnosi; mai le parole «problema», «manuale», «guida»;
- ganci forti, specifici, con numeri quando possibile; niente punto finale nei titoli; niente emoji nei testi delle immagini.
- la scena: un'illustrazione in cui KAO vive il tema in modo emotivo e chiaro (metafora capibile subito), con persone/oggetti/ambiente, mai statica;
  sempre COERENTE con il punto B che il lettore vuole raggiungere (mai mostrare il contrario dell'obiettivo).

Rispondi SOLO con JSON:
{{"temi": [ {{
  "fonte": "link del contenuto virale scelto",
  "tema": "il tema in 6-10 parole",
  "ebook_slug": "slug dell'ebook piu' affine",
  "scena": "English prompt, 40-70 words: what KAO does, where, with whom, the emotion; vivid, no text in the image",
  "reel": {{"gancio": "MAIUSCOLO, max 7 parole", "punti": ["max 8 parole", "max 8 parole", "max 8 parole"]}},
  "carosello": {{"occhiello": "KAO PSICOLOGIA", "titolo1": "max 4 parole", "titolo2": "max 4 parole (in corsivo)", "sotto": "max 14 parole",
     "consigli": [{{"titolo": "max 5 parole", "evidenza": "max 3 parole (in colore)", "testo": "max 26 parole", "posa": "una di {pose}"}}, x3],
     "finale1": "max 5 parole sull'ebook", "finale2": "max 6 parole (in corsivo)"}},
  "commento": "primo commento: una domanda al lettore + «Scrivi EBOOK e ti mando il link in privato 👉» (max 25 parole)"
}}, {{...}} ]}}"""
t = claude(prompt)
temi = json.loads(t[t.find('{'):t.rfind('}') + 1])['temi'][:2]
for x in temi:
    log('TEMA:', x['tema'], '| fonte', x['fonte'], '| ebook', x['ebook_slug'])

# ---------------------------------------------------------------- 2) scene (KAO identico, controllo difetti)
RIF = 'https://raw.githubusercontent.com/gggweb23-gif/ambience/main/personaggi/kao/rif_bello.jpg'
RIF_B64 = base64.b64encode(urllib.request.urlopen(RIF, timeout=60).read()).decode()
STILE = ("Same character as in the reference image: KAO, bald round-headed cartoon man with peach skin, simple face with small black oval eyes, magenta long-sleeve sweater, "
         "black trousers, EXACTLY the same proportions as the reference (never taller, never shorter, SHORT neck, same head size, never chibi), thick clean black outlines, "
         "same polished 2D cartoon style as the reference with soft shading. The WHOLE scene is drawn in the same 2D cartoon style. Vivid, warm, saturated colors, crisp lines, "
         "beautiful and emotional, high quality illustration. KAO appears only once. Exactly two arms, two hands, no text, no letters, no watermark. Scene: ")


def difetti(f):
    b64 = base64.b64encode(open(f, 'rb').read()).decode()
    req = urllib.request.Request('https://api.anthropic.com/v1/messages', method='POST', data=json.dumps({
        'model': 'claude-haiku-4-5-20251001', 'max_tokens': 150, 'messages': [{'role': 'user', 'content': [
            {'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/jpeg', 'data': RIF_B64}},
            {'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/jpeg', 'data': b64}},
            {'type': 'text', 'text': 'Image 1 is the reference of the character KAO (bald round head, magenta sweater). Image 2 is a new cartoon illustration. '
             'Answer DIFETTO: <reason> at the first problem, otherwise OK. 0) KAO missing or drawn in a different style; 1) KAO drawn more than once; '
             '2) readable text or letters anywhere; 3) body without head, extra/missing arms, hands, legs, deformed faces or objects; '
             '4) KAO off model (long neck, stretched body). Pose, framing and size in the scene are free.'}]}]}).encode(),
        headers={'x-api-key': E('ANTHROPIC_API_KEY', ''), 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    try:
        j = json.loads(urllib.request.urlopen(req, timeout=120).read())
        r = ''.join(x.get('text', '') for x in j['content'] if x.get('type') == 'text').strip()
        return '' if r.upper().startswith('OK') else r
    except Exception as e:
        log('controllo non riuscito', str(e)[:80]); return ''


def scena(prompt, nome):
    for k in range(3):
        r = fal('fal-ai/nano-banana-2/edit', {'prompt': STILE + prompt, 'image_urls': [RIF], 'aspect_ratio': '4:5', 'resolution': '2K', 'output_format': 'jpeg', 'num_images': 1})
        f = f'{OUT}/{nome}.jpg'; urllib.request.urlretrieve(r['images'][0]['url'], f); spesa.append(['scena', 0.12])
        d = difetti(f)
        if not d:
            return f
        log('  scena scartata:', d[:120])
    sys.exit('scena con difetti anche al terzo tentativo: niente pubblicazione sbagliata')


def carica(f):
    subprocess.run(['gh', 'release', 'upload', 'social', f, '--clobber', '-R', REPO], check=True)


# ---------------------------------------------------------------- 3) Reel + carosello per ogni tema, in coda
if (E('SOSTITUISCI') or '').upper() == 'SI':
    for x in coda:
        if x.get('dopo', '').startswith(GIORNO) and not x.get('ig') and x.get('tipo') in ('reel', 'carosello', 'immagine'):
            x['tipo'] = 'saltato'; x['nota'] = '4 dic: sostituito dai contenuti dai virali social'
orari = [('09:00', '20:00'), ('17:00', '13:00')]   # (carosello, Reel) del tema A e del tema B
musiche = sorted(glob.glob(f'{R}/libreria_musica/curiosita_*.mp3'))
for i, x in enumerate(temi):
    eb = next((b for b in ebook if b['slug'] == x['ebook_slug']), ebook[-1])
    cop = (sorted(glob.glob(f"{R}/kao_copertine/ebook/{eb['nome']}_copertina*.jpg")) or [None])[0]
    if not cop:
        sys.exit(f"copertina dell'ebook {eb['nome']} non trovata")
    sc = scena(x['scena'], f'kao_scena_{G}_{i + 1}')
    pref = f'{OUT}/kao_car_{G}_{chr(97 + i)}'
    spc = dict(x['carosello'], brand='kao', scena=sc, copertina=cop, uscita_prefisso=pref, fonti=f'{R}/node_modules/@fontsource')
    json.dump(spc, open(f'{OUT}/spc{i}.json', 'w'), ensure_ascii=False)
    subprocess.run(['python3', f'{R}/strumenti/carosello.py', f'{OUT}/spc{i}.json'], check=True)
    files = [f'{pref}_{k}.jpg' for k in range(1, 6)]
    reel = f'{OUT}/kao_pers_{G}_{chr(97 + i)}.mp4'
    spr = {'scena': sc, 'copertina': cop, 'gancio': x['reel']['gancio'], 'punti': x['reel']['punti'], 'brand': 'KAO PSICOLOGIA',
           'primario': '#C0177F', 'fondo': '#F7F4EF', 'ink': '#24201D', 'musica': random.choice(musiche), 'uscita': reel}
    json.dump(spr, open(f'{OUT}/spr{i}.json', 'w'), ensure_ascii=False)
    subprocess.run(['python3', f'{R}/strumenti/reel_personaggio.py', f'{OUT}/spr{i}.json'], check=True)
    for f in files + [reel]:
        carica(f)
    oc, orl = orari[i]
    base = {'video_lungo': '', 'tema': x['tema'], 'fonte_virale': x['fonte'], 'ebook': eb['link'], 'commento': x['commento'], 'ig': '', 'fb': ''}
    coda.append(dict(base, tipo='carosello', files=[os.path.basename(f) for f in files], file=os.path.basename(files[0]),
                     gancio=f"{x['carosello']['titolo1']} {x['carosello']['titolo2']}", dopo=f'{GIORNO} {oc}'))
    coda.append(dict(base, tipo='reel', file=os.path.basename(reel), gancio=x['reel']['gancio'], titolo=x['reel']['gancio'].capitalize(), dopo=f'{GIORNO} {orl}'))
    usati.append(x['fonte'])
    log('PRONTO tema', i + 1, '| carosello', oc, '| Reel', orl, '| ebook', eb['titolo'])
json.dump(coda, open(CODA_F, 'w'), ensure_ascii=False, indent=1)
json.dump(usati, open(USATI_F, 'w'), ensure_ascii=False, indent=1)
print('SPESA $', round(sum(s[-1] for s in spesa), 2), spesa)
