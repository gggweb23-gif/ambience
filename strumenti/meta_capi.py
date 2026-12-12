#!/usr/bin/env python3
"""VENDITE GUMROAD -> META (API Conversions), 12 dic 2026, Giorgio.
Ogni vendita dei 3 brand arriva a Meta come evento "Purchase" dal server, anche quando il pixel del browser la perde
(blocco cookie, PayPal, Safari). Cosi' le campagne Vendite imparano chi compra davvero.
- event_id = id della vendita Gumroad (Meta non conta due volte lo stesso acquisto se arriva anche dal pixel con lo stesso id)
- dati cliente solo cifrati (sha256) come richiede Meta; nei log niente nomi o email
- fbclid preso dal link della sponsorizzata (referrer) -> Meta collega la vendita all'annuncio cliccato
- registro delle vendite gia' inviate: vendite/capi_inviati.json (solo impronte dell'id, nessun dato personale)
- primo giro di un brand: le vendite vecchie si segnano come gia' viste senza inviarle (il pixel le aveva gia' contate),
  tranne i brand in RECUPERA (es. KAO, la cui vendita dell'11 dic il pixel ha perso). Meta accetta eventi fino a 7 giorni.
"""
import datetime, hashlib, json, os, re, time, urllib.parse, urllib.request

BRAND = {
    'kao':     {'gumroad': 'GUMROAD_TOKEN',         'pixel': '1871809283939165', 'capi': 'META_CAPI_KAO'},
    'massimo': {'gumroad': 'GUMROAD_TOKEN_MASSIMO', 'pixel': '2605210803316484', 'capi': 'META_CAPI_MASSIMO'},
    'valeria': {'gumroad': 'GUMROAD_TOKEN_VALERIA', 'pixel': '1700757301420828', 'capi': 'META_CAPI_VALERIA'},
}
REGISTRO = 'vendite/capi_inviati.json'
RECUPERA = {b.strip().lower() for b in os.environ.get('RECUPERA', '').split(',') if b.strip()}
GRAPH = 'https://graph.facebook.com/v21.0'


def h(x):
    x = (x or '').strip().lower()
    return hashlib.sha256(x.encode()).hexdigest() if x else None


def impronta(sale_id):
    return hashlib.sha256(('gumroad:' + sale_id).encode()).hexdigest()[:20]


def vendite(token, dal):
    out, pagina = [], ''
    while True:
        q = {'access_token': token, 'after': dal}
        if pagina:
            q['page_key'] = pagina
        r = json.load(urllib.request.urlopen('https://api.gumroad.com/v2/sales?' + urllib.parse.urlencode(q), timeout=60))
        out += r.get('sales', [])
        pagina = r.get('next_page_key')
        if not pagina:
            return out


def evento(v):
    ts = int(datetime.datetime.fromisoformat(v['created_at'].replace('Z', '+00:00')).timestamp())
    ref = str(v.get('referrer') or '')
    fbclid = (urllib.parse.parse_qs(urllib.parse.urlparse(ref).query).get('fbclid') or [''])[0]
    nome = (v.get('full_name') or '').split()
    ud = {'em': [h(v.get('email') or v.get('purchase_email'))],
          'country': [h(v.get('country_iso2'))],
          'zp': [h(re.sub(r'\s', '', str(v.get('zip_code') or '')))],
          'fn': [h(nome[0])] if nome else None,
          'ln': [h(nome[-1])] if len(nome) > 1 else None,
          'external_id': [h(str(v.get('email') or v.get('purchase_email') or ''))]}
    if fbclid:
        ud['fbc'] = f'fb.1.{ts * 1000}.{fbclid}'
    ud = {k: x for k, x in ud.items() if x and x != [None]}
    url = ref.split('?')[0] if ref.startswith('http') else ''
    e = {'event_name': 'Purchase', 'event_time': ts, 'event_id': v['id'], 'action_source': 'website', 'user_data': ud,
         'custom_data': {'value': round(float(v.get('price', 0)) / 100, 2), 'currency': (v.get('currency') or 'eur').upper(),
                         'content_ids': [v.get('product_id')], 'content_name': v.get('product_name'),
                         'content_type': 'product', 'order_id': str(v.get('order_id') or v['id'])}}
    if url:
        e['event_source_url'] = url
    return e, bool(fbclid)


def main():
    reg = json.load(open(REGISTRO)) if os.path.exists(REGISTRO) else {}
    adesso = time.time()
    dal = (datetime.datetime.utcnow() - datetime.timedelta(days=7)).strftime('%Y-%m-%d')
    cambiato = False
    for b, c in BRAND.items():
        tg, tc = os.environ.get(c['gumroad'], '').strip(), os.environ.get(c['capi'], '').strip()
        print(f'[{b.upper()}] token Gumroad: {"OK" if tg else "MANCA"} | token Meta: {"OK" if tc else "MANCA"}')
        if not (tg and tc):
            continue
        visti = set(reg.get(b, []))
        primo_giro = b not in reg
        nuove = []
        for v in vendite(tg, dal):
            if v.get('refunded') or v.get('chargedback') or float(v.get('price', 0)) <= 0:
                continue
            ts = datetime.datetime.fromisoformat(v['created_at'].replace('Z', '+00:00')).timestamp()
            if adesso - ts > 7 * 86400 - 3600 or impronta(v['id']) in visti:
                continue
            nuove.append(v)
        if primo_giro and b not in RECUPERA:
            print(f'  primo giro: {len(nuove)} vendite gia\' contate dal pixel, segnate come viste senza inviarle')
            reg[b] = sorted(visti | {impronta(v['id']) for v in nuove}); cambiato = True
            continue
        if not nuove:
            print('  nessuna vendita nuova')
            reg.setdefault(b, sorted(visti)); cambiato = cambiato or primo_giro
            continue
        eventi = [evento(v) for v in nuove]
        dati = urllib.parse.urlencode({'data': json.dumps([e for e, _ in eventi]), 'access_token': tc}).encode()
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(f'{GRAPH}/{c["pixel"]}/events', data=dati), timeout=60))
        except urllib.error.HTTPError as err:
            print(f'  ERRORE Meta HTTP {err.code}: {err.read()[:400]!r}')
            continue
        con_annuncio = sum(1 for _, f in eventi if f)
        print(f'  inviate {len(nuove)} vendite ({con_annuncio} con click della sponsorizzata), Meta ha ricevuto: {r.get("events_received")}')
        for v in nuove:
            print(f'    - {v["created_at"][:16]}Z  {v.get("product_name")}  {float(v.get("price", 0)) / 100:.2f}')
        reg[b] = sorted(visti | {impronta(v['id']) for v in nuove}); cambiato = True
    if cambiato:
        os.makedirs(os.path.dirname(REGISTRO), exist_ok=True)
        json.dump(reg, open(REGISTRO, 'w'), indent=0)


if __name__ == '__main__':
    main()
