#!/usr/bin/env python3
"""SCHEDA CONCORRENTI (6 dic 2026, Giorgio: da fare sempre, per ogni settore e brand nuovo): per ogni concorrente
- inserzioni ATTIVE oggi nella Libreria Meta (Italia), da quando e' attiva la piu' vecchia (= da quanto vende), formati, link pubblicizzati;
- cosa vende sul suo sito: elenco prodotti con link esatto e prezzo (WooCommerce: API pubblica dei prodotti; Shopify: /products.json;
  altri: pagine pubblicizzate + sitemap). Env: APIFY_TOKEN, BUDGET_USD. Uscita: strategia/concorrenti.json"""
import json, os, re, sys, time, urllib.parse, urllib.request
sys.argv = [sys.argv[0]]
src = open(os.path.join(os.path.dirname(__file__), 'annunci_ricerca.py')).read().split("OUT = 'strategia/annunci_ricerca.json'")[0]
exec(src)
N = 50; BUDGET = float(os.environ.get('BUDGET_USD') or 2)
C = json.load(open('strategia/concorrenti_elenco.json'))
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0) Chrome/124 Safari/537.36'}


def get(u, t=25):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read(3_000_000).decode('utf-8', 'ignore')


def prodotti(sito):
    base = '{0.scheme}://{0.netloc}'.format(urllib.parse.urlparse(sito)); out = []
    try:   # WooCommerce Store API (pubblica)
        for pg in range(1, 4):
            j = json.loads(get(f'{base}/wp-json/wc/store/v1/products?per_page=100&page={pg}'))
            if not j: break
            for p in j:
                pr = p.get('prices', {}); m = int(pr.get('currency_minor_unit', 2) or 2)
                out.append({'nome': re.sub('<[^>]+>', '', p.get('name', '')), 'link': p.get('permalink'),
                            'prezzo': (int(pr['price']) / 10 ** m) if pr.get('price') else None, 'valuta': pr.get('currency_code')})
        if out: return 'WooCommerce', out
    except Exception:
        pass
    try:   # Shopify
        j = json.loads(get(f'{base}/products.json?limit=250'))
        for p in j.get('products', []):
            v = (p.get('variants') or [{}])[0]
            out.append({'nome': p['title'], 'link': f"{base}/products/{p['handle']}", 'prezzo': float(v.get('price') or 0), 'valuta': ''})
        if out: return 'Shopify', out
    except Exception:
        pass
    return None, out


def prezzi_pagina(u):
    try:
        h = get(u)
    except Exception as e:
        return {'link': u, 'errore': str(e)[:60]}
    t = re.search(r'<title[^>]*>(.*?)</title>', h, re.S | re.I)
    pz = re.findall(r'(?:€\s?|&euro;\s?)(\d{1,4}(?:[.,]\d{2})?)|(\d{1,4}(?:[.,]\d{2})?)\s?(?:€|&euro;|EUR\b)', h)
    pz = sorted({float((a or b).replace('.', '').replace(',', '.')) if ',' in (a or b) else float(a or b) for a, b in pz} - {0.0})
    return {'link': u, 'titolo': re.sub(r'\s+', ' ', t.group(1)).strip()[:120] if t else '', 'prezzi_visti': pz[:8]}


spesa, out = 0.0, []
for c in C:
    r = {'nome': c['nome'], 'settore': c['settore']}
    if spesa + N * PREZZO <= BUDGET:
        v = apify(url('IT', c['query'])); spesa += len(v) * PREZZO
        mie = [pulisci(a, 'IT', c['query']) for a in v]
        mie = [x for x in mie if c['pagina'].lower() in (x['pagina'] or '').lower()]
        gg = [x['giorni_attiva'] for x in mie if x['giorni_attiva'] is not None]
        r.update({'inserzioni_attive': len(mie), 'giorni_piu_vecchia': max(gg) if gg else None, 'formati': sorted({x['formato'] for x in mie}),
                  'link_pubblicizzati': sorted({x['link'].split('?')[0] for x in mie if x['link']}),
                  'esempi_id': [x['id'] for x in sorted(mie, key=lambda x: -(x['giorni_attiva'] or 0))[:3]]})
    pf, pr = prodotti(c['sito'])
    r['piattaforma_negozio'] = pf; r['prodotti'] = pr[:60]
    r['pagine_pubblicizzate'] = [prezzi_pagina(u) for u in (r.get('link_pubblicizzati') or [c['sito']])[:8] if u.startswith('http')]
    out.append(r)
    log(c['nome'], '| attive', r.get('inserzioni_attive'), '| giorni', r.get('giorni_piu_vecchia'), '| prodotti', len(pr), pf, '| spesa $', round(spesa, 2))
json.dump(out, open('strategia/concorrenti.json', 'w'), ensure_ascii=False, indent=1)
log('FATTO spesa $', round(spesa, 2))
