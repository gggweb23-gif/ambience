#!/usr/bin/env python3
"""MAPPA - TUTTE LE PAGINE FINALI DI VENDITA (6 dic 2026, Giorgio: «per ogni venditore tutte le pagine finali dove vendono, l'ultimo step,
così capisco quanti prodotti offrono: ebook, corso, consulenza, scarica PDF, e a che prezzo»).
Per ogni venditore delle tabelle: link di tutte le sue inserzioni (dalle ricerche gia' pagate, gratis) -> pagina di arrivo ->
pulsanti di acquisto/checkout seguiti di un passo -> Claude Haiku legge le pagine e scrive l'elenco prodotti {nome, tipo, prezzo, link}.
Nessuna spesa Apify. Uscita: strategia/mappa/prodotti.json"""
import html as H, json, os, re, sys, urllib.parse, urllib.request
_d = os.path.dirname(os.path.abspath(__file__))
exec(open(f'{_d}/mappa_settori.py').read().split('spesa, mappa, chiavi_viste = 0.0, {}, None')[0])
URLP = lambda pid: ('https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=IT&view_all_page_id='
                    + pid + '&search_type=page&media_type=all')
COMPRA = re.compile(r'checkout|carrello|cart|acquist|compra|order|ordina|pay\.|/pay|offers?/|offerta|iscriv|prodott|products?/|shop|thrivecart|'
                    r'gumroad|payhip|systeme|stripe|kajabi|sales|vendita|prezzo|bundle|pacchetto|corso|ebook|scarica|download', re.I)
NO = re.compile(r'facebook\.com|instagram\.com|whatsapp|youtube|tiktok|linkedin|twitter|x\.com|privacy|cookie|termini|terms|login|accedi|'
                r'\.(jpg|png|webp|pdf|css|js)(\?|$)', re.I)


def scarica(u):
    try:
        return get(u, 20)
    except Exception:
        return ''


def testo(h):
    h = re.sub(r'(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>', ' ', h)
    t = re.sub(r'(?s)<[^>]+>', ' ', h)
    return re.sub(r'\s+', ' ', H.unescape(t)).strip()


def link_acquisto(base, h):
    out = []
    for href, lab in re.findall(r'(?is)<a[^>]+href=["\']([^"\'#]+)["\'][^>]*>(.*?)</a>', h):
        u = urllib.parse.urljoin(base, H.unescape(href))
        lab = testo(lab)[:60]
        if u.startswith('http') and not NO.search(u) and (COMPRA.search(u) or COMPRA.search(lab)):
            out.append((u.split('#')[0], lab))
    vis, ris = set(), []
    for u, l in out:
        if u not in vis and u.rstrip('/') != base.rstrip('/'):
            vis.add(u); ris.append((u, l))
    return ris[:10]


def estratto(u, h):
    t = re.search(r'(?is)<title[^>]*>(.*?)</title>', h)
    tt = testo(h)
    pezzi = [m.group(0) for m in re.finditer(r'.{0,90}(?:€|EUR|euro)\s?\d|.{0,60}\d+[.,]?\d*\s?(?:€|EUR|euro).{0,40}', tt)][:12]
    return {'link': u, 'titolo': H.unescape(t.group(1)).strip()[:120] if t else '', 'parole': len(tt.split()), 'immagini': len(re.findall(r'(?i)<img', h)),
            'inizio': tt[:500], 'prezzi': pezzi}


