#!/usr/bin/env python3
"""COMMENTI SOTTO I VIDEO (1 dic 2026, Giorgio): leggere i commenti per rispondere agganciandosi a cio' che ha scritto la persona
e invitarla ad approfondire con il manuale (rimando al commento fissato). Due modi:
- MODO=LEGGI: VIDEO_IDS separati da virgola -> /tmp/commenti/<id>.json (il workflow lo cifra)
- MODO=RISPONDI: RISPOSTE = JSON [{"parent": id_commento, "testo": "..."}] -> pubblica le risposte dal canale
Env: CANALE, YT_*"""
import json, os, sys, urllib.parse, urllib.request
E = os.environ.get
tk = json.load(urllib.request.urlopen(urllib.request.Request('https://oauth2.googleapis.com/token', data=urllib.parse.urlencode({
    'client_id': E('YT_CLIENT_ID'), 'client_secret': E('YT_CLIENT_SECRET'), 'refresh_token': E('YT_REFRESH_TOKEN_' + (E('CANALE') or 'KAO')),
    'grant_type': 'refresh_token'}).encode()), timeout=60))['access_token']
H = {'Authorization': 'Bearer ' + tk}
def yt(p, **q):
    return json.load(urllib.request.urlopen(urllib.request.Request('https://www.googleapis.com/youtube/v3/' + p + '?' + urllib.parse.urlencode(q), headers=H), timeout=60))
me = yt('channels', part='id', mine='true')['items'][0]['id']
if (E('MODO') or 'LEGGI').upper() == 'LEGGI':
    os.makedirs('/tmp/commenti', exist_ok=True)
    for v in E('VIDEO_IDS').split(','):
        out, tok = [], None
        while True:
            q = dict(part='snippet,replies', videoId=v.strip(), maxResults=100, order='time', textFormat='plainText')
            if tok: q['pageToken'] = tok
            r = yt('commentThreads', **q)
            for t in r.get('items', []):
                s = t['snippet']['topLevelComment']['snippet']
                risposte = [x['snippet'] for x in t.get('replies', {}).get('comments', [])]
                out.append({'id': t['id'], 'autore': s.get('authorDisplayName'), 'nostro': s.get('authorChannelId', {}).get('value') == me,
                            'data': s.get('publishedAt'), 'like': s.get('likeCount'), 'testo': s.get('textDisplay'),
                            'risposto_da_noi': any(x.get('authorChannelId', {}).get('value') == me for x in risposte), 'n_risposte': t['snippet'].get('totalReplyCount')})
            tok = r.get('nextPageToken')
            if not tok or len(out) >= 1000: break
        json.dump(out, open(f'/tmp/commenti/{v.strip()}.json', 'w'), ensure_ascii=False, indent=0)
        print(v, 'commenti', len(out), '| di altri', sum(1 for c in out if not c['nostro']), '| gia risposti da noi', sum(1 for c in out if c['risposto_da_noi']))
else:
    for x in json.loads(E('RISPOSTE')):
        body = json.dumps({'snippet': {'parentId': x['parent'], 'textOriginal': x['testo']}}).encode()
        r = json.load(urllib.request.urlopen(urllib.request.Request('https://www.googleapis.com/youtube/v3/comments?part=snippet', data=body,
                                                                    headers=dict(H, **{'Content-Type': 'application/json'}), method='POST'), timeout=60))
        print('RISPOSTA PUBBLICATA', x['parent'], r.get('id'))
