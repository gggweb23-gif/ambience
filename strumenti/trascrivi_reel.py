#!/usr/bin/env python3
"""TRASCRIZIONE DEI REEL VIRALI (4 dic 2026, Giorgio: «quando ci sono reel parlati, copiamoli esattamente con la voce in italiano»).
Per ogni link (Instagram o TikTok) prende il video con Apify (pochi centesimi), lo scarica e lo trascrive con faster-whisper sul runner (gratis).
Env: LINK (separati da virgola), APIFY_TOKEN. Scrive strategia/trascrizioni/<id>.json (testo, lingua, durata, segmenti con i tempi)."""
import json, os, re, subprocess, urllib.error, urllib.request
E = os.environ.get
TOK = (E('APIFY_TOKEN') or '').strip()
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = f'{R}/strategia/trascrizioni'; os.makedirs(OUT, exist_ok=True)


def apify(actor, inp, maxusd=0.3):
    u = f'https://api.apify.com/v2/acts/{actor}/run-sync-get-dataset-items?token={TOK}&maxTotalChargeUsd={maxusd}'
    try:
        return json.load(urllib.request.urlopen(urllib.request.Request(u, data=json.dumps(inp).encode(), headers={'Content-Type': 'application/json'}), timeout=300))
    except urllib.error.HTTPError as e:
        print('APIFY ERRORE', e.code, e.read()[:600]); raise


from faster_whisper import WhisperModel
modello = WhisperModel('small', device='cpu', compute_type='int8')
for link in [x.strip() for x in (E('LINK') or '').split(',') if x.strip()]:
    if 'tiktok.com' in link:
        it = apify('clockworks~tiktok-scraper', {'postURLs': [link], 'shouldDownloadVideos': True, 'resultsPerPage': 1})
        v = it[0]; vurl = (v.get('mediaUrls') or [None])[0] or v.get('videoMeta', {}).get('downloadAddr'); testo_post = v.get('text', '')
    else:
        it = apify('apify~instagram-scraper', {'directUrls': [link], 'resultsType': 'posts', 'resultsLimit': 1})
        v = it[0]; vurl = v.get('videoUrl'); testo_post = v.get('caption', '')
    pid = re.sub(r'\W+', '_', link.rstrip('/').split('/')[-1])
    if not vurl:
        print('NESSUN VIDEO (forse un carosello di foto):', link); json.dump({'link': link, 'video': False, 'didascalia': testo_post}, open(f'{OUT}/{pid}.json', 'w'), ensure_ascii=False, indent=1); continue
    urllib.request.urlretrieve(vurl, '/tmp/v.mp4')
    pcm = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', '/tmp/v.mp4', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True, check=True).stdout
    import numpy as np
    seg, info = modello.transcribe(np.frombuffer(pcm, np.int16).astype(np.float32) / 32768, vad_filter=True)   # audio gia' decodificato (niente PyAV)
    seg = [{'da': round(s.start, 2), 'a': round(s.end, 2), 'testo': s.text.strip()} for s in seg]
    d = {'link': link, 'video': True, 'lingua': info.language, 'durata': round(info.duration, 1), 'testo': ' '.join(s['testo'] for s in seg), 'segmenti': seg, 'didascalia': testo_post}
    json.dump(d, open(f'{OUT}/{pid}.json', 'w'), ensure_ascii=False, indent=1)
    print('==', link, d['lingua'], d['durata'], 's\n', d['testo'][:3000])
