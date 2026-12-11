#!/usr/bin/env python3
"""COPERTINE PERSONE VERE per gli ebook KAO della linea YouTube (11 dic 2026, Giorgio: "tutto coordinato, niente cartoni").
Come copertine_persone.py, ma il riquadro dell'illustrazione e il sigillo si trovano da soli (trova_riquadro.py),
perche' i titoli hanno lunghezze diverse. Sorgente annunci/copertine_pdf/kaoyt_<permalink>.jpg, uscita annunci/copertine_persone/.
13 foto x 0,035 $ = 0,46 $."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import esempi_umani as U
from trova_riquadro import sigillo

SCENE = {
 'seduzione': 'A confident Italian man about 32 laughing naturally with friends at an aperitivo in a warm bar, relaxed genuine smile, friends slightly blurred',
 'solitudine': 'An Italian woman about 40 sitting at a cafe table by the window, gentle relieved smile while talking with a friend whose shoulder is visible in the foreground, warm light',
 'fuoriposto': 'A young Italian woman about 28 at a small gathering of friends in a living room, shy but sincere smile, finally at ease, holding a cup, others blurred behind',
 'passatotroppo': 'An Italian woman about 50 sitting calmly on a terrace at sunset, eyes softly closed, serene and peaceful expression, warm golden light',
 'senzaamore': 'An Italian woman about 38 standing by a window at home in the morning light, thoughtful but determined expression, ready to change her life',
 'distanza': 'An Italian man about 40 standing on a quiet country road at golden hour, calm relieved expression, looking ahead with serenity',
 'narcisisti': 'An Italian woman about 35 in a sunny Italian old town street, free and confident smile, head held high, wind in her hair',
 'amato': 'An Italian couple in their thirties hugging warmly on a sofa at home, the woman smiling with eyes closed, tender and safe, both faces visible',
 'gatti': 'An Italian woman about 35 at home holding a tabby cat close to her cheek, tender smile, warm window light',
 'intimita': 'An Italian couple in their forties at a candlelit dinner at home, smiling at each other with complicity, warm romantic light',
 'stareacasa': 'An Italian woman about 40 relaxing in a cozy armchair with a blanket and a book, content peaceful smile, warm evening lamp light',
 'litigi': 'An Italian couple in their thirties sitting at the kitchen table talking calmly and holding hands, relieved gentle smiles, daylight',
 'nonbuttare': 'An Italian woman about 45 in a bright tidy living room holding a cardboard box of old objects, light relieved smile, letting go',
}
U.TETTO = 0.50
SRC = os.path.join(U.BASE, 'annunci', 'copertine_pdf')
OUT = os.path.join(U.BASE, 'annunci', 'copertine_persone'); os.makedirs(OUT, exist_ok=True)
for k, scena in SCENE.items():
    if os.environ.get('SOLO') and k not in os.environ['SOLO'].split(','):
        continue
    nome = 'kaoyt_' + k
    cop = Image.open(os.path.join(SRC, nome + '.jpg')).convert('RGB')
    bx = (203, 784, 1547, 1734)   # stesso modello per tutte le 13 copertine (verificato a occhio su tutte, 11 dic)
    cx, cy, r = sigillo(cop, bx)
    foto_p = os.path.join(OUT, nome + '_foto.jpg')
    foto = Image.open(foto_p).convert('RGB') if os.path.exists(foto_p) else U.foto(scena, 1440, 1024)
    foto.save(foto_p, quality=92)
    nuova = cop.copy(); nuova.paste(U.copri(foto, bx[2] - bx[0], bx[3] - bx[1]), bx[:2])
    m = Image.new('L', cop.size, 0); ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    Image.composite(cop, nuova, m).save(os.path.join(OUT, nome + '.jpg'), quality=94); U.log(nome, 'ok', bx)
U.log(f'spesa: {U.SPESA[0]:.3f} $')
