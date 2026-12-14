"""Studio copertine romanzi (gratis, niente Apify): provino delle copertine in cima a Contemporary,
Fake Dating, Romantic Comedy (link già salvati dal radar) + foto candidate Pexels per la nostra copertina."""
import json, os, io, requests
from PIL import Image, ImageDraw
R = 'strategia/romance'
l1 = json.load(open('strategia/kdp_radar/romance_grezzo_l1.json'))
CAT = ['Fake Dating', 'Contemporary', 'Romantic Comedy']
libri = [x for c in CAT for x in l1 if x['categoryName'] == c]
W, H, COL = 240, 360, 10
righe = (len(libri) + COL - 1) // COL
foglio = Image.new('RGB', (W * COL, (H + 30) * righe), 'white'); d = ImageDraw.Draw(foglio)
for i, x in enumerate(libri):
    try:
        u = x['thumbnailUrl'].split('._')[0] + '._SY500_.jpg'
        im = Image.open(io.BytesIO(requests.get(u, timeout=20).content)).convert('RGB')
        im.thumbnail((W - 8, H - 8)); px, py = (i % COL) * W, (i // COL) * (H + 30)
        foglio.paste(im, (px + 4, py + 4)); d.text((px + 4, py + H), f"{x['categoryName'][:12]} #{x['position']} {x['price']}"[:40], fill='black')
    except Exception as e: print('salto', x['asin'], e)
foglio.save(f'{R}/copertine_competitor.jpg', quality=85)
os.makedirs(f'{R}/foto_prova', exist_ok=True)
k = os.environ['PEXELS_API_KEY']
for q in ['elegant couple embrace evening', 'bride wedding dress back elegant', 'couple wedding suit tuxedo', 'florence italy night', 'perfume bottle luxury']:
    r = requests.get('https://api.pexels.com/v1/search', params={'query': q, 'per_page': 6, 'orientation': 'portrait'}, headers={'Authorization': k}, timeout=30).json()
    for j, p in enumerate(r.get('photos', [])):
        open(f"{R}/foto_prova/{q.split()[0]}_{q.split()[1]}_{j}_{p['id']}.jpg", 'wb').write(requests.get(p['src']['large2x'], timeout=60).content)
print('fatto')
