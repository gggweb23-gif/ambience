#!/usr/bin/env python3
"""COPERTINE EBOOK CON PERSONE VERE (11 dic 2026, Giorgio: "non più a cartone, con persone vere, tutto coordinato:
sponsorizzate, post, copertine degli ebook; l'interno resta com'e'").
Sostituisce solo il riquadro dell'illustrazione nella copertina gia' fatta (titolo, numeri, sigillo restano identici).
Sorgente: prima pagina del PDF (annunci/copertine_pdf/<nome>.jpg, 300 dpi). Foto realistica Seedream 5 Lite (0,035 $),
volto sempre intero, al massimo mezzo busto, emozione del risultato. Uscita: annunci/copertine_persone/<nome>.jpg"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import esempi_umani as U

BOX = (135, 522, 1031, 1156)              # riquadro dell'illustrazione nella copertina B, misurato a 1167 px di larghezza
SIGILLO = (980, 1093, 124)                # sigillo «EBOOK PRATICO»: si rimette sopra la foto
SCENE = {
 'social_parole_feriscono': 'A serene, confident Italian woman in her thirties sitting in a bright cozy living room with plants, soft morning light, gentle relieved smile, calm and at peace',
 'social_usa_sparisce': 'A confident Italian woman in her thirties walking calmly on a sunny old town street, head high, serene self-assured smile, she has let go of someone who used her',
 'social_figli_segreti': 'An Italian mother in her forties and her teenage daughter sitting close on a sofa, the girl smiling and confiding, the mother listening warmly, both faces fully visible',
 'massimo_colloquio_perfetto': 'A confident Italian man about 30 in a navy suit smiling and shaking hands with a female recruiter in a bright modern office, he just got the job, both faces fully visible',
 'massimo_cv_ti_fa_chiamare': 'A happy young Italian man in a light blue shirt answering a phone call at his desk with a laptop, excited surprised smile, he is being called for an interview',
 'massimo_lavoro_da_casa': 'A relaxed Italian woman in her thirties working on a laptop at a bright home desk with plants and a cup of coffee, satisfied confident smile',
 'valeria_cammina_dimagrisci': 'A fit happy Italian woman about 35 with long wavy brown hair in a ponytail, teal sports top, walking briskly in a sunny green park, energetic natural smile',
 'valeria_pilates_casa': 'A fit Italian woman about 35 with long wavy brown hair in a ponytail, teal sportswear, doing pilates on a mat in a bright living room, focused serene smile',
 'valeria_flessibile_21_giorni': 'An Italian woman about 40 in teal sportswear stretching her arms up in a bright room, relieved free smile, her stiff back finally loose',
}
U.TETTO = 0.40
SRC = os.path.join(U.BASE, 'annunci', 'copertine_pdf')
OUT = os.path.join(U.BASE, 'annunci', 'copertine_persone'); os.makedirs(OUT, exist_ok=True)
for nome, scena in SCENE.items():
    if os.environ.get('SOLO') and nome not in os.environ['SOLO'].split(','):
        continue
    cop = Image.open(os.path.join(SRC, nome + '.jpg')).convert('RGB'); s = cop.width / 1167
    foto_p = os.path.join(OUT, nome + '_foto.jpg')
    foto = Image.open(foto_p).convert('RGB') if os.path.exists(foto_p) else U.foto(scena, 1440, 1024)
    foto.save(foto_p, quality=92)
    bx = tuple(round(v * s) for v in BOX)
    nuova = cop.copy(); nuova.paste(U.copri(foto, bx[2] - bx[0], bx[3] - bx[1]), bx[:2])
    cx, cy, r = (round(v * s) for v in SIGILLO)
    m = Image.new('L', cop.size, 0); ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    Image.composite(cop, nuova, m).save(os.path.join(OUT, nome + '.jpg'), quality=94); U.log(nome, 'ok')
U.log(f'spesa: {U.SPESA[0]:.3f} $')
