#!/usr/bin/env python3
"""RISPOSTE AI COMMENTI CON IL MANUALE (1 dic 2026, Giorgio): risponde all'ULTIMO commento di ogni persona sotto i video che hanno
un ebook, agganciandosi a cio' che ha scritto e invitando ad approfondire (rimando al commento fissato, niente link: anti-spam).
Personalizzate davvero: si riprendono le parole della persona, emoji solo se aggiunge valore e in sintonia, mai frasi fatte uguali.
Commenti ostili, fuori tema o spam: si saltano. Quota YouTube: si ferma da solo e riprende al giro dopo; tra una risposta e l'altra una pausa.
Env: LIMITE (risposte per giro), ANTHROPIC_API_KEY, YT_*. Il registro dei commenti gia' gestiti e' strategia/risposte_fatte.json."""
import json, os, random, re, sys, time, urllib.parse, urllib.request
E = os.environ.get
LIBRI = json.load(open('strategia/ebook_video.json'))
REG = 'strategia/risposte_fatte.json'
fatte = json.load(open(REG)) if os.path.exists(REG) else {}
tk = json.load(urllib.request.urlopen(urllib.request.Request('https://oauth2.googleapis.com/token', data=urllib.parse.urlencode({
    'client_id': E('YT_CLIENT_ID'), 'client_secret': E('YT_CLIENT_SECRET'), 'refresh_token': E('YT_REFRESH_TOKEN_KAO'),
    'grant_type': 'refresh_token'}).encode()), timeout=60))['access_token']
H = {'Authorization': 'Bearer ' + tk}
def yt(p, **q):
    return json.load(urllib.request.urlopen(urllib.request.Request('https://www.googleapis.com/youtube/v3/' + p + '?' + urllib.parse.urlencode(q), headers=H), timeout=60))
