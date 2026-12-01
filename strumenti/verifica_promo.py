#!/usr/bin/env python3
"""Controlla sotto ogni video: riga del manuale subito dopo il titolo (con lo spazio) e commento del canale con il link.
Env: COPPIE = "video_id|link;video_id|link", CANALE, YT_*. Non scrive nulla."""
import json, os, urllib.parse, urllib.request
E = os.environ.get
tk = json.load(urllib.request.urlopen(urllib.request.Request('https://oauth2.googleapis.com/token', data=urllib.parse.urlencode({
    'client_id': E('YT_CLIENT_ID'), 'client_secret': E('YT_CLIENT_SECRET'), 'refresh_token': E('YT_REFRESH_TOKEN_' + (E('CANALE') or 'KAO')),
    'grant_type': 'refresh_token'}).encode()), timeout=60))['access_token']
H = {'Authorization': 'Bearer ' + tk}
yt = lambda p, **q: json.load(urllib.request.urlopen(urllib.request.Request('https://www.googleapis.com/youtube/v3/' + p + '?' + urllib.parse.urlencode(q), headers=H), timeout=60))
me = yt('channels', part='id', mine='true')['items'][0]['id']
for c in E('COPPIE').split(';'):
    v, link = c.split('|')
    sn = yt('videos', part='snippet', id=v)['items'][0]['snippet']
    r = sn['description'].split('\n')
    riga = r[0] == sn['title'] and len(r) > 2 and r[1] == '' and link in r[2]
    com = [t for t in yt('commentThreads', part='snippet', videoId=v, maxResults=100, order='time').get('items', [])
           if t['snippet']['topLevelComment']['snippet'].get('authorChannelId', {}).get('value') == me and link in t['snippet']['topLevelComment']['snippet'].get('textOriginal', '')]
    print(f"{v} | {sn['title'][:50]} | riga manuale {'OK' if riga else 'NO'} | commento {'OK' if com else 'NO'} | tag {len(sn.get('tags', []))}")
