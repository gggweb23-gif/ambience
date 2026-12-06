#!/usr/bin/env python3
"""MAPPA - QUANTE INSERZIONI SONO SUL TEMA (6 dic 2026, Giorgio: «Corsi.it ha 30 inserzioni attive: sono tutte di psicologia?»).
Gratis: rilegge da Apify le ricerche gia' pagate (ultimi 3 giorni).
1) per ogni venditore misurato: quante delle sue inserzioni attive parlano del tema della categoria, e la spesa stimata solo di quelle;
2) per i venditori senza numero di pagina: lo trova nelle ricerche gia' fatte (nome pagina), per mettere il link giusto.
Uscita: strategia/mappa/tema.json"""
import json, os, re, sys, urllib.request
_d = os.path.dirname(os.path.abspath(__file__))
exec(open(f'{_d}/mappa_settori.py').read().split('spesa, mappa, chiavi_viste = 0.0, {}, None')[0])
TEMA = {
    'psicologia': r'tornare|torni|lui\b|uomo|donna|lasciat|ferit|evitante|cuore|ti ama|rapport|famiglia|figli|solitud|insicur|paura|ansia|autostima|relazion|amore|ex\b|partner|narcis|dipendenza affettiva|emozion|panico|psicolog|coppia|tradiment|gelosi|separazion|manipola|trauma|mindfulness|stress|felicit|sentiment',
    'fitness': r'dimagr|peso|allenament|fitness|dieta|addome|pancia|metabolism|muscol|palestra|alimentazion|nutrizion|grasso|forma fisica|pilates|camminat|calorie',
    'lavoro': r'lavoro|colloquio|curriculum|\bcv\b|carriera|concorso|stipendio|assunt|professione|mestiere|azienda|capo\b|linkedin|selezione',
    'soldi': r'soldi|risparm|investi|trading|finanz|patrimon|rendita|guadagn|debit|immobil|borsa|pension|euro al mese',
    'mindset': r'mindset|filosof|stoic|seneca|marco aurelio|epitteto|samurai|crescita personale|abitudin|disciplina|motivazion|saggezza|consapevolezza',
    'ecommerce': r'e-?commerce|shop|store|negozio online|vendere online|dropshipping|amazon|shopify|prodott',
}
TEMA['ecommerce_coaching'] = TEMA['ecommerce']
NOMI_TEMA = {'psicologia': 'psicologia, relazioni, amore, autostima, ansia, emozioni', 'fitness': 'dimagrimento, allenamento, dieta, forma fisica',
             'lavoro': 'trovare lavoro, colloqui, CV, carriera, concorsi, imparare un mestiere', 'soldi': 'soldi, risparmio, investimenti, trading, finanza personale',
             'mindset': 'mindset, filosofia, crescita personale, abitudini', 'ecommerce': 'e-commerce, vendere online, negozi online',
             'ecommerce_coaching': 'e-commerce, vendere online, negozi online'}


