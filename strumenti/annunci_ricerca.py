#!/usr/bin/env python3
"""RICERCA INSERZIONI (5 dic 2026, Giorgio): prima di sponsorizzare si guarda cosa vende GIA' nella Libreria inserzioni di Meta
sugli stessi argomenti, per copiare i pattern che funzionano (non le inserzioni).
Segnale di inserzione che funziona: e' attiva da molti giorni (chi spende la tiene accesa solo se vende) e ha piu' varianti.
Per ogni progetto: ricerche per parola chiave in Italia + mondo (US/GB), solo inserzioni attive.
Poi Claude Sonnet legge le migliori e scrive: ganci, pain (punto A), promessa (punto B) con il TEMPO dei primi risultati, formato, offerta, CTA.
Regole di Giorgio (5 dic): far leva sul pain, la persona va da A a B e compra per risolvere; dire in quanto tempo ottiene i primi risultati.
Env: APIFY_TOKEN, ANTHROPIC_API_KEY, PROGETTI (massimo,kao,valeria), PER_RICERCA (30), BUDGET_USD (3).
Uscita: strategia/annunci_ricerca.json (dati + analisi per progetto)."""
import json, os, time, urllib.parse, urllib.request

E = os.environ.get
TOK = (E('APIFY_TOKEN') or '').strip()
N = int(E('PER_RICERCA') or 30)
BUDGET = float(E('BUDGET_USD') or 3)
PREZZO = 0.003   # $ per inserzione (misurato a nov: 640 inserzioni = 1,77 $)
ATTORE = 'apify~facebook-ads-scraper'
ORA = time.time()
RICERCHE = {
    'massimo': {'ebook': 'Il colloquio perfetto', 'brand': 'MASSIMO LAVORO',
                'IT': ['colloquio di lavoro', 'curriculum vitae', 'come superare un colloquio', 'trovare lavoro', 'aumento di stipendio'],
                'US': ['job interview', 'resume template', 'interview questions answers'], 'GB': ['job interview tips']},
    'kao': {'ebook': 'Le parole che feriscono', 'brand': 'KAO PSICOLOGIA',
            'IT': ['autostima', 'relazione tossica', 'dipendenza affettiva', 'narcisista', 'psicologia ebook'],
            'US': ['toxic relationship', 'emotional abuse words', 'self esteem workbook'], 'GB': ['narcissist']},
    'valeria': {'ebook': 'Cammina e dimagrisci', 'brand': 'VALERIA FITNESS',
                'IT': ['dimagrire camminando', 'perdere peso', 'dimagrire', 'camminata veloce', 'pancia piatta'],
                'US': ['walking for weight loss', 'walking workout plan', 'lose belly fat'], 'GB': ['walking weight loss']},
}


def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def url(paese, q):
    return ('https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=' + paese +
            '&q=' + urllib.parse.quote(q) + '&search_type=keyword_unordered&media_type=all')


def apify(u):
    req = urllib.request.Request(f'https://api.apify.com/v2/acts/{ATTORE}/run-sync-get-dataset-items?token={TOK}&timeout=600'
                                 f'&maxItems={N}&maxTotalChargeUsd={round(N * PREZZO * 1.5, 2)}', method='POST',
                                 data=json.dumps({'startUrls': [{'url': u}], 'resultsLimit': N, 'activeStatus': 'active',
                                                  'isDetailsPerAd': False, 'onlyTotal': False}).encode(),
                                 headers={'Content-Type': 'application/json'})
    try:
        r = json.loads(urllib.request.urlopen(req, timeout=700).read())
        return r if isinstance(r, list) else []
    except Exception as e:
        log('ricerca non riuscita', str(e)[:120]); return []


def g(d, *chiavi):
    for k in chiavi:
        cur = d
        for p in k.split('.'):
            cur = cur.get(p) if isinstance(cur, dict) else None
        if cur not in (None, '', [], {}):
            return cur
    return None


def ts(x):
    if isinstance(x, (int, float)):
        return x / 1000 if x > 1e12 else x
    if isinstance(x, str):
        try:
            import datetime as dt
            return dt.datetime.fromisoformat(x.replace('Z', '+00:00')).timestamp()
        except Exception:
            return None
    return None


def pulisci(a, paese, q):
    s = a.get('snapshot') or {}
    carte = s.get('cards') or []
    testo = g(s, 'body.text') or (carte[0].get('body') if carte else '') or ''
    if isinstance(testo, dict):
        testo = testo.get('text', '')
    inizio = ts(g(a, 'startDate', 'start_date', 'startDateFormatted'))
    formato = (s.get('displayFormat') or s.get('display_format') or '').upper() or ('CAROSELLO' if len(carte) > 1 else '?')
    if s.get('videos') or any(c.get('videoHdUrl') or c.get('videoSdUrl') for c in carte):
        formato = 'VIDEO'
    return {'pagina': g(a, 'pageName', 'snapshot.pageName', 'page_name') or '', 'paese': paese, 'ricerca': q,
            'giorni_attiva': round((ORA - inizio) / 86400) if inizio else None,
            'varianti': g(a, 'collationCount', 'collation_count') or 1, 'formato': formato,
            'testo': str(testo)[:900], 'titolo': g(s, 'title') or (carte[0].get('title') if carte else '') or '',
            'cta': g(s, 'ctaText', 'cta_text') or '', 'link': g(s, 'linkUrl', 'link_url') or (carte[0].get('linkUrl') if carte else '') or '',
            'piattaforme': g(a, 'publisherPlatform', 'publisher_platform') or '',
            'id': str(g(a, 'adArchiveID', 'adArchiveId', 'ad_archive_id') or ''),
            'immagine': g(s, 'images.0.originalImageUrl', 'videos.0.videoPreviewImageUrl') or (carte[0].get('originalImageUrl') or carte[0].get('videoPreviewImageUrl') if carte else '') or ''}


