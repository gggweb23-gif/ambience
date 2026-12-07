#!/usr/bin/env python3
"""7 dic 2026 (Giorgio): libri in italiano su Amazon.it con «e-commerce» nel titolo: quanti sono, parole piu' usate, angoli d'attacco.
Apify junglee~amazon-crawler sulle ricerche amazon.it (Libri + Kindle), tetto di spesa BUDGET $. Poi Claude Haiku: lingua + raggruppamento.
Uscita: strategia/amazon/<nome>.json"""
import collections, json, os, re, urllib.error, urllib.parse, urllib.request
E = os.environ.get
TOK, BUD, NOME = E('APIFY_TOKEN', '').strip(), E('BUDGET', '2').strip(), E('NOME', 'ecommerce')
PAROLE = [p.strip() for p in E('PAROLE', 'e-commerce|ecommerce').split('|')]
urls = []
for p in PAROLE:
    for rep in ('stripbooks', 'digital-text'):
        urls.append({'url': f'https://www.amazon.it/s?k={urllib.parse.quote(p)}&i={rep}'})
inp = {'categoryOrProductUrls': urls, 'maxItemsPerStartUrl': int(E('MAX', '400')), 'scrapeProductDetails': False}  # 7 dic: le pagine prodotto vengono bloccate e la ricerca gira a vuoto; bastano i risultati di ricerca
import time
u = f'https://api.apify.com/v2/acts/junglee~amazon-crawler/runs?token={TOK}&maxTotalChargeUsd={BUD}'
if E('RIUSA', '').strip() == 'si':   # riprende l'ultima ricerca gia' pagata, senza lanciarne (e pagarne) un'altra
    run = json.loads(urllib.request.urlopen(f'https://api.apify.com/v2/acts/junglee~amazon-crawler/runs?token={TOK}&desc=1&limit=1', timeout=60).read())['data']['items'][0]
    print('riuso la ricerca', run['id'], run['status'])
else:
    try:
        run = json.loads(urllib.request.urlopen(urllib.request.Request(u, data=json.dumps(inp).encode(), headers={'content-type': 'application/json'}), timeout=120).read())['data']
    except urllib.error.HTTPError as e:
        print('APIFY ERRORE', e.code, e.read()[:1500].decode('utf-8', 'replace')); raise
rid, ds = run['id'], run['defaultDatasetId']
print('ricerca Apify', rid)
for _ in range(0 if E('RIUSA', '').strip() == 'si' else 360):   # fino a 60 minuti
    try: st = json.loads(urllib.request.urlopen(f'https://api.apify.com/v2/actor-runs/{rid}?token={TOK}', timeout=60).read())['data']
    except Exception as e: print('stato non letto', e); time.sleep(10); continue
    if st['status'] not in ('READY', 'RUNNING'): break
    time.sleep(10)
st = json.loads(urllib.request.urlopen(f'https://api.apify.com/v2/actor-runs/{rid}?token={TOK}', timeout=120).read())['data']
if st['status'] in ('READY', 'RUNNING'):   # si prende quello che ha gia' raccolto e si ferma la spesa
    urllib.request.urlopen(urllib.request.Request(f'https://api.apify.com/v2/actor-runs/{rid}/abort?token={TOK}', data=b'', method='POST'), timeout=60)
    print('ricerca fermata (raccolto abbastanza, niente altra spesa)')
    st = json.loads(urllib.request.urlopen(f'https://api.apify.com/v2/actor-runs/{rid}?token={TOK}', timeout=120).read())['data']
print('stato', st['status'], 'costo $', st.get('usageTotalUsd'))
items = json.loads(urllib.request.urlopen(f'https://api.apify.com/v2/datasets/{ds}/items?token={TOK}&clean=true', timeout=300).read())
print('righe', len(items))
if not items:
    try: print('LOG APIFY (fine):', urllib.request.urlopen(f'https://api.apify.com/v2/actor-runs/{rid}/log?token={TOK}', timeout=60).read().decode('utf-8','replace')[-3000:])
    except Exception as e: print('log non letto', e)
    raise SystemExit('NESSUN RISULTATO: niente analisi (mai inventare dati)')
