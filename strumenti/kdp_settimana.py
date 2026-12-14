#!/usr/bin/env python3
"""LINEA LIBRI AMAZON KDP - LA SETTIMANA (14 dic 2026, Giorgio).
«Ogni settimana 2 ebook + libri su KDP, presi dai video piu' virali. Le persone hanno un PAIN: capire quale problema ha reso
virale il video, fare il libro su come risolverlo/migliorarlo, e usare le parole piu' cercate su Google Ads (AdWords)
per essere trovati piu' dei competitor.»

Per ogni slot della settimana (2, limite Amazon per formato):
 1) FONTE: il contenuto piu' virale non ancora usato del brand di turno (strategia/libreria_temi.json, scraping
    TikTok/Instagram/YouTube Shorts per nicchia) oppure un ebook gia' scritto nato da un virale (strategia/libreria_lancio.json).
 2) PAIN: Claude legge il testo del virale e dice il dolore, la promessa di soluzione e 10 frasi che la gente scriverebbe su Google.
 3) PAROLE: suggerimenti di Google (gratis) partendo da quelle frasi -> fino a 60 frasi reali.
 4) VOLUMI: Google Ads Keyword Planner Italia (Apify adyg/keyword-search-volume, ~0,004 $ a parola + 0,15 $ a richiesta).
 5) SCELTA: titolo con la frase del pain piu' cercata, sottotitolo con la 2a e 3a, le 7 caselle parole chiave KDP
    (le frasi piu' cercate non gia' nel titolo), descrizione Amazon con le parole dentro.
Ordine brand (14 dic, Giorgio): prima VALERIA, MASSIMO, AUGUSTO, LORENZO; la coda KAO dopo i nuovi brand.
Spesa solo con SPESA=si (Giorgio deve dare l'ok): circa 0,45 $ a libro (Apify) + 0,02 $ (Claude). Senza: solo passi gratis.
Uscita: strategia/kdp_settimana/<lunedi>.json + .md (schede pronte per KDP). Registro usati: strategia/kdp_settimana/usati.json.
Env: ANTHROPIC_API_KEY, APIFY_TOKEN, SPESA (si/no), BRAND (forza un brand), N (default 2), FONTE (lancio|virali|auto)."""
import datetime as dt, json, os, re, sys, urllib.parse, urllib.request

E = os.environ.get
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(BASE, *a)
SPESA = (E('SPESA') or 'no').strip().lower() in ('si', 'sì', 'yes', '1')
N = int(E('N') or 2)
ORDINE = ['valeria', 'massimo', 'augusto', 'lorenzo', 'kao']
SCRAPING = {'valeria': 'balzo', 'massimo': 'volo', 'augusto': 'sofo', 'lorenzo': 'saggio', 'kao': 'kao'}
NOME = {'valeria': 'VALERIA FITNESS', 'massimo': 'MASSIMO LAVORO', 'augusto': 'AUGUSTO MINDSET', 'lorenzo': 'LORENZO SOLDI', 'kao': 'KAO PSICOLOGIA'}
DIR = P('strategia', 'kdp_settimana'); os.makedirs(DIR, exist_ok=True)
REG = os.path.join(DIR, 'usati.json')
usati = json.load(open(REG)) if os.path.exists(REG) else {'contenuti': [], 'ebook': []}
costo = [0.0]


def log(*a):
    print(*a, flush=True)


def http(url, data=None, headers=None, timeout=120):
    r = urllib.request.Request(url, data=json.dumps(data).encode() if data is not None else None,
                               headers=headers or {'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'},
                               method='POST' if data is not None else 'GET')
    return urllib.request.urlopen(r, timeout=timeout).read()


def claude(prompt, max_tokens=1500):
    out = json.loads(http('https://api.anthropic.com/v1/messages', {
        'model': 'claude-sonnet-5-5', 'max_tokens': max_tokens, 'messages': [{'role': 'user', 'content': prompt}]},
        {'x-api-key': E('ANTHROPIC_API_KEY', '').strip(), 'anthropic-version': '2023-06-01', 'content-type': 'application/json'}))
    u = out.get('usage', {}); costo[0] += u.get('input_tokens', 0) * 3e-6 + u.get('output_tokens', 0) * 15e-6
    t = ''.join(c.get('text', '') for c in out.get('content', []) if c.get('type') == 'text')   # 14 dic: solo i blocchi di testo
    return json.loads(t[t.find('{'):t.rfind('}') + 1])


def suggerimenti(frase):
    """Google Suggest (gratis): quello che la gente scrive davvero."""
    try:
        u = 'https://suggestqueries.google.com/complete/search?client=firefox&hl=it&gl=it&q=' + urllib.parse.quote(frase)
        return [s.lower() for s in json.loads(http(u, timeout=20).decode('utf-8', 'ignore'))[1]]
    except Exception as e:
        log('  suggest non riuscito', frase, str(e)[:80]); return []


