#!/usr/bin/env python3
"""Scarica il testo (sottotitoli) dei video di un canale, per capire di cosa parlano (1 dic 2026: ebook problema o approfondimento).
Env: VIDEO_IDS (separati da virgola), CANALE, YT_*. Uscita: /tmp/testi/<id>.txt (il workflow la cifra)."""
import json, os, urllib.parse, urllib.request
E = os.environ.get
tk = json.load(urllib.request.urlopen(urllib.request.Request('https://oauth2.googleapis.com/token', data=urllib.parse.urlencode({
    'client_id': E('YT_CLIENT_ID'), 'client_secret': E('YT_CLIENT_SECRET'), 'refresh_token': E('YT_REFRESH_TOKEN_' + (E('CANALE') or 'KAO')),
    'grant_type': 'refresh_token'}).encode()), timeout=60))['access_token']
H = {'Authorization': 'Bearer ' + tk}
os.makedirs('/tmp/testi', exist_ok=True)
for v in E('VIDEO_IDS').split(','):
    v = v.strip()
    cs = json.load(urllib.request.urlopen(urllib.request.Request('https://www.googleapis.com/youtube/v3/captions?part=snippet&videoId=' + v, headers=H), timeout=60)).get('items', [])
    cs.sort(key=lambda c: (c['snippet'].get('language', '')[:2] != 'it', c['snippet'].get('trackKind') == 'asr'))
    ok = False
    for c in cs:
        try:
            srt = urllib.request.urlopen(urllib.request.Request(f"https://www.googleapis.com/youtube/v3/captions/{c['id']}?tfmt=srt", headers=H), timeout=60).read().decode('utf-8', 'ignore')
            t = ' '.join(r for r in srt.splitlines() if r.strip() and not r.strip().isdigit() and '-->' not in r)
            open(f'/tmp/testi/{v}.txt', 'w').write(t); print(v, 'testo', len(t), 'caratteri'); ok = True; break
        except Exception as e:
            print(v, 'traccia non scaricata', str(e)[:80])
    if not ok:
        print(v, 'NESSUN TESTO', len(cs), 'tracce')
