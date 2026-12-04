#!/usr/bin/env python3
"""SCRAPING LIBRERIA (4 dic 2026, Giorgio): cosa funziona davvero su TikTok, Instagram e YouTube Shorts per ogni nicchia,
per costruire piano editoriale ed ebook. «Fatto benissimo»: e' la base di investimenti di tempo, soldi, brand e sponsorizzate.
Facebook escluso (Reel ripubblicati da Instagram, trend in ritardo, dati scarsi).

Fasi per ogni brand (BRAND=kao, oppure kao,nocciola,...):
 1) TikTok per hashtag (clockworks/tiktok-scraper) e Instagram per hashtag (apify/instagram-hashtag-scraper, Reel E caroselli)
 2) i creator italiani che vincono (piu' views/giorno nella fase 1) -> i loro ultimi contenuti (profili TikTok e Instagram)
 3) YouTube Shorts italiani (API YouTube, gratis)
 4) metriche: views/giorno, condivisioni e salvataggi (segnale di contenuto utile = vicino all'acquisto), commenti, engagement
 5) Claude Sonnet analizza i migliori: temi, ganci, formati, 30 temi di ebook, piano editoriale
Budget: BUDGET_USD (default 10) di crediti Apify per brand; lo script stima la spesa e si ferma prima di superarla.
Modo AGGIORNAMENTO (mensile): GIORNI=30 e meno contenuti.
Uscita: strategia/libreria_temi.json (dati per brand) e strategia/libreria_piano.json (analisi per brand); gli altri brand restano.
Env: APIFY_TOKEN, ANTHROPIC_API_KEY, YT_CLIENT_ID/SECRET/REFRESH_TOKEN_KAO, BRAND, GIORNI (90), PER_HASHTAG (50), PER_PROFILO (25), BUDGET_USD (10)."""
import datetime as dt, json, os, re, time, urllib.parse, urllib.request