me = yt('channels', part='id', mine='true')['items'][0]['id']
spesa = 0.0
def claude(prompt):
    # 4 dic 2026 (Giorgio: stessa qualita', meno spesa): le regole fisse + i dati del video vanno in cache (prompt caching Anthropic),
    # il commento resta fuori. Il testo mandato a Claude e' identico a prima, cambia solo che la parte fissa costa il 90% in meno
    # dalla seconda risposta sotto lo stesso video. Se il blocco fisso e' sotto la soglia minima della cache, Anthropic la ignora (nessun costo in piu').
    fisso, var = prompt
    req = urllib.request.Request('https://api.anthropic.com/v1/messages', data=json.dumps({'model': 'claude-sonnet-5-5', 'max_tokens': 1500,
          'messages': [{'role': 'user', 'content': [{'type': 'text', 'text': fisso, 'cache_control': {'type': 'ephemeral'}}, {'type': 'text', 'text': var}]}]}).encode(),
          headers={'x-api-key': E('ANTHROPIC_API_KEY'), 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    global spesa
    j = json.loads(urllib.request.urlopen(req, timeout=120).read()); u = j.get('usage', {})
    spesa += (u.get('input_tokens', 0) * 3e-6 + u.get('cache_creation_input_tokens', 0) * 3.75e-6
              + u.get('cache_read_input_tokens', 0) * 0.3e-6 + u.get('output_tokens', 0) * 15e-6)
    if u.get('cache_read_input_tokens'):
        print('  cache usata:', u['cache_read_input_tokens'], 'token')
    claude.stop = j.get('stop_reason')
    return ''.join(b.get('text', '') for b in j['content'] if b.get('type') == 'text').strip()


def PROMPT(L, tipo, autore, testo):
    return f"""Sei lo psicologo che gestisce il canale YouTube italiano KAO Psicologia (psicologia divulgativa, tono caldo, rispettoso, professionale).
Sotto il video «{L['video']}» una persona ha scritto il commento qui sotto. Scrivi la RISPOSTA del canale.
Obiettivo (2 dic, Giorgio): far sentire la persona ascoltata da uno psicologo, rispondere in modo coerente e veloce, e portarla a comprare l'ebook che approfondisce il tema.
Regole:
- Riprendi in modo naturale una parola, un'immagine o un concetto preciso del suo commento: deve capire che l'abbiamo letto davvero, mai frasi fatte.
- Rispondi come uno psicologo: una piccola osservazione vera e utile su cio' che ha scritto (il perche' di quello che prova o racconta), senza diagnosi.
- Breve: massimo 3 frasi e 300 caratteri in tutto. Apri ogni volta in modo diverso (non iniziare quasi mai con «Hai ragione» o «Grazie»). Italiano semplice, dai del tu, niente giudizi, mai la parola «problema».
- Poi il gancio per approfondire: chiamalo SEMPRE «ebook» (non manuale, non guida) e di' SEMPRE in modo chiarissimo dove trovarlo: «nel primo commento fissato in alto» (queste parole devono esserci). Titolo dell'ebook: «{L['titolo']}» ({L['tema']}); puoi citarlo o no. Niente link. Formula l'invito ogni volta in modo diverso e legato a cio' che ha scritto.
- MAI BUGIE (2 dic, Giorgio): questi sono i capitoli VERI dell'ebook: {json.dumps(L.get('capitoli') or [], ensure_ascii=False)}. Di' che nell'ebook c'e' l'approfondimento su cio' che la persona ha scritto SOLO se uno di questi capitoli ne parla davvero (puoi citarlo). Se il collegamento non c'e', non inventarlo: invita in modo generico ad approfondire il tema del video nell'ebook. Non promettere mai contenuti, esercizi o risultati che non sono nell'elenco.
- Tipo di ebook: {L['tipo']} ({'spiega il perche, non c e niente da risolvere: niente toni da cura' if tipo == 'guida' else 'aiuta a cambiare, con esercizi'}).
- Emoji: al massimo una, solo se aggiunge valore ed e' in sintonia con il commento (es. 🤍 per un dolore, 😄 per una battuta); spesso meglio nessuna.
- Se la persona racconta un dolore forte o un lutto: prima l'empatia, l'invito all'ebook gentile e discreto.
- Rispondi a TUTTI: anche a commenti brevi («Bellissimo», «Presente»), critici ma educati, sfoghi di rabbia o racconti di violenza e traumi (con empatia e delicatezza; per violenze o traumi forti invita anche, con tatto, a parlarne con un professionista).
- Solo se il commento e' spam, pubblicita' di altri canali, insulti diretti a persone o gruppi, oppure in una lingua diversa dall'italiano, rispondi solo con: SALTA
Rispondi SOLO con il testo della risposta (oppure SALTA).
""", f"""COMMENTO di {autore}: {testo[:1500]}"""


FINE = re.compile(r'[.!?…»)\u2600-\u27BF\U0001F300-\U0001FAFF\u2B50\u2764]\s*$')
finita = lambda t: bool(FINE.search(re.sub(r'[\uFE0F\u200D\U0001F3FB-\U0001F3FF\s]+$', '', t or '')))   # 2 dic: ❤️ e ✌️ finiscono con un carattere invisibile


def virgolette(t):
    # 2 dic: a volte la risposta inizia citando la persona ma perde la « iniziale (es. «Ogni cosa richiede qualcosa» è...)
    i = t.find('»')
    if i > 0 and '«' not in t[:i]:
        t = '«' + t
    return t


def completa(t):
    # 2 dic (Giorgio): risposte tagliate a meta' («Nel commento fissato trov»): si pubblica SOLO una risposta finita e con il rimando giusto
    return claude.stop == 'end_turn' and 'fissato in alto' in t and finita(t) and len(t) <= 500


def risposta(L, autore, testo):
    tipo = 'guida' if L['tipo'] == 'APPROFONDIMENTO' else 'manuale'
    prompt = PROMPT(L, tipo, autore, testo)
    for _ in range(3):
        r = virgolette(claude(prompt).strip().strip('" '))   # 2 dic: non togliere la « iniziale di una citazione
        if r.upper().startswith('SALTA'):
            return 'SALTA'
        if completa(r):
            return r
        print('  risposta non completa, riprovo:', claude.stop, '|', r[-60:].replace('\n', ' '))
    return None


def post(url, dati, metodo='POST'):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, data=json.dumps(dati).encode(), method=metodo,
                                                                   headers=dict(H, **{'Content-Type': 'application/json'})), timeout=60))


