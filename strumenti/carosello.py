#!/usr/bin/env python3
"""CAROSELLO SOCIAL (4 dic 2026, Giorgio): il post immagine diventa un carosello da 5 immagini 1080x1350, alta qualita', costo zero.
1) copertina: la scena dell'ebook del giorno (gia' pagata) + titolo editoriale + «SCORRI →»
2-4) un consiglio per immagine: numero, titolo forte, spiegazione breve, il personaggio del brand con la posa adatta
5) finale: copertina dell'ebook + UNA sola azione: «SCRIVI "EBOOK" NEI COMMENTI» -> il link arriva in privato
   (4 dic, Giorgio: una sola strada, niente «oppure link in bio»: due strade tolgono forza e interazione).
Colori dal brand book (brand/<id>/social.json; KAO = default). Emoji: nessuna nelle immagini.
Uso: python3 carosello.py spec.json   spec = {brand, occhiello, titolo1, titolo2, sotto, scena, copertina, consigli:[{titolo, evidenza, testo, posa}x3],
     finale1, finale2, uscita_prefisso}   -> <prefisso>_1.jpg ... _5.jpg"""
import html, json, os, subprocess, sys, tempfile

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
e = html.escape


def colori(brand):
    if brand and os.path.exists(f'{R}/brand/{brand}/social.json'):
        s = json.load(open(f'{R}/brand/{brand}/social.json')); b = json.load(open(f'{R}/brand/{brand}/ebook.json'))['colori']
        return s['primario'], s['fondo'], s['ink'], b['accento2'], b['tenue'], b['box']
    return '#C0177F', '#F7F4EF', '#24201D', '#B8892F', '#e3d3a8', '#f3e6ec'   # brand book KAO


def crea(sp):
    P, FO, INK, ORO, TEN, ALONE = colori(sp.get('brand'))
    FN = sp.get('fonti') or os.path.join(os.getcwd(), 'node_modules/@fontsource')
    F = ''.join(f"@font-face{{font-family:{a};font-weight:{w};font-style:{st};src:url(file://{FN}/{d}/files/{d}-latin-{w}-{st}.woff2)}}"
                for a, d, w, st in (('PF', 'playfair-display', 700, 'normal'), ('PF', 'playfair-display', 400, 'italic'), ('MS', 'montserrat', 400, 'normal'), ('MS', 'montserrat', 600, 'normal')))
    F += f"@font-face{{font-family:AN;src:url(file://{R}/ctr_test/Anton.ttf)}}"
    base = F + f"""*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1350px;background:{FO};color:{INK};font-family:MS;position:relative;overflow:hidden}}
.cornice{{position:absolute;inset:28px;border:2px solid {ORO};border-radius:4px}}.occ{{font:600 22px MS;letter-spacing:9px;color:{ORO};text-transform:uppercase}}
.dots{{position:absolute;bottom:70px;left:0;right:0;display:flex;gap:14px;justify-content:center}}.dots i{{width:14px;height:14px;border-radius:50%;background:{TEN}}}.dots i.on{{background:{P}}}"""
    dots = lambda n: '<div class="dots">' + ''.join(f'<i class="{"on" if k == n else ""}"></i>' for k in range(5)) + '</div>'
    q = lambda t: e(t).replace('«', '“').replace('»', '”')   # Anton non ha « »
    pag = [f"""<style>{base}.img{{position:absolute;left:0;right:0;top:0;height:760px;background:url('file://{sp['scena']}') center 45%/cover}}
.img:after{{content:"";position:absolute;left:0;right:0;bottom:0;height:160px;background:linear-gradient(rgba(0,0,0,0),{FO})}}
.txt{{position:absolute;top:735px;left:90px;right:90px;text-align:center}}h1{{font:700 84px/1.05 PF;margin:22px 0 26px}}h1 i{{font-weight:400;color:{P}}}
.sub{{font:400 32px/1.45 MS;color:{INK};opacity:.8}}.sc{{display:inline-block;margin-top:34px;background:{P};color:#fff;font:600 26px MS;letter-spacing:3px;padding:16px 34px;border-radius:999px}}</style>
<div class="img"></div><div class="cornice"></div><div class="txt"><div class="occ">{e(sp['occhiello'])}</div><h1>{e(sp['titolo1'])}<br><i>{e(sp['titolo2'])}</i></h1><div class="sub">{e(sp['sotto'])}</div><div class="sc">SCORRI →</div></div>{dots(0)}"""]
    for n, c in enumerate(sp['consigli'][:3], 1):
        posa = c['posa'] if os.path.isabs(c['posa']) else f"{R}/personaggi/{sp.get('brand') or 'kao'}/pose/{c['posa']}.png"
        pag.append(f"""<style>{base}.n{{position:absolute;top:120px;left:110px;width:150px;height:150px;border-radius:50%;background:{P};color:#fff;font:700 96px/150px PF;text-align:center}}
.t{{position:absolute;top:330px;left:110px;right:110px;font:400 92px/1.04 AN;text-transform:uppercase}}.t b{{color:{P};font-weight:400}}
.b{{position:absolute;top:700px;left:110px;width:470px;font:400 38px/1.5 MS;color:{INK}}}.k{{position:absolute;right:80px;bottom:120px;max-height:580px;max-width:420px}}
.alone{{position:absolute;right:40px;bottom:150px;width:420px;height:420px;border-radius:50%;background:{ALONE}}}.occ{{position:absolute;top:175px;left:300px}}</style>
<div class="cornice"></div><div class="n">{n}</div><div class="occ">{e(sp.get('etichetta', 'Consiglio'))} {n} di 3</div><div class="t">{q(c['titolo'])} <b>{q(c.get('evidenza', ''))}</b></div>
<div class="b">{e(c['testo'])}</div><div class="alone"></div><img class="k" src="file://{posa}">{dots(n)}""")
    pag.append(f"""<style>{base}.cop{{position:absolute;top:150px;left:50%;transform:translateX(-50%) rotate(-3deg);width:470px;box-shadow:0 30px 60px rgba(40,30,30,.28);border-radius:4px}}
.txt{{position:absolute;top:880px;left:90px;right:90px;text-align:center}}h2{{font:700 58px/1.1 PF;margin:16px 0 26px}}h2 i{{font-weight:400;color:{P}}}
.cta{{display:inline-block;background:{P};color:#fff;font:400 44px AN;letter-spacing:1px;padding:22px 40px;border-radius:18px}}.alt{{margin-top:18px;font:400 28px MS;color:{INK};opacity:.8}}</style>
<div class="cornice"></div><img class="cop" src="file://{sp['copertina']}"><div class="txt"><div class="occ">L'ebook completo</div><h2>{e(sp['finale1'])}<br><i>{e(sp['finale2'])}</i></h2>
<div class="cta">SCRIVI “EBOOK” NEI COMMENTI</div><div class="alt">e ti mando il link in privato</div></div>{dots(4)}""")
    tmp = tempfile.mkdtemp(); out = []
    for i, h in enumerate(pag, 1):
        open(f'{tmp}/s{i}.html', 'w').write('<!doctype html><meta charset=utf-8>' + h); out.append(f"{sp['uscita_prefisso']}_{i}.jpg")
    js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});"
    js += ''.join(f"await p.goto('file://{tmp}/s{i}.html');await p.waitForTimeout(400);await p.screenshot({{path:'{o}',type:'jpeg',quality:92}});" for i, o in enumerate(out, 1))
    subprocess.run(['node', '-e', js + 'await b.close();})()'], check=True)
    return out


if __name__ == '__main__':
    print('\n'.join(crea(json.load(open(sys.argv[1])))))
