#!/usr/bin/env python3
"""Pagine dedicate dei brand LIBRERIA (4 dic 2026, Giorgio): il link nella bio di Instagram e TikTok porta qui.
Una pagina per brand, nei colori del suo brand book, con gli ebook del brand e i pulsanti verso Gumroad.
Legge brand/<id>/ebook.json (colori, nomi) e brand/<id>/catalogo.json ([{titolo, sottotitolo, copertina, link, data}], il piu' recente in cima).
Uso: python3 strumenti/libreria_pagine.py <cartella di uscita>   -> <uscita>/<id>/index.html + <uscita>/<id>/personaggio.jpg
La fonte del clic (?utm_source=instagram|tiktok|facebook) passa ai link Gumroad per sapere da dove arriva ogni vendita."""
import html, json, os, shutil, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else '_pagine'
BRAND = {'nocciola': 'Soldi semplici, vita più libera', 'promosso': 'Il lavoro che vuoi, un passo alla volta',
         'quiete': 'Dormi meglio, vivi meglio', 'marmo': 'Mente salda, vita forte'}
e = html.escape

for b, payoff in BRAND.items():
    cfg = json.load(open(f'brand/{b}/ebook.json'))
    c = cfg['colori']
    cat = json.load(open(f'brand/{b}/catalogo.json')) if os.path.exists(f'brand/{b}/catalogo.json') else []
    os.makedirs(f'{OUT}/{b}', exist_ok=True)
    for f in (f'personaggi/{b}/pose/felice.png', f'personaggi/{b}/riferimento.jpg'):
        if os.path.exists(f):
            est = f.rsplit('.', 1)[1]; shutil.copy(f, f'{OUT}/{b}/personaggio.{est}'); foto = f'personaggio.{est}'; break
    if cat:
        p = cat[0]
        primo = f"""<section class="nuovo"><img src="{e(p['copertina'])}" alt="Copertina di {e(p['titolo'])}" width="420" height="594">
<div><p class="et">L'ebook di oggi</p><h2>{e(p['titolo'])}</h2><p>{e(p.get('sottotitolo', ''))}</p>
<a class="btn" data-g href="{e(p['link'])}">Scarica l'ebook</a></div></section>"""
        altri = ''.join(f"""<a class="eb" data-g href="{e(x['link'])}"><img src="{e(x['copertina'])}" alt="" loading="lazy" width="210" height="297"><span>{e(x['titolo'])}</span></a>"""
                        for x in cat[1:])
        altri = f'<h3>Tutti gli ebook</h3><div class="griglia">{altri}</div>' if altri else ''
    else:
        primo, altri = '<p class="presto">Il primo ebook arriva a breve.</p>', ''
    pagina = f"""<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(cfg['nome'])} · ebook</title><meta name="description" content="{e(payoff)}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Anton&family=Playfair+Display:ital,wght@0,700;1,400&family=Montserrat:wght@400;600&display=swap" rel="stylesheet">
<style>
*{{box-sizing:border-box}}body{{margin:0;background:{c['fondo']};color:{c['ink']};font:16px/1.55 Montserrat,system-ui,sans-serif}}
header{{background:{c['primario']};color:#fff;padding:28px max(5vw,16px) 0;display:flex;align-items:flex-end;gap:18px;overflow:hidden}}
header img{{width:120px;height:auto;flex:none;margin-bottom:-4px}}
header h1{{font:400 clamp(40px,9vw,64px)/1 Anton,Impact,sans-serif;margin:0;letter-spacing:.01em}}
header p{{font:italic 400 18px/1.3 "Playfair Display",Georgia,serif;margin:6px 0 22px;opacity:.95}}
main{{max-width:960px;margin:0 auto;padding:28px max(5vw,16px) 48px}}
.nuovo{{display:grid;grid-template-columns:minmax(0,300px) minmax(0,1fr);gap:28px;align-items:center}}
.nuovo img{{width:100%;height:auto;border-radius:4px;box-shadow:0 10px 28px rgba(0,0,0,.16)}}
.et{{font-weight:600;color:{c['scuro']};margin:0 0 6px}}
h2{{font:700 clamp(28px,5vw,40px)/1.1 "Playfair Display",Georgia,serif;margin:0 0 10px}}
.btn{{display:inline-block;margin-top:10px;background:{c['primario']};color:#fff;text-decoration:none;font-weight:600;padding:16px 26px;border-radius:14px;font-size:17px}}
.btn:hover{{background:{c['scuro']}}}
h3{{font:700 24px/1.2 "Playfair Display",Georgia,serif;margin:44px 0 14px}}
.griglia{{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:18px}}
.eb{{color:inherit;text-decoration:none;font-weight:600;font-size:14px;line-height:1.3}}.eb img{{width:100%;height:auto;border-radius:3px;box-shadow:0 4px 12px rgba(0,0,0,.12);margin-bottom:6px}}
.presto{{font-size:18px}}
footer{{text-align:center;font-size:13px;padding:24px 16px 36px;color:{c['ink']};opacity:.75}}
@media(max-width:620px){{.nuovo{{grid-template-columns:1fr}}.nuovo img{{max-width:260px;margin:0 auto;display:block}}header img{{width:92px}}}}
</style></head><body>
<header><img src="{foto}" alt="{e(cfg['nome'])}"><div><h1>{e(cfg['nome'].upper())}</h1><p>«{e(payoff)}»</p></div></header>
<main>{primo}{altri}</main>
<footer>{e(cfg['nome'])} · ebook pratici per migliorare, passo dopo passo<br>Pagamenti sicuri tramite Gumroad</footer>
<script>{{const f=new URLSearchParams(location.search).get('utm_source');if(f&&/^[a-z]+$/.test(f))document.querySelectorAll('[data-g]').forEach(a=>{{const u=new URL(a.href);u.searchParams.set('utm_source',f);u.searchParams.set('utm_medium','bio');u.searchParams.set('utm_campaign','{b}');a.href=u}});}}</script>
</body></html>"""
    open(f'{OUT}/{b}/index.html', 'w').write(pagina)
    print('pagina', b, len(cat), 'ebook')
