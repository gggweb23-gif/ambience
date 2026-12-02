"""Kit Amazon KDP di un ebook (2 dic 2026, Giorgio): ebook Kindle + libro cartaceo, impostazioni fisse della collana
(vedi strategia/linee_guida_ebook.md, sezione Amazon KDP). Costo 0 €: solo impaginazione dei file gia' fatti.

Uso: python3 strumenti/kdp_kit.py SRC OUT DATI.json
  SRC  = cartella dell'ebook decifrata (ebook.html, copertina.html, copertina_dopo.jpg, illustrazioni, scheda.json)
  OUT  = cartella del kit
  DATI = json con: titolo, sottotitolo, video, tipo, descrizione (lista paragrafi), dentro (lista punti), parole (7), retro (lista paragrafi)
Variabili: FONTI (cartella node_modules con @fontsource), ANTON (font Anton.ttf).
Esce con errore se un CONTROLLO non passa (parole vietate, asterischi, margini, retro troppo lungo): mai dare file sbagliati.
"""
import html as H, json, os, re, shutil, subprocess, sys
from PIL import Image

SRC, OUT, DATI = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
FONTI = os.environ.get('FONTI') or os.path.abspath('node_modules')
ANTON = os.environ.get('ANTON') or os.path.abspath('ctr_test/Anton.ttf')
os.makedirs(OUT, exist_ok=True)
AP = DATI['tipo'] == 'APPROFONDIMENTO'
ERR = []


def pdf(html_path, out, **k):
    opz = json.dumps({'path': out, 'printBackground': True, 'preferCSSPageSize': True, **k})
    subprocess.run(['node', '-e', f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();"
                    f"await p.goto('file://{html_path}',{{waitUntil:'networkidle'}});await p.pdf({opz});await b.close();}})()"], check=True)


def percorsi(h):
    h = re.sub(r'file:///home/runner/work/ambience/ambience/node_modules', 'file://' + FONTI, h)
    h = re.sub(r'file://[^)\'"]*?/ctr_test/Anton.ttf', 'file://' + ANTON, h)
    return h.replace('file:///tmp/ebook/', 'file://' + SRC + '/')


def corsivi(h):  # markdown rimasto nel testo -> corsivo/grassetto veri
    h = re.sub(r'\*\*(?!\s)(.+?)(?<!\s)\*\*', r'<b>\1</b>', h)
    return re.sub(r'(?<![\w*])\*(?!\s)([^*<>]+?)(?<!\s)\*(?![\w*])', r'<i>\1</i>', h)


AP_ = r"(?:'|&#x27;|’)"
def libro(h):  # nel cartaceo il libro e' un «libro», mai «ebook»
    for a, b in ((rf"\b([Qq])uesto ebook", r'\1uesto libro'), (rf"\b([Nn])ell{AP_}ebook", r'\1el libro'), (rf"\b([Dd])ell{AP_}ebook", r'\1el libro'),
                 (rf"\b([Aa])ll{AP_}ebook", r'\1l libro'), (rf"\b([Ll]){AP_}ebook", lambda m: ('I' if m.group(1) == 'L' else 'i') + 'l libro'),
                 (r"\b([Uu])n ebook", r'\1n libro'), (r"\bebook\b", 'libro')):
        h = re.sub(a, b, h)
    return h


def testo_visibile(h):
    return H.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<style.*?</style>', ' ', h, flags=re.S)))


def controlla_parole(t, dove, cartaceo):
    for w in re.findall(r'\b(guida|manuale|manuali)\b', t, re.I):
        pass
    vietate = [m.group(0) for m in re.finditer(r'.{25}\b(GUIDA PRATICA|MANUALE PRATICO|questa guida|questo manuale|nella guida|nel manuale)\b.{10}', t, re.I | re.S)]
    if vietate: ERR.append(f'{dove}: parole vietate {vietate[:3]}')
    if cartaceo and re.search(r'e-?book', t, re.I): ERR.append(f'{dove}: «ebook» nel cartaceo: ' + str(re.findall(r'.{20}e-?book.{10}', t, re.I | re.S)[:3]))
    if '*' in t: ERR.append(f'{dove}: asterischi nel testo')


