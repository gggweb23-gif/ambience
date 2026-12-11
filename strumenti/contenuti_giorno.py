#!/usr/bin/env python3
"""CONTENUTI DEL GIORNO «persone vere» (11 dic 2026, Giorgio). Legge social/contenuti/<GIORNO>.json e per ogni brand crea:
- post delle 17:00 (dolore -> foto -> COSA FARE -> banda «Scrivi EBOOK»): 1 foto AI
- carosello delle 09:00 del giorno dopo (5 slide): 4 foto AI
e li aggiunge in coda al piano social/piani/<brand>_persone.json (prima il post 17, poi il carosello).
Il reel delle 21:00 lo fa reel_persone.py (video Pexels) con gli stessi testi.
Costo: 5 foto x 0,035 $ x 3 brand = 0,53 $ al giorno. Ogni file sta nella cartella del SUO brand (mai nomi condivisi)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import esempi_umani as U

BASE = U.BASE
G = os.environ['GIORNO']
CT = json.load(open(os.path.join(BASE, 'social', 'contenuti', G + '.json')))
W, H, TOP, SOL, BAND = 1080, 1350, 330, 200, 230


def post17(k, b, p, foto, dest):
    s = Image.new('RGB', (W, H), b['fondo']); d = ImageDraw.Draw(s)
    d.text((70, 45), b['nome'], font=U.MS(28, b'SemiBold'), fill=b['oro'])
    y = U.testo_blocco(d, 70, 95, p['a'], U.PF_B(64), b['ink'], 940, 1.1)
    U.testo_blocco(d, 70, y, p['b'], U.PF_I(60), b['prim'], 940, 1.1)
    hf = H - TOP - SOL - BAND
    s.paste(U.copri(foto, W, hf), (0, TOP))
    ys = TOP + hf
    d.rectangle((0, ys, 12, ys + SOL), fill=b['prim'])
    d.text((70, ys + 28), 'COSA FARE', font=U.MS(26, b'SemiBold'), fill=b['oro'])
    U.testo_blocco(d, 70, ys + 68, p['sol'], U.MS(38, b'SemiBold'), b['ink'], 940, 1.22)
    d.rectangle((0, H - BAND, W, H), fill=b['prim'])
    f1 = U.MS(56); f2 = U.MS(56, b'ExtraBold'); w1 = d.textlength('Scrivi ', font=f1); w2 = d.textlength('EBOOK', font=f2) + 36
    w3 = d.textlength(' nei commenti', font=f1); x = (W - w1 - w2 - w3) // 2; yb = H - BAND + 40
    d.text((x, yb), 'Scrivi ', font=f1, fill='white')
    d.rounded_rectangle((x + w1, yb - 6, x + w1 + w2, yb + 70), 14, fill='white')
    d.text((x + w1 + 18, yb), 'EBOOK', font=f2, fill=b['prim'])
    d.text((x + w1 + w2, yb), ' nei commenti', font=f1, fill='white')
    d.text((W // 2, H - 60), f"e ti mando in privato {p['tema']}", font=U.MS(36, b'Medium'), fill='white', anchor='mm')
    s.save(dest, quality=92)


def main():
    for k in (os.environ.get('BRAND') or 'kao,massimo,valeria').split(','):
        c = CT[k]; b = dict(U.B[k]); out = os.path.join(BASE, 'social', 'giorno', G, k); os.makedirs(out, exist_ok=True)
        rel = lambda n: os.path.relpath(os.path.join(out, n), BASE)
        # post 17:00
        fp = os.path.join(out, 'post17_foto.jpg')
        if not os.path.exists(fp):
            U.foto(c['post17']['scena'], 1440, 1440).save(fp, quality=92)
        post17(k, b, c['post17'], Image.open(fp).convert('RGB'), os.path.join(out, 'post17.jpg'))
        # carosello
        cr = c['carosello']; b.update(titolo=cr['titolo'], corsivo=cr['corsivo'], sotto=cr['sotto'], punti=[tuple(x) for x in cr['punti']])
        ims = []
        for i, descr in enumerate(cr['foto']):
            f = os.path.join(out, f'car_foto_{i}.jpg')
            if not os.path.exists(f):
                U.foto(descr, 1440, 1800 if i == 0 else 2560).save(f, quality=90)
            ims.append(Image.open(f).convert('RGB'))
        U.carosello(k, b, ims, out)
        # piano: prima il post delle 17, poi il carosello delle 9 del giorno dopo (una volta sola)
        fpiano = os.path.join(BASE, 'social', 'piani', f'{k}_persone.json'); piano = json.load(open(fpiano))
        if not any(x.get('img') == rel('post17.jpg') for x in piano['post']):
            p = c['post17']
            piano['post'].append({'tipo': 'immagine', 'img': rel('post17.jpg'), 'giorno': G, 'frase': 'post 17:00',
                                  'testo': f"{p['a']} {p['b']}\n{p['sol']}"})
            piano['post'].append({'tipo': 'carosello', 'imgs': [rel(f'carosello_{i}.jpg') for i in range(1, 6)], 'giorno': G,
                                  'frase': 'carosello 09:00 giorno dopo', 'testo': cr['testo']})
            json.dump(piano, open(fpiano, 'w'), ensure_ascii=False, indent=1)
        U.log(k, 'contenuti pronti')
    U.log(f'spesa immagini: {U.SPESA[0]:.2f} $')


if __name__ == '__main__':
    main()
