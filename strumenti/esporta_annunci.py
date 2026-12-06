#!/usr/bin/env python3
"""ESPORTA TUTTE LE INSERZIONI di una o piu' categorie della mappa (6 dic 2026, Giorgio: «dammi il link di tutte le sponsorizzate
che hai rilevato, le porto in un altro progetto»). Gratis: rilegge da Apify le ricerche gia' pagate.
Env: SETTORI (es. ecommerce,ecommerce_coaching). Uscita: strategia/mappa/annunci_<settori>.json + .csv"""
import csv, json, os, sys, urllib.request
_d = os.path.dirname(os.path.abspath(__file__))
exec(open(f'{_d}/mappa_settori.py').read().split('spesa, mappa, chiavi_viste = 0.0, {}, None')[0])
SETT = (os.environ.get('SETTORI') or 'ecommerce,ecommerce_coaching').split(',')
URLP = lambda pid: ('https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=IT&view_all_page_id='
                    + pid + '&search_type=page&media_type=all')
C = cache()
righe, viste = [], set()


def aggiungi(a, st, origine):
    x = pulisci(a, 'IT', '')
    if not x['id'] or x['id'] in viste:
        return
    viste.add(x['id'])
    righe.append({'categoria': st, 'venditore': x['pagina'], 'origine': origine, 'giorni_attiva': x['giorni_attiva'], 'formato': x['formato'],
                  'piattaforme': ','.join(x['piattaforme']) if isinstance(x['piattaforme'], list) else x['piattaforme'],
                  'titolo': x['titolo'], 'testo': x['testo'][:600], 'cta': x['cta'], 'destinazione': x['link'],
                  'libreria': 'https://www.facebook.com/ads/library/?id=' + x['id']})


for st in SETT:
    try:
        d = json.load(open(f'strategia/mappa/{st}.json'))
    except FileNotFoundError:   # primi lanci: psicologia, fitness, lavoro stanno in mappa_settori.json
        d = {'venditori': json.load(open('strategia/mappa_settori.json'))['settori'][st]}
    nomi = {r['pagina'] for r in d['venditori']}
    for q in RICERCHE.get(st, []):        # tutte le inserzioni trovate con le parole della categoria
        ds = C.get((url('IT', q), False))
        if ds:
            for a in json.loads(urllib.request.urlopen(f'https://api.apify.com/v2/datasets/{ds}/items?token={TOK}&clean=true', timeout=120).read()):
                if (g(a, 'pageName', 'snapshot.pageName') or '') in nomi:
                    aggiungi(a, st, 'ricerca: ' + q)
    for r in d['venditori']:              # tutte le inserzioni attive delle pagine misurate
        ds = C.get((URLP(r['page_id']), True))
        if ds:
            for a in json.loads(urllib.request.urlopen(f'https://api.apify.com/v2/datasets/{ds}/items?token={TOK}&clean=true', timeout=120).read()):
                aggiungi(a, st, 'pagina del venditore')
nome = 'annunci_' + '_'.join(SETT)
json.dump(righe, open(f'strategia/mappa/{nome}.json', 'w'), ensure_ascii=False, indent=1)
with open(f'strategia/mappa/{nome}.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(righe[0].keys()) if righe else ['vuoto']); w.writeheader(); w.writerows(righe)
log('FATTO', len(righe), 'inserzioni', nome)