CACHE = P('strategia', 'kdp_volumi_cache.json')   # 14 dic: i volumi gia' pagati si salvano subito, mai pagarli due volte


def volumi(parole):
    """Google Ads Keyword Planner Italia via Apify (stessi attori di libreria_volumi.py). Usa la cache per le parole gia' lette."""
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    nuove = [w for w in parole if w.lower() not in cache]
    if nuove:
        cache.update(_volumi(nuove)); json.dump(cache, open(CACHE, 'w'), ensure_ascii=False, indent=0)
    return {w.lower(): cache[w.lower()] for w in parole if w.lower() in cache}


def _volumi(parole):
    tok = (E('APIFY_TOKEN') or '').strip()
    for att, dati in (('saliga~keyword-search-volume', {'keywords': parole, 'countries': ['IT'], 'mode': 'volume', 'language': 'it'}),
                      ('adyg~keyword-search-volume', {'keywords': parole, 'location': 'IT', 'language': 'it'})):
        try:
            r = json.loads(http(f'https://api.apify.com/v2/acts/{att}/run-sync-get-dataset-items?token={tok}&timeout=600&maxTotalChargeUsd=1',
                                dati, timeout=660))
            if r:
                costo[0] += 0.15 + 0.004 * len(parole)
                out = {}
                for x in r:
                    v = next((x.get(k) for k in ('search_volume', 'searchVolume', 'avgMonthlySearches', 'volume') if x.get(k) is not None), None)
                    out[(x.get('keyword') or x.get('text') or '').lower()] = {'volume': v or 0, 'cpc': x.get('cpc') or x.get('cpcUsd'),
                                                                             'concorrenza': x.get('competition')}
                return out
        except Exception as e:
            log('  attore non riuscito', att, str(e)[:100])
    return {}


def candidati(brand):
    """Prima gli ebook gia' scritti nati da un virale (costo zero di scrittura), poi i virali nuovi."""
    fonte = (E('FONTE') or 'auto').lower()
    lancio = json.load(open(P('strategia', 'libreria_lancio.json'))).get(brand, {})
    ebook = [e for e in lancio.get('ebook', []) + lancio.get('di_riserva', []) if e not in usati['ebook']]
    scelti = [x.strip() for x in (E('EBOOK') or '').split(',') if x.strip()]
    if scelti:   # 14 dic 2026 (Giorgio): ebook scelti da lui, in quest'ordine (es. VALERIA: camminata + pilates in casa)
        ebook, fonte = [e for e in scelti if e.split('_', 1)[0] == brand], 'lancio'
    if fonte in ('auto', 'lancio'):
        for e in ebook:
            yield {'tipo': 'ebook_pronto', 'ebook': e,
                   'testo': 'Ebook gia scritto, nato da uno dei contenuti piu virali della nicchia, sul tema: ' + e.split('_', 1)[1].replace('_', ' ')}
    if fonte in ('auto', 'virali'):
        temi = json.load(open(P('strategia', 'libreria_temi.json')))['categorie'].get(SCRAPING[brand], {})
        for c in sorted(temi.get('contenuti', []), key=lambda c: -(c.get('punteggio') or c.get('views') or 0)):
            if c['link'] not in usati['contenuti'] and len((c.get('testo') or '').strip()) > 25:
                yield {'tipo': 'virale', 'link': c['link'], 'views': c.get('views'), 'testo': c['testo'][:900],
                       'condivisioni': c.get('condivisioni'), 'salvataggi': c.get('salvataggi')}