E = os.environ.get
TOK = (E('APIFY_TOKEN') or '').strip()   # 4 dic: il token incollato puo' avere uno spazio o un a capo finale
BRANDS = [b.strip() for b in (E('BRAND') or 'kao').split(',') if b.strip()]
GIORNI = int(E('GIORNI') or 90)
N_TAG = int(E('PER_HASHTAG') or 50)
N_PROF = int(E('PER_PROFILO') or 25)
BUDGET = float(E('BUDGET_USD') or 10)
PREZZO = {'tiktok': 0.0045, 'instagram': 0.0027}   # $ per contenuto (stima prudente; il consumo vero e' letto da Apify a fine run)
ORA = time.time()
CAT = {
    'kao': {'nome': 'Psicologia, relazioni e crescita personale (Italia)',
            'tiktok': ['psicologia', 'psicologiaitaliana', 'relazioni', 'relazionitossiche', 'autostima', 'ansia', 'narcisismo', 'narcisista',
                       'manipolazione', 'intelligenzaemotiva', 'amorproprio', 'crescitapersonale', 'psicologo', 'attaccamento', 'dipendenzaaffettiva',
                       'comunicazione', 'linguaggiodelcorpo', 'psicologiadellamore', 'saluteMentale', 'consapevolezza'],
            'instagram': ['psicologia', 'psicologiaitaliana', 'relazionitossiche', 'autostima', 'ansia', 'narcisismo', 'manipolazione',
                          'intelligenzaemotiva', 'amorproprio', 'crescitapersonale', 'psicologo', 'dipendenzaaffettiva', 'consapevolezza',
                          'benesserepsicologico', 'relazioni'],
            'youtube': ['psicologia', 'relazioni tossiche', 'narcisista', 'autostima', 'ansia', 'manipolazione', 'linguaggio del corpo', 'psicologia dell amore'],
            # 4 dic (Giorgio): «il meglio del mondo»: la psicologia funziona in ogni Paese, si prende cio' che e' esploso ovunque
            'tiktok_mondo': ['psychology', 'psychologyfacts', 'attachmentstyle', 'narcissist', 'toxicrelationship', 'emotionalintelligence',
                             'selfworth', 'darkpsychology', 'relationshipadvice', 'healing'],
            'instagram_mondo': ['psychology', 'psychologyfacts', 'attachmentstyle', 'narcissisticabuse', 'toxicrelationships', 'selfworth',
                                'emotionalintelligence', 'relationshipadvice'],
            'youtube_mondo': ['psychology facts', 'attachment style', 'narcissist', 'dark psychology', 'body language', 'relationship psychology']},
    'nocciola': {'nome': 'Soldi e risparmio', 'tiktok': ['risparmio', 'finanzapersonale', 'risparmiare'], 'instagram': ['risparmio', 'finanzapersonale'], 'youtube': ['risparmiare soldi']},
    'promosso': {'nome': 'Lavoro e carriera', 'tiktok': ['colloquiodilavoro', 'lavoro', 'carriera'], 'instagram': ['colloquiodilavoro', 'carriera'], 'youtube': ['colloquio di lavoro']},
    'quiete': {'nome': 'Sonno', 'tiktok': ['dormire', 'insonnia', 'sonno'], 'instagram': ['insonnia', 'dormirebene'], 'youtube': ['dormire meglio']},
    'marmo': {'nome': 'Stoicismo e mentalita', 'tiktok': ['stoicismo', 'crescitapersonale', 'disciplina'], 'instagram': ['stoicismo', 'disciplina'], 'youtube': ['stoicismo']},
    # 4 dic (Giorgio): i 5 brand definitivi. Hashtag del mondo (il meglio ovunque) + 2 italiani per brand
    'balzo': {'nome': 'Fitness e dieta (BALZO Fitness)', 'tiktok': [], 'instagram': [], 'youtube': [],
              'tiktok_mondo': ['fitness', 'weightloss', 'homeworkout', 'pilates', 'calisthenics', 'healthyrecipes', 'dimagrire', 'allenamento'],
              'instagram_mondo': ['fitness', 'weightlossjourney', 'homeworkout', 'pilates'],
              'youtube_mondo': ['weight loss tips', 'home workout', 'pilates at home']},
    'saggio': {'nome': 'Soldi, risparmio e investimenti (SAGGIO Soldi)', 'tiktok': [], 'instagram': [], 'youtube': [],
               'tiktok_mondo': ['personalfinance', 'moneytips', 'investing', 'sidehustle', 'financialfreedom', 'savingmoney', 'risparmio', 'finanzapersonale'],
               'instagram_mondo': ['personalfinance', 'moneytips', 'investing', 'financialfreedom'],
               'youtube_mondo': ['money tips', 'how to save money', 'investing for beginners']},
    'sofo': {'nome': 'Mindset, filosofia e disciplina (SOFO Mindset)', 'tiktok': [], 'instagram': [], 'youtube': [],
             'tiktok_mondo': ['stoicism', 'philosophy', 'discipline', 'mindset', 'selfimprovement', 'motivation', 'stoicismo', 'filosofia'],
             'instagram_mondo': ['stoicism', 'philosophy', 'discipline', 'selfimprovement'],
             'youtube_mondo': ['stoicism', 'philosophy quotes', 'discipline motivation']},
    'volo': {'nome': 'Lavoro, curriculum e colloquio (VOLO Lavoro)', 'tiktok': [], 'instagram': [], 'youtube': [],
             'tiktok_mondo': ['jobsearch', 'careertips', 'jobinterview', 'resume', 'remotework', 'careeradvice', 'lavoro', 'colloquiodilavoro'],
             'instagram_mondo': ['careertips', 'jobsearch', 'jobinterview', 'resumetips'],
             'youtube_mondo': ['job interview tips', 'resume tips', 'remote work']},
}
speso = 0.0


