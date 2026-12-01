#!/usr/bin/env python3
"""EBOOK DAI VIDEO (1 dic 2026, Giorgio): per un video del canale nasce un ebook PDF ORIGINALE sullo stesso tema
(mai la trascrizione del video: KAO traduce un competitor, l'ebook va scritto da zero), da vendere sul negozio digitale.
- testo: Claude (piano + un capitolo per chiamata), italiano, esempi italiani, un esercizio pratico per capitolo
- immagini: copertina + 3 illustrazioni con il personaggio del canale (fal nano-banana-2/edit, dalla copertina del video)
- impaginazione: HTML -> PDF A5 (Playwright)
Uscita in /tmp/ebook (il workflow la cifra: il repository e' pubblico e l'ebook e' un prodotto in vendita).
Variabili: TITOLO_VIDEO, RIF (immagine di riferimento del personaggio), CANALE, LINK_CANALE"""
import base64, html, json, os, re, subprocess, time, urllib.request

E = os.environ.get
OUT = '/tmp/ebook'; os.makedirs(OUT, exist_ok=True)
MODELLO = E('MODELLO_TESTO') or 'claude-sonnet-5-5'
spesa = []
log = lambda *a: print(time.strftime('%H:%M:%S'), *a, flush=True)


def claude(prompt, max_tokens=9000):
    req = urllib.request.Request('https://api.anthropic.com/v1/messages', method='POST', data=json.dumps({
        'model': MODELLO, 'max_tokens': max_tokens, 'messages': [{'role': 'user', 'content': prompt}]}).encode(),
        headers={'x-api-key': E('ANTHROPIC_API_KEY', ''), 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    j = json.loads(urllib.request.urlopen(req, timeout=600).read())
    u = j.get('usage') or {}
    d = u.get('input_tokens', 0) * 3e-6 + u.get('output_tokens', 0) * 15e-6
    spesa.append(['testo Claude', MODELLO, round(d, 4)]); log(f'Claude {d:.3f} $')
    return ''.join(b.get('text', '') for b in j['content'] if b.get('type') == 'text')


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


TIT = E('TITOLO_VIDEO', '')
CAN = E('CANALE') or 'KAO Psicologia'
piano = claude(f"""Sei un autore italiano di divulgazione psicologica, chiaro, caldo e concreto. Devi progettare un ebook ORIGINALE
(circa 35 pagine A5, 9.000-10.000 parole) sul tema del video YouTube: "{TIT}".
Non riassumere il video: scrivi un libro nuovo, piu' profondo e utile, per chi si riconosce nel tema e per chi vive accanto a queste persone.
Regole: italiano semplice, esempi di vita italiana (nomi come Marco, Giulia, Andrea; famiglia, lavoro, casa), basato su idee riconosciute della psicologia
(cita concetti e studiosi solo se ne sei certo, senza inventare dati, numeri o citazioni), tono rispettoso, mai giudicante, niente diagnosi.
Se il tema tocca un disturbo vero, spiega con delicatezza quando e' il caso di rivolgersi a un professionista.
Rispondi SOLO con JSON: {{"titolo": "titolo del libro (max 7 parole, forte e positivo)", "sottotitolo": "...", "promessa": "2 frasi per la quarta di copertina",
"capitoli": [{{"titolo": "...", "contenuto": "cosa spiega in 3-4 righe", "esercizio": "idea dell'esercizio pratico"}}] (8 capitoli),
"illustrazioni": ["3 descrizioni in inglese di scene da illustrare, ciascuna con il personaggio che fa qualcosa legato a un capitolo"]}}""", 4000)
P = json.loads(piano[piano.find('{'): piano.rfind('}') + 1])
log('piano:', P['titolo'])

capitoli = []
for i, c in enumerate(P['capitoli'], 1):
    t = claude(f"""Stai scrivendo il capitolo {i} di 8 dell'ebook italiano "{P['titolo']}" ({P['sottotitolo']}), tema: "{TIT}".
Indice completo: {json.dumps([x['titolo'] for x in P['capitoli']], ensure_ascii=False)}.
Capitolo {i}: "{c['titolo']}" - {c['contenuto']}. Esercizio: {c['esercizio']}.
Scrivi 1.100-1.300 parole, testo originale (mai la trascrizione di un video), italiano semplice e caldo, seconda persona (tu), esempi di vita italiana,
nessun dato o citazione inventati. Formato: paragrafi separati da una riga vuota; sottotitoli che iniziano con "## " (2 o 3 nel capitolo);
alla fine un riquadro che inizia con "### Esercizio" con istruzioni pratiche numerate (righe che iniziano con "1. ", "2. "...),
poi una riga "### In breve" con 3 punti (righe che iniziano con "- "). Niente titolo del capitolo in cima, niente altro testo fuori dal capitolo.""", 4500)
    capitoli.append((c['titolo'], t.strip())); log('capitolo', i)

# immagini: copertina verticale + 3 illustrazioni, sempre lo stesso personaggio del canale
rif = 'data:image/jpeg;base64,' + base64.b64encode(open(E('RIF'), 'rb').read()).decode()
STILE = ('Same character as in the reference image: bald round-headed cartoon man with a magenta long-sleeve sweater and black trousers, '
         'thick clean black outlines, flat warm colors, cozy soft lighting, same 2D cartoon style as the reference. Exactly two arms, two hands, '
         'no text, no letters, no watermark. ')
def immagine(prompt, nome, ar):
    for _ in range(2):
        try:
            r = fal('fal-ai/nano-banana-2/edit', {'prompt': STILE + prompt, 'image_urls': [rif], 'aspect_ratio': ar, 'resolution': '2K',
                                                  'output_format': 'jpeg', 'num_images': 1})
            urllib.request.urlretrieve(r['images'][0]['url'], f'{OUT}/{nome}.jpg'); spesa.append(['immagine', nome, 0.12]); return True
        except Exception as e:
            log('immagine non riuscita', nome, str(e)[:80])
    return False
immagine(f'Book cover illustration, vertical composition, the character in a meaningful scene about: {TIT}. Leave the top 40% of the image as calm simple background for the title.', 'copertina', '2:3')
for k, d in enumerate(P['illustrazioni'][:3], 1):
    immagine(d, f'illustrazione_{k}', '4:3')


def corpo(t):
    out, lista, tipo = [], [], None
    def chiudi():
        nonlocal lista, tipo
        if lista:
            out.append(f'<{tipo}>' + ''.join(f'<li>{x}</li>' for x in lista) + f'</{tipo}>'); lista = []; tipo = None
    box = False
    for r in t.split('\n'):
        r = r.strip()
        if not r:
            chiudi(); continue
        e = html.escape(r)
        e = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', e)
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


anton = os.path.abspath('ctr_test/Anton.ttf')
ill = {3: 'illustrazione_1', 5: 'illustrazione_2', 7: 'illustrazione_3'}
cap_html = ''
for i, (titolo, testo) in enumerate(capitoli, 1):
    im = f'<img class="ill" src="file://{OUT}/{ill[i]}.jpg">' if i in ill and os.path.exists(f'{OUT}/{ill[i]}.jpg') else ''
    cap_html += f'<section class="cap"><div class="num">Capitolo {i}</div><h2>{html.escape(titolo)}</h2>{im}{corpo(testo)}</section>'
indice = ''.join(f'<li><span>{i}.</span> {html.escape(t)}</li>' for i, (t, _) in enumerate(capitoli, 1))
cop = f'file://{OUT}/copertina.jpg'
HTML = f"""<!doctype html><html lang="it"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Literata:ital,wght@0,400;0,600;1,400&display=swap" rel="stylesheet">
<style>
@font-face{{font-family:Anton;src:url(file://{anton})}}
@page{{size:A5;margin:18mm 16mm 20mm}} @page:first{{margin:0}}
body{{font-family:Literata,Georgia,serif;font-size:10.6pt;line-height:1.62;color:#222}}
.cover{{width:148mm;height:210mm;position:relative;background:#fdf6ec url('{cop}') center/cover;page-break-after:always}}
.cover .t{{position:absolute;top:12mm;left:9mm;right:9mm;background:#fff;border:2.2mm solid #111;border-radius:5mm;padding:6mm 5mm;text-align:center}}
.cover h1{{font-family:Anton;color:#E010C8;font-size:30pt;line-height:1.05;margin:0;text-transform:uppercase}}
.cover .s{{font-family:Literata;font-size:10.5pt;margin-top:3mm;color:#333}}
.cover .a{{position:absolute;bottom:8mm;left:0;right:0;text-align:center;font-family:Anton;font-size:13pt;color:#fff;letter-spacing:1px;text-shadow:0 0 4px #000}}
h2{{font-family:Anton;font-weight:normal;color:#E010C8;font-size:22pt;line-height:1.1;margin:2mm 0 5mm}}
h3{{font-size:12pt;margin:6mm 0 2mm;color:#111}}
.num{{font-family:Anton;color:#999;letter-spacing:2px;font-size:10pt;text-transform:uppercase}}
.cap{{page-break-before:always}}
p{{margin:0 0 3mm;text-align:justify;hyphens:auto}}
.box{{background:#fdf0fa;border-left:2mm solid #E010C8;border-radius:2mm;padding:3mm 4mm;margin:5mm 0;page-break-inside:avoid}}
.box h4{{font-family:Anton;font-weight:normal;color:#E010C8;font-size:13pt;margin:0 0 2mm}}
img.ill{{width:100%;border-radius:3mm;margin:0 0 5mm}}
.indice li{{list-style:none;margin:2mm 0;font-size:11pt}} .indice span{{color:#E010C8;font-family:Anton;margin-right:2mm}}
.pag{{page-break-before:always}} .piccolo{{font-size:8.5pt;color:#666}}
</style></head><body>
<div class="cover"><div class="t"><h1>{html.escape(P['titolo'])}</h1><div class="s">{html.escape(P['sottotitolo'])}</div></div><div class="a">{html.escape(CAN.upper())}</div></div>
<section><h2>Indice</h2><ul class="indice">{indice}</ul><p style="margin-top:8mm"><i>{html.escape(P['promessa'])}</i></p></section>
{cap_html}
<section class="pag"><h2>Prima di salutarci</h2><p>Questo libro nasce dal canale YouTube {html.escape(CAN)}: se ti è stato utile, lì trovi ogni giorno un nuovo video su come funziona la nostra mente.</p>
<p>{html.escape(E('LINK_CANALE') or '')}</p>
<p class="piccolo">Questo ebook ha scopo divulgativo e non sostituisce il parere di uno psicologo o di un medico. Se ti riconosci in una sofferenza che dura nel tempo, parlane con un professionista.<br>
© {time.strftime('%Y')} {html.escape(CAN)}. Tutti i diritti riservati. Vietata la riproduzione e la condivisione del file.</p></section>
</body></html>"""
open(f'{OUT}/ebook.html', 'w').write(HTML)
subprocess.run(['node', '-e', f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://{OUT}/ebook.html',{{waitUntil:'networkidle'}});await p.pdf({{path:'{OUT}/ebook.pdf',format:'A5',printBackground:true,preferCSSPageSize:true}});await b.close();}})()"""], check=True)
pag = subprocess.run(['pdfinfo', f'{OUT}/ebook.pdf'], capture_output=True, text=True).stdout
json.dump({'titolo': P['titolo'], 'sottotitolo': P['sottotitolo'], 'promessa': P['promessa'], 'video': TIT, 'spesa': spesa,
           'totale_dollari': round(sum(x[2] for x in spesa), 2), 'pagine': re.search(r'Pages:\s+(\d+)', pag).group(1) if 'Pages' in pag else '?'},
          open(f'{OUT}/scheda.json', 'w'), ensure_ascii=False, indent=1)
log('EBOOK PRONTO', P['titolo'], '| pagine', re.search(r'Pages:\s+(\d+)', pag).group(1) if 'Pages' in pag else '?', '| spesa $', round(sum(x[2] for x in spesa), 2))
