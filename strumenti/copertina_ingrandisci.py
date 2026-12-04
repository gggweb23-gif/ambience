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
def vecchio_cartoncino(im):
    """Riquadro del cartoncino bianco gia' presente (righe/colonne con molto bianco puro nella meta' della scritta)."""
    W, Hh = im.size; px = im.load(); xa, xb = (0, int(W * .62)) if LATO == 'sinistra' else (int(W * .38), W)
    bianco = lambda x, y: min(px[x, y]) > 238
    righe = [y for y in range(Hh) if sum(bianco(x, y) for x in range(xa, xb, 4)) > (xb - xa) / 4 * .45]
    if not righe:
        return None
    y0, y1 = min(righe), max(righe)
    col = [x for x in range(xa, xb) if sum(bianco(x, y) for y in range(y0, y1, 3)) > (y1 - y0) / 3 * .6]
    return (min(col), y0, max(col), y1) if col else None


def cartoncino(im, frase, box):
    """Stesso stile di scritta_cartoncino, ma su un riquadro fisso (deve coprire del tutto il cartoncino vecchio)."""
    F = lambda k: ImageFont.truetype(ns['FONT'], k); ah = ns['altezza_righe']
    parole = frase.upper().split(); n = len(parole); best = None
    larg, alt = box[2] - box[0], box[3] - box[1]
    for m in range(1 << max(0, n - 1)):
        rr, cur = [], [parole[0]]
        for i in range(1, n):
            if m >> (i - 1) & 1: rr.append(' '.join(cur)); cur = [parole[i]]
            else: cur.append(parole[i])
        rr.append(' '.join(cur))
        if len(rr) > 4 or (len(rr) > 1 and any(len(r) <= 2 for r in rr)): continue
        lo, hi = 20, 400
        while lo < hi:
            k = (lo + hi + 1) // 2
            if max(F(k).getlength(r) for r in rr) + 2 * k * .12 <= larg and ah(F(k), rr)[2] + 2 * k * .14 <= alt: lo = k
            else: hi = k - 1
        if not best or lo > best[0]: best = (lo, rr)
    k, rr = best; f = F(k); bb, gap, ht = ah(f, rr)
    base = im.convert('RGBA'); pad = int(im.size[0] * .016)
    sh = Image.new('RGBA', base.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((box[0] + 8, box[1] + 10, box[2] + 8, box[3] + 10), radius=int(pad * 1.4), fill=(0, 0, 0, 110))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    dr = ImageDraw.Draw(base)
    dr.rounded_rectangle(box, radius=int(pad * 1.4), fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=max(4, k // 18))
    cx, y = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2 - ht / 2
    for i, (r, b) in enumerate(zip(rr, bb)):
        if i: y += gap
        dr.text((cx, y - b[1]), r, font=f, fill=(236, 0, 214), anchor='ms'); y += b[3] - b[1]
    print('font', k, 'righe', rr)
    return base.convert('RGB')


orig = Image.open(prima).convert('RGB'); W, Hh = orig.size
v = vecchio_cartoncino(orig); print('cartoncino vecchio', v)
x0, x1 = (int(W * .025), int(W * .53)) if LATO == 'sinistra' else (int(W * .47), int(W * .975))
if v:   # il nuovo copre sempre del tutto il vecchio (bordo e ombra compresi)
    x0, x1 = min(x0, v[0] - 6), max(x1, v[2] + 12)
nuova = cartoncino(orig, FRASE, (x0, int(Hh * .05), x1, int(Hh * .88)))
out = f'{R}/kao_copertine/a_mano/{VID}_grande.jpg'
nuova.save(out, quality=92)
print('anteprima', out)
if APPLICA:
    b = io.BytesIO(); nuova.save(b, 'JPEG', quality=92)
    urllib.request.urlopen(urllib.request.Request(f'https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={VID}', data=b.getvalue(),
                                                  method='POST', headers=dict(H, **{'Content-Type': 'image/jpeg'})), timeout=120)
    print('COPERTINA CARICATA su YouTube', VID)
