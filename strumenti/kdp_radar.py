#!/usr/bin/env python3
"""RADAR KDP (14 dic 2026, Giorgio: «andiamo dove ci sono i soldi, quantità ma anche valore assoluto»).
Nessuna nicchia fissa: legge le classifiche Kindle di Amazon.it e trova le categorie dove ogni giorno girano piu' euro
e dove un libro nuovo puo' entrare.
Livello 1: classifica Kindle di ogni categoria principale (primi N libri, Apify junglee/amazon-bestsellers).
Livello 2: i rami (sottocategorie) delle categorie piu' ricche.
Dettagli (rank assoluto Kindle, recensioni, data, editore) solo per pochi libri a categoria (Apify junglee/amazon-crawler).
Punteggio: EURO AL GIORNO (copie stimate x prezzo x royalty) 55% + ENTRABILITA' 30% + FACILITA' 15%.
Tetto di spesa: TETTO_USD (default 2 $). Uscita: strategia/kdp_radar/AAAA-MM-GG.json e .md.
Modalita' SONDA=1: stampa solo lo schema di input degli attori (gratis)."""
import json, math, os, re, sys, time, urllib.error, urllib.parse, urllib.request
E = os.environ.get
TOK = (E('APIFY_TOKEN') or '').strip()
OUT = 'strategia/kdp_radar'; os.makedirs(OUT, exist_ok=True)
LIV = E('LIVELLO', 'it')   # it = categorie principali; romance = livello 2 sui sottogeneri
PRE = '' if LIV == 'it' else LIV + '_'
SPESO = [0.0]; TETTO = float(E('TETTO_USD', '2'))


def api(path, dati=None, metodo='GET', timeout=900):
    u = 'https://api.apify.com/v2/' + path + ('&' if '?' in path else '?') + 'token=' + TOK
    r = urllib.request.Request(u, data=json.dumps(dati).encode() if dati is not None else None, method=metodo,
                               headers={'Content-Type': 'application/json'})
    try:
        return json.load(urllib.request.urlopen(r, timeout=timeout))
    except urllib.error.HTTPError as e:
        print('Apify errore', e.code, e.read().decode()[:600], flush=True); raise


def corri(attore, dati, tetto):
    tetto = round(min(tetto, TETTO - SPESO[0]), 2)
    if tetto < 0.02:
        raise SystemExit(f'tetto di spesa raggiunto ({SPESO[0]:.2f} $)')
    run = api(f'acts/{attore}/runs?maxTotalChargeUsd={tetto}&waitForFinish=60', dati, 'POST')['data']
    while run['status'] in ('READY', 'RUNNING'):
        time.sleep(10); run = api(f"actor-runs/{run['id']}")['data']
    SPESO[0] += float(run.get('usageTotalUsd') or 0) + float((run.get('stats') or {}).get('chargedUsd') or 0) or tetto * 0.5
    print(f'{attore}: {run["status"]} | spesa finora ~{SPESO[0]:.2f} $', flush=True)
    return api(f"datasets/{run['defaultDatasetId']}/items?clean=1&limit=5000")


# rank assoluto Kindle -> copie al giorno (curva di riferimento per Amazon.it, ebook; stima prudente, da tarare con le nostre vendite)
def copie(bsr):
    if not bsr or bsr <= 0:
        return 0.0
    return round(max(0.0, 2600 * bsr ** -0.86), 2)


def royalty(p):
    return p * (0.70 if 2.99 <= p <= 9.99 else 0.35) / 1.04   # 70% tra 2,99 e 9,99 €, 35% fuori; IVA ebook 4%


FACILE = {  # 15%: possiamo farlo bene con testo + copertina? (1 = facile, 0 = molto difficile)
    'fumett': 0.1, 'manga': 0.1, 'graphic': 0.1, 'bambin': 0.5, 'ragazz': 0.6, 'cucina': 0.6, 'ricett': 0.6, 'arte': 0.4,
    'fotograf': 0.3, 'narrativa': 0.6, 'romanz': 0.6, 'rosa': 0.6, 'gialli': 0.5, 'fantasy': 0.5, 'medicin': 0.2, 'diritto': 0.3,
    'scolast': 0.3, 'universit': 0.2, 'lingue': 0.5}
def facilita(nome):
    n = nome.lower()
    return min([v for k, v in FACILE.items() if k in n] or [0.9])


