#!/usr/bin/env python3
"""LANDING DI VENDITA DI UN EBOOK (1 dic 2026, Giorgio): stessa struttura per tutti i manuali.
Chiara, copertina, chip, prezzo da Gumroad (data-gumroad-field), pulsanti di acquisto (data-gumroad-action), e le sezioni:
Ti riconosci / Nel video il perche', nel manuale il come / Cosa ottieni / Dentro il manuale / Il percorso con i tempi /
4 pagine vere ingrandibili (indice, pagina illustrata, esercizio, inizio capitolo senza immagine) / Per chi e' / FAQ / chiusura.
Uso: python3 landing_ebook.py <cartella ebook con ebook.pdf> <testi.json> <uscita.html>
Le immagini vanno dentro la pagina (WebP in base64): Gumroad accetta al massimo 500.000 caratteri."""
import base64, html, io, json, re, subprocess, sys, tempfile
from PIL import Image

D, TESTI, OUT = sys.argv[1:4]
T = json.load(open(TESTI))
PDF = D + '/ebook.pdf'
e = html.escape
N = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', PDF], capture_output=True, text=True).stdout).group(1))


def testo(p):
    return subprocess.run(['pdftotext', '-f', str(p), '-l', str(p), '-layout', PDF, '-'], capture_output=True, text=True).stdout


