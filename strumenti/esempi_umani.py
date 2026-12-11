#!/usr/bin/env python3
"""ESEMPI NUOVO STILE «PERSONE VERE» (11 dic 2026, Giorgio: "meno cartone, più umano... dobbiamo vendere").
Per ogni brand: 1 carosello 1080x1350 (5 slide) + 1 reel 1080x1920 da 15 s con voce del brand.
Foto realistiche AI (Seedream 5 Lite, 0,035 $ l'una, 4 per brand), testi scritti a mano (valore concreto, una CTA).
Tetto di spesa: 0,70 $ in tutto. Uscita: social/esempi_umani/<brand>/ (niente viene pubblicato)."""
import base64, io, json, os, re, subprocess, time, urllib.request
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = os.environ.get
OUT = os.path.join(BASE, 'social', 'esempi_umani')
TETTO, COSTO, SPESA = 0.70, 0.035, [0.0]
F = lambda n: os.path.join(BASE, 'fonts_libreria', n)
PF_B = lambda s: ImageFont.truetype(F('playfair-display-latin-700-normal.ttf'), s)
PF_I = lambda s: ImageFont.truetype(F('playfair-display-latin-700-italic.ttf'), s)


def MS(s, peso=b'Bold'):
    f = ImageFont.truetype(F('Montserrat-var.ttf'), s); f.set_variation_by_name(peso); return f


FOTO = ('Photorealistic editorial photograph, natural light, shot on 35mm, shallow depth of field, real people with natural skin, '
        'Italian setting, authentic candid moment, no text, no logos, no watermark, anatomically correct hands. '
        # 11 dic 2026 (Giorgio): volto ben visibile, al massimo mezzo busto, emozione sempre in linea con il messaggio
        'Framing: close-up or half-body portrait (from the waist up at most), the face large, sharp and fully visible, never cut. '
        'The facial expression must clearly match the emotion described in the scene. ')
B = {
 'kao': dict(nome='KAO PSICOLOGIA', prim='#C0177F', fondo='#F7F4EF', ink='#24201D', oro='#B8892F', voce='glnsgBC77wt5zOYU0szz',
   cop='annunci/copertine_persone/social_parole_feriscono.jpg', ebook='Parole che non fanno più male',
   foto=['A couple in their thirties at a kitchen table in the evening, the woman looks hurt and silent, the man looks at his phone, warm lamp light',
         'A woman in her thirties sitting on a sofa at night reading a message on her phone, face lit by the screen, emotional',
         'A man in his forties standing alone by a window at dusk, pensive, reflection on the glass',
         'Two people in their thirties sitting close on a bench in a park, one gently touching the other\'s arm, reconciliation, golden hour'],
   titolo='3 frasi che feriscono', corsivo='anche se dette per scherzo', sotto='La terza la diciamo quasi tutti.',
   punti=[('«Sei troppo sensibile»', 'Prova: «Non volevo ferirti. Cosa ti ha fatto male?»'),
          ('«Fai sempre così»', 'Prova: «Oggi è successo questo, e mi è pesato.»'),
          ('«Era solo uno scherzo»', 'Prova: «Hai ragione, non era divertente. Scusa.»')],
   voce_testo='Ci sono frasi che durano dieci secondi e restano addosso per anni. «Sei troppo sensibile» è una di queste. '
              'La prossima volta prova a chiedere: cosa ti ha fatto male? Scrivi EBOOK nei commenti e ti mando la guida.',
   righe=['Dieci secondi.', 'Anni di peso.', '«Sei troppo sensibile»', 'Chiedi invece:', 'cosa ti ha fatto male?']),
 'massimo': dict(nome='MASSIMO LAVORO', prim='#1F3A6B', fondo='#F4F1EA', ink='#1C2230', oro='#D4A017', voce='PJucOeN3PPVPnud4XocS',
   cop='annunci/copertine_persone/massimo_colloquio_perfetto.jpg', ebook='Il colloquio perfetto',
   foto=['A job interview in a bright modern Italian office, a 30-year-old candidate in a navy suit facing a female recruiter across a desk, both attentive',
         'Close-up of a young professional man in a navy suit waiting outside a meeting room, holding a folder, slightly nervous',
         'A woman recruiter in her forties listening carefully and taking notes during an interview, modern office',
         'A confident young man shaking hands with a recruiter after an interview, smiling, modern office, daylight'],
   titolo='«Mi parli di lei»', corsivo='la risposta che ti fa scartare', sotto='E quella che invece ti fa ricordare.',
   punti=[('Non raccontare tutta la vita', 'Niente storia dal liceo in poi: il selezionatore smette di ascoltare dopo un minuto.'),
          ('Usa 3 frasi', 'Chi sei oggi. Un risultato con un numero. Perché vuoi proprio quel posto.'),
          ('Esempio', '«Da 4 anni seguo clienti nel retail. Ho ridotto i reclami del 30%. Cerco un ruolo dove farlo in grande.»')],
   voce_testo='Al colloquio la prima domanda decide quasi tutto. «Mi parli di lei» non vuole la tua storia: vuole tre frasi. '
              'Chi sei oggi, un risultato con un numero, perché vuoi quel posto. Scrivi EBOOK nei commenti e ti mando la guida.',
   righe=['La prima domanda', 'decide quasi tutto.', 'Tre frasi:', 'chi sei, un risultato,', 'perché quel posto.']),
 'valeria': dict(nome='VALERIA FITNESS', prim='#0E9A8A', fondo='#FFF4E6', ink='#1F2A2A', oro='#E8742A', voce='YQ36DZjvxVXPUHeSwvFK',
   cop='annunci/copertine_persone/valeria_cammina_dimagrisci.jpg', ebook='Cammina e dimagrisci',
   foto=['A fit Italian woman about 35 years old with long wavy brown hair in a ponytail, teal leggings and sports top, walking briskly in a city park in the morning, natural smile',
         'The same woman, 35, long wavy brown hair ponytail, teal sportswear, walking up a gentle hill path among trees, determined',
         'Close-up of white running sneakers walking on a park path with autumn leaves, morning light',
         'The same woman, 35, long wavy brown hair ponytail, teal sportswear, stretching after a walk by a lake, relaxed and happy'],
   titolo='Cammini ogni giorno', corsivo='ma non dimagrisci?', sotto='Probabilmente fai uno di questi 3 errori.',
   punti=[('Passo troppo lento', 'Il ritmo giusto: riesci a parlare, ma non a cantare.'),
          ('Sempre lo stesso giro', 'Aggiungi una salita, o 2 minuti più veloci ogni 10.'),
          ('Solo nel weekend', 'Meglio 30 minuti tutti i giorni che 3 ore la domenica.')],
   voce_testo='Camminare fa dimagrire, ma solo se lo fai nel modo giusto. Il trucco è il passo: devi riuscire a parlare, ma non a cantare. '
              'E trenta minuti ogni giorno valgono più di tre ore la domenica. Scrivi EBOOK e ti mando la guida.',
   righe=['Camminare fa dimagrire', 'se lo fai bene.', 'Parla, ma non cantare.', '30 minuti ogni giorno', 'battono 3 ore la domenica.']),
}