# ---------- 1. interno: testo dell'ebook senza la sua copertina ----------
eb = corsivi(percorsi(open(f'{SRC}/ebook.html').read()))
testa, corpo = eb.split('<body', 1)
corpo = '<body' + corpo
corpo_senza_cop = '<body>' + corpo[corpo.index('<section'):]  # la copertina dell'ebook (prima della prima sezione) non va nel Kindle
for nome, cart in (('kindle', False), ('stampa', True)):
    h = testa + (libro(corpo) if cart else corpo)
    open(f'{OUT}/_{nome}.html', 'w').write(h)

# ---------- 2. copertine (fronte): bollino e piede giusti per Kindle e per la stampa ----------
cop = percorsi(open(f'{SRC}/copertina.html').read()).replace('CAPITOLI<br>EBOOK', 'CAPITOLI')
def fronte(parola):
    c = re.sub(r'(class="(?:seal|sigillo)">)(.*?)(<b>)(.*?)(</b>)', lambda m: m.group(1) + parola + m.group(3) + 'PRATICO' + m.group(5), cop, count=1, flags=re.S)
    c = re.sub(r'UN (MANUALE|EBOOK|LIBRO|GUIDA) PER MIGLIORARE', f'UN {parola} PER MIGLIORARE', c)
    return c
for parola, nome in (('EBOOK', 'kindle'), ('LIBRO', 'stampa')):
    c = fronte(parola)
    t = testo_visibile(c)
    if re.search(r'GUIDA|MANUALE', t.replace('GUIDATE', '')): ERR.append(f'copertina {nome}: GUIDA/MANUALE ' + str(re.findall(r'.{15}(?:GUIDA|MANUALE).{10}', t)))
    if nome == 'stampa' and 'EBOOK' in t.upper(): ERR.append('copertina stampa: EBOOK')
    open(f'{OUT}/_cop_{nome}.html', 'w').write(c)
    pdf(f'{OUT}/_cop_{nome}.html', f'{OUT}/_cop_{nome}.pdf', format='A5', pageRanges='1')
    subprocess.run(['pdftoppm', '-r', '300', '-jpeg', '-jpegopt', 'quality=95', '-singlefile', f'{OUT}/_cop_{nome}.pdf', f'{OUT}/_cop_{nome}'], check=True)
Image.open(f'{OUT}/_cop_kindle.jpg').convert('RGB').resize((1810, 2560), Image.LANCZOS).save(f'{OUT}/copertina_kindle.jpg', quality=92)

# ---------- 3. interno cartaceo: frontespizio + copyright + testo ----------
tit_html = re.search(r'<h1[^>]*>(.*?)</h1>', cop, re.S).group(1)
FF = (f"@font-face{{font-family:PF;font-weight:700;src:url(file://{FONTI}/@fontsource/playfair-display/files/playfair-display-latin-700-normal.woff2)}}"
      f"@font-face{{font-family:PF;font-style:italic;src:url(file://{FONTI}/@fontsource/playfair-display/files/playfair-display-latin-400-italic.woff2)}}"
      f"@font-face{{font-family:Literata;src:url(file://{FONTI}/@fontsource/literata/files/literata-latin-400-normal.woff2)}}"
      f"@font-face{{font-family:MS;font-weight:600;src:url(file://{FONTI}/@fontsource/montserrat/files/montserrat-latin-600-normal.woff2)}}"
      f"@font-face{{font-family:MS;font-weight:400;src:url(file://{FONTI}/@fontsource/montserrat/files/montserrat-latin-500-normal.woff2)}}")
