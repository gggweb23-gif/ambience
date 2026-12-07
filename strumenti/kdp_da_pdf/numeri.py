"""Elenchi numerati usciti tutti «1.»: rinumera 1,2,3... (glifo per glifo). Uso: numeri.py in.pdf out.pdf"""
import sys, pymupdf as fitz
d = fitz.open(sys.argv[1]); F = fitz.Font(fontfile='lit400.ttf'); FB = fitz.Font(fontfile='lit400.ttf')
cont, fatti = 0, 0
for p in d:
    mod = []
    for b in p.get_text('rawdict', sort=True)['blocks']:
        for l in b.get('lines', []):
            ch = [c for s in l['spans'] for c in s['chars']]
            t = ''.join(c['c'] for c in ch).lstrip()
            s0 = l['spans'][0]
            if 'Anton' in s0['font'] or ('SemiBold' in s0['font'] and s0['size'] > 9):
                cont = 0; continue
            if len(t) > 2 and t[0].isdigit() and t[1] == '.':
                n = int(t[0])
                if n == 1 and cont >= 1:
                    cont += 1
                    vis = [c for c in ch if c['c'].strip()]
                    mod.append((vis[0], cont, s0, vis[1]['origin'][0]))
                else:
                    cont = n
    for c1, n, s0, dx in mod:
        r = fitz.Rect(c1['bbox']); cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
        p.add_redact_annot(fitz.Rect(cx - 0.3, cy - 0.3, cx + 0.3, cy + 0.3), fill=False)
    if mod:
        p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_NONE)
        for c1, n, s0, dx in mod:
            tw = fitz.TextWriter(p.rect, color=tuple(((s0['color'] >> k) & 255) / 255 for k in (16, 8, 0)))
            r = fitz.Rect(c1['bbox']); w1 = F.text_length('1', s0['size']); wn = F.text_length(str(n), s0['size'])
            ox, oy = c1['origin']
            tw.append((dx - wn - 0.1, oy), str(n), font=F, fontsize=s0['size']); tw.write_text(p); fatti += 1
d.save(sys.argv[2]); print('rinumerati', fatti)