lib = {}
for a in items:
    t = (a.get('title') or '').strip(); asin = a.get('asin') or a.get('originalAsin')
    if not t: continue
    k = re.sub(r'\W+', ' ', t.lower()).strip()[:90]
    r = lib.setdefault(k, {'titolo': t, 'link': a.get('url'), 'prezzo': (a.get('price') or {}).get('value') if isinstance(a.get('price'), dict) else a.get('price'),
                           'stelle': a.get('stars'), 'recensioni': a.get('reviewsCount'), 'autore': a.get('author') or a.get('brand'), 'formati': set()})
    r['formati'].add('kindle' if 'digital-text' in (a.get('input') or a.get('categoryUrl') or '') else 'libro')
lista = [dict(v, formati=sorted(v['formati'])) for v in lib.values()]
con = [x for x in lista if re.search(r'e[\s-]?commerce', x['titolo'], re.I)]
print('titoli unici', len(lista), 'con e-commerce nel titolo', len(con))


def claude(prompt, mx=4000):
    req = urllib.request.Request('https://api.anthropic.com/v1/messages', method='POST', data=json.dumps({
        'model': 'claude-haiku-4-5-20251001', 'max_tokens': mx, 'messages': [{'role': 'user', 'content': prompt}]}).encode(),
        headers={'x-api-key': E('ANTHROPIC_API_KEY'), 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=300).read())['content'][0]['text']


ita = []
for i in range(0, len(con), 120):
    blocco = con[i:i + 120]
    t = claude('Per ogni titolo di libro dimmi se e\' scritto in italiano. Rispondi SOLO con un array JSON di 0/1 nello stesso ordine.\n' +
               '\n'.join(f'{j}. {x["titolo"]}' for j, x in enumerate(blocco)), 1500)
    v = json.loads(t[t.index('['):t.rindex(']') + 1])
    ita += [x for x, s in zip(blocco, v) if s]
print('in italiano', len(ita))
STOP = set('di a da in con su per tra fra il lo la i gli le un una uno e ed o del della dei delle degli al alla ai alle dal dalla nel nella nei sul sulla come che non più tuo tua tuoi tue il tuo dal zero ecommerce commerce e-commerce'.split())
cont = collections.Counter(w for x in ita for w in set(re.findall(r"[a-zàèéìòù0-9]+", x['titolo'].lower())) if w not in STOP and len(w) > 2)
big = collections.Counter(b for x in ita for b in set(zip(*(lambda ws: (ws, ws[1:]))([w for w in re.findall(r"[a-zàèéìòù0-9]+", x['titolo'].lower()) if w not in STOP]))))
analisi = claude('Sei un editor. Questi sono i titoli dei libri in italiano su Amazon.it con «e-commerce» nel titolo (con recensioni). '
                 'Raggruppa i titoli in 6-10 ANGOLI/PROMESSE ricorrenti (es. «guida da zero», «Shopify/Amazon FBA», «dropshipping», «marketing», «aspetti legali/fiscali»...). '
                 'Per ogni angolo: nome, quanti titoli, 2-3 esempi, recensioni totali. Poi elenca gli SPAZI VUOTI: angoli/pubblici/promesse che nessuno usa o quasi, '
                 'adatti a un libro di chi gestisce davvero un e-commerce da 3 milioni di euro. Rispondi SOLO JSON: {"angoli":[{"nome":"","titoli":0,"esempi":[],"recensioni":0}],"vuoti":[{"angolo":"","perche":""}]}\n\n' +
                 '\n'.join(f'- {x["titolo"]} ({x["recensioni"] or 0} rec.)' for x in ita), 6000)
an = json.loads(analisi[analisi.index('{'):analisi.rindex('}') + 1])
os.makedirs('strategia/amazon', exist_ok=True)
json.dump({'ricerche': urls, 'titoli_unici': len(lista), 'con_parola': len(con), 'in_italiano': len(ita), 'parole': cont.most_common(60),
           'coppie': [[' '.join(k), v] for k, v in big.most_common(40)], 'analisi': an,
           'libri': sorted(ita, key=lambda x: -(x['recensioni'] or 0))}, open(f'strategia/amazon/{NOME}.json', 'w'), ensure_ascii=False, indent=1)
print('FATTO')
