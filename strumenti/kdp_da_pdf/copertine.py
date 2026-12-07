"""Copertine KDP dal PDF Gumroad (7 dic 2026): bollino «EBOOK/LIBRO PRATICO», via «EBOOK» sotto CAPITOLI, piede senza MANUALE.
Si disegna SOPRA l'originale (cerchio e riquadri dello stesso colore) e si riscrive con i font del brand book."""
import math, sys, pymupdf as fitz

PDF, OUT = sys.argv[1], sys.argv[2]
FONT = {'MS': fitz.Font(fontfile='ms600.ttf'), 'PF': fitz.Font(fontfile='pf700.ttf')}


def misura(l):
    ch = [c for s in l['spans'] for c in s['chars']]
    vis = [c for c in ch if c['c'].strip()]
    d = l['dir']; s0 = l['spans'][0]
    f = FONT['PF' if 'Playfair' in s0['font'] else 'MS']; size = s0['size']
    a = fitz.Point(vis[0]['origin']); last = vis[-1]
    b = fitz.Point(last['origin']) + fitz.Point(d) * f.text_length(last['c'], size)
    testo = ''.join(c['c'] for c in ch).replace(' ', '') if len(vis) * 2 - 1 <= len(ch) else ''.join(c['c'] for c in ch)
    L = abs(b - a)
    adv = sum(f.text_length(c['c'], size) for c in vis)
    sp = (L - adv) / max(len(vis) - 1, 1)
    return {'L': L, 'nvis': len(vis), 'centro': (a + b) / 2, 'dir': d, 'size': size, 'sp': max(sp, 0), 'font': 'PF' if 'Playfair' in s0['font'] else 'MS', 'col': s0['color'], 'testo': testo}


def scrivi(page, m, testo, sp=None, font=None):
    f = FONT[font or m['font']]; size = m['size']; sp = m['sp'] if sp is None else sp
    parole = testo
    larg = sum(f.text_length(c, size) for c in parole) + sp * (len(parole) - 1)
    col = tuple(((m['col'] >> k) & 255) / 255 for k in (16, 8, 0))
    tw = fitz.TextWriter(page.rect, color=col)
    cx, cy = m['centro'].x, m['centro'].y
    x = cx - larg / 2
    for c in parole:
        tw.append((x, cy), c, font=f, fontsize=size); x += f.text_length(c, size) + sp
    ang = math.atan2(m['dir'][1], m['dir'][0])
    tw.write_text(page, morph=(fitz.Point(cx, cy), fitz.Matrix(math.cos(ang), -math.sin(ang), math.sin(ang), math.cos(ang), 0, 0)))


for parola in ('EBOOK', 'LIBRO'):
    d = fitz.open(PDF); d.select([0]); p = d[0]
    righe = [l for b in p.get_text('rawdict')['blocks'] for l in b.get('lines', [])]
    M = [misura(l) for l in righe]
    cerchio = [dr for dr in p.get_drawings() if dr['type'] == 'fs' and dr['rect'].x0 > 290 and 330 < dr['rect'].y0 < 380][0]
    nel = [m for m in M if fitz.Point(m['centro']) in cerchio['rect']]
    cap = [m for m in M if m['testo'] in ('CAPITOLI', 'EBOOK') and 455 < m['centro'].y < 480]
    piede = [m for m in M if 'MANUALE' in m['testo'].replace(' ', '') and m['centro'].y > 540]
    # 1. bollino: cerchio nuovo uguale sopra il vecchio, poi le 4 righe
    r = cerchio['rect']; c = fitz.Point((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)
    p.draw_circle(c, r.width / 2 - cerchio['width'] / 2, fill=cerchio['fill'], color=cerchio['color'], width=cerchio['width'])
    for m in nel:
        t = m['testo']
        if t.replace(' ', '') in ('MANUALE', 'GUIDA'): t = parola
        if t == 'PRATICA': t = 'PRATICO'
        t = {'DALEGGERE': 'DA LEGGERE', 'NONSOLO': 'NON SOLO'}.get(t.replace(' ', ''), t)
        scrivi(p, m, t, sp=0 if m['font'] == 'PF' else m['sp'] * 0.8)
    # 2. «CAPITOLI EBOOK» -> «CAPITOLI»
    if any(m['testo'] == 'EBOOK' for m in cap):
        a = [m for m in cap if m['testo'] == 'CAPITOLI'][0]
        p.draw_rect(fitz.Rect(48, 457, 141, 477), fill=(1, 1, 1), color=None)
        scrivi(p, a, 'CAPITOLI')
    # 3. piede senza «MANUALE»
    for m in piede:
        p.draw_rect(fitz.Rect(30, m['centro'].y - 6, 390, m['centro'].y + 3), fill=(253/255, 250/255, 246/255), color=None)
        nuovo = f'UN {parola} PER MIGLIORARE, PASSO DOPO PASSO'; f = FONT['MS']
        target = m['L'] * len(nuovo.replace(' ', '')) / m['nvis']
        sp = (target - sum(f.text_length(c, m['size']) for c in nuovo)) / (len(nuovo) - 1)
        scrivi(p, m, nuovo, sp=sp)
    d.save(f'{OUT}_{parola.lower()}.pdf')
    print(parola, 'bollino', [m['testo'] for m in nel], 'cap', len(cap), 'piede', len(piede))
