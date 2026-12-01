#!/usr/bin/env python3
"""Completa un ebook gia' fatto con le regole decise dopo (1 dic 2026, Giorgio: valgono per TUTTI gli ebook di tutti i canali):
- riquadro "Il tuo percorso, con i tempi" subito dopo l'indice
- sezione finale "Il tuo piano di 7 giorni" con "Cosa aspettarti e quando" (3, 7, 30 giorni)
- copertina fissa versione B "Avorio editoriale" come prima pagina
Testo, capitoli e illustrazioni restano IDENTICI. Unica spesa: 1 chiamata Claude per il piano (~0,05-0,10 $).
Lavora su /tmp/ebook (archivio gia' decifrato dal workflow)."""
import base64, html, json, os, re, subprocess, sys, time, urllib.request
OUT = '/tmp/ebook'
E = os.environ.get
MODELLO = 'claude-sonnet-5-5'
log = lambda *a: print(time.strftime('%H:%M:%S'), *a, flush=True)
H = open(f'{OUT}/ebook.html').read()
# font del testo dal pacchetto locale (mai da Google Fonts: se la rete salta il libro cambia carattere e numero di pagine)
_FN = os.path.abspath('node_modules/@fontsource')
_LIT = ''.join(f"@font-face{{font-family:Literata;font-weight:{w};font-style:{st};src:url(file://{_FN}/literata/files/literata-latin-{w}-{st}.woff2)}}"
               for w, st in ((400, 'normal'), (600, 'normal'), (400, 'italic'), (600, 'italic')))
H = re.sub(r'<link href="https://fonts.googleapis.com[^>]*>', '', H)
if '/literata/files/' not in H:
    H = H.replace('<style>', '<style>' + _LIT, 1)
S = json.load(open(f'{OUT}/scheda.json'))
if E('SOTTOTITOLO'):
    S['sottotitolo'] = E('SOTTOTITOLO')
if E('TITOLO'):
    S['titolo'] = E('TITOLO')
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
# 1 dic 2026 (Giorgio): i numeri in copertina (capitoli, esercizi) devono essere VERI. AGGIUNGI_ESERCIZIO=n -> scrive il riquadro
# mancante (esercizio o riflessione + In breve) in fondo al capitolo n. SOSTITUISCI="vecchio=>nuovo||vecchio2=>nuovo2" corregge frasi del testo.
if E('AGGIUNGI_ESERCIZIO'):
    _n = int(E('AGGIUNGI_ESERCIZIO')); _secs = list(re.finditer(r'<section class="cap"><div class="num">Capitolo (\d+)</div>(.*?)</section>', H, flags=re.S))
    _m = next(m for m in _secs if int(m.group(1)) == _n)
    _box = 'Riflessione' if S.get('tipo') == 'APPROFONDIMENTO' else 'Esercizio'
    _txt = re.sub(r'<[^>]+>', ' ', _m.group(2))
    _es = claude(f"""Sei uno psicologo professionista. Questo e' il capitolo {_n} dell'ebook italiano "{S['titolo']}": manca il riquadro finale.
Scrivi SOLO il riquadro, in italiano semplice, seconda persona: una riga "### {_box}: <nome breve>" con istruzioni pratiche numerate (righe "1. ", "2. "...), fattibile in 10-20 minuti,
legato a cio' che spiega il capitolo; poi una riga "### In breve" con 3 punti (righe "- "). Niente altro testo.
CAPITOLO:
{_txt[:9000]}""", 2000)
    if f'### {_box}' not in _es:
        sys.exit('riquadro non valido')
    H = H[:_m.end() - len('</section>')] + corpo(_es.strip()) + H[_m.end() - len('</section>'):]
    log('riquadro aggiunto al capitolo', _n)
for _c in filter(None, (E('SOSTITUISCI') or '').split('||')):
    _a, _b = _c.split('=>', 1)
    if _a.strip() not in H:
        sys.exit('frase da sostituire non trovata: ' + _a[:60])
    H = H.replace(_a.strip(), _b.strip()); log('sostituito:', _a[:50])
_caps = [m for m in re.finditer(r'<section class="cap"><div class="num">Capitolo \d+</div><h2>(.*?)</h2>(.*?)</section>', H, flags=re.S) if m.group(1) != 'Il tuo piano di 7 giorni']
_box = 'Riflessione' if S.get('tipo') == 'APPROFONDIMENTO' else 'Esercizio'
_senza = [i + 1 for i, m in enumerate(_caps) if not re.search('<h4>' + _box, m.group(2))]
if _senza:
    sys.exit(f'capitoli senza {_box}: {_senza} -> in copertina il numero non sarebbe vero')
open(f'{OUT}/ebook.html', 'w').write(H)