def main():
    if E('SONDA'):
        for a in ('junglee~amazon-bestsellers', 'junglee~amazon-crawler'):
            b = api(f'acts/{a}/builds/default')['data']
            print('==', a, json.dumps((b.get('inputSchema') and json.loads(b['inputSchema']) or b.get('actorDefinition', {}).get('input', {})).get('properties', {}), ensure_ascii=False)[:3000])
        return
    N1 = int(E('N1', '10'))
    radice = E('RADICE', 'https://www.amazon.it/gp/bestsellers/digital-text/827182031')   # Kindle eBook (non tutto il Kindle Store)
    # LIVELLO 1: tutte le categorie principali Kindle, primi N1 libri ciascuna
    cats = [c['url'] for c in json.load(open(f'{OUT}/categorie_{LIV}.json'))['categorie']]
    g = f'{OUT}/{PRE}grezzo_l1.json'
    vecchio = json.load(open(g)) if os.path.exists(g) else []
    if E('RIUSA') and len({x.get('categoryName') for x in vecchio}) > 5:
        righe = vecchio; print('classifiche gia lette oggi: riuso, nessuna spesa')
        lette = {x.get('categoryName') for x in vecchio}
        manc = [c['url'] for c in json.load(open(f'{OUT}/categorie_{LIV}.json'))['categorie'] if c['nome'] not in lette]
        if manc and not E('SOLO_CALCOLO'):
            print('categorie mancanti, le leggo:', len(manc))
            righe = vecchio + corri('junglee~amazon-bestsellers', {'categoryUrls': manc, 'maxItemsPerStartUrl': N1, 'depthOfCrawl': 1}, 0.4)
            json.dump(righe, open(g, 'w'), ensure_ascii=False)
    else:
      righe = corri('junglee~amazon-bestsellers', {'categoryUrls': cats, 'maxItemsPerStartUrl': N1, 'depthOfCrawl': 1}, 1.1)
      json.dump(righe, open(g, 'w'), ensure_ascii=False)
    cat = {}
    for r in righe:
        c = r.get('categoryName') or r.get('category') or '?'
        if c in ('Kindle Store', 'Kindle eBooks', 'eBook Kindle'):
            continue   # la classifica generale non e' una categoria
        p = r.get('price'); p = p.get('value') if isinstance(p, dict) else p
        try:
            p = float(str(p).replace(',', '.').replace('€', '').strip()) if p not in (None, '') else 0.0
        except ValueError:
            p = 0.0
        cat.setdefault(c, {'nome': c, 'url': r.get('categoryUrl'), 'percorso': r.get('categoryFullName'), 'libri': []})['libri'].append(
            {'pos': int(r.get('position') or 0), 'titolo': r.get('name'), 'prezzo': p, 'url': r.get('url')})
    print('categorie lette:', len(cat))
    # dettagli (rank assoluto, recensioni, data, editore) per il n.1 e il n.N1 di ogni categoria: 2 libri a categoria
    if not cat:
        raise SystemExit('nessuna categoria letta: controllare grezzo_l1.json')
    urls = []
    for c in cat.values():
        c['libri'].sort(key=lambda x: x['pos'])
        for l in (c['libri'][0], c['libri'][-1]):
            if l.get('url') and {'url': l['url']} not in urls:
                urls.append({'url': l['url']})
    gd = f'{OUT}/{PRE}grezzo_dettagli.json'
    vecchi = json.load(open(gd)) if os.path.exists(gd) else []
    noti = {x.get('asin') for x in vecchi}
    mancano = [u for u in urls if re.search(r'/dp/(\w{10})', u['url']) and re.search(r'/dp/(\w{10})', u['url']).group(1) not in noti]
    det = vecchi
    if mancano and not E('SOLO_CALCOLO'):
        det = vecchi + corri('junglee~amazon-crawler', {'categoryOrProductUrls': mancano, 'scrapeProductDetails': True, 'maxItemsPerStartUrl': 1,
                                                       'proxyCountry': 'AUTO_SELECT_PROXY_COUNTRY'}, 0.6)
        json.dump(det, open(gd, 'w'), ensure_ascii=False)
    D = {}
    for x in det:
        att = {a.get('key'): a.get('value') for a in (x.get('attributes') or [])}
        bsr = next((int(b['rank']) for b in (x.get('bestsellerRanks') or []) if b.get('category') == 'Kindle Store' and b.get('rank')), None)
        anno = re.search(r'(20\d\d)', att.get('Publication date') or '')
        D[x.get('asin') or ''] = {'bsr': bsr, 'recensioni': int(x.get('reviewsCount') or 0), 'autore': x.get('author'),
                                  'editore': att.get('Publisher') or '', 'self': not att.get('Publisher'),
                                  'anno': int(anno.group(1)) if anno else None, 'titolo_det': x.get('title')}
    def asin(u):
        m = re.search(r'/dp/(\w{10})', u or ''); return m.group(1) if m else ''
    tab = []
    for c in cat.values():
        L = c['libri']; a, z = D.get(asin(L[0]['url']), {}), D.get(asin(L[-1]['url']), {})
        b1, bn = a.get('bsr'), z.get('bsr')
        if not b1:
            continue
        bn = bn or b1 * 20
        # rank dei libri intermedi stimato tra il primo e l'ultimo (scala logaritmica)
        stime = [math.exp(math.log(b1) + (math.log(bn) - math.log(b1)) * i / max(1, len(L) - 1)) for i in range(len(L))]
        cp = [copie(s) for s in stime]
        prezzi = [l['prezzo'] for l in L if l['prezzo']] or [0]
        euro = sum(c_ * royalty(l['prezzo'] or 0) for c_, l in zip(cp, L))
        rec = [v.get('recensioni', 0) for v in (a, z)]
        # entrabilita': poche recensioni, libri autopubblicati e recenti (2026) tra quelli in classifica = porta aperta
        entr = (0.4 * (1.0 if min(rec) < 50 else 0.7 if min(rec) < 300 else 0.4 if min(rec) < 2000 else 0.15)
                + 0.35 * sum(1 for v in (a, z) if v.get('self')) / 2 + 0.25 * sum(1 for v in (a, z) if (v.get('anno') or 0) >= 2026) / 2)
        entr = round(entr, 2)
        c.update({'copie_giorno': round(sum(cp), 1), 'euro_giorno_top': round(euro, 2), 'prezzo_medio': round(sum(prezzi) / len(prezzi), 2),
                  'bsr_primo': b1, 'bsr_ultimo': bn, 'recensioni_min': min(rec), 'entrabilita': entr, 'autori': [(v.get('autore'), v.get('editore') or 'autopubblicato', v.get('anno')) for v in (a, z)], 'facilita': facilita(c['nome'])})
        tab.append(c)
    mx = max([c['euro_giorno_top'] for c in tab] or [1])
    for c in tab:
        c['punteggio'] = round(100 * (0.55 * math.sqrt(c['euro_giorno_top'] / mx) + 0.30 * c['entrabilita'] + 0.15 * c['facilita']), 1)
    tab.sort(key=lambda c: -c['punteggio'])
    oggi = time.strftime('%Y-%m-%d')
    json.dump({'data': oggi, 'spesa_usd': round(SPESO[0], 2), 'categorie': tab}, open(f'{OUT}/{oggi}{"" if not PRE else "_" + LIV}.json', 'w'), ensure_ascii=False, indent=1)
    md = [f'# Radar KDP Amazon.it - {oggi}', f'Spesa: ~{SPESO[0]:.2f} $ | categorie lette: {len(cat)}, con dati completi: {len(tab)}', '',
          '| # | Categoria | € al giorno per noi (primi %d, royalty) | Copie al giorno | Prezzo medio | Recensioni min | Entrabilità | Facilità | Punteggio |' % N1, '|---|---|---|---|---|---|---|---|---|']
    for i, c in enumerate(tab, 1):
        md.append(f"| {i} | {c['nome']} | {c['euro_giorno_top']:.0f} € | {c['copie_giorno']:.0f} | {c['prezzo_medio']:.2f} € | {c['recensioni_min']} | {c['entrabilita']} | {c['facilita']} | {c['punteggio']} |")
    md += ['', '## Primi libri delle 5 categorie migliori']
    for c in tab[:int(E('MOSTRA', '5'))]:
        md.append(f"### {c['nome']}")
        md.append(f"Chi firma (n.1 e n.{N1}): " + '; '.join(f'{x[0]} ({x[1]}, {x[2]})' for x in c['autori']))
        md += [f"- {l['pos']}. {l['titolo']} - {l['prezzo']:.2f} €" for l in c['libri']]
    open(f'{OUT}/{oggi}{"" if not PRE else "_" + LIV}.md', 'w').write('\n'.join(md))
    print('\n'.join(md[:40]))


if __name__ == '__main__':
    main()