def scheda(brand, cand):
    log(f'== {brand} | {cand["tipo"]} | {cand.get("ebook") or cand.get("link")}')
    b = json.load(open(P('brand', brand, 'ebook.json')))
    s = {'brand': brand, 'brand_nome': NOME[brand], **cand}
    if not SPESA:
        s['semi'] = suggerimenti(cand.get('ebook', '').split('_', 1)[-1].replace('_', ' ') or cand['testo'][:60]); s['nota'] = 'solo passi gratis: manca SPESA=si'
        return s
    # 2) PAIN
    p = claude(f"""Sei l'esperto di {b.get('ambito', '')} per il brand {NOME[brand]} ({b.get('esperto', '')}).
Questo contenuto e' diventato virale in Italia ({cand.get('views') or 'molte'} visualizzazioni):
---
{cand['testo']}
---
Capisci QUALE PROBLEMA (pain) delle persone lo ha reso virale e cosa vogliono ottenere. Rispondi solo JSON:
{{"pain": "il dolore in una frase, con le parole di chi lo vive", "desiderio": "il risultato che vogliono",
"promessa": "cosa il libro gli fa ottenere, concreto e misurabile", "pubblico": "chi e'",
"semi": ["10 frasi brevi (2-5 parole) che queste persone scriverebbero su Google, in italiano, minuscole"]}}
Regole del brand: {b.get('limite', '')}""")
    s.update(p)
    # titoli gia' approvati da Giorgio (copertina fatta) e titoli dei bestseller Amazon (angoli occupati: mai somigliare)
    fissi = json.load(open(P('strategia', 'kdp_titoli_approvati.json'))) if os.path.exists(P('strategia', 'kdp_titoli_approvati.json')) else {}
    fisso = fissi.get(cand.get('ebook') or '')
    try:
        best = [x['titolo'] for x in sorted(json.load(open(P('strategia', 'amazon_bestseller', f'{brand}.json'))), key=lambda x: -(x.get('recensioni') or 0))[:25] if x.get('titolo')]
    except Exception:
        best = []
    # 3) Google Suggest
    frasi = set(p['semi'])
    for f in p['semi'][:10]:
        frasi.update(suggerimenti(f))
        frasi.update(suggerimenti('come ' + f) if not f.startswith('come') else [])
    frasi = sorted(f for f in frasi if 2 <= len(f.split()) <= 7)[:80]
    # 4) volumi Google Ads
    vol = volumi(frasi)
    classifica = sorted(({'parola': k, **v} for k, v in vol.items() if v['volume']), key=lambda x: -x['volume'])
    s['parole_google_ads'] = classifica[:40]
    # 5) titolo, sottotitolo, 7 caselle KDP, descrizione
    t = claude(f"""Libro pratico Amazon KDP del brand {NOME[brand]}.
Pain: {p['pain']}. Desiderio: {p['desiderio']}. Promessa: {p['promessa']}. Pubblico: {p['pubblico']}.
Parole cercate su Google in Italia (volume mensile, Google Ads):
{json.dumps([(x['parola'], x['volume']) for x in classifica[:40]], ensure_ascii=False)}
{('TITOLO GIA DECISO (copertina approvata), usalo IDENTICO nel campo titolo: ' + fisso) if fisso else ''}
Titoli dei bestseller Amazon della categoria (angoli gia occupati: il nostro titolo NON deve somigliare a nessuno, angolo nuovo sullo stesso pain):
{json.dumps(best, ensure_ascii=False)}
Scrivi solo JSON: {{"titolo": "max 60 caratteri, contiene ESATTA la parola piu' cercata coerente col pain, positivo e incuriosente",
"sottotitolo": "max 120 caratteri, contiene altre 2 parole tra le piu' cercate e la promessa concreta",
"parole_kdp": ["7 caselle, ognuna max 50 caratteri, frasi cercate NON gia' nel titolo, dalla piu' cercata"],
"descrizione": "descrizione Amazon 150-200 parole: apre col pain, promette il risultato, elenco di 5 benefici, usa 4-5 parole cercate in modo naturale",
"angolo_contro_competitor": "1 frase: cosa ha questo libro che i primi risultati Amazon non hanno",
"capitoli": ["6-8 titoli di capitolo, ognuno risolve un pezzo del pain"]}}
Mai promesse estreme. {b.get('limite', '')}""", 3000)
    s.update(t)
    if fisso:
        s['titolo'] = fisso
    return s


def main():
    oggi = dt.date.today(); lunedi = oggi - dt.timedelta(days=oggi.weekday())
    if oggi.weekday() == 6:
        lunedi += dt.timedelta(days=7)
    ordine = [E('BRAND')] if E('BRAND') else ORDINE
    schede = []
    for brand in ordine:
        for cand in candidati(brand):
            if len(schede) >= N:
                break
            schede.append(scheda(brand, cand))
            (usati['ebook'] if cand['tipo'] == 'ebook_pronto' else usati['contenuti']).append(cand.get('ebook') or cand['link'])
        if len(schede) >= N:
            break
    out = {'settimana': str(lunedi), 'spesa_usd': round(costo[0], 3), 'spesa_attiva': SPESA, 'schede': schede}
    json.dump(out, open(os.path.join(DIR, f'{lunedi}.json'), 'w'), ensure_ascii=False, indent=1)
    if SPESA:   # gli usati si registrano solo quando la scheda e' completa
        json.dump(usati, open(REG, 'w'), ensure_ascii=False, indent=1)
    md = [f'# Libri KDP - settimana del {lunedi}', f'Spesa ricerca: {costo[0]:.2f} $', '']
    for i, s in enumerate(schede, 1):
        md += [f'## {i}. {s["brand_nome"]} - {s.get("titolo") or s.get("ebook") or s.get("link")}',
               f'- Fonte: {s.get("ebook") or s.get("link")} ({s.get("views") or "ebook gia scritto"} views)',
               f'- PAIN: {s.get("pain", "-")}', f'- Promessa: {s.get("promessa", "-")}',
               f'- Sottotitolo: {s.get("sottotitolo", "-")}',
               '- 7 parole chiave KDP: ' + ' | '.join(s.get('parole_kdp', [])),
               '- Parole piu cercate: ' + ', '.join(f'{x["parola"]} ({x["volume"]})' for x in s.get('parole_google_ads', [])[:10]), '']
    open(os.path.join(DIR, f'{lunedi}.md'), 'w').write('\n'.join(md))
    log('\n'.join(md))


if __name__ == '__main__':
    main()
