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
    global spesa
    req = urllib.request.Request('https://api.anthropic.com/v1/messages', data=json.dumps({'model': 'claude-sonnet-5-5', 'max_tokens': 400,
          'messages': [{'role': 'user', 'content': prompt}]}).encode(), headers={'x-api-key': E('ANTHROPIC_API_KEY'), 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    j = json.loads(urllib.request.urlopen(req, timeout=120).read()); u = j.get('usage', {})
    spesa += u.get('input_tokens', 0) * 3e-6 + u.get('output_tokens', 0) * 15e-6
    return ''.join(b.get('text', '') for b in j['content'] if b.get('type') == 'text').strip()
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
    tipo = 'guida' if L['tipo'] == 'APPROFONDIMENTO' else 'manuale'
    risp = claude(f"""Sei lo psicologo che gestisce il canale YouTube italiano KAO Psicologia (psicologia divulgativa, tono caldo, rispettoso, professionale).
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
COMMENTO di {c['autore']}: {c['testo'][:1500]}""")
    if risp.upper().startswith('SALTA') or len(risp) < 10:
        fatte[c['id']] = 'saltato'; print('SALTATO', c['video'], c['autore'], '|', c['testo'][:80].replace('\n', ' ')); continue
    risp = risp.strip('"«» ')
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
