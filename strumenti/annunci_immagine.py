# 5 dic 2026 (Giorgio): immagine singola 4:5 delle sponsorizzate (copertina ebook + gancio + tempo dei primi risultati). Costo 0.
import json, subprocess, html
S='/tmp/claude-0/-home-claude/42780c28-4eb1-5b2d-abae-e2eeedb35095/scratchpad'; R='/home/claude/ambience'; A=S+'/ads'
FN=f'{S}/fonti/node_modules/@fontsource'
FF=''.join(f"@font-face{{font-family:{a};font-weight:{w};font-style:{st};src:url(file://{FN}/{d}/files/{d}-latin-{w}-{st}.woff2)}}"
           for a,d,w,st in (('PF','playfair-display',700,'normal'),('PF','playfair-display',400,'italic'),('MS','montserrat',600,'normal'),('MS','montserrat',400,'normal')))
P=[
 dict(n='massimo_colloquio_perfetto',brand='MASSIMO LAVORO',pay='CV e colloqui per farti assumere e pagare di più',col='#1F3A6B',fondo='#F4F1EA',acc='#D4A017',posa='personaggi/massimo/pose_belle/pensa.png',
      su='«Parlami di te.»',su2='Cosa rispondi?',giu='15 risposte pronte per il tuo prossimo colloquio',tempo='Pronto in 2 settimane'),
 dict(n='social_parole_feriscono',brand='KAO PSICOLOGIA',pay="Psicologia dell'amore, relazioni e autostima",col='#C0177F',fondo='#F7F4EF',acc='#C0177F',posa='personaggi/kao/pose_belle/pensa.png',
      su='«Stavo scherzando.»',su2='E invece ti è rimasta dentro.',giu='Rispondi con calma alle frasi che feriscono',tempo='Primi risultati in 2 settimane'),
 dict(n='valeria_cammina_dimagrisci',brand='VALERIA FITNESS',pay='Allenamento e dieta per dimagrire senza estremi',col='#0E9A8A',fondo='#FFF4E6',acc='#0E9A8A',posa='personaggi/valeria/pose_belle/indica.png',
      su='Senza palestra. Senza dieta.',su2='Solo 30 minuti di camminata.',giu='Il metodo per dimagrire camminando',tempo='Primi risultati in 2 settimane'),
]
js="const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});"
for x in P:
    h=f"""<!doctype html><meta charset=utf-8><style>{FF}*{{margin:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;background:{x['fondo']};position:relative;overflow:hidden;font-family:MS;color:#1c1c1c}}
.cor{{position:absolute;inset:26px;border:2px solid {x['acc']};opacity:.5;border-radius:4px}}
.su{{position:absolute;top:84px;left:70px;right:70px;text-align:center;font:700 66px/1.08 PF;color:{x['col']}}}
.su2{{position:absolute;top:186px;left:70px;right:70px;text-align:center;font:italic 400 50px/1.15 PF;color:#2a2a2a}}
.cop{{position:absolute;top:290px;left:120px;width:520px;transform:rotate(-3deg);box-shadow:0 24px 50px rgba(0,0,0,.28);border-radius:3px}}
.posa{{position:absolute;right:30px;top:420px;height:640px}}
.giu{{position:absolute;top:1068px;left:70px;right:70px;text-align:center;font:600 38px/1.25 MS;color:#1c1c1c}}
.pill{{position:absolute;top:1160px;left:0;right:0;text-align:center}}
.pill span{{display:inline-block;background:{x['col']};color:#fff;font:600 32px MS;padding:16px 34px;border-radius:60px}}
.band{{position:absolute;left:0;right:0;bottom:0;height:86px;background:{x['col']};color:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 46px}}
.band b{{font:600 30px MS;letter-spacing:4px}}.band i{{font:400 22px MS;font-style:normal}}</style>
<div class=cor></div><div class=su>{html.escape(x['su'])}</div><div class=su2>{html.escape(x['su2'])}</div>
<img class=cop src="file://{A}/cop_{x['n']}.png"><img class=posa src="file://{R}/{x['posa']}">
<div class=giu>{html.escape(x['giu'])}</div><div class=pill><span>{html.escape(x['tempo'])} · Ebook 9,99 €</span></div>
<div class=band><b>{x['brand']}</b><i>{html.escape(x['pay'])}</i></div>"""
    open(f"{A}/img_{x['n']}.html",'w').write(h)
    js+=f"await p.goto('file://{A}/img_{x['n']}.html',{{waitUntil:'networkidle'}});await p.waitForTimeout(300);await p.screenshot({{path:'{A}/annuncio_{x['n']}.jpg',type:'jpeg',quality:92}});"
open(f'{S}/fonti/ads.js','w').write(js+"await b.close()})()"); subprocess.run(['node','ads.js'],cwd=S+'/fonti',check=True); print('ok')
