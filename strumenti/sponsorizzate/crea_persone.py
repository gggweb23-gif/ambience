import sys, json, base64, importlib.util as iu
sys.path.insert(0,'/mnt/user-data/outputs/gr')
from gr_landing import BRAND
sp=iu.spec_from_file_location('fb','/mnt/user-data/outputs/gr/font_brand.py');FB=iu.module_from_spec(sp);sp.loader.exec_module(FB)
A=[
 ('kao_A','KAO PSICOLOGIA','/home/claude/ambience/annunci/copertine_persone/social_parole_feriscono.jpg','Una frase detta a cena.<br><em>Ci ripensi da tre giorni.</em>','Cosa fare nei 10 secondi dopo<br>e come rispondere con calma'),
 ('kao_B','KAO PSICOLOGIA','/home/claude/ambience/annunci/copertine_persone/social_parole_feriscono.jpg','«Stavo scherzando.»<br><em>E intanto fa male.</em>','Riconosci le parole che feriscono<br>anche quando sembrano scherzi'),
 ('kao_C','KAO PSICOLOGIA','/home/claude/ambience/annunci/copertine_persone/social_parole_feriscono.jpg','Ogni parola dura è un chiodo.<br><em>Anche se lo togli, il segno resta.</em>','Impara a non lasciare che una frase<br>ti segni per giorni'),
 ('valeria_A','VALERIA FITNESS','/home/claude/ambience/annunci/copertine_persone/valeria_cammina_dimagrisci.jpg','Dimagrire camminando<br><em>30 minuti al giorno</em>','Niente palestra, niente dieta estrema.<br>Primi risultati in 2 settimane'),
 ('valeria_B','VALERIA FITNESS','/home/claude/ambience/annunci/copertine_persone/valeria_cammina_dimagrisci.jpg','Niente tempo per la palestra?<br><em>Ti bastano 30 minuti a piedi.</em>','Il metodo che si incastra<br>nella giornata che hai già'),
 ('valeria_C','VALERIA FITNESS','/home/claude/ambience/annunci/copertine_persone/valeria_cammina_dimagrisci.jpg','Camminare: l\'allenamento<br><em>più sottovalutato che c\'è</em>','30 minuti al giorno, nel modo giusto:<br>primi risultati in 2 settimane'),
 ('massimo_A','MASSIMO LAVORO','/home/claude/ambience/annunci/copertine_persone/massimo_colloquio_perfetto.jpg','«Mi parli di lei.»<br><em>E la mente va in bianco.</em>','15 risposte pronte per il tuo<br>prossimo colloquio, in 2 settimane'),
 ('massimo_B','MASSIMO LAVORO','/home/claude/ambience/annunci/copertine_persone/massimo_colloquio_perfetto.jpg','«Quanto vorrebbe guadagnare?»<br><em>Ecco cosa rispondere.</em>','Stipendio, contratto, disponibilità:<br>le parole giuste, senza imbarazzo'),
 ('massimo_C','MASSIMO LAVORO','/home/claude/ambience/annunci/copertine_persone/massimo_colloquio_perfetto.jpg','Il trucco per il colloquio<br><em>che nessuno ti dice</em>','Cosa vuole sentirsi dire davvero<br>chi ti intervista, e come dirlo'),
]
for k,br,cop,hook,sub in A:
  b=BRAND[br]; img='data:image/jpeg;base64,'+base64.b64encode(open(cop,'rb').read()).decode()
  for W,H in ((1080,1080),(1080,1350),(1080,1920)):
    big = H>1500
    q = H==1080
    bw = 400 if q else (520 if H==1350 else 640)
    h=f"""<html><head><meta charset="utf-8"><style>
*{{margin:0;box-sizing:border-box}}body{{width:{W}px;height:{H}px;background:{b['bg']};font-family:Montserrat,sans-serif;color:#1d1d1f;overflow:hidden;display:flex;flex-direction:column;align-items:center}}
.bar{{width:100%;background:{b['acc']};color:#fff;text-align:center;font-weight:800;letter-spacing:.18em;font-size:30px;padding:{'60px 0 24px' if big else '22px 0'}}}
h1{{font-family:'Playfair Display',serif;font-weight:700;font-size:{64 if q else (82 if big else 72)}px;line-height:1.08;text-align:center;margin:{'34px' if q else ('90px' if big else '50px')} 60px 0}}
h1 em{{font-style:italic;font-weight:400;color:{b['acc2']}}}
.book{{position:relative;width:{bw}px;aspect-ratio:430/620;margin-top:{'34px' if q else ('90px' if big else '50px')};border-radius:6px 16px 16px 6px;overflow:hidden;transform:perspective(1400px) rotateY(-10deg);box-shadow:0 40px 70px rgba(0,0,0,.30),0 10px 20px rgba(0,0,0,.18)}}
.book img{{position:absolute;width:100%;height:100%;object-fit:cover;left:0;top:0}}
.book:after{{content:"";position:absolute;inset:0 auto 0 0;width:18px;background:linear-gradient(90deg,rgba(0,0,0,.3),rgba(255,255,255,.12) 60%,rgba(0,0,0,0))}}
.sub{{font-size:{36 if big else 33}px;text-align:center;margin:{'60px' if big else '34px'} 60px 0;line-height:1.35;color:#333}}
.row{{display:flex;gap:26px;align-items:center;margin-top:{'50px' if big else '30px'}}}
.price{{background:{b['acc']};color:#fff;font-weight:800;font-size:46px;border-radius:999px;padding:14px 34px}}
.cta{{border:4px solid {b['acc2']};color:{b['acc2']};font-weight:800;font-size:36px;border-radius:999px;padding:14px 30px}}
/* 9 dic 2026 (Giorgio): invito all'azione grande e visibile, mai prezzo */
.go{{margin-top:{'34px' if q else ('70px' if big else '46px')};background:{b['acc']};color:#fff;font-weight:800;font-size:{44 if q else (54 if big else 48)}px;border-radius:999px;padding:{'20px 54px' if q else '26px 64px'};box-shadow:0 10px 24px rgba(0,0,0,.22);letter-spacing:.01em}}
.go span{{display:inline-block;margin-left:14px}}
.note{{font-size:26px;color:#666;margin-top:22px}}
</style></head><body><div class="bar">{br}</div><h1>{hook}</h1><div class="book"><img src="{img}"></div><div class="go">Clicca qui e ricevi l'ebook<span>→</span></div></body></html>"""
    open(f'nuove/{k}_{W}x{H}.html','w').write(FB.applica(h, limite=5000000))