con_img = sorted({int(r.split()[0]) for r in subprocess.run(['pdfimages', '-list', PDF], capture_output=True, text=True).stdout.splitlines()[2:]})
pag = {p: testo(p) for p in range(2, N + 1)}
BOX = 'Riflessione' if T.get('tipo') == 'APPROFONDIMENTO' else 'Esercizio'
indice = next(p for p, t in pag.items() if 'Indice' in t)
illustrata = next(p for p in con_img if p > indice)
# pagina con il riquadro dell'esercizio (meglio se a meta' libro e con le istruzioni numerate)
eserc = [p for p, t in pag.items() if re.search(r'^\s*' + BOX, t, re.M) and re.search(r'^\s*2\.', t, re.M)]
in_cima = [p for p in eserc if re.match(BOX, next((r.strip() for r in pag[p].splitlines() if r.strip()), ''))]   # riquadro che apre la pagina
eserc = in_cima or eserc
esercizio = eserc[len(eserc) // 2] if eserc else indice + 6
prima = lambda t: next((r.strip() for r in t.splitlines() if r.strip()), '')
inizio = [p for p, t in pag.items() if re.match(r'CAPITOLO\d', prima(t).replace(' ', ''), re.I) and p not in con_img and p > indice + 1
          and 'piano di 7 giorni' not in t.lower()]
capitolo = inizio[len(inizio) // 2] if inizio else illustrata + 4


def webp(p, larg, q):
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(['pdftoppm', '-f', str(p), '-l', str(p), '-r', '200', '-png', PDF, td + '/x'], check=True)
        import glob
        im = Image.open(glob.glob(td + '/x*.png')[0]).convert('RGB')
    im = im.resize((larg, int(im.height * larg / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6)
    return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()


def corpo(img):
    ch = ''.join(f'<div class="ch reveal"><h3>{e(c["t"])}</h3><div class="ex"><b>{BOX}:</b> {e(c["ex"])}</div></div>' for c in T['capitoli'])
    li = lambda xs: ''.join(f'<li>{x}</li>' for x in xs)   # testi gia' in HTML semplice (<b>)
    return f'''<header class="wrap hero">
  <div>
    <div class="eyebrow">KAO Psicologia · {e(T["etichetta"])}</div>
    <h1 class="serif">{e(T["titolo1"])}<br><i>{e(T["titolo2"])}</i></h1>
    <p class="lead">{T["lead"]}</p>
    <ul class="chips">{li(T["chips"])}</ul>
    <div class="price-row"><span class="price" data-gumroad-field="price">{{{{PREZZO}}}}</span><span class="price-note">Ebook PDF · download immediato</span></div>
    <a class="btn" href="#" data-gumroad-action="buy">Compra adesso <span class="arr" aria-hidden="true">→</span></a>
    <div class="trust"><span aria-hidden="true">🔒</span> Pagamento sicuro con Gumroad · carta, PayPal, Apple Pay</div>
  </div>
  <div class="cover"><img src="{img['cop']}" alt="Copertina: {e(T['titolo1'] + ' ' + T['titolo2'])}" width="640" height="906"></div>
</header>
<section class="alt"><div class="wrap narrow">
  <h2 class="serif">{e(T["riconosci_titolo"])}</h2>
  <ul class="check">{li(T["riconosci"])}</ul>
  <p style="margin-top:22px">{T["riconosci_nota"]}</p>
</div></section>
<section class="mid"><div class="wrap">
  <h2 class="serif center">{e(T["video_titolo"])}</h2>
  <p class="center lead narrow">È l'approfondimento del video di KAO Psicologia «{e(T["video"])}». {T["video_nota"]}</p>
  <div class="two" style="margin-top:22px">
    <div class="card"><h3 class="serif" style="font-size:22px">Nel video</h3><ul class="check">{li(T["nel_video"])}</ul></div>
    <div class="card" style="border-color:var(--acc)"><h3 class="serif" style="font-size:22px">{e(T.get("nel_manuale_titolo", "Nell'ebook, in più"))}</h3><ul class="check">{li(T["nel_manuale"])}</ul></div>
  </div>
</div></section>
<section><div class="wrap">
  <h2 class="serif center">Cosa ottieni</h2>
  <div class="grid3" style="margin-top:26px">{''.join(f'<div class="card reveal"><div class="ico" aria-hidden="true">{o["ico"]}</div><h3>{e(o["h"])}</h3><p>{o["p"]}</p></div>' for o in T["ottieni"])}</div>
</div></section>
<section class="alt"><div class="wrap">
  <h2 class="serif center">Dentro l'ebook</h2>
  <p class="center lead narrow">{T["dentro"]}</p>
  <div class="chapters">{ch}</div>
</div></section>
<section><div class="wrap">
  <h2 class="serif center">Il tuo percorso, con i tempi</h2>
  <p class="center lead narrow">{T["percorso_intro"]}</p>
  <div class="timeline">{''.join(f'<div class="step reveal"><div class="when">{e(s["q"])}</div><p>{s["p"]}</p></div>' for s in T["percorso"])}</div>
</div></section>
<section class="alt"><div class="wrap">
  <h2 class="serif center">Sfoglia qualche pagina</h2>
  <p class="center lead narrow">{N} pagine illustrate, comode da leggere anche sul telefono. Tocca una pagina per ingrandirla.</p>
  <div class="pages">
    <figure class="reveal"><img src="{img['p0']}" alt="Indice dell'ebook con il percorso e i tempi"><figcaption>L'indice e il tuo percorso, con i tempi</figcaption></figure>
    <figure class="reveal"><img src="{img['p1']}" alt="Capitolo illustrato con KAO"><figcaption>Capitoli illustrati con KAO</figcaption></figure>
    <figure class="reveal"><img src="{img['p2']}" alt="Pagina con {BOX.lower()} guidata"><figcaption>{'Una riflessione guidata, passo per passo' if BOX == 'Riflessione' else 'Un esercizio guidato, passo per passo'}</figcaption></figure>
    <figure class="reveal"><img src="{img['p3']}" alt="Inizio di un capitolo"><figcaption>Testo chiaro, con esempi di vita vera</figcaption></figure>
  </div>
</div></section>
<section><div class="wrap two">
  <div class="card"><h3 class="serif" style="font-size:24px">È per te se…</h3><ul class="check">{li(T["per_te"])}</ul></div>
  <div class="card"><h3 class="serif" style="font-size:24px">Cosa non è</h3><p style="font-size:16px">{T["non_e"]}</p></div>
</div></section>
<section class="alt"><div class="wrap narrow faq">
  <h2 class="serif center">Domande frequenti</h2>
  {''.join(f'<details><summary>{e(f["q"])}</summary><p>{f["a"]}</p></details>' for f in T["faq"])}
</div></section>
<section class="final"><div class="wrap narrow">
  <div class="eyebrow">Inizia oggi</div>
  <h2 class="serif" style="margin-top:.4em">{e(T["chiusura"])}</h2>
  <div class="price-row" style="justify-content:center"><span class="price" data-gumroad-field="price">{{{{PREZZO}}}}</span></div>
  <a class="btn" href="#" data-gumroad-action="buy">Compra adesso <span class="arr" aria-hidden="true">→</span></a>
  <div class="trust" style="justify-content:center"><span aria-hidden="true">🔒</span> Pagamento sicuro con Gumroad · download immediato</div>
</div></section>'''


import os
base = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'modelli/landing_ebook.html')).read()
for q in (84, 78, 72, 66, 60):   # qualita' piu' alta possibile restando sotto il limite di Gumroad
    img = {'cop': webp(1, 640, q), 'p0': webp(indice, 860, q), 'p1': webp(illustrata, 860, q), 'p2': webp(esercizio, 860, q), 'p3': webp(capitolo, 860, q)}
    H = base.replace('{{CORPO}}', corpo(img)).replace('{{PREZZO}}', '9,99 €')
    if len(H) < 480000:
        break
# 4 dic 2026 (Giorgio): brand LIBRERIA (env BRAND=<cartella in brand/>): nome, personaggio e colori del suo brand book
import os
if os.environ.get('BRAND'):
    _b = json.load(open(f"brand/{os.environ['BRAND']}/ebook.json")); _c = _b['colori']
    _chiaro = lambda h, f=.45: '#%02x%02x%02x' % tuple(int(int(h.lstrip('#')[i:i + 2], 16) + (255 - int(h.lstrip('#')[i:i + 2], 16)) * f) for i in (0, 2, 4))
    for _a, _z in {'KAO Psicologia · ': _b['nome'] + ' · ', "È l'approfondimento del video di KAO Psicologia": f"Nasce dal contenuto più amato di {_b['nome']} sui social",
                   'Capitolo illustrato con KAO': f"Capitolo illustrato con {_b['nome']}", 'Capitoli illustrati con KAO': f"Capitoli illustrati con {_b['nome']}",
                   '--bg2:#f7f4ef': '--bg2:' + _c['fondo'], '--acc:#c0177f': '--acc:' + _c['primario'], '--acc2:#9e1268': '--acc2:' + _c['scuro'],
                   '--gold:#b8892f': '--gold:' + _c['accento2'], '--acc:#ef4fa8': '--acc:' + _chiaro(_c['primario']), '--acc2:#ff74bb': '--acc2:' + _chiaro(_c['primario'], .6),
                   '--gold:#d9ad55': '--gold:' + _c['accento']}.items():
        H = H.replace(_a, _z)
open(OUT, 'w').write(H)
print('landing', OUT, len(H), 'caratteri | qualita', q, '| pagine', indice, illustrata, esercizio, capitolo)
