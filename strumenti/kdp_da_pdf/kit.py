"""Kit KDP ricostruito dal PDF Gumroad (7 dic 2026, kit cifrati con la chiave vecchia non leggibili).
Uso: python3 kit.py <slug> <pdf gumroad> <out>   (lanciare dalla cartella kit: font, copertine.py gia' eseguito)"""
import html as H, json, os, re, subprocess, sys, pymupdf as fitz
from PIL import Image

SLUG, PDF, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
D = os.path.dirname(os.path.abspath(__file__)); FONTI = f'{D}/node_modules'
X = [x for x in json.load(open('/home/claude/kaopsicologia-sito/dati/ebook.json')) if x['slug'] == SLUG][0]; T = X['t']
ERR = []
pulisci = lambda s: re.sub(r'<[^>]+>', '', s)
sottotitolo = re.sub(r'\s*Un ebook da (fare|vivere).*$', '', T['lead'])


def pdf(html_path, out, **k):
    opz = json.dumps({'path': out, 'printBackground': True, 'preferCSSPageSize': True, **k})
    subprocess.run(['node', '-e', f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();"
                    f"await p.goto('file://{html_path}',{{waitUntil:'networkidle'}});await p.pdf({opz});await b.close();}})()"], check=True)


# ---------- copertine fronte (gia' corrette da copertine.py) ----------
for nome in ('ebook', 'libro'):
    p = fitz.open(f'{D}/{SLUG}_{nome}.pdf')[0]
    pix = p.get_pixmap(matrix=fitz.Matrix(2560 / p.rect.height, 2560 / p.rect.height))
    pix.save(f'{OUT}/_f_{nome}.png')
Image.open(f'{OUT}/_f_ebook.png').convert('RGB').resize((1810, 2560), Image.LANCZOS).save(f'{OUT}/copertina_kindle.jpg', quality=92)

# ---------- interno: frontespizio + copyright + pagine 2..N (ultima pagina: «Questo libro») ----------
FF = (f"@font-face{{font-family:PF;font-weight:700;src:url(file://{FONTI}/@fontsource/playfair-display/files/playfair-display-latin-700-normal.woff2)}}"
      f"@font-face{{font-family:PF;font-style:italic;src:url(file://{FONTI}/@fontsource/playfair-display/files/playfair-display-latin-400-italic.woff2)}}"
      f"@font-face{{font-family:Literata;src:url(file://{FONTI}/@fontsource/literata/files/literata-latin-400-normal.woff2)}}"
      f"@font-face{{font-family:MS;font-weight:600;src:url(file://{FONTI}/@fontsource/montserrat/files/montserrat-latin-600-normal.woff2)}}"
      f"@font-face{{font-family:MS;font-weight:400;src:url(file://{FONTI}/@fontsource/montserrat/files/montserrat-latin-500-normal.woff2)}}")
tit_html = f"{H.escape(T['titolo1'])}<br><i>{H.escape(T['titolo2'])}</i>"
front = f"""<!doctype html><html lang="it"><head><meta charset="utf-8"><style>{FF}
@page{{size:A5;margin:0}} body{{margin:0;font-family:Literata,Georgia,serif;color:#222}} p{{margin:0 0 3mm}}
.pg{{width:148mm;height:209.8mm;box-sizing:border-box;page-break-after:always}}
h1{{font-family:PF,serif;font-weight:700;font-size:23pt;line-height:1.2;margin:14mm 0 5mm;color:#1f1a24}} h1 i{{color:#b3266f;font-weight:400}}
</style></head><body>
<div class="pg" style="padding:55mm 24mm 0;text-align:center"><div style="letter-spacing:.35em;font-size:9pt;color:#b3266f">KAO PSICOLOGIA</div>
<h1>{tit_html}</h1><p style="font-size:10.5pt;line-height:1.5;color:#444">{H.escape(sottotitolo)}</p>
<p style="margin-top:20mm;font-size:9pt;letter-spacing:.2em;color:#8a7a3a">LIBRO PRATICO</p></div>
<div class="pg" style="padding:150mm 22mm 0;font-size:8.5pt;line-height:1.55;color:#555">
<p>© 2026 KAO Psicologia. Tutti i diritti riservati.</p>
<p>Nessuna parte di questo libro può essere riprodotta o diffusa in alcuna forma senza il permesso scritto dell'autore.</p>
<p>Questo libro ha scopo divulgativo e non sostituisce il parere di uno psicologo o di un altro professionista della salute.</p>
<p>Prima edizione: dicembre 2026.</p></div></body></html>"""
open(f'{OUT}/_titolo.html', 'w').write(front); pdf(f'{OUT}/_titolo.html', f'{OUT}/_titolo.pdf', format='A5')

