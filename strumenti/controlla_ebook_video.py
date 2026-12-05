#!/usr/bin/env python3
"""CONTROLLO EBOOK SOTTO I VIDEO LUNGHI KAO (5 dic 2026, Giorgio: «ogni video lungo KAO, appena pubblicato, deve avere la riga ebook in
descrizione e il primo commento con lo stesso link. Mai piu' video senza»).
Per gli ultimi N video lunghi PUBBLICI del canale: (1) riga 📚 con link in descrizione? (2) commento del canale con lo stesso link?
MODO=CONTROLLA: solo elenco. MODO=RIPARA: se manca la riga, sceglie l'ebook in vendita piu' coerente (ebook_scelta.scegli), la mette subito
dopo la prima riga della descrizione; se manca il commento lo pubblica con lo stesso link (poi Giorgio lo fissa dall'app).
Env: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN_KAO, ANTHROPIC_API_KEY, QUANTI (15), MODO."""
import json, os, re, sys, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ebook_scelta import scegli  # noqa: E402

E = os.environ.get
MODO = (E('MODO') or 'CONTROLLA').upper()
CODA = "Nel video ti ho spiegato il perché, nell'ebook trovi il come, passo dopo passo."


def http(url, data=None, headers=None, metodo=None, form=False):
    body = (urllib.parse.urlencode(data).encode() if form else json.dumps(data).encode()) if data is not None else None
    h = {'Content-Type': 'application/x-www-form-urlencoded' if form else 'application/json'}; h.update(headers or {})
    with urllib.request.urlopen(urllib.request.Request(url, data=body, headers=h, method=metodo), timeout=60) as r:
        return json.loads(r.read() or b'{}')


tk = http('https://oauth2.googleapis.com/token', {'client_id': E('YT_CLIENT_ID'), 'client_secret': E('YT_CLIENT_SECRET'),
          'refresh_token': E('YT_REFRESH_TOKEN_KAO'), 'grant_type': 'refresh_token'}, form=True)['access_token']
H = {'Authorization': 'Bearer ' + tk}
yt = lambda p, **q: http('https://www.googleapis.com/youtube/v3/' + p + '?' + urllib.parse.urlencode(q), headers=H)

ch = yt('channels', part='id,contentDetails', mine='true')['items'][0]
me, up = ch['id'], ch['contentDetails']['relatedPlaylists']['uploads']
ids = [x['contentDetails']['videoId'] for x in yt('playlistItems', part='contentDetails', playlistId=up, maxResults=50)['items']]
vids = yt('videos', part='snippet,status,contentDetails', id=','.join(ids))['items']
lunghi = [v for v in vids if v['status']['privacyStatus'] == 'public' and 'M' in v['contentDetails']['duration']
          and '#short' not in v['snippet']['title'].lower()][:int(E('QUANTI') or 15)]
problemi = 0
# CAMBI = {"<video_id>": "<slug ebook>"}: cambia l'ebook di un video (riga in descrizione + testo del commento del canale, modificato, non cancellato)
CAMBI = json.loads(E('CAMBI') or '{}')
if CAMBI:
    import ebook_scelta
    cat = {c['slug']: c for c in ebook_scelta.catalogo()}
    for v in [x for x in vids if x['id'] in CAMBI]:
        sn, vid, x = v['snippet'], v['id'], cat[CAMBI[v['id']]]
        riga = f"📚 L'EBOOK DI QUESTO VIDEO: «{x['titolo']}» 👉 {x['link']}"
        righe = [r for r in sn.get('description', '').split('\n') if not r.startswith('📚')]
        nuova = righe[0] + '\n\n' + riga + '\n\n' + '\n'.join(righe[1:]).lstrip('\n')
        corpo = {'id': vid, 'snippet': {k: sn[k] for k in ('title', 'categoryId', 'defaultLanguage', 'defaultAudioLanguage') if sn.get(k)}}
        corpo['snippet'].update({'description': nuova, 'tags': sn.get('tags', [])})
        http('https://www.googleapis.com/youtube/v3/videos?part=snippet', corpo, H, 'PUT')
        for c in yt('commentThreads', part='snippet', videoId=vid, maxResults=100, order='time').get('items', []):
            t = c['snippet']['topLevelComment']
            if t['snippet'].get('authorChannelId', {}).get('value') == me and t['snippet'].get('textOriginal', '').startswith('📚'):
                http('https://www.googleapis.com/youtube/v3/comments?part=snippet', {'id': t['id'], 'snippet': {'textOriginal': riga + '\n' + CODA}}, H, 'PUT')
        print('CAMBIATO', vid, '->', x['titolo'], flush=True)
    sys.exit(0)
for v in lunghi:
    sn, vid = v['snippet'], v['id']
    desc = sn.get('description', '')
    riga = next((r for r in desc.split('\n') if r.startswith('📚') and 'http' in r), '') or \
        next((r for r in desc.split('\n') if 'gumroad.com' in r or 'kaopsicologia.it' in r), '')   # righe ebook dei giorni prima del 📚
    link = re.search(r'https?://\S+', riga).group(0) if riga else ''
    coms = yt('commentThreads', part='snippet', videoId=vid, maxResults=100, order='time').get('items', [])
    mio = [c for c in coms if c['snippet']['topLevelComment']['snippet'].get('authorChannelId', {}).get('value') == me
           and link and link in c['snippet']['topLevelComment']['snippet'].get('textOriginal', '')]
    stato = ('OK' if riga and mio else ('MANCA COMMENTO' if riga else 'MANCA RIGA EBOOK'))
    print(f"{sn['publishedAt'][:10]} {vid} | {stato} | {sn['title'][:70]}" + (f' | {link}' if link else ''), flush=True)
    if stato == 'OK':
        continue
    problemi += 1
    if MODO != 'RIPARA':
        continue
    if not riga:
        x = scegli(sn['title'])
        if not x:
            print('   ATTENZIONE: nessun ebook scelto, video non sistemato'); continue
        link = x['link']
        riga = f"📚 L'EBOOK DI QUESTO VIDEO: «{x['titolo']}» 👉 {link}"
        righe = desc.split('\n')
        nuova = righe[0] + '\n\n' + riga + '\n\n' + '\n'.join(righe[1:]).lstrip('\n')
        corpo = {'id': vid, 'snippet': {k: sn[k] for k in ('title', 'categoryId') if k in sn}}
        corpo['snippet']['description'] = nuova
        corpo['snippet']['tags'] = sn.get('tags', [])
        if sn.get('defaultLanguage'):
            corpo['snippet']['defaultLanguage'] = sn['defaultLanguage']
        if sn.get('defaultAudioLanguage'):
            corpo['snippet']['defaultAudioLanguage'] = sn['defaultAudioLanguage']
        http('https://www.googleapis.com/youtube/v3/videos?part=snippet', corpo, H, 'PUT')
        print('   descrizione aggiornata:', x['titolo'])
    http('https://www.googleapis.com/youtube/v3/commentThreads?part=snippet',
         {'snippet': {'videoId': vid, 'topLevelComment': {'snippet': {'textOriginal': riga + '\n' + CODA}}}}, H, 'POST')
    print('   commento pubblicato (da fissare a mano dall\'app YouTube)')
print('video con problemi:', problemi, '| modo', MODO)