def giudice(st, testi):
    """6 dic: Claude Haiku dice quali inserzioni VENDONO un ebook/corso/percorso sul tema (le parole chiave sbagliavano: annunci di lavoro contati come psicologia)"""
    k = os.environ.get('ANTHROPIC_API_KEY')
    if not k or not testi:
        return None
    elenco = '\n'.join(f'{i}. {t[:350]}' for i, t in enumerate(testi))
    prompt = (f'Ecco {len(testi)} inserzioni Facebook di uno stesso inserzionista italiano. Per ognuna decidi se PROMUOVE un prodotto da comprare '
              f'(ebook, libro, guida, corso, videocorso, percorso, coaching, anche gratis come primo passo) sul tema: {NOMI_TEMA[st]}. '
              'Annunci di lavoro/ricerca di personale, prodotti fisici o temi diversi = NO. '
              'Rispondi SOLO con JSON: {"si":[numeri],"altro":"in 6 parole cosa promuovono le inserzioni NO"}\n\n' + elenco)
    req = urllib.request.Request('https://api.anthropic.com/v1/messages', method='POST', data=json.dumps({
        'model': 'claude-haiku-4-5-20251001', 'max_tokens': 400, 'messages': [{'role': 'user', 'content': prompt}]}).encode(),
        headers={'x-api-key': k, 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    try:
        t = json.loads(urllib.request.urlopen(req, timeout=120).read())['content'][0]['text']
        return json.loads(t[t.index('{'):t.rindex('}') + 1])
    except Exception as e:
        log('giudice non riuscito', str(e)[:80]); return None


URLP = lambda pid: ('https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=IT&view_all_page_id='
                    + pid + '&search_type=page&media_type=all')


def items(ds):
    try:
        return json.loads(urllib.request.urlopen(f'https://api.apify.com/v2/datasets/{ds}/items?token={TOK}&clean=true', timeout=120).read())
    except Exception:
        return []


C = cache()
# indice nome pagina -> id, da tutte le ricerche gia' fatte (anche quelle di stamattina)
nomi = {}
for (u, det), ds in C.items():
    if 'view_all_page_id' in u:
        continue
    for a in items(ds):
        pid = str(g(a, 'pageId', 'page_id') or ''); n = (g(a, 'pageName', 'snapshot.pageName') or '').strip()
        if pid and n:
            nomi.setdefault(n.lower(), (n, pid))
out = {'pagine_trovate': {}, 'tema': {}}
CERCA = ['Laura Toni', 'Claudia Marcolin', 'Natura fai da te', 'Umberto Miletto', 'Basilico Secco', 'Luigi Colbax', 'Marcello Chiapponi',
         'Marta Molin', 'Aziende che si finanziano', 'Camille Dubois', 'Psicomagnetismo']
for c in CERCA:
    m = [(n, pid) for k, (n, pid) in nomi.items() if c.lower() in k]
    out['pagine_trovate'][c] = m[:3]
    log('PAGINA', c, m[:3])
TUTTI = {}
try:
    TUTTI.update(json.load(open('strategia/mappa_settori.json'))['settori'])   # psicologia, fitness, lavoro (primo lancio)
except Exception:
    pass
for f in sorted(os.listdir('strategia/mappa')):
    if f[:-5] in TEMA:
        TUTTI[f[:-5]] = json.load(open(f'strategia/mappa/{f}'))['venditori']
for st, V in TUTTI.items():
    if st not in TEMA:
        continue
    for r in V:
        if r.get('attive') is None:
            continue
        ds = C.get((URLP(r['page_id']), True))
        v = items(ds) if ds else []
        tot, sul, sp = len(v), 0, [0.0, 0.0]
        xs = [pulisci(a, 'IT', '') for a in v]
        gj = giudice(st, [(x['titolo'] + ' / ' + x['testo']).replace(chr(10), ' ') for x in xs])
        si = set(gj.get('si') or []) if gj else None
        for i, a in enumerate(v):
            x = xs[i]
            ok = (i in si) if si is not None else re.search(TEMA[st], (x['testo'] + ' ' + x['titolo'] + ' ' + x['link']), re.I)
            if r['pagina'] in (os.environ.get('MOSTRA') or ''):
                log('   ', st, 'SI' if ok else 'no', (x['pagina'] or '')[:25], '|', (x['titolo'] + ' / ' + x['testo'])[:150].replace(chr(10), ' '))
            if ok:
                sul += 1
                rc = [val for k, val in cerca(a, 'reach') if 'lower' not in k]
                if rc and x['giorni_attiva'] is not None:
                    imp = max(rc) * FREQ / (max(x['giorni_attiva'], 1) / 30)
                    sp[0] += imp * CPM[0] / 1000; sp[1] += imp * CPM[1] / 1000
        out['tema'].setdefault(st, {})[r['pagina']] = {'lette': tot, 'sul_tema': sul, 'spesa_tema': [round(sp[0]), round(sp[1])],
                                                       'altro': (gj or {}).get('altro', '')}
        log(st, r['pagina'], '| lette', tot, '| sul tema', sul, '| spesa tema', [round(sp[0]), round(sp[1])], '| altro:', (gj or {}).get('altro', ''))
json.dump(out, open('strategia/mappa/tema.json', 'w'), ensure_ascii=False, indent=1)
log('FATTO')