src = fitz.open(PDF)
# asterischi rimasti dal markdown: tolti glifo per glifo (solo l'asterisco, il resto del testo resta identico)
for p in src:
    for b in p.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                for c in s['chars']:
                    if c['c'] == '*':
                        r = fitz.Rect(c['bbox']); cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
                        p.add_redact_annot(fitz.Rect(cx - 0.4, cy - 0.4, cx + 0.4, cy + 0.4), fill=False)
    p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_NONE)
k = fitz.open(); k.insert_pdf(src, from_page=1); k.save(f'{OUT}/ebook_kindle.pdf', garbage=3, deflate=True)
lit = fitz.Font(fontfile=f'{D}/lit400.ttf')
ultima = src[-1]
for b in ultima.get_text('rawdict')['blocks']:
    for l in b.get('lines', []):
        ch = [c for s in l['spans'] for c in s['chars']]; t = ''.join(c['c'] for c in ch)
        if 'ebook' in t:
            s0 = l['spans'][0]; bb = fitz.Rect(l['bbox'])
            ultima.add_redact_annot(bb, fill=False)
            ultima.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_NONE)
            tw = fitz.TextWriter(ultima.rect, color=tuple(((s0['color'] >> k) & 255) / 255 for k in (16, 8, 0)))
            tw.append(ch[0]['origin'], t.replace('Questo ebook', 'Questo libro').replace('ebook', 'libro'), font=lit, fontsize=s0['size'])
            tw.write_text(ultima)
tit = fitz.open(f'{OUT}/_titolo.pdf')
interno = fitz.open(); interno.insert_pdf(tit); interno.insert_pdf(src, from_page=1)
if len(interno) % 2:
    interno.new_page(width=src[0].rect.width, height=src[0].rect.height)
interno.save(f'{OUT}/interno_A5.pdf', garbage=3, deflate=True)
pag = len(interno)
testo = subprocess.run(['pdftotext', f'{OUT}/interno_A5.pdf', '-'], capture_output=True, text=True).stdout
if re.search(r'e-?book', testo, re.I): ERR.append('interno: ebook ' + str(re.findall(r'.{20}e-?book.{10}', testo, re.I)[:3]))
if re.search(r'questa guida|questo manuale|nel manuale|nella guida|GUIDA PRATICA|MANUALE PRATICO', testo, re.I): ERR.append('interno: guida/manuale')
if '*' in testo: ERR.append('interno: asterischi')
subprocess.run(['pdftoppm', '-r', '40', '-gray', f'{OUT}/interno_A5.pdf', f'{OUT}/_m'], check=True)
for f in sorted(x for x in os.listdir(OUT) if x.startswith('_m')):
    im = Image.open(f'{OUT}/{f}').point(lambda v: 255 if v > 235 else 0).convert('L')
    w, hh = im.size; m = round(9.6 / 25.4 * 40)
    bb = Image.eval(im, lambda v: 255 - v).getbbox()
    if bb and (bb[0] < m or bb[1] < m or bb[2] > w - m or bb[3] > hh - m): ERR.append(f'margini {f}: {bb} su {w}x{hh}')
    os.remove(f'{OUT}/{f}')