anno = '2026'
front = f"""<!doctype html><html lang="it"><head><meta charset="utf-8"><style>{FF}
@page{{size:A5;margin:0}} body{{margin:0;font-family:Literata,Georgia,serif;color:#222}} p{{margin:0 0 3mm}}
.pg{{width:148mm;height:209.8mm;box-sizing:border-box;page-break-after:always}}
h1{{font-family:PF,serif;font-weight:700;font-size:23pt;line-height:1.2;margin:14mm 0 5mm;color:#1f1a24}} h1 i{{color:#b3266f;font-weight:400}} h1 br{{display:block}}
</style></head><body>
<div class="pg" style="padding:55mm 24mm 0;text-align:center"><div style="letter-spacing:.35em;font-size:9pt;color:#b3266f">KAO PSICOLOGIA</div>
<h1>{tit_html}</h1><p style="font-size:10.5pt;line-height:1.5;color:#444">{H.escape(DATI['sottotitolo'])}</p>
<p style="margin-top:20mm;font-size:9pt;letter-spacing:.2em;color:#8a7a3a">LIBRO PRATICO</p></div>
<div class="pg" style="padding:150mm 22mm 0;font-size:8.5pt;line-height:1.55;color:#555">
<p>© {anno} KAO Psicologia. Tutti i diritti riservati.</p>
<p>Nessuna parte di questo libro può essere riprodotta o diffusa in alcuna forma senza il permesso scritto dell'autore.</p>
<p>Questo libro ha scopo divulgativo e non sostituisce il parere di uno psicologo o di un altro professionista della salute.</p>
<p>Prima edizione: dicembre {anno}.</p></div></body></html>"""
open(f'{OUT}/_titolo.html', 'w').write(front)
pdf(f'{OUT}/_titolo.html', f'{OUT}/_titolo.pdf', format='A5')
pdf(f'{OUT}/_stampa.html', f'{OUT}/_stampa.pdf', format='A5')
subprocess.run(f"cd {OUT} && rm -f r_*.pdf && pdfseparate -f 2 _stampa.pdf r_%03d.pdf && pdfunite _titolo.pdf r_*.pdf _int.pdf && rm r_*.pdf", shell=True, check=True)
pag = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', f'{OUT}/_int.pdf'], capture_output=True, text=True).stdout).group(1))
if pag % 2:  # numero pari di pagine: l'ultima bianca
    open(f'{OUT}/_bianca.html', 'w').write('<html><head><style>@page{size:A5;margin:0}</style></head><body></body></html>')
    pdf(f'{OUT}/_bianca.html', f'{OUT}/_bianca.pdf', format='A5')
    subprocess.run(f"cd {OUT} && pdfunite _int.pdf _bianca.pdf _int2.pdf && mv _int2.pdf _int.pdf", shell=True, check=True); pag += 1
INTERNO = f'{OUT}/interno_A5.pdf'; shutil.move(f'{OUT}/_int.pdf', INTERNO)
t = subprocess.run(['pdftotext', INTERNO, '-'], capture_output=True, text=True).stdout
controlla_parole(t, 'interno', True)
# margini: nessun segno a meno di 10 mm dal bordo (KDP chiede almeno 6,4 mm fuori e 9,6 mm verso la rilegatura)
subprocess.run(['pdftoppm', '-r', '40', '-gray', INTERNO, f'{OUT}/_m'], check=True)
for f in sorted(x for x in os.listdir(OUT) if x.startswith('_m')):
    im = Image.open(f'{OUT}/{f}').point(lambda v: 255 if v > 235 else 0).convert('L')
    w, hh = im.size; m = round(10 / 25.4 * 40)
    bb = Image.eval(im, lambda v: 255 - v).getbbox()
    if bb and (bb[0] < m or bb[1] < m or bb[2] > w - m or bb[3] > hh - m): ERR.append(f'margini pagina {f}: {bb} su {w}x{hh}')
    os.remove(f'{OUT}/{f}')

# ---------- 4. copertina cartacea completa (retro + dorso + fronte) ----------
dorso = pag * 0.002347   # colore premium, carta bianca
L = 0.125 * 2 + 5.83 * 2 + dorso; A = 8.27 + 0.25
lista = ''.join(f'<li>{x}</li>' for x in DATI['dentro'])
retro = ''.join(f'<p>{H.escape(p)}</p>' for p in DATI['retro'])
cov = f"""<!doctype html><html><head><meta charset="utf-8"><style>{FF}
@page{{size:{L:.4f}in {A}in;margin:0}} html,body{{margin:0;width:{L:.4f}in;height:{A}in;background:#fcfbf7;overflow:hidden}}
.back{{position:absolute;left:0;top:0;width:{0.125+5.83:.3f}in;height:{A}in;box-sizing:border-box;padding:.75in .55in 0 .75in;font-family:MS;color:#2b2430}}
.front{{position:absolute;left:{0.125+5.83+dorso:.4f}in;top:.125in;width:5.83in;height:8.27in}} .front img{{width:100%;height:100%;display:block}}
h2{{font-family:PF;font-size:21pt;line-height:1.2;margin:0 0 .18in;color:#1f1a24}} h2 i{{color:#b3266f;font-weight:400}}
p{{font-size:10pt;line-height:1.6;margin:0 0 .13in}} ul{{margin:.05in 0 .15in;padding-left:.2in;font-size:10pt;line-height:1.6}} li::marker{{color:#b3266f}}
.k{{letter-spacing:.3em;font-size:8pt;color:#b3266f;margin-bottom:.25in}} .nota{{font-size:8pt;color:#777;margin-top:.2in;width:3.1in}}
.firma{{position:absolute;left:.75in;bottom:.8in;font-size:8.5pt;color:#8a7a3a;letter-spacing:.15em}}
</style></head><body><div class="back"><div id="testo"><div class="k">KAO PSICOLOGIA · LIBRO PRATICO</div><h2>{tit_html}</h2>{retro}<ul>{lista}</ul>
<p class="nota">Dal canale YouTube KAO Psicologia. Ha scopo divulgativo e non sostituisce il parere di uno psicologo.</p></div>
<div class="firma">KAO PSICOLOGIA</div></div><div class="front"><img src="file://{OUT}/_cop_stampa.jpg"></div></body></html>"""
open(f'{OUT}/_cover.html', 'w').write(cov)
COPERTINA = f'{OUT}/copertina_cartaceo.pdf'
pdf(f'{OUT}/_cover.html', COPERTINA, width=f'{L:.4f}in', height=f'{A}in', pageRanges='1')
# il testo del retro deve finire sopra il codice a barre (KDP lo mette in basso a destra: alto 1,2" a 0,25" dal fondo)
fondo = subprocess.run(['node', '-e', f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();"
                        f"await p.goto('file://{OUT}/_cover.html',{{waitUntil:'networkidle'}});console.log(await p.evaluate(()=>document.getElementById('testo').getBoundingClientRect().bottom/96));await b.close();}})()"],
                       capture_output=True, text=True, check=True).stdout.strip()
