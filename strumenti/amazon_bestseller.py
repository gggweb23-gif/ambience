#!/usr/bin/env python3
"""BESTSELLER AMAZON.IT PER COPERTINE E TITOLI (14 dic 2026, Giorgio: «guarda su Amazon i libri piu' venduti della categoria:
stile grafico, immagini, titoli; copiamo lo stile che ha dimostrato di vincere e mescoliamo i titoli con le parole Google Ads»).
14 dic: la lettura diretta da GitHub risponde 503 -> Apify junglee/amazon-crawler (ok di Giorgio, tetto TETTO_USD, default 0,50 $ in tutto).
Uscita: strategia/amazon_bestseller/<brand>.json (titolo, autore, recensioni, stelle, copertina) e <brand>.jpg (provino copertine)."""
import html, io, json, os, re, time, urllib.parse, urllib.request
from PIL import Image, ImageDraw
Q = {'valeria': ['dimagrire camminando', 'dimagrire'],
     'massimo': ['curriculum vitae', 'colloquio di lavoro'],
     'lorenzo': ['educazione finanziaria', 'risparmiare soldi'],
     'augusto': ['stoicismo', 'disciplina abitudini'],
     'valeria_pilates': ['pilates a casa', 'pilates per principianti']}   # 2 ricerche a voce: spesa ~0,05 $ l'una
# 14 dic 2026 (Giorgio: «bisogna capire sempre l'argomento e fare l'analisi su quello»): si tengono solo i libri il cui titolo
# parla dell'argomento (via romanzi e libri fuori tema, es. «Viaggio al termine della notte» uscito per «colloquio di lavoro»).
ARGOMENTO = {'valeria': ['dimagr', 'peso', 'dieta', 'digiuno', 'camminat', 'camminare', 'pancia', 'fitness', 'allenament', 'metabol', 'grasso', 'tai chi', 'pilates'],
             'massimo': ['curriculum', ' cv', 'colloquio', 'lavoro', 'carriera', 'selezion', 'assun', 'linkedin', 'stipendio', 'recruit', 'concors'],
             'lorenzo': ['soldi', 'denaro', 'risparm', 'invest', 'finanz', 'ricc', 'economi', 'budget', 'debit', 'rendit', 'borsa', 'kakebo'],
             'augusto': ['stoic', 'disciplin', 'abitudin', 'mente', 'mindset', 'aurelio', 'seneca', 'epitteto', 'filosof', 'volont', 'habits', 'fermarti', 'pensieri', 'se stesso', 'brevità della vita', 'lucilio', 'marco aurelio'],
             'valeria_pilates': ['pilates']}
def in_tema(brand, titolo):
    t = ' ' + (titolo or '').lower()
    return any(k in t for k in ARGOMENTO.get(brand, [''])) if brand in ARGOMENTO else True
H = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36',
     'Accept-Language': 'it-IT,it;q=0.9', 'Accept': 'text/html,application/xhtml+xml'}
OUT = 'strategia/amazon_bestseller'; os.makedirs(OUT, exist_ok=True)
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=40).read()
TOK = (os.environ.get('APIFY_TOKEN') or '').strip()
def apify(q, n=15):
    u = ('https://api.apify.com/v2/acts/junglee~amazon-crawler/run-sync-get-dataset-items?token=' + TOK +
         '&timeout=540&maxTotalChargeUsd=' + os.environ.get('TETTO_QUERY', '0.08'))
    dati = {'categoryOrProductUrls': [{'url': 'https://www.amazon.it/s?i=stripbooks&k=' + urllib.parse.quote(q)}],
            'maxItemsPerStartUrl': n, 'scrapeProductDetails': False, 'proxyCountry': 'AUTO_SELECT_PROXY_COUNTRY'}
    r = json.load(urllib.request.urlopen(urllib.request.Request(u, data=json.dumps(dati).encode(),
                  headers={'Content-Type': 'application/json'}, method='POST'), timeout=600))
    out = []
    for pos, x in enumerate(r, 1):
        out.append({'ricerca': q, 'pos': pos, 'asin': x.get('asin'), 'titolo': x.get('title'),
                    'autore': x.get('author') or x.get('brand'), 'recensioni': int(x.get('reviewsCount') or 0),
                    'stelle': x.get('stars'), 'prezzo': (x.get('price') or {}).get('value') if isinstance(x.get('price'), dict) else x.get('price'),
                    'copertina': x.get('thumbnailImage') or (x.get('highResolutionImages') or [None])[0], 'url': x.get('url')})
    return out