def apify(attore, dati, piatt, attesi):
    """Esegue un attore; si ferma se la spesa stimata supera il budget del brand."""
    global speso
    stima = attesi * PREZZO[piatt]
    if speso + stima > BUDGET:
        print(f'  SALTATO {attore} (budget: {speso:.2f}+{stima:.2f} > {BUDGET})', flush=True); return []
    u = (f'https://api.apify.com/v2/acts/{attore}/run-sync-get-dataset-items?token={TOK}&timeout=600'
         f'&maxItems={attesi}&maxTotalChargeUsd={round(stima * 1.3, 2)}')
    req = urllib.request.Request(u, data=json.dumps(dati).encode(), headers={'Content-Type': 'application/json'}, method='POST')
    try:
        r = json.load(urllib.request.urlopen(req, timeout=660)); speso += min(len(r), attesi) * PREZZO[piatt]; return r
    except Exception as e:
        print('  apify non riuscito', attore, str(e)[:200], flush=True); speso += stima * 0.3; return []


def giorni_da(ts):
    try:
        t = ts if isinstance(ts, (int, float)) else dt.datetime.fromisoformat(str(ts).replace('Z', '+00:00')).timestamp()
        return max((ORA - t) / 86400, 1)
    except Exception:
        return None


def tt(x):
    g = giorni_da(x.get('createTime') or 0) if x.get('createTime') else None
    if not g or g > GIORNI:
        return None
    a = x.get('authorMeta') or {}
    return {'piattaforma': 'tiktok', 'formato': 'carosello' if x.get('isSlideshow') or x.get('imagePost') else 'video',
            'link': x.get('webVideoUrl', ''), 'account': a.get('name', ''), 'follower': a.get('fans') or 0,
            'views': x.get('playCount') or 0, 'like': x.get('diggCount') or 0, 'commenti': x.get('commentCount') or 0,
            'condivisioni': x.get('shareCount') or 0, 'salvataggi': x.get('collectCount') or 0,
            'giorni': round(g), 'testo': (x.get('text') or '')[:400]}


def ig(x):
    g = giorni_da(x.get('timestamp') or '')
    if not g or g > GIORNI:
        return None
    tipo = (x.get('type') or '').lower()
    return {'piattaforma': 'instagram', 'formato': 'carosello' if tipo == 'sidecar' else ('video' if tipo == 'video' else 'immagine'),
            'link': x.get('url', ''), 'account': x.get('ownerUsername', ''), 'follower': 0,
            'views': x.get('videoPlayCount') or x.get('videoViewCount') or 0, 'like': max(x.get('likesCount') or 0, 0),
            'commenti': x.get('commentsCount') or 0, 'condivisioni': 0, 'salvataggi': 0,
            'giorni': round(g), 'testo': (x.get('caption') or '')[:400]}


def tiktok_tag(tags):
    return [y for y in map(tt, apify('clockworks~tiktok-scraper', {'hashtags': tags, 'resultsPerPage': N_TAG, 'shouldDownloadVideos': False,
            'shouldDownloadCovers': False, 'shouldDownloadSlideshowImages': False}, 'tiktok', N_TAG * len(tags))) if y]


def tiktok_profili(nomi):
    return [y for y in map(tt, apify('clockworks~tiktok-scraper', {'profiles': nomi, 'resultsPerPage': N_PROF, 'profileSorting': 'latest',
            'shouldDownloadVideos': False, 'shouldDownloadCovers': False}, 'tiktok', N_PROF * len(nomi))) if y]


def instagram_tag(tags):
    return [y for y in map(ig, apify('apify~instagram-hashtag-scraper', {'hashtags': tags, 'resultsLimit': N_TAG, 'resultsType': 'posts'},
            'instagram', N_TAG * len(tags))) if y]


def instagram_profili(nomi):
    return [y for y in map(ig, apify('apify~instagram-scraper', {'directUrls': [f'https://www.instagram.com/{n}/' for n in nomi],
            'resultsType': 'posts', 'resultsLimit': N_PROF, 'onlyPostsNewerThan': f'{GIORNI} days'}, 'instagram', N_PROF * len(nomi))) if y]