if float(fondo) > A - 0.25 - 1.2 - 0.15: ERR.append(f'retro troppo lungo: finisce a {fondo}"')
t = subprocess.run(['pdftotext', COPERTINA, '-'], capture_output=True, text=True).stdout
controlla_parole(t, 'copertina cartacea', True)

# ---------- 5. EPUB Kindle ----------
c = corpo_senza_cop
c = re.sub(r'<div class="num">(.*?)</div>\s*<h2>(.*?)</h2>', r'<h2>\1 – \2</h2>', c)
c = re.sub(r'</?section[^>]*>', '', c)
c = re.sub(r'src="file://[^"]*/([^/"]+\.jpg)"', r'src="\1"', c)
e = (f'<html><head><meta charset="utf-8"><title>{H.escape(DATI["titolo"])}</title><style>.box{{border:1px solid #c9a227;padding:.6em 1em;margin:1em 0;background:#fbf6ec}}'
     'img.ill{max-width:100%}h2{color:#3a2a4a}</style></head>' + c)
os.makedirs(f'{OUT}/_epub', exist_ok=True)
open(f'{OUT}/_epub/libro.html', 'w').write(e)
for f in os.listdir(SRC):
    if f.startswith('illustrazione_') and f.endswith('.jpg'):
        Image.open(f'{SRC}/{f}').convert('RGB').resize((1000, 747) if Image.open(f'{SRC}/{f}').size[0] > 1000 else Image.open(f'{SRC}/{f}').size).save(f'{OUT}/_epub/{f}', quality=82)
Image.open(f'{OUT}/copertina_kindle.jpg').save(f'{OUT}/_epub/copertina_epub.jpg', quality=82)
subprocess.run(['pandoc', 'libro.html', '-f', 'html', '-o', '../ebook_kindle.epub', '--split-level=2', '--epub-cover-image=copertina_epub.jpg',
                '--metadata', f'title={DATI["titolo"]}', '--metadata', 'author=KAO Psicologia', '--metadata', 'lang=it-IT'], cwd=f'{OUT}/_epub', check=True)
t = testo_visibile(e)
controlla_parole(t, 'epub', False)

# ---------- 6. scheda con i campi KDP ----------
json.dump({**DATI, 'pagine_cartaceo': pag, 'dorso_pollici': round(dorso, 4), 'copertina_pollici': [round(L, 4), A]}, open(f'{OUT}/scheda_kdp.json', 'w'), ensure_ascii=False, indent=1)
for f in os.listdir(OUT):
    if f.startswith('_') and os.path.isfile(f'{OUT}/{f}') and not f.startswith('_cop_'): os.remove(f'{OUT}/{f}')
shutil.rmtree(f'{OUT}/_epub', ignore_errors=True)
if ERR:
    print('CONTROLLI NON PASSATI:'); [print(' -', x) for x in ERR]; sys.exit(1)
print('OK', DATI['titolo'], 'pagine', pag)