# ---------- copertina cartacea: retro + dorso + fronte ----------
dorso = pag * 0.002347
L = 0.125 * 2 + 5.83 * 2 + dorso; A = 8.27 + 0.25
retro = [pulisci(T['riconosci_nota']).replace('Questo ebook', 'Questo libro')]
lista = ''.join(f'<li>{H.escape(x.rstrip(";."))}</li>' for x in T['nel_manuale'])
cov = f"""<!doctype html><html><head><meta charset="utf-8"><style>{FF}
@page{{size:{L:.4f}in {A}in;margin:0}} html,body{{margin:0;width:{L:.4f}in;height:{A}in;background:#fcfbf7;overflow:hidden}}
.back{{position:absolute;left:0;top:0;width:{0.125 + 5.83:.3f}in;height:{A}in;box-sizing:border-box;padding:.75in .55in 0 .75in;font-family:MS;color:#2b2430}}
.front{{position:absolute;left:{0.125 + 5.83 + dorso:.4f}in;top:.125in;width:5.83in;height:8.27in}} .front img{{width:100%;height:100%;display:block}}
h2{{font-family:PF;font-size:21pt;line-height:1.2;margin:0 0 .18in;color:#1f1a24}} h2 i{{color:#b3266f;font-weight:400}}
p{{font-size:10pt;line-height:1.6;margin:0 0 .13in}} ul{{margin:.05in 0 .15in;padding-left:.2in;font-size:10pt;line-height:1.6}} li::marker{{color:#b3266f}}
.k{{letter-spacing:.3em;font-size:8pt;color:#b3266f;margin-bottom:.25in}} .nota{{font-size:8pt;color:#777;margin-top:.2in;width:3.1in}}
.firma{{position:absolute;left:.75in;bottom:.8in;font-size:8.5pt;color:#8a7a3a;letter-spacing:.15em}}
</style></head><body><div class="back"><div id="testo"><div class="k">KAO PSICOLOGIA · LIBRO PRATICO</div><h2>{tit_html}</h2>{''.join(f'<p>{H.escape(p)}</p>' for p in retro)}
<p><b>Nel libro:</b></p><ul>{lista}</ul>
<p class="nota">Dal canale YouTube KAO Psicologia. Ha scopo divulgativo e non sostituisce il parere di uno psicologo.</p></div>
<div class="firma">KAO PSICOLOGIA</div></div><div class="front"><img src="file://{OUT}/_f_libro.png"></div></body></html>"""
open(f'{OUT}/_cover.html', 'w').write(cov)
pdf(f'{OUT}/_cover.html', f'{OUT}/copertina_cartaceo.pdf', width=f'{L:.4f}in', height=f'{A}in', pageRanges='1')
fondo = subprocess.run(['node', '-e', f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();"
                        f"await p.goto('file://{OUT}/_cover.html',{{waitUntil:'networkidle'}});console.log(await p.evaluate(()=>document.getElementById('testo').getBoundingClientRect().bottom/96));await b.close();}})()"],
                       capture_output=True, text=True, check=True).stdout.strip()
if float(fondo) > A - 0.25 - 1.2 - 0.15: ERR.append(f'retro troppo lungo: {fondo}"')
tc = subprocess.run(['pdftotext', f'{OUT}/copertina_cartaceo.pdf', '-'], capture_output=True, text=True).stdout
if re.search(r'e-?book|manuale|guida(?!t)', tc, re.I): ERR.append('copertina cartacea: parole vietate')

# ---------- Kindle: PDF dell'ebook (copertina tolta: Amazon usa copertina_kindle.jpg) ----------
json.dump({'titolo': f"{T['titolo1']} {T['titolo2']}", 'sottotitolo': sottotitolo, 'pagine_cartaceo': pag, 'dorso_pollici': round(dorso, 4),
           'copertina_pollici': [round(L, 4), A], 'video': X['video'], 'tipo': X['tipo'], 'riconosci_nota': retro[0], 'nel_libro': T['nel_manuale']},
          open(f'{OUT}/scheda_kdp.json', 'w'), ensure_ascii=False, indent=1)
for f in os.listdir(OUT):
    if f.startswith('_') and f != '_f_libro.png': os.remove(f'{OUT}/{f}')
print('PAGINE', pag, 'DORSO', round(dorso, 4), 'ERRORI', ERR or 'nessuno')