def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def http(url, data=None, headers=None, timeout=180, raw=False):
    h = {'Content-Type': 'application/json'} if data is not None else {}
    h.update(headers or {})
    with urllib.request.urlopen(urllib.request.Request(url, data=json.dumps(data).encode() if data is not None else None, headers=h), timeout=timeout) as r:
        b = r.read()
    return b if raw else json.loads(b.decode() or '{}')


def foto(descr, w, h):
    if SPESA[0] + COSTO > TETTO:
        raise RuntimeError('tetto di spesa raggiunto')
    hd = {'Authorization': 'Key ' + E('FAL_KEY', '')}
    inv = http('https://queue.fal.run/bytedance/seedream/v5/lite/text-to-image',
               {'prompt': FOTO + descr, 'num_images': 1, 'image_size': {'width': w, 'height': h}}, hd)
    for _ in range(200):
        time.sleep(2.5)
        if http(inv['status_url'], headers=hd).get('status') == 'COMPLETED':
            break
    r = http(inv['response_url'], headers=hd); SPESA[0] += COSTO
    return Image.open(io.BytesIO(http(r['images'][0]['url'], raw=True))).convert('RGB')


def volti(im):
    """Riquadri dei volti (x, y, w, h); lista vuota se OpenCV non c'e'."""
    try:
        import cv2, numpy as np
    except ImportError:
        return []
    g = cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2GRAY)
    out = []
    for nome in ('haarcascade_frontalface_default.xml',):
        c = cv2.CascadeClassifier(cv2.data.haarcascades + nome)
        out += [tuple(int(v) for v in f) for f in c.detectMultiScale(g, 1.1, 12, minSize=(im.width // 14, im.width // 14))]   # 12: niente falsi volti (foglie, sfondi)
    return out


def copri(im, w, h):
    """Riempie w x h senza mai tagliare i volti (11 dic 2026, Giorgio: 'devono vedersi i volti, non tagliarle')."""
    s = max(w / im.width, h / im.height); im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x, y = (im.width - w) // 2, int((im.height - h) * 0.3)   # senza volti trovati: verso l'alto, dove di solito c'e' la testa
    fs = volti(im)
    if fs:
        top = min(f[1] for f in fs); bot = max(f[1] + f[3] for f in fs)
        lef = min(f[0] for f in fs); rig = max(f[0] + f[2] for f in fs)
        aria = int(0.6 * max(f[3] for f in fs))                       # spazio sopra la testa
        y = min(max(0, top - aria), im.height - h)
        if bot > y + h:                                                 # volti piu' alti del riquadro: centra
            y = max(0, min(im.height - h, (top + bot) // 2 - h // 2))
        x = min(max(0, (lef + rig) // 2 - w // 2), im.width - w)
    return im.crop((x, y, x + w, y + h))


def a_capo(d, testo, font, larg):
    righe, r = [], ''
    for p in testo.split():
        t = (r + ' ' + p).strip()
        if d.textlength(t, font=font) <= larg: r = t
        else: righe.append(r); r = p
    return righe + ([r] if r else [])


def testo_blocco(d, x, y, testo, font, col, larg, inter=1.15):
    for r in a_capo(d, testo, font, larg):
        d.text((x, y), r, font=font, fill=col); y += int(font.size * inter)
    return y


def sfuma_basso(im, da, al, col=(0, 0, 0), alfa=230):
    g = Image.new('L', (1, im.height), 0)
    for yy in range(da, im.height):
        g.putpixel((0, yy), min(alfa, int(alfa * (yy - da) / max(1, al - da))))
    nero = Image.new('RGB', im.size, col)
    return Image.composite(nero, im, g.resize(im.size))


def carosello(k, b, ims, out):
    W, H = 1080, 1350
    # 1 copertina: foto a tutto schermo, testo sul fondo sfumato
    s = sfuma_basso(copri(ims[0], W, H), 620, 1100); d = ImageDraw.Draw(s)
    d.text((70, 60), b['nome'], font=MS(30, b'SemiBold'), fill='white', stroke_width=2, stroke_fill=(0, 0, 0))
    y = testo_blocco(d, 70, 750, b['titolo'], PF_B(84), 'white', 940)
    y = testo_blocco(d, 70, y, b['corsivo'], PF_I(78), 'white', 940)
    testo_blocco(d, 70, y + 20, b['sotto'], MS(36, b'Medium'), (235, 235, 235), 940)
    d.rounded_rectangle((70, 1225, 330, 1290), 32, fill=b['prim']); d.text((100, 1240), 'SCORRI →', font=MS(30), fill='white')
    s.save(f'{out}/carosello_1.jpg', quality=92)
    # 2-4 un consiglio per slide: foto in alto, testo su carta sotto
    for i, (tit, txt) in enumerate(b['punti']):
        s = Image.new('RGB', (W, H), b['fondo']); s.paste(copri(ims[1 + i], W, 760), (0, 0)); d = ImageDraw.Draw(s)
        d.ellipse((70, 710, 170, 810), fill=b['prim']); d.text((120, 760), str(i + 1), font=PF_B(60), fill='white', anchor='mm')
        y = testo_blocco(d, 70, 850, tit, PF_B(62), b['ink'], 940)
        testo_blocco(d, 70, y + 20, txt, MS(38, b'Medium'), b['ink'], 940, 1.3)
        d.text((70, 1275), b['nome'], font=MS(26, b'SemiBold'), fill=b['oro'])
        s.save(f'{out}/carosello_{i + 2}.jpg', quality=92)
    # 5 finale: copertina ebook + CTA unica
    s = Image.new('RGB', (W, H), b['fondo']); d = ImageDraw.Draw(s)
    d.text((W // 2, 90), "L'EBOOK COMPLETO", font=MS(32, b'SemiBold'), fill=b['oro'], anchor='mm')
    cop = Image.open(os.path.join(BASE, b['cop'])).convert('RGB'); cop = cop.resize((560, int(560 * cop.height / cop.width)), Image.LANCZOS)
    cop = cop.crop((0, 0, 560, min(cop.height, 800))); s.paste(cop, ((W - 560) // 2, 140))
    yb = 140 + cop.height + 50
    d.rounded_rectangle((90, yb, 990, yb + 120), 60, fill=b['prim'])
    d.text((W // 2, yb + 60), 'SCRIVI "EBOOK" NEI COMMENTI', font=MS(42), fill='white', anchor='mm')
    d.text((W // 2, yb + 170), 'e ti mando il link in privato', font=MS(34, b'Medium'), fill=b['ink'], anchor='mm')
    s.save(f'{out}/carosello_5.jpg', quality=92)


def voce(b, mp3):
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{b['voce']}?output_format=mp3_44100_128",
                                 data=json.dumps({'text': b['voce_testo'], 'model_id': 'eleven_multilingual_v2',
                                                  'voice_settings': {'stability': 0.75, 'similarity_boost': 0.8, 'style': 0.0, 'use_speaker_boost': True, 'speed': 1.0}}).encode(),
                                 headers={'xi-api-key': E('ELEVENLABS_API_KEY'), 'Content-Type': 'application/json'})
    open(mp3, 'wb').write(urllib.request.urlopen(req, timeout=180).read())
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp3], capture_output=True, text=True).stdout)


def reel(k, b, ims, out):
    W, H, FPS, DUR = 1080, 1920, 30, 15.0
    tmp = f'/tmp/eu_{k}'; os.makedirs(tmp, exist_ok=True)
    mp3 = f'{tmp}/voce.mp3'; dv = voce(b, mp3); log(k, 'voce', round(dv, 1), 's')
    scene = [copri(im, W, H) for im in ims[:3]] + [None]   # 3 foto + finale ebook
    cop = Image.open(os.path.join(BASE, b['cop'])).convert('RGB'); cop = cop.resize((620, int(620 * cop.height / cop.width)), Image.LANCZOS)
    n = int(DUR * FPS); per = [0, 4.0, 8.0, 11.5]           # inizio di ogni scena (s)
    righe_t = [0.3 + i * (min(dv, 11.0) / len(b['righe'])) for i in range(len(b['righe']))]
    for f in range(n):
        t = f / FPS; si = max(i for i, p in enumerate(per) if t >= p)
        if scene[si] is None:
            fr = Image.new('RGB', (W, H), b['fondo']); fr.paste(cop.crop((0, 0, 620, min(cop.height, 860))), ((W - 620) // 2, 380))
            d = ImageDraw.Draw(fr)
            d.rounded_rectangle((90, 1300, 990, 1430), 65, fill=b['prim']); d.text((W // 2, 1365), 'SCRIVI "EBOOK" NEI COMMENTI', font=MS(42), fill='white', anchor='mm')
            d.text((W // 2, 1490), 'e ti mando la guida in privato', font=MS(36, b'Medium'), fill=b['ink'], anchor='mm')
        else:
            z = 1.0 + 0.04 * (t - per[si]) / 4.0                 # avvicinamento lentissimo, mai fermo
            im = scene[si]; zw, zh = int(W / z), int(H / z)
            fr = im.crop(((W - zw) // 2, (H - zh) // 2, (W - zw) // 2 + zw, (H - zh) // 2 + zh)).resize((W, H), Image.BILINEAR)
            fr = sfuma_basso(fr, 900, 1500, alfa=200); d = ImageDraw.Draw(fr)
            vis = [r for r, tt in zip(b['righe'], righe_t) if t >= tt][-2:]   # le ultime 2 righe dette
            y = 1080
            for r in vis:
                f_ = PF_B(70); w_ = d.textlength(r, font=f_)
                d.rounded_rectangle(((W - w_) // 2 - 30, y - 12, (W + w_) // 2 + 30, y + 92), 18, fill='white')
                d.text((W // 2, y + 40), r, font=f_, fill=b['prim'], anchor='mm'); y += 125
        d.text((W // 2, 330), b['nome'], font=MS(34, b'SemiBold'), fill='white' if scene[si] is not None else b['oro'], anchor='mm')
        fr.save(f'{tmp}/f{f:04d}.jpg', quality=88)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{tmp}/f%04d.jpg', '-i', mp3,
                    '-filter_complex', '[1:a]loudnorm=I=-14:TP=-1.5,apad[a]', '-map', '0:v', '-map', '[a]', '-t', str(DUR),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-c:a', 'aac', '-b:a', '160k', f'{out}/reel.mp4'], check=True)


def main():
    for k in (E('BRAND') or 'kao,massimo,valeria').split(','):
        b = B[k]; out = os.path.join(OUT, k); os.makedirs(out, exist_ok=True)
        if E('RIUSA'):
            ims = [Image.open(f'{out}/foto_{i}.jpg').convert('RGB') for i in range(4)]
            carosello(k, b, ims, out); log(k, 'carosello rifatto (foto gia\' fatte)'); continue
        ims = [foto(b['foto'][0], 1440, 1800)] + [foto(x, 1440, 2560) for x in b['foto'][1:]]
        for i, im in enumerate(ims): im.save(f'{out}/foto_{i}.jpg', quality=90)
        carosello(k, b, ims, out); log(k, 'carosello ok')
        reel(k, b, ims[1:], out); log(k, 'reel ok')
        json.dump({'didascalia_carosello': f"{b['titolo']} {b['corsivo']} 👇\n\n📚 Scrivi EBOOK nei commenti e ti mando «{b['ebook']}» in privato.",
                   'voce': b['voce_testo']}, open(f'{out}/testi.json', 'w'), ensure_ascii=False, indent=1)
    log(f'spesa immagini: {SPESA[0]:.2f} $')


if __name__ == '__main__':
    main()
