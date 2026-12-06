#!/usr/bin/env python3
"""MAPPA SETTORI (6 dic 2026, Giorgio): per ogni settore (psicologia, fitness, lavoro; poi soldi, mindset) gli inserzionisti
ITALIANI che vendono ebook / corsi / videocorsi su Meta (Facebook + Instagram), tabelle SEPARATE per settore.
Per ogni venditore: inserzioni attive, da quanti giorni e' accesa la piu' vecchia (= da quanto vende), link pubblicizzati,
piattaforma del sito (Gumroad/Shopify/WooCommerce/Kajabi...), prodotti e prezzi, e STIMA della spesa al mese
(Meta non pubblica la spesa delle inserzioni commerciali: si stima dalla copertura UE di ogni inserzione x CPM Italia).
Env: APIFY_TOKEN, BUDGET_USD (3), SETTORI (psicologia,fitness,lavoro), PAGINE_PER_SETTORE (5). Uscita: strategia/mappa_settori.json"""
import json, os, re, sys, time, urllib.parse, urllib.request
sys.argv = [sys.argv[0]]
_d = os.path.dirname(os.path.abspath(__file__))
exec(open(f'{_d}/concorrenti.py').read().split('spesa, out = 0.0, []')[0])   # apify, pulisci, prodotti, prezzi_pagina, get, log
BUDGET = float(os.environ.get('BUDGET_USD') or 3)
SETTORI = (os.environ.get('SETTORI') or 'psicologia,fitness,lavoro').split(',')
TOP = int(os.environ.get('PAGINE_PER_SETTORE') or 5)
SOLO = set(filter(None, (os.environ.get('PAGINE_ID') or '').split(',')))   # se dato: si misurano queste pagine (oltre a quelle gia' in cache)
NS = int(os.environ.get('PER_RICERCA') or 30)   # inserzioni lette per ricerca (30 = leggera, 100 = profonda)
NP = 30                  # inserzioni lette per pagina venditore
QUOTA_SCAN = float(os.environ.get('QUOTA_SCAN') or 0.55)   # parte del budget per le ricerche, il resto per misurare i venditori
CPM = (4.0, 9.0)         # euro ogni 1000 impression in Italia (forchetta prudente)
FREQ = 1.4               # impression per persona raggiunta
RICERCHE = {
    'generale': ['ebook', 'scarica ebook', 'ebook pdf', 'guida pdf', 'videocorso', 'corso online', 'masterclass', 'workbook'],
    'psicologia': ['ebook autostima', 'corso online autostima', 'videocorso relazioni', 'dipendenza affettiva corso',
                   'farlo tornare', 'corso online ansia'],
    'fitness': ['ebook dimagrire', 'programma allenamento a casa', 'videocorso pilates', 'corso online dimagrire',
                'piano alimentare pdf', 'allenamento over 50'],
    'lavoro': ['corso colloquio di lavoro', 'curriculum vitae guida', 'corso online trovare lavoro', 'corso concorso pubblico',
               'corso linkedin', 'lavoro da casa corso'],
    'ecommerce': ['corso ecommerce', 'ebook ecommerce', 'vendere online corso', 'corso shopify', 'corso dropshipping', 'corso amazon fba'],
    'ecommerce_coaching': ['coaching ecommerce', 'consulenza ecommerce', 'mentor ecommerce', 'consulenza shopify',
                           'aumentare vendite online consulenza', 'call gratuita ecommerce'],
    'soldi': ['ebook finanza personale', 'corso online investire', 'risparmiare guida pdf', 'corso trading'],
    # 6 dic (Giorgio): ricerca PROFONDA psicologia, 20 parole, per capire se la leggera basta
    'psicologia_profonda': ['ebook autostima', 'corso online autostima', 'videocorso relazioni', 'dipendenza affettiva corso',
                            'farlo tornare', 'corso online ansia', 'relazione tossica', 'narcisista', 'riconquistare ex',
                            'attacchi di panico corso', 'guida gratuita psicologia', 'ebook psicologia', 'corso gelosia',
                            'superare una separazione', 'amore non corrisposto', 'manipolazione emotiva', 'videocorso ansia',
                            'crescita personale ebook', 'intelligenza emotiva corso', 'corso online psicologia'],
    'mindset': ['ebook mindset', 'corso crescita personale', 'videocorso motivazione', 'abitudini ebook', 'ebook filosofia', 'stoicismo'],
}
DIGITALE = re.compile(r'e-?book|pdf|corso|videocors|guida|workshop|webinar|masterclass|metodo|percorso|programma|academy|lezion|libro|kindle|protocollo|schede|coach|consulen|mentor|call gratuita|chiamata gratuita|sessione strategica', re.I)
IT = re.compile(r'\b(il|di|che|per|non|una|della|sono|come|questo|anche|più|tuo|tua)\b', re.I)
NO = re.compile(r'play\.google|apps\.apple|itunes\.apple', re.I)
FIRME = [('Gumroad', 'gumroad'), ('Kajabi', 'kajabi'), ('Shopify', 'cdn.shopify|myshopify'), ('WooCommerce', 'woocommerce'),
         ('Systeme.io', 'systeme.io'), ('Teachable', 'teachable'), ('Thinkific', 'thinkific'), ('ClickFunnels', 'clickfunnels'),
         ('HighLevel', 'leadconnectorhq|msgsndr|highlevel'), ('Payhip', 'payhip'), ('Podia', 'podia'), ('Amazon', 'amazon\\.'),
         ('WordPress', 'wp-content'), ('Elementor', 'elementor')]
