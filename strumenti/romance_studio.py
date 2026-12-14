#!/usr/bin/env python3
"""STUDIO ROMANZI ROSA (14 dic 2026, Giorgio: macchina romanzi, passi 2-3).
TIKTOK: video organici #BookTok Italia sui tropi dei sottogeneri candidati (esclusi sponsorizzati: isAd / isSponsored).
RECENSIONI: recensioni buone e cattive dei primi libri dei sottogeneri candidati (cosa amano, cosa manca).
SONDA=1: stampa lo schema di input dell'attore recensioni (gratis). Tetto: TETTO_USD."""
import collections, json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kdp_radar as R
E = os.environ.get
OUT = 'strategia/romance'; os.makedirs(OUT, exist_ok=True)
R.TETTO = float(E('TETTO_USD', '1'))
TAG = {'sport': ['sportromance', 'hockeyromance'], 'fake_dating': ['fakedating', 'matrimoniodiconvenienza'],
       'medical': ['medicalromance'], 'dark': ['darkromance', 'mafiaromance'], 'generale': ['booktokitalia', 'romanceitaliani', 'libriromance']}


def tiktok():
    tags = sorted({t for v in TAG.values() for t in v})
    righe = R.corri('clockworks~tiktok-scraper', {'hashtags': tags, 'resultsPerPage': int(E('N_TAG', '25')), 'shouldDownloadVideos': False,
                    'shouldDownloadCovers': False, 'shouldDownloadSlideshowImages': False, 'shouldDownloadSubtitles': False}, 0.5)
    json.dump(righe, open(f'{OUT}/tiktok_grezzo.json', 'w'), ensure_ascii=False)
    org = [x for x in righe if not (x.get('isAd') or x.get('isSponsored') or x.get('isPaidPartnership'))]
    print('video letti:', len(righe), '| organici:', len(org), '| sponsorizzati esclusi:', len(righe) - len(org))
    agg = {}
    for x in org:
        hs = [h.get('name', '').lower() for h in (x.get('hashtags') or []) if isinstance(h, dict)]
        for k, v in TAG.items():
            if any(t in hs or t in (x.get('searchHashtag', {}) or {}).get('name', '') for t in v):
                a = agg.setdefault(k, {'video': 0, 'views': 0, 'top': []}); a['video'] += 1; a['views'] += x.get('playCount') or 0
                a['top'].append({'views': x.get('playCount') or 0, 'testo': (x.get('text') or '')[:220], 'link': x.get('webVideoUrl'),
                                 'hashtag': hs[:12], 'n_hashtag': len(hs)})
    for a in agg.values():
        a['top'] = sorted(a['top'], key=lambda t: -t['views'])[:6]
    json.dump(agg, open(f'{OUT}/tiktok_tropi.json', 'w'), ensure_ascii=False, indent=1)
    for k, a in sorted(agg.items(), key=lambda kv: -kv[1]['views']):
        print(f"== {k}: {a['video']} video organici, {a['views']:,} views totali")
        for t in a['top'][:3]:
            print('   ', f"{t['views']:,}", t['testo'][:120].replace('\n', ' '))


SOTTO = {'Romance - Dark Romance': 'dark', 'Romance - Fake Dating': 'fake_dating', 'Romance - Sport': 'sport', 'Romance - Medical': 'medical'}


def claude(testo):
    import urllib.request
    r = urllib.request.Request('https://api.anthropic.com/v1/messages', data=json.dumps({'model': 'claude-haiku-4-5-20251001', 'max_tokens': 1500,
        'messages': [{'role': 'user', 'content': testo}]}).encode(), headers={'x-api-key': E('ANTHROPIC_API_KEY'), 'anthropic-version': '2023-06-01',
        'content-type': 'application/json'})
    out = json.load(urllib.request.urlopen(r, timeout=180))
    t = ''.join(c.get('text', '') for c in out.get('content', []) if c.get('type') == 'text')
    return json.loads(t[t.find('{'):t.rfind('}') + 1])


def recensioni():
    rad = json.load(open('strategia/kdp_radar/2026-12-14_romance.json'))['categorie']
    nomi = {}
    for c in rad:
        k = next((v for n, v in SOTTO.items() if c['nome'].endswith(n.split(' - ')[1]) or c['nome'] == n), None)
        if k:
            for l in c['libri'][:5]:
                if l.get('url'):
                    nomi[l['url']] = (k, l['titolo'], l['prezzo'])
    urls = [{'url': u} for u in nomi]
    print('libri da leggere:', len(urls))
    rec = R.corri('junglee~amazon-reviews-scraper', {'productUrls': urls, 'maxReviews': 30, 'sort': 'helpful', 'includeGdprSensitive': False}, 0.5)
    json.dump(rec, open(f'{OUT}/recensioni_grezzo.json', 'w'), ensure_ascii=False)
    per = collections.defaultdict(list)
    for x in rec:
        u = x.get('productUrl') or x.get('url') or ''
        a = re.search(r'/dp/(\w{10})', u); a = a.group(1) if a else x.get('asin') or x.get('productAsin')
        k = next((v[0] for kk, v in nomi.items() if a and a in kk), None)
        if k:
            per[k].append({'stelle': x.get('ratingScore') or x.get('rating'), 'titolo': (x.get('reviewTitle') or '')[:120], 'testo': (x.get('reviewDescription') or x.get('text') or '')[:600]})
    print({k: len(v) for k, v in per.items()})
    sintesi = {}
    for k, v in per.items():
        sintesi[k] = claude('Sei un editor di romanzi rosa per il mercato italiano. Queste sono recensioni Amazon dei bestseller del sottogenere «' + k + '». '
                            'Riassumi in italiano, senza copiare frasi: cosa AMANO le lettrici (4-5 stelle) da replicare, cosa NON va o manca (1-3 stelle) da migliorare, '
                            'e 3 idee di angolo nuovo per una nostra serie. Solo JSON: {"amano": [max 6], "manca": [max 6], "angoli": [3]}\n' + json.dumps(v, ensure_ascii=False)[:60000])
        print('==', k, json.dumps(sintesi[k], ensure_ascii=False)[:900])
    json.dump(sintesi, open(f'{OUT}/recensioni_sintesi.json', 'w'), ensure_ascii=False, indent=1)


def main():
    if E('SONDA'):
        b = R.api('acts/junglee~amazon-reviews-scraper/builds/default')['data']
        sch = b.get('inputSchema') and json.loads(b['inputSchema']) or b.get('actorDefinition', {}).get('input', {})
        print('== recensioni', json.dumps(sch.get('properties', {}), ensure_ascii=False)[:2500]); return
    if E('FASE', 'tiktok') == 'tiktok':
        tiktok()
    elif E('FASE') == 'recensioni':
        recensioni()
    print(f'spesa ~{R.SPESO[0]:.2f} $')


if __name__ == '__main__':
    main()
