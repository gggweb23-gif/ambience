"""EPUB Kindle ricostruito dal PDF dell'ebook (testo ridimensionabile). Uso: epub.py <ebook_kindle.pdf> <copertina.jpg> <titolo> <out.epub>"""
import html as H, os, re, subprocess, sys, pymupdf as fitz

PDF, COP, TIT, OUT = sys.argv[1:5]
W = os.path.dirname(os.path.abspath(OUT)) + '/_ep'; os.makedirs(W, exist_ok=True)
d = fitz.open(PDF)
out, img_n = [], 0


def span_html(s):
    t = H.escape(s['text'])
    if not t.strip(): return t
    f = s['font']
    if 'Italic' in f: t = f'<i>{t}</i>'
    if 'SemiBold' in f or 'Bold' in f: t = f'<b>{t}</b>'
    return t


def blocco(b):
    righe = []
    for l in b['lines']:
        righe.append(''.join(span_html(s) for s in l['spans']))
    testo = ''
    for r in righe:
        if testo.endswith('-') and re.match(r'^(<[bi]>)?[a-zàèéìòù]', r): testo = testo[:-1] + r
        elif testo.endswith('-</b>') or testo.endswith('-</i>'): testo = testo[:-5] + testo[-4:] + r
        else: testo = (testo + ' ' + r) if testo else r
    testo = re.sub(r'</b>\s*<b>', ' ', re.sub(r'</b><b>', '', testo)); testo = re.sub(r'</i><i>', '', testo)
    return re.sub(r'\s+', ' ', testo).strip()


righe = []
for pi, p in enumerate(d):
    riquadri = [dr['rect'] for dr in p.get_drawings() if dr.get('fill') and dr['rect'].width > 150 and dr['rect'].height > 20 and dr['fill'] != (1.0, 1.0, 1.0)]
    for b in p.get_text('dict', sort=True)['blocks']:
        if b['type'] == 1:
            img_n += 1; f = f'img{img_n}.jpg'
            from PIL import Image
            import io
            Image.open(io.BytesIO(b['image'])).convert('RGB').save(f'{W}/{f}', quality=82)
            righe.append({'tipo': 'img', 'html': f'<p class="ill"><img src="{f}" alt=""/></p>', 'pag': pi}); continue
        for l in b['lines']:
            sp = [s for s in l['spans'] if s['text'].strip()]
            if not sp: continue
            s0 = sp[0]; font, size = s0['font'], round(s0['size'], 1)
            h = ''.join(span_html(s) for s in l['spans']).strip()
            if 'Anton' in font and size >= 15: tipo = 'h1'
            elif 'Anton' in font and s0['color'] == 0x999999: tipo = 'kick'
            elif 'Anton' in font: tipo = 'h3'
            elif 'SemiBold' in font and size >= 9: tipo = 'h2'; h = re.sub(r'</?b>', '', h)
            elif size < 7: tipo = 'small'
            else: tipo = 'p'
            pl = re.sub(r'<[^>]+>', '', h)
            nuovo = tipo == 'p' and bool(re.match(r'^(•|·|\d+\.)\s', pl))
            if nuovo and pl[0] in '•·': h = re.sub(r'^(<[bi]>)?[•·]\s*', r'\1', h); tipo = 'li'
            dentro = any(r.contains(fitz.Rect(l['bbox'])) for r in riquadri)
            righe.append({'tipo': tipo, 'html': h, 'pag': pi, 'x0': l['bbox'][0], 'y0': l['bbox'][1], 'y1': l['bbox'][3], 'size': size, 'box': dentro, 'nuovo': nuovo})

def unisci(a, b):
    if a.endswith('-') and re.match(r'^(<[bi]>)?[a-zàèéìòù]', b): return a[:-1] + b
    m = re.search(r'-(</[bi]>)$', a)
    if m and re.match(r'^(<[bi]>)?[a-zàèéìòù]', b): return a[:m.start()] + m.group(1) + b
    return a + ' ' + b