def youtube(query, mondo=False):
    """Shorts italiani piu' visti degli ultimi GIORNI giorni (API YouTube, gratis: ~100 unita' per ricerca)."""
    try:
        tk = json.load(urllib.request.urlopen(urllib.request.Request('https://oauth2.googleapis.com/token', data=urllib.parse.urlencode({
            'client_id': E('YT_CLIENT_ID'), 'client_secret': E('YT_CLIENT_SECRET'), 'refresh_token': E('YT_REFRESH_TOKEN_KAO'),
            'grant_type': 'refresh_token'}).encode()), timeout=60))['access_token']
    except Exception as e:
        print('  YouTube non disponibile', str(e)[:80]); return []
    yt = lambda p, **q: json.load(urllib.request.urlopen(urllib.request.Request('https://www.googleapis.com/youtube/v3/' + p + '?' + urllib.parse.urlencode(q),
                                                                                  headers={'Authorization': 'Bearer ' + tk}), timeout=60))
    dopo = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=GIORNI)).strftime('%Y-%m-%dT%H:%M:%SZ'); out = []
    for q in query:
        try:
            filtro = {} if mondo else {'regionCode': 'IT', 'relevanceLanguage': 'it'}
            ids = [i['id']['videoId'] for i in yt('search', part='id', q=q + ' #shorts', type='video', videoDuration='short', order='viewCount',
                                                   publishedAfter=dopo, maxResults=25, **filtro).get('items', [])]
            for v in yt('videos', part='snippet,statistics', id=','.join(ids)).get('items', []) if ids else []:
                s, st = v['snippet'], v.get('statistics', {}); g = giorni_da(s['publishedAt'])
                out.append({'piattaforma': 'youtube', 'formato': 'video', 'link': 'https://youtube.com/shorts/' + v['id'], 'account': s.get('channelTitle', ''),
                            'follower': 0, 'views': int(st.get('viewCount', 0)), 'like': int(st.get('likeCount', 0)), 'commenti': int(st.get('commentCount', 0)),
                            'condivisioni': 0, 'salvataggi': 0, 'giorni': round(g or 1), 'testo': (s.get('title', '') + ' | ' + s.get('description', ''))[:400]})
        except Exception as e:
            print('  ricerca YouTube non riuscita', q, str(e)[:80])
    return out


