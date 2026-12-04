#!/usr/bin/env python3
"""SCRAPING LIBRERIA (4 dic 2026, Giorgio): cosa funziona su TikTok e Instagram per ogni macro categoria, per replicarlo.
Apify (piano gratuito: 5 $ di crediti al mese, senza carta): TikTok per hashtag (clockworks/tiktok-scraper) e Instagram per hashtag
(apify/instagram-hashtag-scraper). Si tengono i contenuti degli ultimi 90 giorni ordinati per visualizzazioni al giorno;
poi Claude Haiku riassume i ganci e i temi che funzionano e propone i prossimi temi di Reel + ebook per ogni brand.
Uscita: strategia/libreria_temi.json (dati) e strategia/libreria_piano.json (temi proposti). Costo Apify stampato a fine run.
Env: APIFY_TOKEN, ANTHROPIC_API_KEY, PER_HASHTAG (default 30), PIATTAFORME (default tiktok,instagram)."""
import datetime as dt, json, os, time, urllib.request

E = os.environ.get
TOK = E('APIFY_TOKEN', '')
N = int(E('PER_HASHTAG') or 30)
PIATT = (E('PIATTAFORME') or 'tiktok,instagram').split(',')
CAT = {
    'kao': ('Psicologia e relazioni', ['psicologia', 'relazioni', 'autostima']),
    'nocciola': ('Soldi e finanza personale', ['risparmio', 'finanzapersonale', 'risparmiare']),
    'promosso': ('Lavoro e carriera', ['colloquiodilavoro', 'lavoro', 'carriera']),
    'quiete': ('Salute e benessere (sonno)', ['dormire', 'insonnia', 'sonno']),
    'marmo': ('Mentalita e crescita personale', ['stoicismo', 'crescitapersonale', 'disciplina']),
}
ORA = time.time()


def apify(attore, dati):
    u = f'https://api.apify.com/v2/acts/{attore}/run-sync-get-dataset-items?token={TOK}&timeout=280'
    req = urllib.request.Request(u, data=json.dumps(dati).encode(), headers={'Content-Type': 'application/json'}, method='POST')
    try:
        return json.load(urllib.request.urlopen(req, timeout=320))
    except Exception as e:
        print('  apify non riuscito', attore, str(e)[:160], flush=True); return []


def tiktok(tag):
    out = []
    for x in apify('clockworks~tiktok-scraper', {'hashtags': [tag], 'resultsPerPage': N, 'shouldDownloadVideos': False, 'shouldDownloadCovers': False}):
        t = x.get('createTime') or 0
        giorni = max((ORA - t) / 86400, 1) if t else None
        if not giorni or giorni > 90:
            continue
        out.append({'piattaforma': 'tiktok', 'link': x.get('webVideoUrl', ''), 'account': (x.get('authorMeta') or {}).get('name', ''),
                    'views': x.get('playCount') or 0, 'giorni': round(giorni), 'testo': (x.get('text') or '')[:300]})
    return out


def instagram(tag):
    out = []
    for x in apify('apify~instagram-hashtag-scraper', {'hashtags': [tag], 'resultsLimit': N, 'resultsType': 'reels'}):
        ts = x.get('timestamp') or ''
        try:
            giorni = max((ORA - dt.datetime.fromisoformat(ts.replace('Z', '+00:00')).timestamp()) / 86400, 1)
        except Exception:
            continue
        if giorni > 90:
            continue
        v = x.get('videoPlayCount') or x.get('videoViewCount') or x.get('likesCount') or 0
        out.append({'piattaforma': 'instagram', 'link': x.get('url', ''), 'account': x.get('ownerUsername', ''),
                    'views': v, 'giorni': round(giorni), 'testo': (x.get('caption') or '')[:300]})
    return out


def claude(prompt):
    req = urllib.request.Request('https://api.anthropic.com/v1/messages', method='POST', data=json.dumps({
        'model': 'claude-haiku-4-5-20251001', 'max_tokens': 3000, 'messages': [{'role': 'user', 'content': prompt}]}).encode(),
        headers={'x-api-key': E('ANTHROPIC_API_KEY', ''), 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    j = json.load(urllib.request.urlopen(req, timeout=180))
    return ''.join(c.get('text', '') for c in j['content'])


dati, piano = {}, {}
for b, (nome, tags) in CAT.items():
    tutti = []
    for t in tags:
        if 'tiktok' in PIATT:
            tutti += tiktok(t)
        if 'instagram' in PIATT:
            tutti += instagram(t)
        print(b, t, len(tutti), flush=True)
    visti, unici = set(), []
    for x in tutti:
        if x['link'] and x['link'] not in visti:
            visti.add(x['link']); x['views_giorno'] = round(x['views'] / x['giorni']); unici.append(x)
    unici.sort(key=lambda x: -x['views_giorno'])
    dati[b] = {'categoria': nome, 'contenuti': unici[:40]}
    if unici:
        elenco = '\n'.join(f"- {x['views_giorno']} views/giorno ({x['piattaforma']}): {x['testo'][:220]}" for x in unici[:25])
        r = claude(f"""Questi sono i contenuti social piu' visti degli ultimi 90 giorni nella categoria "{nome}" (TikTok e Instagram, Italia).
{elenco}
Analizza cosa funziona e rispondi SOLO con JSON: {{"ganci_che_funzionano": ["5 schemi di gancio ricorrenti, con un esempio"],
"temi_vincenti": ["8 temi che fanno piu' views"], "prossimi_reel": [{{"gancio": "gancio in MAIUSCOLO, max 9 parole, positivo e incuriosente",
"punti": ["3 punti brevi, max 8 parole"], "ebook": "titolo dell'ebook collegato, max 6 parole, risultato concreto"}}] (10 proposte originali, mai copiate)}}""")
        try:
            piano[b] = json.loads(r[r.find('{'): r.rfind('}') + 1])
        except Exception:
            piano[b] = {'errore': r[:500]}
os.makedirs('strategia', exist_ok=True)
json.dump({'data': dt.date.today().isoformat(), 'categorie': dati}, open('strategia/libreria_temi.json', 'w'), ensure_ascii=False, indent=1)
json.dump({'data': dt.date.today().isoformat(), 'brand': piano}, open('strategia/libreria_piano.json', 'w'), ensure_ascii=False, indent=1)
try:   # consumo Apify del mese (crediti gratuiti: 5 $)
    u = json.load(urllib.request.urlopen(f'https://api.apify.com/v2/users/me/usage/monthly?token={TOK}', timeout=60))
    print('APIFY spesa del mese $', round(((u.get('data') or {}).get('totalUsageCreditsUsdAfterVolumeDiscount') or 0), 2))
except Exception as e:
    print('consumo Apify non letto', str(e)[:80])
print('FATTO', {b: len(v['contenuti']) for b, v in dati.items()})