if (E('MODO') or '').upper() == 'PULISCI':
    # 2 dic (Giorgio ha detto si'): cancella i nostri messaggi di scuse mandati per errore e le risposte doppie in una discussione
    VID = E('VIDEO'); SCUSE = set(filter(None, (E('SCUSE') or '').split(','))); DOPPI = set(filter(None, (E('DOPPI') or '').split(',')))
    tok, n = None, 0
    while True:
        q = dict(part='snippet', videoId=VID, maxResults=100, order='time', textFormat='plainText')
        if tok: q['pageToken'] = tok
        r = yt('commentThreads', **q)
        for t in r.get('items', []):
            aut = t['snippet']['topLevelComment']['snippet'].get('authorDisplayName', '').lstrip('@')
            if aut not in SCUSE | DOPPI or not t['snippet'].get('totalReplyCount'): continue
            nostri = [x for x in sorted(yt('comments', part='snippet', parentId=t['id'], maxResults=100, textFormat='plainText').get('items', []),
                      key=lambda x: x['snippet']['publishedAt']) if x['snippet'].get('authorChannelId', {}).get('value') == me]
            via = [x for x in nostri if aut in SCUSE and (x['snippet'].get('textOriginal') or '').startswith('Scusa, la mia risposta si era tagliata')]
            resto = [x for x in nostri if x not in via]
            if aut in DOPPI and len(resto) > 1: via += resto[:-1]
            for x in via:
                urllib.request.urlopen(urllib.request.Request('https://www.googleapis.com/youtube/v3/comments?id=' + x['id'], headers=H, method='DELETE'), timeout=60)
                n += 1; print('CANCELLATO', aut, '|', (x['snippet'].get('textOriginal') or '')[:80].replace('\n', ' '))
        tok = r.get('nextPageToken')
        if not tok: break
    if (E('PRIMO') or '').upper() == 'SI':   # 2 dic (Giorgio): sotto i video lunghi resta solo il nostro commento con l'ebook
        for t in yt('commentThreads', part='snippet', videoId=VID, maxResults=100, order='time', textFormat='plainText').get('items', []):
            sn = t['snippet']['topLevelComment']['snippet']
            if sn.get('authorChannelId', {}).get('value') == me and 'gumroad.com' not in (sn.get('textOriginal') or ''):
                urllib.request.urlopen(urllib.request.Request('https://www.googleapis.com/youtube/v3/comments?id=' + t['snippet']['topLevelComment']['id'], headers=H, method='DELETE'), timeout=60)
                n += 1; print('CANCELLATO primo commento senza ebook |', (sn.get('textOriginal') or '')[:80])
    print('FATTO pulizia:', n, 'commenti cancellati'); sys.exit(0)


if (E('MODO') or '').upper() == 'RIPARA':
    # 2 dic (Giorgio): le nostre risposte tagliate a meta' si riscrivono complete (stesso commento, modificato) e, se la persona
    # ha chiesto qualcosa sotto (es. «trov?»), le si risponde scusandosi in breve.
    fatti = 0
    for v, L in LIBRI.items():
        tok = None
        while True:
            q = dict(part='snippet', videoId=v, maxResults=100, order='time', textFormat='plainText')
            if tok: q['pageToken'] = tok
            r = yt('commentThreads', **q)
            for t in r.get('items', []):
                if not t['snippet'].get('totalReplyCount'): continue
                top = t['snippet']['topLevelComment']['snippet']; autore_id = top.get('authorChannelId', {}).get('value')
                rs = sorted(yt('comments', part='snippet', parentId=t['id'], maxResults=100, textFormat='plainText').get('items', []), key=lambda x: x['snippet']['publishedAt'])
                for k, x in enumerate(rs):
                    sn = x['snippet']; testo = sn.get('textOriginal') or sn.get('textDisplay', '')
                    if sn.get('authorChannelId', {}).get('value') != me or finita(testo):
                        continue
                    if fatti >= int(E('LIMITE') or 30): break
                    nuova = risposta(L, top.get('authorDisplayName'), top.get('textDisplay', ''))
                    if not nuova or nuova == 'SALTA':
                        print('NON RIPARATA', v, testo[-60:]); continue
                    try:
                        post('https://www.googleapis.com/youtube/v3/comments?part=snippet', {'id': x['id'], 'snippet': {'textOriginal': nuova}}, 'PUT')
                        dopo = [y for y in rs[k + 1:] if y['snippet'].get('authorChannelId', {}).get('value') == autore_id]
                        if dopo:
                            post('https://www.googleapis.com/youtube/v3/comments?part=snippet', {'snippet': {'parentId': t['id'], 'textOriginal':
                                 'Scusa, la mia risposta si era tagliata: ora qui sopra la trovi completa. L\'ebook è nel primo commento fissato in alto 🙂'}})
                    except urllib.error.HTTPError as e:
                        msg = e.read().decode()[:300]; print('STOP YouTube:', e.code, msg)
                        if 'quota' in msg.lower(): sys.exit(0)
                        continue
                    fatti += 1
                    print(f"RIPARATA {fatti} | {v} | {top.get('authorDisplayName')} | era: «{testo[-50:]}» -> {nuova}" + (' | + scuse sotto' if dopo else '').replace('\n', ' '))
                    time.sleep(random.randint(15, 30))
            tok = r.get('nextPageToken')
            if not tok: break
    print(f'FATTO riparazione: {fatti} risposte riscritte | spesa Claude {spesa:.3f} $'); sys.exit(0)