def claude(prompt, max_tokens=8000):
    req = urllib.request.Request('https://api.anthropic.com/v1/messages', method='POST', data=json.dumps({
        'model': 'claude-sonnet-5-5', 'max_tokens': max_tokens, 'messages': [{'role': 'user', 'content': prompt}]}).encode(),
        headers={'x-api-key': E('ANTHROPIC_API_KEY', ''), 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    j = json.load(urllib.request.urlopen(req, timeout=600)); u = j.get('usage', {})
    print('  analisi Claude $', round(u.get('input_tokens', 0) * 3e-6 + u.get('output_tokens', 0) * 15e-6, 3))
    return ''.join(c.get('text', '') for c in j['content'])


def punteggi(lista):
    visti, unici = set(), []
    for x in lista:
        if x['link'] and x['link'] not in visti and not re.search(r'[Ѐ-ӿ؀-ۿ]', x['testo']):
            visti.add(x['link']); g = max(x['giorni'], 1)
            x['views_giorno'] = round(x['views'] / g)
            # salvataggi e condivisioni pesano di piu': chi salva trova utile, e' il segnale piu' vicino all'acquisto di un ebook
            x['interazioni'] = x['like'] + 3 * x['commenti'] + 5 * x['condivisioni'] + 5 * x['salvataggi']
            x['eng'] = round(x['interazioni'] / x['views'], 4) if x['views'] else None
            x['punteggio'] = round(x['views_giorno'] + 20 * x['interazioni'] / g)
            unici.append(x)
    return sorted(unici, key=lambda x: -x['punteggio'])


os.makedirs('strategia', exist_ok=True)
FT, FP = 'strategia/libreria_temi.json', 'strategia/libreria_piano.json'
temi = json.load(open(FT)) if os.path.exists(FT) else {}
piano = json.load(open(FP)) if os.path.exists(FP) else {}
temi.setdefault('categorie', {}); piano.setdefault('brand', {})
SOLO_IT = (E('LINGUA') or 'tutte').lower() == 'it'   # 4 dic (Giorgio): di norma TUTTE le lingue, il meglio del mondo
MONDO = (E('MONDO') or 'NO').upper() == 'SI'   # SI = hashtag internazionali + si aggiungono ai dati gia' raccolti (niente doppioni pagati)
SOLO_ANALISI = (E('SOLO_ANALISI') or 'NO').upper() == 'SI'   # rifa' solo filtro italiano + analisi sui dati gia' salvati: 0 $ di Apify
for b in BRANDS:
    c, speso = CAT[b], 0.0
    if SOLO_ANALISI:
        vecchi = temi['categorie'].get(b, {}).get('contenuti', [])
        tutti = [dict(x) for x in vecchi]
    else:
        tutti = None
    print('==', b, c['nome'], f'(ultimi {GIORNI} giorni, budget {BUDGET} $)', flush=True)
    if tutti is None and MONDO:
        tutti = [dict(x) for x in temi['categorie'].get(b, {}).get('contenuti', [])]; print('  dati gia raccolti', len(tutti), flush=True)
        tutti += tiktok_tag(c['tiktok_mondo']); print('  + tiktok mondo', len(tutti), f'~{speso:.2f}$', flush=True)
        tutti += instagram_tag(c['instagram_mondo']); print('  + instagram mondo', len(tutti), f'~{speso:.2f}$', flush=True)
        tutti += youtube(c['youtube_mondo'], True); print('  + youtube shorts mondo', len(tutti), flush=True)
    if tutti is None:
        tutti = tiktok_tag(c['tiktok']); print('  tiktok hashtag', len(tutti), f'~{speso:.2f}$', flush=True)
        tutti += instagram_tag(c['instagram']); print('  + instagram hashtag', len(tutti), f'~{speso:.2f}$', flush=True)
        tutti += youtube(c['youtube']); print('  + youtube shorts', len(tutti), flush=True)
    # fase 2: i creator che vincono (somma dei punteggi), almeno 2 contenuti forti o un contenuto molto forte
    forza = {}
    for x in punteggi(list(tutti)):
        if x['account'] and x['piattaforma'] in ('tiktok', 'instagram'):
            forza[(x['piattaforma'], x['account'])] = forza.get((x['piattaforma'], x['account']), 0) + x['punteggio']
    top = sorted(forza, key=lambda k: -forza[k])
    tk_top = [a for p, a in top if p == 'tiktok'][:20]; ig_top = [a for p, a in top if p == 'instagram'][:15]
    if SOLO_ANALISI:
        tk_top = ig_top = []
    if tk_top:
        tutti += tiktok_profili(tk_top); print('  + profili tiktok', len(tk_top), len(tutti), f'~{speso:.2f}$', flush=True)
    if ig_top:
        tutti += instagram_profili(ig_top); print('  + profili instagram', len(ig_top), len(tutti), f'~{speso:.2f}$', flush=True)
    unici = punteggi(tutti)
    creator = {}
    for x in unici:
        k = x['piattaforma'] + ':' + x['account']
        cr = creator.setdefault(k, {'account': x['account'], 'piattaforma': x['piattaforma'], 'contenuti': 0, 'views_giorno': 0, 'follower': x['follower']})
        cr['contenuti'] += 1; cr['views_giorno'] += x['views_giorno']
    formati = {}
    for x in unici[:150]:
        f = formati.setdefault(x['piattaforma'] + ' ' + x['formato'], {'n': 0, 'views_giorno': 0})
        f['n'] += 1; f['views_giorno'] += x['views_giorno']
    temi['categorie'][b] = {'data': dt.date.today().isoformat(), 'giorni': GIORNI, 'categoria': c['nome'], 'totale': len(unici),
                           'apify_stima_usd': round(speso, 2), 'formati_top150': formati,
                           'creator': sorted(creator.values(), key=lambda x: -x['views_giorno'])[:40], 'contenuti': unici[:1500]}
    print(f'  contenuti unici {len(unici)}, spesa Apify stimata {speso:.2f} $', flush=True)
    if not unici:
        continue
    elenco = '\n'.join(f"- [{x['piattaforma']} {x['formato']}] {x['views_giorno']} views/g, {x['salvataggi']} salv., {x['condivisioni']} cond., "
                       f"{x['commenti']} comm. | @{x['account']}: {x['testo'][:260]}" for x in unici[:120])
    r = claude(f"""Sei uno stratega editoriale. Questi sono i 120 contenuti social (di tutto il mondo, in varie lingue) che funzionano di piu' negli ultimi {GIORNI} giorni
nella categoria "{c['nome']}" (TikTok, Instagram, YouTube Shorts), ordinati per forza (views al giorno + interazioni; salvataggi e condivisioni
pesano di piu' perche' indicano contenuto utile, il segnale piu' vicino all'acquisto di un ebook).
{elenco}

Analizza con rigore cosa funziona e perche'. Serve per un brand che vende ebook da 9,99 EUR con caroselli (formato principale) e Reel non parlati
con un personaggio cartoon. Rispondi SOLO con JSON valido:
{{"temi_vincenti": [{{"tema": "...", "perche_funziona": "...", "forza": "alta|media", "esempi": ["2 testi abbreviati"]}}] (12 temi, dal piu' forte),
"ganci": [{{"schema": "schema riutilizzabile del gancio", "esempio_nostro": "esempio originale in italiano, max 10 parole, positivo e incuriosente"}}] (10),
"formati": "cosa funziona meglio tra caroselli, Reel, immagini, e come sono costruiti i migliori (numero slide, testo, durata)",
"emozioni_e_bisogni": ["i 6 bisogni profondi che il pubblico cerca"],
"parole_chiave": ["le 30 parole/espressioni piu' ricorrenti nei contenuti vincenti"]}}
"da_evitare": ["cosa non funziona o satura"]}}
Rispondi in italiano, per il pubblico italiano: prendi il meglio del mondo e adattalo. Mai copiare testi: tutto deve essere originale, ispirato agli schemi che funzionano. Testi brevi.""", 12000)
    # 4 dic: la risposta unica si troncava: l'analisi e' divisa in 2 richieste (1: cosa funziona; 2: ebook e piano), ognuna piu' corta
    def js(t):
        return json.loads(t[t.find('{'): t.rfind('}') + 1])
    try:
        a1 = js(r)
        r2 = claude(f"""Sei uno stratega editoriale. Questa e' l'analisi di cio' che funziona nel mondo nella categoria "{c['nome']}":
{json.dumps(a1, ensure_ascii=False)[:9000]}
Per un brand italiano che vende ebook da 9,99 EUR con caroselli e Reel non parlati con un personaggio cartoon, rispondi SOLO con JSON valido e compatto:
{{"ebook": [{{"titolo": "max 6 parole, risultato concreto", "promessa": "1 frase", "tema": "tema vincente collegato"}}] (30, dal piu' vendibile),
"piano_14_giorni": [{{"giorno": 1, "carosello_09": "titolo", "reel_13": "gancio", "carosello_17": "titolo", "reel_20": "gancio", "ebook": "titolo ebook collegato"}}] (14),
"da_evitare": ["cosa non funziona o satura"]}}
Tutto originale e in italiano, testi brevi.""", 12000)
        piano['brand'][b] = dict(a1, **js(r2), data=dt.date.today().isoformat())
    except Exception as e:
        print('  analisi non leggibile', str(e)[:120])
        piano['brand'][b] = {'errore': r[:1500], 'testo_completo': r}
json.dump(temi, open(FT, 'w'), ensure_ascii=False, indent=1)
json.dump(piano, open(FP, 'w'), ensure_ascii=False, indent=1)
try:
    u = json.load(urllib.request.urlopen(f'https://api.apify.com/v2/users/me/usage/monthly?token={TOK}', timeout=60))
    print('APIFY spesa vera del mese $', round(((u.get('data') or {}).get('totalUsageCreditsUsdAfterVolumeDiscount') or 0), 2))
except Exception as e:
    print('consumo Apify non letto', str(e)[:80])
print('FATTO', {b: temi['categorie'][b]['totale'] for b in BRANDS if b in temi['categorie']})
