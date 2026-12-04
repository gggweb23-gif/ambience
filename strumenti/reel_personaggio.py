#!/usr/bin/env python3
"""REEL COL PERSONAGGIO, SENZA VOCE (4 dic 2026, Giorgio): per KAO sui social e per i brand LIBRERIA.
Struttura approvata nell'esperimento: scena con il personaggio a tutto schermo (leggero zoom), gancio in alto nel colore del brand,
3 punti uno alla volta, finale con la copertina dell'ebook e «SCRIVI "EBOOK" NEI COMMENTI» (4 dic: una sola strada), nome del brand in basso, musica bassa.
La scena e' un'illustrazione dell'ebook del giorno (gia' pagata): se non e' verticale va al centro su sfondo sfocato della stessa scena.
Uso: python3 reel_personaggio.py spec.json   spec = {scena, copertina, gancio, punti[3], brand, primario, fondo, ink, musica, uscita}"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
ANTON = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ctr_test', 'Anton.ttf')
DURATA, TEMPI = 19, [(0, 3.5), (3.5, 7), (7, 10.5), (10.5, 14), (14, 19)]


def rgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def a_capo(d, t, f, larg):
    righe, r = [], ''
    for p in t.split():
        x = (r + ' ' + p).strip()
        if d.textlength(x, font=f) <= larg:
            r = x
        else:
            righe.append(r); r = p
    return righe + [r]


def riquadro(testo, fondo, colore, size, y, larg=900, pad=34):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(ANTON, size)
    while True:   # il testo non deve mai uscire: si riduce finche' sta in 4 righe
        righe = a_capo(d, testo, f, larg)
        if len(righe) <= 4 or size <= 48:
            break
        size -= 6; f = ImageFont.truetype(ANTON, size)
    lh = int(size * 1.15); h = len(righe) * lh + pad * 2
    w = max(d.textlength(r, font=f) for r in righe) + pad * 2; x0 = (W - w) / 2
    d.rounded_rectangle([x0, y, x0 + w, y + h], 28, fill=fondo + (240,), outline=(0, 0, 0, 255), width=6)
    for i, r in enumerate(righe):
        d.text(((W - d.textlength(r, font=f)) / 2, y + pad + i * lh - 4), r, font=f, fill=colore)
    return im, h


def sfondo(scena):
    sc = Image.open(scena).convert('RGB')
    if sc.width / sc.height < 0.7:   # verticale: riempie lo schermo
        s = max(W / sc.width, H / sc.height); sc = sc.resize((round(sc.width * s), round(sc.height * s)), Image.LANCZOS)
        return sc.crop(((sc.width - W) // 2, (sc.height - H) // 2, (sc.width - W) // 2 + W, (sc.height - H) // 2 + H))
    s = H / sc.height; bl = sc.resize((round(sc.width * s), H)).filter(ImageFilter.GaussianBlur(30))
    bl = bl.crop(((bl.width - W) // 2, 0, (bl.width - W) // 2 + W, H))
    s = W / sc.width; fg = sc.resize((W, round(sc.height * s)), Image.LANCZOS)
    bl.paste(fg, (0, 520)); return bl   # sotto il gancio, sopra i punti: niente si sovrappone alla scena


def reel(sp):
    P, FO, INK = rgb(sp['primario']), rgb(sp['fondo']), rgb(sp['ink'])
    tmp = tempfile.mkdtemp()
    sfondo(sp['scena']).save(f'{tmp}/bg.jpg', quality=93)
    verticale = Image.open(sp['scena']).width / Image.open(sp['scena']).height < 0.7
    q = lambda t: t.replace('«', '"').replace('»', '"')   # Anton non ha le virgolette « »
    strati = [riquadro(q(sp['gancio']), P, (255, 255, 255), 96, 200)[0]]
    for i, p in enumerate(sp['punti'][:3], 1):
        strati.append(riquadro(q(f'{i}. {p}'), FO, INK, 72, 1300 if verticale else 1420)[0])
    cop = Image.open(sp['copertina']).convert('RGBA'); cw = 640
    cop = cop.resize((cw, round(cop.height * cw / cop.width)), Image.LANCZOS)
    fin = Image.new('RGBA', (W, H), (0, 0, 0, 150)); fin.paste(cop, ((W - cw) // 2, 330), cop)
    fin = Image.alpha_composite(fin, riquadro('SCRIVI "EBOOK" NEI COMMENTI', P, (255, 255, 255), 70, 330 + cop.height + 50)[0])
    strati.append(fin)
    for i, im in enumerate(strati):
        im.save(f'{tmp}/l{i}.png')
    riquadro(sp['brand'].upper(), (0, 0, 0), (255, 255, 255), 40, 1760, pad=18)[0].save(f'{tmp}/brand.png')
    fl = ("[0:v]scale=1188:2112,zoompan=z='min(zoom+0.0009,1.12)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,format=yuv420p[v0]")
    ins = ['-loop', '1', '-t', str(DURATA), '-i', f'{tmp}/bg.jpg']
    for i in range(5):
        ins += ['-loop', '1', '-t', str(DURATA), '-i', f'{tmp}/l{i}.png']
    ins += ['-loop', '1', '-t', str(DURATA), '-i', f'{tmp}/brand.png', '-i', sp['musica']]
    v = '[v0]'
    for i, (a, z) in enumerate(TEMPI):
        fl += f";[{i + 1}:v]format=rgba,fade=t=in:st={a}:d=0.25:alpha=1[l{i}];{v}[l{i}]overlay=0:0:enable='between(t,{a},{z})'[v{i + 1}]"; v = f'[v{i + 1}]'
    fl += f";{v}[6:v]overlay=0:0[vf];[7:a]volume=0.35,afade=t=out:st={DURATA - 1.5}:d=1.5[a]"   # musica solo di sottofondo
    subprocess.run(['ffmpeg', '-y', '-v', 'error'] + ins + ['-filter_complex', fl, '-map', '[vf]', '-map', '[a]', '-t', str(DURATA),
                    '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest',
                    '-movflags', '+faststart', sp['uscita']], check=True)
    return sp['uscita']


if __name__ == '__main__':
    print(reel(json.load(open(sys.argv[1]))))
