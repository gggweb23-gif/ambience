#!/usr/bin/env python3
"""Completa un ebook gia' fatto con le regole decise dopo (1 dic 2026, Giorgio: valgono per TUTTI gli ebook di tutti i canali):
- riquadro "Il tuo percorso, con i tempi" subito dopo l'indice
- sezione finale "Il tuo piano di 7 giorni" con "Cosa aspettarti e quando" (3, 7, 30 giorni)
- copertina fissa versione B "Avorio editoriale" come prima pagina
Testo, capitoli e illustrazioni restano IDENTICI. Unica spesa: 1 chiamata Claude per il piano (~0,05-0,10 $).
Lavora su /tmp/ebook (archivio gia' decifrato dal workflow)."""
import html, json, os, re, subprocess, sys, time, urllib.request
OUT = '/tmp/ebook'
E = os.environ.get
MODELLO = 'claude-sonnet-5-5'
log = lambda *a: print(time.strftime('%H:%M:%S'), *a, flush=True)
H = open(f'{OUT}/ebook.html').read()
S = json.load(open(f'{OUT}/scheda.json'))
CAN = E('CANALE') or 'KAO Psicologia'
caps = [c for c in (html.unescape(re.sub('<[^>]+>', '', m)).strip() for m in re.findall(r'<section class="cap">.*?<h2>(.*?)</h2>', H, re.S))
        if c != 'Il tuo piano di 7 giorni']   # in copertina contano solo i capitoli con esercizio
log('capitoli trovati:', len(caps))