par = []
for r in righe:
    q = par[-1] if par else None
    cont = False
    if q and r['tipo'] == q['tipo'] and r['tipo'] != 'img' and not r.get('nuovo'):
        if r['pag'] == q['pag']:
            cont = (-r['size'] * 0.6 <= r['y0'] - q['y1'] < r['size'] * 0.45) if r['tipo'] in ('h1', 'h2', 'h3') else (0 <= r['y0'] - q['y1'] < r['size'] * 0.45)
        elif r['tipo'] == 'p' and q['tipo'] == 'p':
            a = re.sub(r'<[^>]+>', '', q['html']).rstrip(); b = re.sub(r'<[^>]+>', '', r['html']).lstrip()
            cont = a and a[-1] not in '.!?:»"…' and b[:1].islower()
    if q and r['tipo'] in ('li',) and q['tipo'] == 'li' and False: pass
    if cont:
        q['html'] = unisci(q['html'], r['html']); q['y1'] = r['y1']; q['pag'] = r['pag']
    elif q and q['tipo'] == 'li' and r['tipo'] == 'p' and r['pag'] == q['pag'] and 0 <= r['y0'] - q['y1'] < r['size'] * 0.45 and r['x0'] > 0:
        q['html'] = unisci(q['html'], r['html']); q['y1'] = r['y1']
    else:
        par.append(dict(r))
fin = []
for x in par:
    h = re.sub(r'</([bi])><\1>', '', x['html']); h = re.sub(r'</([bi])>\s+<\1>', ' ', h); h = re.sub(r'\s+', ' ', h)
    h = re.sub(r'\s+([.,;:!?»])', r'\1', h); h = re.sub(r'«\s+', '«', h)
    t = {'h1': f'<h1>{h}</h1>', 'kick': f'<p class="kick">{h}</p>', 'h2': f'<h2>{h}</h2>', 'h3': f'<h3>{h}</h3>', 'small': f'<p class="small">{h}</p>',
         'li': f'<li>{h}</li>', 'p': f'<p>{h}</p>', 'img': h}[x['tipo']]
    fin.append((x['tipo'], t, x.get('box', False), x['pag']))
html, inbox, inlist = [], False, False
for x in fin:
    dentro = len(x) > 2 and x[2]
    if x[0] != 'li' and inlist: html.append('</ul>'); inlist = False
    if dentro and not inbox: html.append('<div class="box">'); inbox = True
    if not dentro and inbox and x[0] != 'li': html.append('</div>'); inbox = False
    if x[0] == 'h1' and html and not html[-1].startswith('<p class="kick"'): pass
    if x[0] == 'li' and not inlist: html.append('<ul>'); inlist = True
    html.append(x[1])
if inlist: html.append('</ul>')
if inbox: html.append('</div>')
corpo = '\n'.join(html)
open(f'{W}/libro.html', 'w').write(f'<html><head><meta charset="utf-8"><title>{H.escape(TIT)}</title></head><body>{corpo}</body></html>')
open(f'{W}/stile.css', 'w').write('h1{color:#b3266f;font-weight:bold;margin-top:0.3em}h2{color:#1f1a24;font-size:1.1em}h3{color:#b3266f;font-size:1em}'
                                   '.kick{color:#999;letter-spacing:.15em;font-size:.8em;margin-bottom:0;page-break-before:always}'
                                   '.box{border:1px solid #e8b4d8;background:#fdf0f8;padding:.5em .9em;margin:1em 0}.small{font-size:.8em;color:#666}'
                                   'p.ill{text-align:center}p.ill img{max-width:100%}')
from PIL import Image
Image.open(COP).convert('RGB').save(f'{W}/copertina.jpg', quality=82)
subprocess.run(['pandoc', 'libro.html', '-f', 'html', '-o', os.path.abspath(OUT), '--css=stile.css', '--epub-cover-image=copertina.jpg', '--split-level=1',
                '--metadata', f'title={TIT}', '--metadata', 'author=KAO Psicologia', '--metadata', 'lang=it-IT'], cwd=W, check=True)
t = re.sub(r'<[^>]+>', ' ', corpo)
print('caratteri', len(t), 'asterischi', t.count('*'), 'immagini', img_n, 'h1', corpo.count('<h1>'), 'box', corpo.count('class="box"'))
