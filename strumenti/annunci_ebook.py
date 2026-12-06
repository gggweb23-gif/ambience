#!/usr/bin/env python3
"""INSERZIONI DI EBOOK ATTIVE (6 dic 2026, Giorgio): quante sponsorizzazioni di ebook ci sono in Italia nella Libreria inserzioni di Meta,
dove portano, da quando sono attive, chi vende di piu' (attive da piu' giorni + piu' varianti = chi spende e rientra), nei nostri 3 settori
(psicologia/relazioni, fitness/dimagrimento, lavoro/CV/colloqui) e in generale. Solo dati grezzi, l'analisi la fa Claude.
Env: APIFY_TOKEN, PER_RICERCA (40), BUDGET_USD (2.5). Uscita: strategia/annunci_ebook.json"""
import json, os, sys, time
sys.argv = [sys.argv[0]]
E = os.environ.get
import importlib.util
sp = importlib.util.spec_from_file_location('ar', os.path.join(os.path.dirname(__file__), 'annunci_ricerca.py'))
src = open(sp.origin).read().split("OUT = 'strategia/annunci_ricerca.json'")[0]   # solo le funzioni (apify, pulisci, ...)
exec(src)
N = int(E('PER_RICERCA') or 40); BUDGET = float(E('BUDGET_USD') or 2.5)
RIC = {'generale': ['ebook', 'ebook pdf', 'scarica la guida pdf', 'guida pdf'],
       'psicologia': ['ebook autostima', 'ebook relazioni', 'ebook narcisista', 'ebook ansia'],
       'fitness': ['ebook dimagrire', 'ebook allenamento', 'ebook dieta'],
       'lavoro': ['ebook colloquio', 'ebook curriculum', 'ebook trovare lavoro']}
out, spesa, visti = {}, 0.0, set()
for sett, qs in RIC.items():
    out[sett] = []
    for q in qs:
        if spesa + N * PREZZO > BUDGET:
            log('tetto di spesa raggiunto', round(spesa, 2)); break
        v = apify(url('IT', q)); spesa += len(v) * PREZZO
        for a in v:
            x = pulisci(a, 'IT', q); k = x['id'] or (x['pagina'] + x['testo'][:80])
            if k in visti or not x['testo']:
                continue
            visti.add(k); out[sett].append(x)
        log(sett, q, len(v), 'inserzioni | spesa $', round(spesa, 2))
out['_spesa_usd'] = round(spesa, 2); out['_data'] = time.strftime('%Y-%m-%d')
json.dump(out, open('strategia/annunci_ebook.json', 'w'), ensure_ascii=False, indent=1)
log('FATTO, spesa stimata $', round(spesa, 2))
