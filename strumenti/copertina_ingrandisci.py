#!/usr/bin/env python3
"""INGRANDISCI LA SCRITTA DI UNA COPERTINA KAO (4 dic 2026, Giorgio: «fai la scritta un po' piu' grande che si veda meglio da mobile»).
Prende la copertina attuale da YouTube, ci mette sopra un cartoncino nuovo (stesso stile approvato: bianco, bordo nero, ombra, testo magenta Anton)
piu' grande, che copre del tutto quello vecchio, nella meta' della copertina dove stava la scritta: il personaggio resta scoperto.
La funzione del cartoncino e' presa identica da copertine_cinema_kao.py (stessa resa delle altre copertine).
APPLICA=NO -> salva solo l'anteprima in kao_copertine/a_mano/<id>_grande.jpg; APPLICA=SI -> la carica anche su YouTube.
La copertina vecchia resta salvata in kao_copertine/originali/<id>_prima_ingrandimento.jpg (per tornare indietro).
Env: VIDEO_ID, FRASE, LATO (sinistra|destra), APPLICA, YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN_KAO."""
import ast, io, json, os, unicodedata, urllib.parse, urllib.request
from PIL import Image, ImageDraw, ImageFilter, ImageFont

E = os.environ.get
VID, FRASE, LATO = E('VIDEO_ID').strip(), E('FRASE').strip(), (E('LATO') or 'sinistra').strip()
APPLICA = (E('APPLICA') or 'NO').strip().upper() == 'SI'
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

src = open(f'{R}/copertine_cinema_kao.py').read()
ns = {'Image': Image, 'ImageDraw': ImageDraw, 'ImageFilter': ImageFilter, 'ImageFont': ImageFont, 'unicodedata': unicodedata,
      'FONT': f'{R}/ctr_test/Anton.ttf', 'MAG_TESTO': (236, 0, 214), 'ARIA_X': .12, 'ARIA_Y': .09, 'log': print}
for n in ast.parse(src).body:
    if isinstance(n, ast.FunctionDef) and n.name in ('scritta_cartoncino', 'altezza_righe'):
        exec(compile(ast.Module([n], []), 'copertine_cinema_kao.py', 'exec'), ns)

tk = json.load(urllib.request.urlopen(urllib.request.Request('https://oauth2.googleapis.com/token', data=urllib.parse.urlencode({
    'client_id': E('YT_CLIENT_ID'), 'client_secret': E('YT_CLIENT_SECRET'), 'refresh_token': E('YT_REFRESH_TOKEN_KAO'),
    'grant_type': 'refresh_token'}).encode()), timeout=60))['access_token']
H = {'Authorization': 'Bearer ' + tk}
th = json.load(urllib.request.urlopen(urllib.request.Request(
    f'https://www.googleapis.com/youtube/v3/videos?part=snippet&id={VID}', headers=H), timeout=60))['items'][0]['snippet']['thumbnails']
url = (th.get('maxres') or th.get('standard') or th.get('high'))['url']
im = Image.open(io.BytesIO(urllib.request.urlopen(url, timeout=60).read())).convert('RGB')
if im.size != (1280, 720):
    im = im.resize((1280, 720), Image.LANCZOS)
os.makedirs(f'{R}/kao_copertine/originali', exist_ok=True); os.makedirs(f'{R}/kao_copertine/a_mano', exist_ok=True)
prima = f'{R}/kao_copertine/originali/{VID}_prima_ingrandimento.jpg'
if not os.path.exists(prima):
    im.save(prima, quality=95)
nuova = ns['scritta_cartoncino'](Image.open(prima).convert('RGB'), FRASE, LATO)
out = f'{R}/kao_copertine/a_mano/{VID}_grande.jpg'
nuova.save(out, quality=92)
print('anteprima', out)
if APPLICA:
    b = io.BytesIO(); nuova.save(b, 'JPEG', quality=92)
    urllib.request.urlopen(urllib.request.Request(f'https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={VID}', data=b.getvalue(),
                                                  method='POST', headers=dict(H, **{'Content-Type': 'image/jpeg'})), timeout=120)
    print('COPERTINA CARICATA su YouTube', VID)
