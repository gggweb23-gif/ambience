#!/usr/bin/env python3
"""PROMO EBOOK SOTTO I VIDEO (1 dic 2026, Giorgio: come La Psicologia Invisible, link al manuale nella descrizione e nel commento fissato
di ogni video; obiettivo vendite). Per un video: inserisce il blocco del manuale nella descrizione SUBITO DOPO la prima riga (la prima frase
resta il titolo, regola del canale) e pubblica il commento con il link dal canale stesso. Il commento va poi FISSATO a mano (le API non lo permettono).
Non tocca titolo, tag, categoria, playlist. Se il link e' gia' in descrizione non lo rimette; se il canale ha gia' un commento con il link non lo ripete.
Env: CANALE (es. KAO), VIDEO_ID, LINK, BLOCCO (testo per la descrizione), COMMENTO, MODO (ANTEPRIMA = non scrive nulla | APPLICA),
YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN_<CANALE>"""
import json, os, sys, urllib.parse, urllib.request

E = os.environ.get


def http(url, data=None, headers=None, metodo=None, form=False):
    body = (urllib.parse.urlencode(data).encode() if form else json.dumps(data).encode()) if data is not None else None
    h = {'Content-Type': 'application/x-www-form-urlencoded' if form else 'application/json'}; h.update(headers or {})
    with urllib.request.urlopen(urllib.request.Request(url, data=body, headers=h, method=metodo), timeout=60) as r:
        return json.loads(r.read() or b'{}')


tk = http('https://oauth2.googleapis.com/token', {'client_id': E('YT_CLIENT_ID'), 'client_secret': E('YT_CLIENT_SECRET'),
          'refresh_token': E('YT_REFRESH_TOKEN_' + E('CANALE', 'KAO')), 'grant_type': 'refresh_token'}, form=True)['access_token']
H = {'Authorization': 'Bearer ' + tk}
yt = lambda p, **q: http('https://www.googleapis.com/youtube/v3/' + p + '?' + urllib.parse.urlencode(q), headers=H)
VID, LINK, MODO = E('VIDEO_ID'), E('LINK'), (E('MODO') or 'ANTEPRIMA').upper()
v = yt('videos', part='snippet', id=VID)['items'][0]
sn = v['snippet']
desc = sn.get('description', '')
print('TITOLO:', sn['title'])
if LINK in desc:
    print('descrizione: link gia presente, non la tocco')
    nuova = desc
else:
    righe = desc.split('\n')
    # il link va nella 2a riga: si vede senza aprire la descrizione (prima riga = titolo, regola del canale)
    resto = '\n'.join(righe[1:]).lstrip('\n')
    nuova = righe[0] + '\n' + E('BLOCCO').strip() + '\n\n' + resto
print('--- DESCRIZIONE (inizio) ---\n' + nuova[:900] + '\n---')
me = yt('channels', part='id', mine='true')['items'][0]['id']
gia = any(LINK in t['snippet']['topLevelComment']['snippet'].get('textOriginal', '') and
          t['snippet']['topLevelComment']['snippet'].get('authorChannelId', {}).get('value') == me
          for t in yt('commentThreads', part='snippet', videoId=VID, maxResults=100, order='time').get('items', []))
print('--- COMMENTO ---\n' + E('COMMENTO').strip() + '\n--- gia presente:', gia)
if MODO != 'APPLICA':
    print('ANTEPRIMA: nulla scritto'); sys.exit(0)
if nuova != desc:
    body = {'id': VID, 'snippet': {k: sn[k] for k in ('title', 'categoryId', 'tags', 'defaultLanguage', 'defaultAudioLanguage') if k in sn}}
    body['snippet']['description'] = nuova
    http('https://www.googleapis.com/youtube/v3/videos?part=snippet', body, headers=H, metodo='PUT'); print('DESCRIZIONE AGGIORNATA')
if not gia:
    r = http('https://www.googleapis.com/youtube/v3/commentThreads?part=snippet', {'snippet': {'videoId': VID, 'topLevelComment': {
        'snippet': {'textOriginal': E('COMMENTO').strip()}}}}, headers=H, metodo='POST')
    print('COMMENTO PUBBLICATO', r.get('id'))
