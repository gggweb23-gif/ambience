#!/usr/bin/env python3
"""ESEMPIO «IMMAGINE CON DOMANDA» (11 dic 2026): post singolo 1080x1350 delle 17:00.
Domanda grande in alto su carta del brand, foto realistica con il volto intero al centro, banda «Scrivi EBOOK» in fondo.
Riusa le foto degli esempi (costo zero). Uscita: social/esempi_umani/<brand>/domanda.jpg"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import esempi_umani as U

DOM = {'kao': ('Qual è la frase', 'che ti porti dietro da anni?', 1),
       'massimo': ('Qual è la domanda', 'che ti mette più in difficoltà al colloquio?', 1),
       'valeria': ('Quanti minuti cammini', 'al giorno, davvero?', 0)}
W, H, TOP, BAND = 1080, 1350, 400, 230
for k, (a, b_, nf) in DOM.items():
    b = U.B[k]; out = os.path.join(U.OUT, k)
    s = Image.new('RGB', (W, H), b['fondo']); d = ImageDraw.Draw(s)
    d.text((70, 50), b['nome'], font=U.MS(28, b'SemiBold'), fill=b['oro'])
    y = U.testo_blocco(d, 70, 105, a, U.PF_B(76), b['ink'], 940, 1.1)
    U.testo_blocco(d, 70, y, b_, U.PF_I(70), b['prim'], 940, 1.1)
    foto = Image.open(f'{out}/foto_{nf}.jpg').convert('RGB')
    s.paste(U.copri(foto, W, H - TOP - BAND), (0, TOP))
    d.rectangle((0, H - BAND, W, H), fill=b['prim'])
    f1 = U.MS(56); f2 = U.MS(56, b'ExtraBold'); w1 = d.textlength('Scrivi ', font=f1); w2 = d.textlength('EBOOK', font=f2) + 36
    w3 = d.textlength(' nei commenti', font=f1); x = (W - w1 - w2 - w3) // 2; yb = H - BAND + 45
    d.text((x, yb), 'Scrivi ', font=f1, fill='white')
    d.rounded_rectangle((x + w1, yb - 6, x + w1 + w2, yb + 70), 14, fill='white')
    d.text((x + w1 + 18, yb), 'EBOOK', font=f2, fill=b['prim'])
    d.text((x + w1 + w2, yb), ' nei commenti', font=f1, fill='white')
    d.text((W // 2, H - 58), "e ti mando l'ebook in privato", font=U.MS(34, b'Medium'), fill='white', anchor='mm')
    s.save(f'{out}/domanda.jpg', quality=92); print(k, 'ok')
