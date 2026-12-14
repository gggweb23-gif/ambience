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
                    'shouldDownloadCovers': False, 'shouldDownloadSlideshowImages': False, 'shouldDownloadSubtitles': False}, 0.45)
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


def main():
    if E('SONDA'):
        b = R.api('acts/junglee~amazon-reviews-scraper/builds/default')['data']
        sch = b.get('inputSchema') and json.loads(b['inputSchema']) or b.get('actorDefinition', {}).get('input', {})
        print('== recensioni', json.dumps(sch.get('properties', {}), ensure_ascii=False)[:2500]); return
    if E('FASE', 'tiktok') == 'tiktok':
        tiktok()
    print(f'spesa ~{R.SPESO[0]:.2f} $')


if __name__ == '__main__':
    main()