def claude(prompt):
    req = urllib.request.Request('https://api.anthropic.com/v1/messages', method='POST', data=json.dumps({
        'model': 'claude-sonnet-5-5', 'max_tokens': 8000, 'messages': [{'role': 'user', 'content': prompt}]}).encode(),
        headers={'x-api-key': E('ANTHROPIC_API_KEY', ''), 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    j = json.loads(urllib.request.urlopen(req, timeout=600).read())
    return ''.join(x.get('text', '') for x in j['content'] if x.get('type') == 'text').strip()


OUT = 'strategia/annunci_ricerca.json'
tutto = json.load(open(OUT)) if os.path.exists(OUT) else {}
spesa = 0.0
for p in [x.strip() for x in (E('PROGETTI') or 'massimo,kao,valeria').split(',') if x.strip()]:
    R = RICERCHE[p]; ann, visti = [], set()
    for paese in ('IT', 'US', 'GB'):
        for q in R.get(paese, []):
            if spesa + N * PREZZO > BUDGET:
                log('tetto di spesa raggiunto, mi fermo', round(spesa, 2)); break
            v = apify(url(paese, q)); spesa += len(v) * PREZZO
            for a in v:
                x = pulisci(a, paese, q)
                k = x['id'] or (x['pagina'] + x['testo'][:80])
                if k in visti or not x['testo']:
                    continue
                visti.add(k); ann.append(x)
            log(p, paese, q, len(v), 'inserzioni | spesa stimata $', round(spesa, 2))
    # le migliori: attive da piu' giorni e con piu' varianti (chi spende tiene accese solo quelle che vendono)
    ann.sort(key=lambda x: ((x['giorni_attiva'] or 0) * (1 + min(x['varianti'] or 1, 10) / 5)), reverse=True)
    top = ann[:45]
    analisi = ''
    if top:
        analisi = claude(
            f"Sei un media buyer esperto di infoprodotti. Progetto: {R['brand']}, ebook da 9,99 € «{R['ebook']}», venduto su Gumroad con upsell del bundle da 3 (24,99 €). "
            "Qui sotto le inserzioni ATTIVE nella Libreria inserzioni di Meta sugli stessi argomenti, ordinate dalle piu' longeve (attive da piu' giorni = vendono). "
            "Regole del proprietario: far leva sul PAIN (la persona parte dal punto A, una situazione che le fa male, e compra per arrivare al punto B); "
            "dire IN QUANTO TEMPO ottiene almeno i primi risultati. Scrivi in italiano, concreto, con esempi presi dalle inserzioni:\n"
            "1) I 5 pattern che funzionano di piu' (gancio, pain, promessa con tempo, prova, offerta, CTA), ognuno con 1-2 esempi reali (pagina, giorni attiva).\n"
            "2) Formati che durano di piu' (video, immagine, carosello) e come sono fatti (prime 3 secondi, testo sull'immagine, chi parla).\n"
            "3) Prezzi e offerte visti, e come presentano il prodotto digitale.\n"
            "4) Cosa NON fare (errori o cose che non vediamo mai nelle longeve).\n"
            "5) Per il NOSTRO ebook: 3 ganci pronti, 3 testi principali (max 90 parole, pain A -> soluzione -> B con tempo dei primi risultati -> CTA), "
            "3 titoli brevi (max 40 caratteri), e i 3 concept delle creativita' (Reel, carosello, immagine singola) da produrre.\n"
            "6) Pubblico consigliato (eta', sesso, interessi) dedotto dalle inserzioni.\n\nINSERZIONI:\n" +
            json.dumps([{k: x[k] for k in ('pagina', 'paese', 'giorni_attiva', 'varianti', 'formato', 'titolo', 'testo', 'cta', 'link')} for x in top], ensure_ascii=False))
    tutto[p] = {'data': time.strftime('%Y-%m-%d'), 'ebook': R['ebook'], 'inserzioni_trovate': len(ann), 'migliori': top, 'analisi': analisi}
    json.dump(tutto, open(OUT, 'w'), ensure_ascii=False, indent=1)
    log(p, 'fatto:', len(ann), 'inserzioni,', len(top), 'analizzate')
log('SPESA APIFY STIMATA $', round(spesa, 2))
