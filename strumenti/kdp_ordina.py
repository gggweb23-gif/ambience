"""Riordina la coda Amazon KDP (strategia/kdp_coda.json): prima i libri dei video con piu' visualizzazioni (2 dic 2026, Giorgio).
Lettura gratuita da YouTube (videos.list statistics, 1 unita' di quota)."""
import json, os, urllib.request, urllib.parse
E = os.environ.get
F = 'strategia/kdp_coda.json'
c = json.load(open(F))
tk = json.loads(urllib.request.urlopen(urllib.request.Request('https://oauth2.googleapis.com/token', data=urllib.parse.urlencode({
    'client_id': E('YT_CLIENT_ID'), 'client_secret': E('YT_CLIENT_SECRET'), 'refresh_token': E('YT_REFRESH_TOKEN'), 'grant_type': 'refresh_token'}).encode()), timeout=30).read())['access_token']
ids = [c['video'][n] for n in c['da_caricare'] if n in c.get('video', {})]
r = json.loads(urllib.request.urlopen(urllib.request.Request('https://www.googleapis.com/youtube/v3/videos?part=statistics&id=' + ','.join(ids),
                                                             headers={'Authorization': 'Bearer ' + tk}), timeout=30).read())
views = {it['id']: int(it['statistics'].get('viewCount', 0)) for it in r.get('items', [])}
c['views'] = {n: views.get(c['video'].get(n), 0) for n in c['da_caricare']}
c['da_caricare'].sort(key=lambda n: -c['views'][n])
json.dump(c, open(F, 'w'), ensure_ascii=False, indent=1)
for n in c['da_caricare']: print(f"{c['views'][n]:>8}  {n}")
