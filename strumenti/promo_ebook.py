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
# 1 dic 2026 (Giorgio): riga vuota tra titolo e riga del manuale, icone piu' visibili. Se la riga del manuale c'e' gia'
# (LINK o VECCHIO_LINK) viene sostituita con il BLOCCO nuovo, il resto della descrizione resta identico.
VECCHIO = E('VECCHIO_LINK') or LINK
righe = [r for r in desc.split('\n') if LINK not in r and VECCHIO not in r]
resto = '\n'.join(righe[1:]).lstrip('\n')
nuova = righe[0] + '\n\n' + E('BLOCCO').strip() + '\n\n' + resto
print('--- DESCRIZIONE (inizio) ---\n' + nuova[:900] + '\n---')
me = yt('channels', part='id', mine='true')['items'][0]['id']
stato = yt('videos', part='status', id=VID)['items'][0]['status']
PRIVATO = stato.get('privacyStatus') != 'public'   # 2 dic: video programmato (privato fino all'uscita): YouTube non accetta commenti -> ora solo la descrizione
mio = []
if not PRIVATO:
    mio = [t for t in yt('commentThreads', part='snippet', videoId=VID, maxResults=100, order='time').get('items', [])
           if t['snippet']['topLevelComment']['snippet'].get('authorChannelId', {}).get('value') == me
           and (LINK in t['snippet']['topLevelComment']['snippet'].get('textOriginal', '') or VECCHIO in t['snippet']['topLevelComment']['snippet'].get('textOriginal', ''))]
gia = bool(mio)
print('--- COMMENTO ---\n' + E('COMMENTO').strip() + '\n--- gia presente:', gia)
# 1 dic 2026 (Giorgio): il link va sotto il video SUBITO appena il manuale e' pubblicato. Con ATTESA=SI il lavoro parte prima
# e aspetta (max 60 minuti) che la pagina Gumroad risulti pubblicata, poi scrive in pochi secondi.
if MODO == 'APPLICA' and (E('ATTESA') or '').upper() == 'SI':
    import time
    for _ in range(180):
        try:
            pag = urllib.request.urlopen(urllib.request.Request(LINK, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read().decode('utf-8', 'ignore')
            if 'is_published&quot;:false' not in pag and '"is_published":false' not in pag:
                print('manuale pubblicato: scrivo sotto il video'); break
        except Exception as e:
            print('pagina non letta', str(e)[:60])
        time.sleep(20)
    else:
        print('manuale non pubblicato entro 60 minuti: non scrivo nulla'); sys.exit(1)
if MODO != 'APPLICA':
    print('ANTEPRIMA: nulla scritto'); sys.exit(0)
if nuova != desc:
    body = {'id': VID, 'snippet': {k: sn[k] for k in ('title', 'categoryId', 'tags', 'defaultLanguage', 'defaultAudioLanguage') if k in sn}}
    body['snippet']['description'] = nuova
    http('https://www.googleapis.com/youtube/v3/videos?part=snippet', body, headers=H, metodo='PUT'); print('DESCRIZIONE AGGIORNATA')
if PRIVATO:
    print('VIDEO ANCORA PRIVATO/PROGRAMMATO (esce', stato.get('publishAt'), '): commento da mettere dopo l\'uscita'); sys.exit(0)
if not gia:
    r = http('https://www.googleapis.com/youtube/v3/commentThreads?part=snippet', {'snippet': {'videoId': VID, 'topLevelComment': {
        'snippet': {'textOriginal': E('COMMENTO').strip()}}}}, headers=H, metodo='POST')
    print('COMMENTO PUBBLICATO', r.get('id'))
elif mio[0]['snippet']['topLevelComment']['snippet'].get('textOriginal', '').strip() != E('COMMENTO').strip():
    # modifica il commento esistente (resta fissato)
    cid = mio[0]['snippet']['topLevelComment']['id']
    http('https://www.googleapis.com/youtube/v3/comments?part=snippet', {'id': cid, 'snippet': {'textOriginal': E('COMMENTO').strip()}},
         headers=H, metodo='PUT')
    print('COMMENTO MODIFICATO', cid)
