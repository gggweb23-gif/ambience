#!/usr/bin/env python3
"""ESEMPIO POST IMMAGINE DELLE 17:00 (11 dic 2026, Giorgio): niente domande aperte (la gente non si espone nei commenti).
Struttura chiusa: SITUAZIONE/DOLORE (frase che racconta un'emozione) -> foto della persona -> COME COMPORTARSI (soluzione)
-> banda «Scrivi EBOOK» per saperne di piu' sul grande tema del brand. Riusa le foto degli esempi (costo zero).
Uscita: social/esempi_umani/<brand>/domanda.jpg"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import esempi_umani as U

POST = {
 'kao': ('Ti hanno detto «sei troppo sensibile».', 'E da allora ti trattieni.',
         'Non sei troppo sensibile. Rispondi con calma: «Mi ha fatto male, parliamone.»', 'come far pesare meno le parole', 1),
 'massimo': ('Al colloquio sai tutto.', 'Poi ti chiedono «mi parli di lei» e vai in bianco.',
             'Prepara 3 frasi: chi sei oggi, un risultato con un numero, perché vuoi quel posto.', 'come superare il colloquio', 1),
 'valeria': ('Cammini ogni giorno,', 'ma la bilancia non si muove.',
             'Alza il passo: devi riuscire a parlare, ma non a cantare. E 30 minuti, tutti i giorni.', 'come dimagrire camminando', 0),
}
SCENA = {'valeria': 'Half-body portrait of an Italian woman about 35 with long wavy brown hair in a ponytail, teal sportswear, standing in her bathroom '
                      'next to a bathroom scale after a walk, frustrated and disappointed expression, looking down at the scale, morning light'}
W, H, TOP, SOL, BAND = 1080, 1350, 330, 200, 230
for k, (a, b_, sol, tema, nf) in POST.items():
    b = U.B[k]; out = os.path.join(U.OUT, k)
    s = Image.new('RGB', (W, H), b['fondo']); d = ImageDraw.Draw(s)
    d.text((70, 45), b['nome'], font=U.MS(28, b'SemiBold'), fill=b['oro'])
    y = U.testo_blocco(d, 70, 95, a, U.PF_B(64), b['ink'], 940, 1.1)
    U.testo_blocco(d, 70, y, b_, U.PF_I(60), b['prim'], 940, 1.1)
    fp = f'{out}/domanda_foto.jpg'
    if not os.path.exists(fp) and k in SCENA and os.environ.get('FAL_KEY'):
        U.foto(SCENA[k], 1440, 1440).save(fp, quality=92)
    foto = Image.open(fp if os.path.exists(fp) else f'{out}/foto_{nf}.jpg').convert('RGB')
    hf = H - TOP - SOL - BAND
    s.paste(U.copri(foto, W, hf), (0, TOP))
    ys = TOP + hf
    d.rectangle((0, ys, 12, ys + SOL), fill=b['prim'])
    d.text((70, ys + 28), 'COSA FARE', font=U.MS(26, b'SemiBold'), fill=b['oro'])
    U.testo_blocco(d, 70, ys + 68, sol, U.MS(40, b'SemiBold'), b['ink'], 940, 1.25)
    d.rectangle((0, H - BAND, W, H), fill=b['prim'])
    f1 = U.MS(56); f2 = U.MS(56, b'ExtraBold'); w1 = d.textlength('Scrivi ', font=f1); w2 = d.textlength('EBOOK', font=f2) + 36
    w3 = d.textlength(' nei commenti', font=f1); x = (W - w1 - w2 - w3) // 2; yb = H - BAND + 40
    d.text((x, yb), 'Scrivi ', font=f1, fill='white')
    d.rounded_rectangle((x + w1, yb - 6, x + w1 + w2, yb + 70), 14, fill='white')
    d.text((x + w1 + 18, yb), 'EBOOK', font=f2, fill=b['prim'])
    d.text((x + w1 + w2, yb), ' nei commenti', font=f1, fill='white')
    d.text((W // 2, H - 60), f'e ti mando in privato {tema}', font=U.MS(36, b'Medium'), fill='white', anchor='mm')
    s.save(f'{out}/domanda.jpg', quality=92); print(k, 'ok')