def claude(prompt, max_tokens=8000):
    req = urllib.request.Request('https://api.anthropic.com/v1/messages', method='POST', data=json.dumps({
        'model': MODELLO, 'max_tokens': max_tokens, 'messages': [{'role': 'user', 'content': prompt}]}).encode(),
        headers={'x-api-key': E('ANTHROPIC_API_KEY', ''), 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    j = json.loads(urllib.request.urlopen(req, timeout=600).read())
    u = j.get('usage') or {}
    d = u.get('input_tokens', 0) * 3e-6 + u.get('output_tokens', 0) * 15e-6
    S.setdefault('spesa', []).append(['testo Claude (piano 7 giorni)', MODELLO, round(d, 4)]); log(f'Claude {d:.3f} $')
    if j.get('stop_reason') == 'max_tokens':
        sys.exit('testo del piano tagliato (max_tokens): non pubblico un piano incompleto')
    return ''.join(b.get('text', '') for b in j['content'] if b.get('type') == 'text')


def corpo(t):  # stessa resa di strumenti/ebook.py
    out, lista, tipo, box = [], [], None, False
    def chiudi():
        nonlocal lista, tipo
        if lista:
            out.append(f'<{tipo}>' + ''.join(f'<li>{x}</li>' for x in lista) + f'</{tipo}>'); lista = []; tipo = None
    for r in t.split('\n'):
        r = r.strip()
        if not r:
            chiudi(); continue
        e = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', html.escape(r))
        if r.startswith('### '):
            chiudi()
            if box: out.append('</div>')
            out.append(f'<div class="box"><h4>{e[4:]}</h4>'); box = True
        elif r.startswith('## '):
            chiudi(); out.append(f'<h3>{e[3:]}</h3>')
        elif re.match(r'^\d+\. ', r):
            if tipo != 'ol': chiudi(); tipo = 'ol'
            lista.append(re.sub(r'^\d+\. ', '', e))
        elif r.startswith('- '):
            if tipo != 'ul': chiudi(); tipo = 'ul'
            lista.append(e[2:])
        else:
            chiudi(); out.append(f'<p>{e}</p>')
    chiudi()
    if box: out.append('</div>')
    return '\n'.join(out)


if E('RIFAI_PIANO') == 'SI':  # toglie il piano gia' inserito e lo riscrive
    H = re.sub(r'<section class="cap"><div class="num">Capitolo \d+</div><h2>Il tuo piano di 7 giorni</h2>.*?</section>\n?', '', H, flags=re.S)
    H = re.sub(r'<li><span>\d+\.</span> Il tuo piano di 7 giorni</li>', '', H)
if 'Il tuo piano di 7 giorni' not in H:
    p7 = claude(f"""Per l'ebook italiano "{S['titolo']}" sul tema "{S.get('video', '')}" scrivi la sezione finale "Il tuo piano di 7 giorni":
un esercizio pratico al giorno (10-20 minuti), in progressione, che riprende i capitoli ({json.dumps(caps, ensure_ascii=False)})
e porta a un miglioramento concreto e visibile. Formato: una breve introduzione (2 frasi), poi per ogni giorno una riga "## Giorno N - titolo"
seguita da istruzioni numerate (righe "1. ", "2. ") e una riga "- Come capisci che funziona: ...".
In fondo una riga "### Cosa aspettarti e quando" con 3 punti (righe "- "): "Dopo 3 giorni: ...", "Dopo 7 giorni: ...", "Dopo 30 giorni (se continui): ...",
cambiamenti realistici e concreti, senza promesse esagerate. Italiano semplice, tu, niente altro testo.""").strip()
    open(f'{OUT}/piano7.txt', 'w').write(p7)
    print(p7[-600:])
    if 'aspettarti' not in p7.lower():  # rete di sicurezza: i tempi devono esserci sempre
        p7 += ('\n\n### Cosa aspettarti e quando\n- Dopo 3 giorni: hai più chiaro cosa ti blocca e ti senti meno in colpa.\n'
               '- Dopo 7 giorni: hai completato il piano e vedi i primi cambiamenti concreti.\n'
               '- Dopo 30 giorni (se continui): le nuove abitudini diventano naturali e il cambiamento si consolida.')
    p7 = re.sub(r'^#+\s*\**\s*(Cosa aspettarti[^*\n]*)\**', r'### Cosa aspettarti e quando', p7, flags=re.M | re.I)
    n = len(caps) + 1
    sez = f'<section class="cap"><div class="num">Capitolo {n}</div><h2>Il tuo piano di 7 giorni</h2>{corpo(p7)}</section>\n'
    H = H.replace('<section class="pag"><h2>Prima di salutarci', sez + '<section class="pag"><h2>Prima di salutarci', 1)
    H = re.sub(r'(<ul class="indice">.*?)</ul>', lambda m: m.group(1) + f'<li><span>{n}.</span> Il tuo piano di 7 giorni</li></ul>', H, count=1, flags=re.S)
    giorni = len(re.findall(r'^## Giorno \d', p7, flags=re.M))
    if giorni < 7:
        sys.exit(f'piano incompleto: {giorni} giorni su 7')
if 'Il tuo percorso, con i tempi' not in H:
    box = ('<div class="box"><h4>Il tuo percorso, con i tempi</h4><ol>'
           '<li><b>Giorni 1-7:</b> leggi un capitolo al giorno (circa 20 minuti) e fai il suo esercizio.</li>'
           '<li><b>Giorni 8-14:</b> segui il Piano di 7 giorni in fondo al libro, un esercizio al giorno (10-20 minuti).</li>'
           '<li><b>Dopo 2 settimane:</b> rileggi gli appunti degli esercizi e guarda cosa è già cambiato.</li>'
           '<li><b>Dopo 30 giorni:</b> rifai l\'esercizio del capitolo 1 e confronta: è il momento di vedere il cambiamento più grande.</li></ol></div>')
    H = re.sub(r'(<section><h2>Indice</h2>.*?</p>)', lambda m: m.group(1) + box, H, count=1, flags=re.S)
for k in ('Il tuo piano di 7 giorni', 'Il tuo percorso, con i tempi', 'cosa aspettarti'):
    if k.lower() not in H.lower():
        sys.exit('MANCA nel libro: ' + k)
open(f'{OUT}/ebook.html', 'w').write(H)

subprocess.run(['node', '-e', f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://{OUT}/ebook.html',{{waitUntil:'networkidle'}});await p.pdf({{path:'{OUT}/ebook.pdf',format:'A5',printBackground:true,preferCSSPageSize:true}});await b.close();}})()"""], check=True)
# copertina B, identica a strumenti/ebook.py
FN = os.path.abspath('node_modules/@fontsource')
FONTI = ''.join(f"@font-face{{font-family:{a};font-weight:{w};font-style:{st};src:url(file://{FN}/{d}/files/{d}-latin-{w}-{st}.woff2)}}"
                for a, d, w, st in (('PF', 'playfair-display', 700, 'normal'), ('PF', 'playfair-display', 400, 'italic'), ('MS', 'montserrat', 300, 'normal'), ('MS', 'montserrat', 600, 'normal')))
T = S['titolo']
T = T[:1] + ' '.join(w if w.isupper() and len(w) > 1 else w.lower() for w in T[1:].split(' '))  # titolo all'italiana: solo la prima maiuscola
_t = T.split(',', 1) if ',' in T else T.rsplit(' ', 2)[0:1] + [' '.join(T.split()[-2:])] if len(T.split()) > 3 else [T]
TIT_COP = html.escape(_t[0].strip()) + (',<br><i>' + html.escape(_t[1].strip()) + '</i>' if len(_t) > 1 else '')
cb = open('strumenti/modelli/copertina_ebook_b.html').read()
for k, v in {'{{FONTI}}': FONTI, '{{IMG}}': f'file://{OUT}/copertina.jpg', '{{TITOLO}}': TIT_COP, '{{SOTTOTITOLO}}': html.escape(S['sottotitolo']),
             '{{CANALE}}': html.escape(CAN.upper()), '{{N}}': str(len(caps))}.items():
    cb = cb.replace(k, v)
open(f'{OUT}/copertina.html', 'w').write(cb)
subprocess.run(['node', '-e', f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://{OUT}/copertina.html',{{waitUntil:'networkidle'}});await p.pdf({{path:'{OUT}/copertina.pdf',format:'A5',printBackground:true,preferCSSPageSize:true,pageRanges:'1'}});await b.close();}})()"""], check=True)
subprocess.run(f"cd {OUT} && pdfseparate -f 2 ebook.pdf r_%03d.pdf && pdfunite copertina.pdf r_*.pdf libro.pdf && rm r_*.pdf && mv libro.pdf ebook.pdf", shell=True, check=True)
pag = subprocess.run(['pdfinfo', f'{OUT}/ebook.pdf'], capture_output=True, text=True).stdout
S['pagine'] = re.search(r'Pages:\s+(\d+)', pag).group(1)
S['totale_dollari'] = round(sum(x[2] for x in S.get('spesa', [])), 2)
json.dump(S, open(f'{OUT}/scheda.json', 'w'), ensure_ascii=False, indent=1)
log('EBOOK COMPLETATO', S['titolo'], '| pagine', S['pagine'])