# 1) raccolgo l'ultimo commento di ogni persona per ogni video, escludendo i nostri e quelli a cui abbiamo gia' risposto
coda = []
for v, L in LIBRI.items():
    per_autore, tok = {}, None
    while True:
        q = dict(part='snippet,replies', videoId=v, maxResults=100, order='time', textFormat='plainText')
        if tok: q['pageToken'] = tok
        r = yt('commentThreads', **q)
        for t in r.get('items', []):
            s = t['snippet']['topLevelComment']['snippet']; a = s.get('authorChannelId', {}).get('value')
            if a == me or t['id'] in fatte: continue
            if any(x['snippet'].get('authorChannelId', {}).get('value') == me for x in t.get('replies', {}).get('comments', [])):
                fatte[t['id']] = 'gia'; continue
            if a not in per_autore:   # ordine per data: il primo che incontro e' l'ultimo commento di quella persona
                per_autore[a] = {'video': v, 'id': t['id'], 'autore': s.get('authorDisplayName'), 'data': s.get('publishedAt'), 'testo': s.get('textDisplay', '')}
        tok = r.get('nextPageToken')
        if not tok: break
    coda += per_autore.values()
coda.sort(key=lambda c: c['data'], reverse=True)
print('da gestire:', len(coda))
fatti = 0
for c in coda:
    if fatti >= int(E('LIMITE') or 40): break
    L = LIBRI[c['video']]
    risp = risposta(L, c['autore'], c['testo'])
    if risp is None:
        print('NON PUBBLICATA (incompleta 3 volte)', c['video'], c['autore']); continue
    if risp == 'SALTA':
        fatte[c['id']] = 'saltato'; print('SALTATO', c['video'], c['autore'], '|', c['testo'][:80].replace('\n', ' ')); continue
    try:
        body = json.dumps({'snippet': {'parentId': c['id'], 'textOriginal': risp}}).encode()
        r = json.load(urllib.request.urlopen(urllib.request.Request('https://www.googleapis.com/youtube/v3/comments?part=snippet', data=body,
                                                                    headers=dict(H, **{'Content-Type': 'application/json'}), method='POST'), timeout=60))
    except urllib.error.HTTPError as e:
        msg = e.read().decode()[:300]
        print('STOP YouTube:', e.code, msg)
        if 'quota' in msg.lower(): break
        fatte[c['id']] = 'errore'; continue
    fatte[c['id']] = 'risposto'; fatti += 1
    print(f"RISPOSTA {fatti} | {c['video']} | {c['autore']} | «{c['testo'][:90]}» -> {risp}".replace('\n', ' '))
    json.dump(fatte, open(REG, 'w'), indent=0)
    time.sleep(random.randint(20, 45))   # ritmo umano, niente raffiche
json.dump(fatte, open(REG, 'w'), indent=0)
rest = sum(1 for c in coda if c['id'] not in fatte)
print(f'FATTO giro: {fatti} risposte | restano {rest} | spesa Claude {spesa:.3f} $')
