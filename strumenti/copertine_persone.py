#!/usr/bin/env python3
"""COPERTINE EBOOK CON PERSONE VERE (11 dic 2026, Giorgio: "non più a cartone, con persone vere, tutto coordinato:
sponsorizzate, post, copertine degli ebook; l'interno resta com'e'").
Sostituisce solo il riquadro dell'illustrazione nella copertina gia' fatta (titolo, numeri, sigillo restano identici).
Foto realistica Seedream 5 Lite (0,035 $), volto sempre intero. Uscita: annunci/copertine_persone/<nome>.jpg"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import esempi_umani as U

BOX = (135, 522, 1031, 1156)              # riquadro dell'illustrazione nella copertina B (1167x1653)
SIGILLO = (980, 1093, 130)                # sigillo «EBOOK PRATICO»: si rimette sopra la foto
SCENE = {
 'social_parole_feriscono': 'A serene, confident Italian woman in her thirties sitting in a bright cozy living room with plants, '
                            'soft morning light, gentle relieved smile, calm and at peace, looking slightly towards the camera, medium shot, face fully visible',
 'massimo_colloquio_perfetto': 'A confident Italian man about 30 in a navy suit smiling and shaking hands with a female recruiter '
                               'in a bright modern office, he just got the job, both faces fully visible, medium shot',
 'valeria_cammina_dimagrisci': 'A fit happy Italian woman about 35 with long wavy brown hair in a ponytail, teal sports top and leggings, '
                               'walking briskly in a sunny green park, energetic natural smile, medium-wide shot, face fully visible',
}
U.TETTO = 0.15
OUT = os.path.join(U.BASE, 'annunci', 'copertine_persone'); os.makedirs(OUT, exist_ok=True)
for nome, scena in SCENE.items():
    if os.environ.get('SOLO') and nome not in os.environ['SOLO']:
        continue
    cop = Image.open(os.path.join(U.BASE, 'annunci', 'copertine', nome + '.jpg')).convert('RGB')
    foto_p = os.path.join(OUT, nome + '_foto.jpg')
    foto = Image.open(foto_p).convert('RGB') if os.path.exists(foto_p) else U.foto(scena, 1440, 1024)
    foto.save(foto_p, quality=92)
    w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]
    nuova = cop.copy(); nuova.paste(U.copri(foto, w, h), BOX[:2])
    cx, cy, r = SIGILLO
    m = Image.new('L', cop.size, 0); ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    nuova = Image.composite(cop, nuova, m)
    nuova.save(os.path.join(OUT, nome + '.jpg'), quality=94); U.log(nome, 'ok')
U.log(f'spesa: {U.SPESA[0]:.3f} $')