def claude(prompt):
    k = os.environ.get('ANTHROPIC_API_KEY')
    req = urllib.request.Request('https://api.anthropic.com/v1/messages', method='POST', data=json.dumps({
        'model': 'claude-haiku-4-5-20251001', 'max_tokens': 2500, 'messages': [{'role': 'user', 'content': prompt}]}).encode(),
        headers={'x-api-key': k, 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    t = json.loads(urllib.request.urlopen(req, timeout=180).read())['content'][0]['text']
    return json.loads(t[t.index('['):t.rindex(']') + 1])


# elenco venditori di tutte le tabelle (+ numeri di pagina ritrovati)
V = {}
try:
    for st, L in json.load(open('strategia/mappa_settori.json'))['settori'].items():
        for r in L:
            V.setdefault(r['pagina'], {'page_id': r['page_id'], 'link': set()})['link'] |= set(r.get('link') or [])
except Exception:
    pass
for f in os.listdir('strategia/mappa'):
    if f in ('tema.json', 'prodotti.json'):
        continue
    for r in json.load(open(f'strategia/mappa/{f}'))['venditori']:
        V.setdefault(r['pagina'], {'page_id': r['page_id'], 'link': set()})['link'] |= set(r.get('link') or [])
try:
    for nome, m in json.load(open('strategia/mappa/tema.json')).get('pagine_trovate', {}).items():
        if m:
            V.setdefault(m[0][0], {'page_id': m[0][1], 'link': set()})
except Exception:
    pass
try:
    for c in json.load(open('strategia/concorrenti.json')):
        for p in c.get('pagine_pubblicizzate') or []:
            for k in V:
                if c['nome'].split(' (')[0].lower() in k.lower():
                    V[k]['link'].add(p['link'])
except Exception:
    pass
SOLO = set(filter(None, (os.environ.get('SOLO') or '').split('|')))
C = cache()
out = {}
for nome, r in V.items():
    if SOLO and nome not in SOLO:
        continue
    ds = C.get((URLP(r['page_id']), True)) or C.get((URLP(r['page_id']), False))
    if ds:
        try:
            for a in json.loads(urllib.request.urlopen(f'https://api.apify.com/v2/datasets/{ds}/items?token={TOK}&clean=true', timeout=120).read()):
                l = pulisci(a, 'IT', '')['link']
                if l:
                    r['link'].add(l)
        except Exception:
            pass
    arrivi = sorted({l.split('?')[0] for l in r['link'] if l.startswith('http') and not NO.search(l) and 'fb.me' not in l})[:10]
    pagine, viste = [], set()
    for u in arrivi:
        h = scarica(u)
        if not h:
            continue
        pagine.append(estratto(u, h)); viste.add(u)
        for v, lab in link_acquisto(u, h)[:5]:
            if v in viste or len(pagine) >= 22:
                continue
            h2 = scarica(v); viste.add(v)
            if h2:
                e = estratto(v, h2); e['pulsante'] = lab; pagine.append(e)
    if not pagine:
        out[nome] = {'page_id': r['page_id'], 'prodotti': [], 'nota': 'nessuna pagina leggibile (solo modulo Meta, Instagram o WhatsApp)'}
        log(nome, '| nessuna pagina'); continue
    prompt = ('Sei un analista. Queste sono le pagine web di un venditore italiano (pagine di arrivo delle sue pubblicita\' e pagine di acquisto). '
              'Elenca TUTTI i prodotti diversi che vende o regala come primo passo: ebook/PDF, libro, guida gratuita, videocorso, corso, '
              'webinar/masterclass, percorso, coaching/consulenza, abbonamento/club, prodotto fisico. Per ognuno: nome, tipo, prezzo '
              '(come scritto, es. "9,90 €", "gratis", "da 497 €"; "non indicato" se manca), link = la pagina piu\' vicina all\'acquisto. '
              'Non inventare nulla che non sia nelle pagine. Rispondi SOLO con un array JSON: '
              '[{"nome":"","tipo":"","prezzo":"","link":""}]\n\n' + json.dumps(pagine, ensure_ascii=False)[:60000])
    try:
        pr = claude(prompt)
    except Exception as e:
        pr = []; log('lettura non riuscita', nome, str(e)[:80])
    out[nome] = {'page_id': r['page_id'], 'prodotti': pr, 'pagine_lette': len(pagine),
                 'pagine': [{k: p.get(k) for k in ('link', 'titolo', 'parole', 'immagini', 'pulsante')} for p in pagine]}
    log(nome, '| pagine', len(pagine), '| prodotti', len(pr), '|', '; '.join(f"{p.get('nome','')[:30]} {p.get('prezzo','')}" for p in pr[:6]))
    json.dump(out, open('strategia/mappa/prodotti.json', 'w'), ensure_ascii=False, indent=1)
json.dump(out, open('strategia/mappa/prodotti.json', 'w'), ensure_ascii=False, indent=1)
log('FATTO', len(out), 'venditori')