subprocess.run(['node', '-e', f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://{OUT}/ebook.html',{{waitUntil:'networkidle'}});await p.pdf({{path:'{OUT}/ebook.pdf',format:'A5',printBackground:true,preferCSSPageSize:true}});await b.close();}})()"""], check=True)
# copertina B, identica a strumenti/ebook.py
FN = os.path.abspath('node_modules/@fontsource')
FONTI = ''.join(f"@font-face{{font-family:{a};font-weight:{w};font-style:{st};src:url(file://{FN}/{d}/files/{d}-latin-{w}-{st}.woff2)}}"
                for a, d, w, st in (('PF', 'playfair-display', 700, 'normal'), ('PF', 'playfair-display', 400, 'italic'), ('MS', 'montserrat', 300, 'normal'), ('MS', 'montserrat', 600, 'normal')))
T = S['titolo']
T = T if '«' in T else T[:1] + ' '.join(w if w.isupper() and len(w) > 1 else w.lower() for w in T[1:].split(' '))  # titolo all'italiana: solo la prima maiuscola
_t = T.split(',', 1) if ',' in T else T.rsplit(' ', 2)[0:1] + [' '.join(T.split()[-2:])] if len(T.split()) > 3 else [T]
def _divid(t):  # titolo su 2 righe: seconda riga in corsivo magenta; la virgola solo se c'e' davvero
    if '«' in t and t.index('«') > 3:
        i = t.index('«'); return html.escape(t[:i].strip()) + '<br><i>' + html.escape(t[i:].strip()) + '</i>'
    if ',' in t:
        a, b = t.split(',', 1); return html.escape(a.strip()) + ',<br><i>' + html.escape(b.strip()) + '</i>'
    m = None
    for m in re.finditer(r' (in|entro|per|senza|con|da|dopo) ', t):
        pass
    if m and m.start() > 3:
        return html.escape(t[:m.start()]) + '<br><i>' + html.escape(t[m.start() + 1:]) + '</i>'
    w = t.split()
    return html.escape(' '.join(w[:-2])) + '<br><i>' + html.escape(' '.join(w[-2:])) + '</i>' if len(w) > 3 else html.escape(t)
TIT_COP = _divid(T)
sys.path.insert(0, 'strumenti'); from etichette_ebook import ETICHETTE
cb = open('strumenti/modelli/copertina_ebook_b.html').read()
# 1 dic (Giorgio): in copertina la miniatura del video (se il video ha funzionato e' merito anche della sua copertina) + "approfondimento del video"
# 1 dic (Giorgio, soluzione B): niente miniatura con la sua scritta; la stessa scena del video ma a problema risolto ("il dopo"): si riconosce e vende il risultato
DOPO = ('Same character, same room, same drawing style and same colors as the reference image (a frame from a YouTube video thumbnail). Show the POSITIVE OUTCOME after reading a practical self-help manual about: "{t}". The problem shown in the reference is now solved: the place is tidy, calm and spacious, the character looks relieved and serene with a gentle smile, keeping only one meaningful object. Bright, airy, clean look: light pastel palette, soft daylight, lots of white and cream, nothing dark or heavy. REMOVE every text, letter, caption box, frame and logo from the reference. No text at all. Exactly two arms, two hands. Composition centered, main subject in the middle (it will be cropped into an arch shape).')
def fal(ep, dati, attesa=600):
    hd = {'Authorization': 'Key ' + E('FAL_KEY', ''), 'Content-Type': 'application/json'}
    r = lambda u, d=None: json.load(urllib.request.urlopen(urllib.request.Request(u, data=json.dumps(d).encode() if d is not None else None, headers=hd), timeout=120))
    inv = r('https://queue.fal.run/' + ep, dati)
    for _ in range(attesa // 3):
        time.sleep(3)
        st = r(inv['status_url']).get('status')
        if st == 'COMPLETED':
            return r(inv['response_url'])
        if st in ('FAILED', 'ERROR'):
            raise RuntimeError(ep)
    raise TimeoutError(ep)
MINI = f'{OUT}/miniatura_video.jpg'
if E('COPERTINA_DOPO') == 'SI' and os.path.exists(MINI):
    rif = 'data:image/jpeg;base64,' + base64.b64encode(open(MINI, 'rb').read()).decode()
    # 1 dic (Giorgio): l'immagine deve raccontare il tema del libro con una metafora chiara; PROMPT_COPERTINA = scena scelta per quel libro
    _pr = (('Same character as the reference image, exactly on model: bald round head, MAGENTA long-sleeve sweater, BLACK trousers, thick clean black outlines, same 2D cartoon style, same TALL adult proportions as the reference (visible thin neck, long torso, long legs, head about one quarter of the body height; never short, chibi or stubby). '
            'Vivid, saturated, warm colors with strong contrast and character (never washed-out, faded, blurry or pale pastel), crisp sharp lines, bright daylight: '
            'psychology book cover, clean, professional, emotionally strong. The character is LARGE in the frame. Scene: ' + E('PROMPT_COPERTINA') +
            ' Exactly two arms, two hands. No text, no letters, no logos, no watermark.') if E('PROMPT_COPERTINA') else DOPO.format(t=S.get('video', '')))
    r = fal('fal-ai/nano-banana-2/edit', {'prompt': _pr, 'image_urls': [rif], 'aspect_ratio': '4:3',
                                          'resolution': '2K', 'output_format': 'jpeg', 'num_images': 1})
    urllib.request.urlretrieve(r['images'][0]['url'], f'{OUT}/copertina_dopo.jpg')
    S.setdefault('spesa', []).append(['immagine', 'copertina_dopo', 0.12]); log('copertina "dopo" creata')
IMGV = next((f for f in (f'{OUT}/copertina_dopo.jpg', f'{OUT}/copertina.jpg') if os.path.exists(f)))
for k, v in {'{{FONTI}}': FONTI, '{{IMG}}': 'file://' + IMGV, '{{VIDEO}}': html.escape(S.get('video', '')), '{{TITOLO}}': TIT_COP, '{{SOTTOTITOLO}}': html.escape(S['sottotitolo']),
             '{{CANALE}}': html.escape(CAN.upper()), '{{N}}': str(len(caps))}.items() | ETICHETTE(S.get('tipo') == 'APPROFONDIMENTO').items():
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
