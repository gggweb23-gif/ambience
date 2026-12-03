#!/usr/bin/env python3
"""3 dic 2026 (Giorgio: «cambia sotto i video ebook»): nella descrizione e nel commento con il link Gumroad di ogni video KAO
sostituisce guida/manuale con ebook. Tocca SOLO le righe/commenti che contengono il link. MODO=ANTEPRIMA|APPLICA."""
import json, os, re, sys, urllib.parse, urllib.request
R = [(r"\bGuida pratica\b", "Ebook"), (r"\bManuale pratico\b", "Ebook"), (r"\bGUIDA PRATICA\b", "EBOOK"), (r"\bMANUALE PRATICO\b", "EBOOK"),
     (r"\bUna guida\b", "Un ebook"), (r"\buna guida\b", "un ebook"), (r"\bUn manuale\b", "Un ebook"), (r"\bun manuale\b", "un ebook"),
     (r"\bQuesta guida\b", "Questo ebook"), (r"\bquesta guida\b", "questo ebook"), (r"\bQuesto manuale\b", "Questo ebook"), (r"\bquesto manuale\b", "questo ebook"),
     (r"\bLa guida\b", "L'ebook"), (r"\bla guida\b", "l'ebook"), (r"\bIl manuale\b", "L'ebook"), (r"\bil manuale\b", "l'ebook"),
     (r"\b[Dd]ella guida\b", "dell'ebook"), (r"\b[Dd]el manuale\b", "dell'ebook"), (r"\bNella guida\b", "Nell'ebook"), (r"\bnella guida\b", "nell'ebook"),
     (r"\bNel manuale\b", "Nell'ebook"), (r"\bnel manuale\b", "nell'ebook"), (r"\balla guida\b", "all'ebook"), (r"\bal manuale\b", "all'ebook"),
     (r"\bdalla guida\b", "dall'ebook"), (r"\bdal manuale\b", "dall'ebook"), (r"\bsulla guida\b", "sull'ebook"), (r"\bsul manuale\b", "sull'ebook"),
     (r"\bVoglio l'ebook\b", "Voglio l'ebook"), (r"\bla tua guida\b", "il tuo ebook"), (r"\bil tuo manuale\b", "il tuo ebook"),
     (r"\bguida\b", "ebook"), (r"\bmanuale\b", "ebook"), (r"\bmanuali\b", "ebook"), (r"\bguide\b", "ebook")]
def conv(t):
    for a, b in R:
        t = re.sub(a, b, t)
    return t
R2 = [(r"\bebook pratica\b", "ebook pratico"), (r"\bebook divulgativa\b", "ebook divulgativo"), (r"\b[Ll]a ricevo\b", "Lo ricevo"), (r"\bleggerla\b", "leggerlo"),
      (r"\bè impaginata\b", "è impaginato"), (r"\bÈ impaginata\b", "È impaginato"), (r"\bè pensata\b", "è pensato"), (r"\bÈ pensata\b", "È pensato"),
      (r"\bè scritta\b", "è scritto"), (r"\bè illustrata\b", "è illustrato"), (r"\b[Ll]a trovi\b", "lo trovi"), (r"\bscaricarla\b", "scaricarlo"), (r"\bessere comoda\b", "essere comodo")]
_conv1 = conv
def conv(t):
    t = _conv1(t)
    for a, b in R2:
        t = re.sub(a, b, t)
    return t.replace('"Lo ricevo', '"Lo ricevo').replace('formato Lo ricevo', 'formato lo ricevo')
E = os.environ.get
def http(url, data=None, headers=None, metodo=None, form=False):
    body = (urllib.parse.urlencode(data).encode() if form else json.dumps(data).encode()) if data is not None else None
    h = {'Content-Type': 'application/x-www-form-urlencoded' if form else 'application/json'}; h.update(headers or {})
    with urllib.request.urlopen(urllib.request.Request(url, data=body, headers=h, method=metodo), timeout=60) as r:
        return json.loads(r.read() or b'{}')
tk = http('https://oauth2.googleapis.com/token', {'client_id': E('YT_CLIENT_ID'), 'client_secret': E('YT_CLIENT_SECRET'),
          'refresh_token': E('YT_REFRESH_TOKEN_KAO'), 'grant_type': 'refresh_token'}, form=True)['access_token']
H = {'Authorization': 'Bearer ' + tk}
yt = lambda p, **q: http('https://www.googleapis.com/youtube/v3/' + p + '?' + urllib.parse.urlencode(q), headers=H)
APPLICA = (E('MODO') or '').upper() == 'APPLICA'
me = yt('channels', part='id', mine='true')['items'][0]['id']
for x in json.load(open('strategia/promo_video.json')):
    vid, link = x['video'], x['link']
    sn = yt('videos', part='snippet', id=vid)['items'][0]['snippet']
    desc = sn.get('description', '')
    righe = desc.split('\n')
    # converte la riga con il link e le 3 righe prima (titolo del blocco ebook), mai la prima riga (titolo video)
    idx = [i for i, r in enumerate(righe) if link in r]
    tocca = {j for i in idx for j in range(max(1, i - 3), i + 1)}
    nuove = [conv(r) if i in tocca else r for i, r in enumerate(righe)]
    nuova = '\n'.join(nuove)
    print('====', vid, sn['title'][:60], '| link in descrizione:', bool(idx))
    for a, b in zip(righe, nuove):
        if a != b: print('  -', a, '\n  +', b)
    if APPLICA and nuova != desc:
        body = {'id': vid, 'snippet': {k: sn[k] for k in ('title', 'categoryId', 'tags', 'defaultLanguage', 'defaultAudioLanguage') if k in sn}}
        body['snippet']['description'] = nuova
        http('https://www.googleapis.com/youtube/v3/videos?part=snippet', body, headers=H, metodo='PUT'); print('  DESCRIZIONE AGGIORNATA')
    try:
        th = yt('commentThreads', part='snippet', videoId=vid, maxResults=100, order='time').get('items', [])
    except Exception as ex:
        print('  commenti non letti', str(ex)[:80]); continue
    for t in th:
        c = t['snippet']['topLevelComment']
        if c['snippet'].get('authorChannelId', {}).get('value') != me or link not in c['snippet'].get('textOriginal', ''): continue
        old = c['snippet']['textOriginal']; new = conv(old)
        if old != new:
            print('  COMMENTO -', old[:300].replace('\n', ' / '), '\n  COMMENTO +', new[:300].replace('\n', ' / '))
            if APPLICA:
                http('https://www.googleapis.com/youtube/v3/comments?part=snippet', {'id': c['id'], 'snippet': {'textOriginal': new}}, headers=H, metodo='PUT')
                print('  COMMENTO MODIFICATO (resta fissato)')
        else:
            print('  commento gia ok')
