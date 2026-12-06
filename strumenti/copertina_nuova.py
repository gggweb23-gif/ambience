#!/usr/bin/env python3
"""RIFAI SOLO L'ILLUSTRAZIONE DI COPERTINA di ebook gia' fatti (6 dic 2026, Giorgio: «sempre la stessa posa, sembra lo stesso ebook:
deve essere una collana; il personaggio fa l'azione piu' coerente con il titolo, mostrato a risultato raggiunto, sempre in forma positiva»).
Stesso stile e stesso controllo difetti di ebook.py (Sonnet per la copertina). Uscita: release 'social' -> cop_illustr_<nome>.jpg (immagine pubblica di copertina).
Env: BRAND (cartella in brand/ e personaggi/), LISTA = JSON [{"nome": ..., "scena": "..."}], FAL_KEY, ANTHROPIC_API_KEY, TENTATIVI (3)."""
import base64, json, os, re, subprocess, time, urllib.request

E = os.environ.get
B = E('BRAND'); BR = json.load(open(f'brand/{B}/ebook.json'))
RIF = open(f'personaggi/{B}/rif.jpg', 'rb').read()
RIF64 = base64.b64encode(RIF).decode()
OUT = '/tmp/cop'; os.makedirs(OUT, exist_ok=True)
STILE = (f"Same character as in the reference image: {BR['personaggio']}. EXACTLY the same design, proportions, head size, colors and outfit as the reference "
         "(never taller, never shorter, never a longer neck, never chibi), thick clean black outlines, same 2D hand-drawn cartoon style as the reference. "
         "Vivid, saturated, warm colors with strong contrast, crisp sharp lines, bright daylight; never washed-out or blurry. Clean and professional book cover illustration, emotionally strong. "
         "The WHOLE scene is drawn in the same 2D hand-drawn cartoon style with thick black outlines: never photographic, never realistic. "
         "Exactly two arms, two hands, two legs, no text, no letters, no watermark. ")
FINE = (' Centered composition, character large and fully visible, shown once only. She looks fit, beautiful, happy and confident: the result is already reached. '
        'Dynamic pose specific to this activity: NEVER standing still facing the viewer, NEVER hands on hips. '
        'Absolutely no text, letters, numbers, words or logos anywhere. Do NOT draw calendars, clocks, screens, signs, posters, labels or books with titles.')


def http(url, data=None, headers=None, t=300):
    r = urllib.request.Request(url, data=json.dumps(data).encode() if data is not None else None, headers=headers or {}, method='POST' if data is not None else 'GET')
    return json.loads(urllib.request.urlopen(r, timeout=t).read())


def fal(dati):
    H = {'Authorization': 'Key ' + E('FAL_KEY', ''), 'Content-Type': 'application/json'}
    inv = http('https://queue.fal.run/fal-ai/nano-banana-2/edit', dati, H)
    for _ in range(120):
        s = http(inv['status_url'], headers=H)
        if s.get('status') == 'COMPLETED':
            return http(inv['response_url'], headers=H)
        time.sleep(5)
    raise RuntimeError('fal: tempo scaduto')


def difetti(f):
    b64 = base64.b64encode(open(f, 'rb').read()).decode(); c = BR['controllo']
    j = http('https://api.anthropic.com/v1/messages', {'model': 'claude-sonnet-5-5', 'max_tokens': 1500, 'messages': [{'role': 'user', 'content': [
        {'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/jpeg', 'data': RIF64}},
        {'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/jpeg', 'data': b64}},
        {'type': 'text', 'text': f'Image 1 is the reference of the character ({c}). Image 2 is a new cartoon book cover illustration. Strict quality check of image 2. '
         'Answer DIFETTO: <short reason> at the first problem, otherwise OK. 0) the character clearly present, same 2D cartoon style? 1) drawn more than once? '
         '2) any readable text, letters, numbers or logos anywhere? 3) body without head, extra or missing arms/hands/legs/fingers, merged bodies, deformed face or objects? '
         '4) clearly off model (longer neck, stretched body, different outfit colors)? 5) is she standing still with hands on hips facing the viewer? (= DIFETTO). '
         'The pose is expected to differ from image 1: judge proportions relative to the pose.'}]}]},
        {'x-api-key': E('ANTHROPIC_API_KEY', ''), 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    r = ''.join(x.get('text', '') for x in j['content'] if x.get('type') == 'text').strip()
    return r if re.search(r'DIFETT[OI]\W{0,4}:', r.upper()) else ''


ko = 0
for x in json.loads(E('LISTA')):
    f = f"{OUT}/cop_illustr_{x['nome']}.jpg"; ok = False
    for t in range(int(E('TENTATIVI') or 3)):
        r = fal({'prompt': STILE + 'Scene: ' + x['scena'] + '.' + FINE, 'image_urls': ['data:image/jpeg;base64,' + RIF64],
                 'aspect_ratio': '4:3', 'resolution': '2K', 'output_format': 'jpeg', 'num_images': 1})
        urllib.request.urlretrieve(r['images'][0]['url'], f)
        d = difetti(f)
        print(x['nome'], 'tentativo', t + 1, 'OK' if not d else d[:160], flush=True)
        if not d:
            ok = True; break
    if ok:
        subprocess.run(['gh', 'release', 'upload', 'social', f, '--clobber', '-R', E('GITHUB_REPOSITORY')], check=True)
        print('PRONTA', x['nome'], flush=True)
    else:
        ko += 1; print('NON RIUSCITA', x['nome'], flush=True)
print('immagini fal stimate $', round(0.12 * 3 * len(json.loads(E('LISTA'))), 2), '(massimo)')
raise SystemExit(1 if ko else 0)