for brand, qs in Q.items():
    if os.environ.get('BRAND') and brand not in os.environ['BRAND'].split(','):
        continue
    libri, visti = [], set()
    if os.environ.get('SOLO_FOGLI'):   # rifa' solo i provini dai json gia' salvati (gratis)
        libri = json.load(open(f'{OUT}/{brand}.json')); qs = []
    for q in qs:
        if TOK:
            try:
                for l in apify(q):
                    if l['asin'] and l['asin'] not in visti and l['titolo']:
                        visti.add(l['asin']); libri.append(l)
                print(brand, q, 'apify ok', len(libri))
            except Exception as e:
                print(brand, q, 'apify errore', str(e)[:150])
            continue
        u = 'https://www.amazon.it/s?i=stripbooks&k=' + urllib.parse.quote(q)
        try:
            t = get(u).decode('utf-8', 'ignore')
        except Exception as e:
            print(brand, q, 'errore', e); continue
        if 'captcha' in t.lower()[:5000] or 'validateCaptcha' in t:
            print(brand, q, 'CAPTCHA'); time.sleep(5); continue
        blocchi = t.split('data-component-type="s-search-result"')[1:]
        for pos, b in enumerate(blocchi[:16], 1):
            asin = re.search(r'data-asin="(\w+)"', b) or re.search(r'/dp/(\w{10})', b)
            tit = re.search(r'<h2[^>]*aria-label="([^"]+)"', b) or re.search(r'<h2[^>]*>.*?<span[^>]*>([^<]+)</span>', b, re.S)
            img = re.search(r'class="s-image"[^>]*src="([^"]+)"', b) or re.search(r'src="([^"]+)"[^>]*class="s-image"', b)
            rec = re.search(r'aria-label="([\d.]+) (?:valutazioni|voti)', b) or re.search(r'>\(?([\d.]+)\)?</span></a></span>', b)
            stel = re.search(r'([\d,]+) su 5 stelle', b)
            if not tit or not asin or asin.group(1) in visti or 'Sponsorizzat' in b[:3000]:
                continue
            visti.add(asin.group(1))
            libri.append({'ricerca': q, 'pos': pos, 'asin': asin.group(1), 'titolo': html.unescape(tit.group(1)).strip(),
                          'recensioni': int(rec.group(1).replace('.', '')) if rec else 0, 'stelle': stel.group(1) if stel else None,
                          'copertina': img.group(1) if img else None})
        print(brand, q, len(blocchi), 'risultati'); time.sleep(3)
    fuori = [l['titolo'] for l in libri if not in_tema(brand, l['titolo'])]
    if fuori:
        print(brand, 'fuori tema tolti:', len(fuori), fuori[:6])
    libri = [l for l in libri if in_tema(brand, l['titolo'])]
    libri.sort(key=lambda x: (-x['recensioni'], x['pos']))
    json.dump(libri, open(f'{OUT}/{brand}.json', 'w'), ensure_ascii=False, indent=1)
    for l in libri:   # copertina dall'ASIN (indirizzo pubblico delle immagini Amazon), gratis
        l['copertina'] = l.get('copertina') or (f"https://images-na.ssl-images-amazon.com/images/P/{l['asin']}.01.LZZZZZZZ.jpg" if l.get('asin') else None)
    json.dump(libri, open(f'{OUT}/{brand}.json', 'w'), ensure_ascii=False, indent=1)
    top = [l for l in libri if l['copertina']][:24]
    W, Hh, c = 200, 300, 6
    foglio = Image.new('RGB', (W * c, (Hh + 40) * ((len(top) + c - 1) // c or 1)), 'white'); d = ImageDraw.Draw(foglio)
    for i, l in enumerate(top):
        try:
            im = Image.open(io.BytesIO(get(l['copertina']))).convert('RGB')
            if im.width < 20: raise ValueError('immagine vuota')
            im.thumbnail((W - 10, Hh - 10)); x, y = (i % c) * W, (i // c) * (Hh + 40)
            foglio.paste(im, (x + (W - im.width) // 2, y + 5)); d.text((x + 6, y + Hh + 4), f"{i+1}. {l['recensioni']} rec.", fill='black')
        except Exception as e:
            print('img', e)
    foglio.save(f'{OUT}/{brand}.jpg', quality=88)
    print(brand, 'libri', len(libri)); [print('  ', l['recensioni'], '|', l['titolo'][:110]) for l in libri[:25]]
