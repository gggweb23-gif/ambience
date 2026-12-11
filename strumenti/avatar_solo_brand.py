#!/usr/bin/env python3
"""IMMAGINE PROFILO SOLO BRAND (11 dic 2026, Giorgio: "niente più cartoni; se non mettiamo una persona specifica, solo il brand").
Cerchio nel colore primario, anello nel colore d'accento, nome del brand su due righe. Uscita: brand/<brand>/avatar_brand.png"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import esempi_umani as U
for k, b in U.B.items():
    S = 1080; im = Image.new('RGB', (S, S), b['prim']); d = ImageDraw.Draw(im)
    d.ellipse((40, 40, S - 40, S - 40), outline=b['oro'], width=14)
    a, c = b['nome'].split(' ', 1)
    f1 = U.PF_B(230 if len(a) <= 3 else 170); f2 = U.MS(64, b'SemiBold')
    d.text((S // 2, S // 2 - 40), a, font=f1, fill='white', anchor='mm')
    d.text((S // 2, S // 2 + 120), ' '.join(c.upper()), font=f2, fill=b['oro'], anchor='mm')
    im.save(os.path.join(U.BASE, 'brand', k, 'avatar_brand.png')); print(k, 'ok')
