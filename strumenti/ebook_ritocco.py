#!/usr/bin/env python3
"""RITOCCO EBOOK (3 dic 2026): rifa' UNA illustrazione di un ebook gia' fatto (es. difetto anatomico) senza rifare il testo.
Lavora su /tmp/ebook (decifrato dal workflow): rigenera illustrazione_<NUM>.jpg con PROMPT, la controlla con Claude, rifa' il PDF.
Spesa: ~0,12 $ a immagine + controllo (~0,002 $)."""
import base64, json, os, re, subprocess, sys, time, urllib.request

E = os.environ.get
OUT = '/tmp/ebook'
spesa = []
log = lambda *a: print(*a, flush=True)
src = open('strumenti/ebook.py').read()
# stesse funzioni e stesso stile dell'ebook (una sola fonte: ebook.py)
for nome in ('def fal(', 'def difetti(', 'def immagine('):
    righe = src[src.index(nome):].split('\n')
    k = 1 + next(n for n, r in enumerate(righe[1:]) if r.strip() and not r[0].isspace())   # fine della funzione
    exec('\n'.join(righe[:k]), globals())
i = src.index('STILE = (E('); j = src.index('\n', src.index("+ ' Exactly two arms", i))
exec(src[i:j], globals())
rif = 'data:image/jpeg;base64,' + base64.b64encode(open(E('RIF'), 'rb').read()).decode()
RIF_KAO = base64.b64encode(open(E('RIF'), 'rb').read()).decode()
n = E('NUM')
if not immagine(E('PROMPT'), f'illustrazione_{n}', '4:3'):
    sys.exit('illustrazione non rifatta')
d = difetti(f'{OUT}/illustrazione_{n}.jpg')
if d:
    sys.exit('ANCORA DIFETTOSA dopo 3 tentativi: ' + d)
subprocess.run(['node', '-e', f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://{OUT}/ebook.html',{{waitUntil:'networkidle'}});await p.pdf({{path:'{OUT}/corpo.pdf',format:'A5',printBackground:true,preferCSSPageSize:true}});await b.close();}})()"""], check=True)
subprocess.run(f"cd {OUT} && pdfseparate -f 2 corpo.pdf r_%03d.pdf && pdfunite copertina.pdf r_*.pdf ebook.pdf && rm r_*.pdf corpo.pdf", shell=True, check=True)
s = json.load(open(f'{OUT}/scheda.json'))
s['spesa'] = s.get('spesa', []) + spesa; s['totale_dollari'] = round(sum(x[2] for x in s['spesa']), 2)
json.dump(s, open(f'{OUT}/scheda.json', 'w'), ensure_ascii=False, indent=1)
log('RITOCCO FATTO illustrazione', n, '| spesa ritocco $', round(sum(x[2] for x in spesa), 3))
