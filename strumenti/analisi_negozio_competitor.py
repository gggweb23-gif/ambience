#!/usr/bin/env python3
"""1 dic 2026 (Giorgio, ebook): per gli ultimi video lunghi di un canale competitor guarda se nella descrizione e nel commento
fissato del canale c'e' un link al negozio, e quale prodotto (un ebook diverso per ogni video?). Solo lettura (chiave API YouTube)."""
import json, os, re, urllib.parse, urllib.request
E = os.environ.get
K = E('YT_API_KEY_RADAR') or E('YT_API_KEY_NOTIZIE')
g = lambda p, **q: json.load(urllib.request.urlopen('https://www.googleapis.com/youtube/v3/' + p + '?' + urllib.parse.urlencode(dict(q, key=K)), timeout=60))
CANALE = E('CANALE_ID') or 'UCAUv6KvqEEXpriK9sNC63dA'
up = g('channels', part='contentDetails', id=CANALE)['items'][0]['contentDetails']['relatedPlaylists']['uploads']
ids, tok = [], None
while len(ids) < int(E('QUANTI') or 60):
    r = g('playlistItems', part='contentDetails', playlistId=up, maxResults=50, **({'pageToken': tok} if tok else {}))
    ids += [x['contentDetails']['videoId'] for x in r['items']]; tok = r.get('nextPageToken')
    if not tok: break
vv = []
for i in range(0, len(ids), 50):
    vv += g('videos', part='snippet,contentDetails,statistics', id=','.join(ids[i:i + 50]))['items']
def sec(d):
    m = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', d); return sum(int(x or 0) * k for x, k in zip(m.groups(), (3600, 60, 1)))
LINK = re.compile(r'https?://[^\s]*(?:tienda|gumroad|hotmart|payhip|shop)[^\s]*', re.I)
for v in [v for v in vv if sec(v['contentDetails']['duration']) >= 180]:
    desc = LINK.findall(v['snippet'].get('description', ''))
    fiss = []
    try:
        c = g('commentThreads', part='snippet', videoId=v['id'], maxResults=5, order='relevance')
        for t in c.get('items', []):
            s = t['snippet']['topLevelComment']['snippet']
            if s.get('authorChannelId', {}).get('value') == CANALE:
                fiss += LINK.findall(s.get('textOriginal', ''))
    except Exception as e:
        fiss = ['commenti chiusi/errore']
    print(f"{v['snippet']['publishedAt'][:10]} | {int(v['statistics'].get('viewCount', 0)):>7} | {v['snippet']['title'][:60]} | DESC {sorted(set(desc))} | COMMENTO {sorted(set(fiss))}")