ORA_ = time.time()


CACHE = None


def cache():
    """6 dic: ricerche gia' pagate negli ultimi 3 giorni (stesso indirizzo, stessi dettagli) -> si rileggono gratis da Apify"""
    global CACHE
    if CACHE is not None:
        return CACHE
    CACHE = {}
    try:
        r = json.loads(urllib.request.urlopen(f'https://api.apify.com/v2/acts/{ATTORE}/runs?token={TOK}&desc=1&limit=300', timeout=60).read())
        for x in r['data']['items']:
            if x.get('status') != 'SUCCEEDED' or ts(x.get('startedAt')) < ORA_ - 3 * 86400:
                continue
            try:
                inp = json.loads(urllib.request.urlopen(f"https://api.apify.com/v2/key-value-stores/{x['defaultKeyValueStoreId']}/records/INPUT?token={TOK}", timeout=30).read())
                k = (inp['startUrls'][0]['url'], bool(inp.get('isDetailsPerAd')))
                CACHE.setdefault(k, x['defaultDatasetId'])
            except Exception:
                pass
    except Exception as e:
        log('cache non letta', str(e)[:80])
    log('ricerche in cache', len(CACHE))
    return CACHE


def apify2(u, n, dettagli):
    ds = cache().get((u, bool(dettagli)))
    if ds:
        try:
            v = json.loads(urllib.request.urlopen(f'https://api.apify.com/v2/datasets/{ds}/items?token={TOK}&clean=true', timeout=120).read())
            if v:
                apify2.gratis += 1
                return v
        except Exception:
            pass
    req = urllib.request.Request(f'https://api.apify.com/v2/acts/{ATTORE}/run-sync-get-dataset-items?token={TOK}&timeout=600'
                                 f'&maxItems={n}&maxTotalChargeUsd={round(n * PREZZO * 2, 2)}', method='POST',
                                 data=json.dumps({'startUrls': [{'url': u}], 'resultsLimit': n, 'activeStatus': 'active',
                                                  'isDetailsPerAd': dettagli, 'onlyTotal': False}).encode(),
                                 headers={'Content-Type': 'application/json'})
    try:
        r = json.loads(urllib.request.urlopen(req, timeout=700).read())
        return r if isinstance(r, list) else []
    except Exception as e:
        log('non riuscita', str(e)[:120]); return []


apify2.gratis = 0


def cerca(d, pat, path=''):
    """tutti i valori numerici sotto chiavi che contengono pat (es. reach)"""
    out = []
    if isinstance(d, dict):
        for k, v in d.items():
            if re.search(pat, k, re.I) and isinstance(v, (int, float)) and not isinstance(v, bool):
                out.append((path + k, v))
            elif re.search(pat, k, re.I) and isinstance(v, dict):
                for kk in ('upper_bound', 'lower_bound', 'value'):
                    if isinstance(v.get(kk), (int, float)):
                        out.append((path + k + '.' + kk, v[kk]))
            out += cerca(v, pat, path + k + '.')
    elif isinstance(d, list):
        for x in d[:50]:
            out += cerca(x, pat, path)
    return out


def piattaforma(u):
    try:
        h = get(u)
    except Exception:
        return []
    return [n for n, p in FIRME if re.search(p, h, re.I)]


