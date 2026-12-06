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
        for a in v:
            x = pulisci(a, 'IT', '')
            ok = re.search(TEMA[st], (x['testo'] + ' ' + x['titolo'] + ' ' + x['link']), re.I)
            if r['pagina'] in (os.environ.get('MOSTRA') or ''):
                log('   ', st, 'SI' if ok else 'no', (x['pagina'] or '')[:25], '|', (x['titolo'] + ' / ' + x['testo'])[:150].replace(chr(10), ' '))
            if ok:
                sul += 1
                rc = [val for k, val in cerca(a, 'reach') if 'lower' not in k]
                if rc and x['giorni_attiva'] is not None:
                    imp = max(rc) * FREQ / (max(x['giorni_attiva'], 1) / 30)
                    sp[0] += imp * CPM[0] / 1000; sp[1] += imp * CPM[1] / 1000
        out['tema'].setdefault(st, {})[r['pagina']] = {'lette': tot, 'sul_tema': sul, 'spesa_tema': [round(sp[0]), round(sp[1])]}
        log(st, r['pagina'], '| lette', tot, '| sul tema', sul, '| spesa tema', [round(sp[0]), round(sp[1])])
json.dump(out, open('strategia/mappa/tema.json', 'w'), ensure_ascii=False, indent=1)
log('FATTO')