spesa, mappa, chiavi_viste = 0.0, {}, None
for st in SETTORI:
    vend = {}
    for q in RICERCHE[st]:
        if spesa + NS * PREZZO > BUDGET * QUOTA_SCAN:
            break
        g0 = apify2.gratis; v = apify2(url('IT', q), NS, False); spesa += 0 if apify2.gratis > g0 else len(v) * PREZZO
        for a in v:
            x = pulisci(a, 'IT', q); pid = str(g(a, 'pageId', 'page_id', 'snapshot.pageId') or '')
            t = ' '.join([x['testo'], x['titolo'], x['link']])
            if chiavi_viste is None:
                chiavi_viste = 'scan:' + ','.join(sorted(a.keys())); log('CHIAVI SCAN', chiavi_viste)
            pid = pid or 'nome:' + x['pagina']
            if NO.search(x['link']) or not DIGITALE.search(t) or len(IT.findall(x['testo'] + ' ' + x['titolo'])) < 2:
                continue
            r = vend.setdefault(pid, {'pagina': x['pagina'], 'page_id': pid, 'trovate': 0, 'ricerche': set(), 'link': set(), 'esempi': []})
            r['trovate'] += 1; r['ricerche'].add(q)
            if x['link']: r['link'].add(x['link'].split('?')[0])
            if len(r['esempi']) < 3: r['esempi'].append({'id': x['id'], 'giorni': x['giorni_attiva'], 'testo': x['testo'][:200], 'formato': x['formato']})
        log(st, q, len(v), 'lette | venditori', len(vend), '| spesa $', round(spesa, 2))
    mappa[st] = vend
# seconda passata: pagina di ogni venditore (tutte le inserzioni attive + copertura UE), i piu' presenti per primi
for st in SETTORI:
    ordine = sorted(mappa[st].values(), key=lambda r: -r['trovate'])
    for i, r in enumerate(ordine):
        r['ricerche'] = sorted(r['ricerche']); r['link'] = sorted(r['link'])[:8]
        if ((r['page_id'] in SOLO) if SOLO else i < TOP) and not r['page_id'].startswith('nome:') and spesa + NP * PREZZO * 1.5 <= BUDGET:
            u = ('https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=IT&view_all_page_id='
                 + r['page_id'] + '&search_type=page&media_type=all')
            g0 = apify2.gratis; v = apify2(u, NP, True); spesa += 0 if apify2.gratis > g0 else len(v) * PREZZO * 1.5
            if v and not str(chiavi_viste).startswith('det:'):
                chiavi_viste = 'det:' + ','.join(sorted(v[0].keys())); log('CHIAVI', chiavi_viste); log('REACH', cerca(v[0], 'reach|spend|impression')[:10])
            gg, mese_min, mese_max, cop = [], 0.0, 0.0, 0
            for a in v:
                x = pulisci(a, 'IT', '')
                if x['giorni_attiva'] is not None: gg.append(x['giorni_attiva'])
                if x['link']: r['link'] = sorted(set(r['link']) | {x['link'].split('?')[0]})[:12]
                rc = [val for k, val in cerca(a, 'reach') if 'lower' not in k]
                if rc and x['giorni_attiva'] is not None:
                    reach = max(rc); cop += reach; mesi = max(x['giorni_attiva'], 1) / 30
                    imp = reach * FREQ / mesi
                    mese_min += imp * CPM[0] / 1000; mese_max += imp * CPM[1] / 1000
            r.update({'attive': len(v), 'attive_oltre': len(v) >= NP, 'giorni_piu_vecchia': max(gg) if gg else None,
                      'copertura_ue_totale': cop or None,
                      'spesa_mese_eur': [round(mese_min), round(mese_max)] if cop else None,
                      'libreria': u})
            log(st, r['pagina'], '| attive', len(v), '| giorni', r['giorni_piu_vecchia'], '| spesa mese', r['spesa_mese_eur'], '| $', round(spesa, 2))
        if i < 12 and r['link']:
            r['piattaforma'] = piattaforma(r['link'][0])
            pf, pr = prodotti(r['link'][0]); r['negozio'] = pf; r['prodotti'] = pr[:30]
            r['pagine'] = [prezzi_pagina(l) for l in r['link'][:4] if l.startswith('http')]
    mappa[st] = ordine
os.makedirs('strategia/mappa', exist_ok=True)   # un file per settore: lanci diversi non si pestano
for st, righe in mappa.items():
    json.dump({'data': time.strftime('%Y-%m-%d'), 'settore': st, 'chiavi_apify': chiavi_viste, 'venditori': righe},
              open(f'strategia/mappa/{st}.json', 'w'), ensure_ascii=False, indent=1)
log('FATTO spesa $', round(spesa, 2))
