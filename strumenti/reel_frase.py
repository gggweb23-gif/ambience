#!/usr/bin/env python3
"""REEL FRASE da 15 secondi (9 dic 2026, Giorgio): pochi centesimi a video.
Il personaggio del brand dalla sua libreria di pose (nessuna immagine generata), la voce del brand
(ElevenLabs, unica spesa: ~150-200 caratteri), le parole che compaiono quando la voce le dice,
una posa diversa per ogni frase, la copertina dell'ebook alla fine, e in basso, fissa per tutto
il video, la banda «Scrivi EBOOK nei commenti». Montaggio con ffmpeg su GitHub (costo 0).

PAYLOAD (json): {"brand":"kao", "nome":"reel_chiodo", "copertina":"percorso.jpg", "crop":[x0,y0,x1,y1],
 "scene":[{"testo":"Ogni parola dura è un chiodo.", "posa":"triste"}, ...], "finale":"Scrivi EBOOK nei commenti..."}
Nel testo, la parte tra *asterischi* esce in corsivo nel colore del brand."""
import base64, json, os, re, subprocess, sys, urllib.request
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = json.loads(os.environ.get('PAYLOAD') or open(sys.argv[1]).read())
BR = P.get('brand', 'kao')
W, H, FPS = 1080, 1920, 30
COL = {'kao': ('#C0177F', '#F7F4EF', '#24201D', '#B8892F', 'KAO PSICOLOGIA', 'glnsgBC77wt5zOYU0szz'),
       'valeria': ('#0E9A8A', '#FFF4E6', '#1F2A2A', '#E8742A', 'VALERIA FITNESS', 'YQ36DZjvxVXPUHeSwvFK'),
       'massimo': ('#1F3A6B', '#F4F1EA', '#1C2230', '#D4A017', 'MASSIMO LAVORO', 'PJucOeN3PPVPnud4XocS')}[BR]  # stesse voci dei reel sponsorizzati
PRIM, FONDO, INK, ORO, NOME_BR, VOCE = COL
F = lambda n: os.path.join(BASE, 'fonts_libreria', n)
PF_B = lambda s: ImageFont.truetype(F('playfair-display-latin-700-normal.ttf'), s)
PF_I = lambda s: ImageFont.truetype(F('playfair-display-latin-400-italic.ttf'), s)


def MS(s, peso=b'Bold'):
    f = ImageFont.truetype(F('Montserrat-var.ttf'), s); f.set_variation_by_name(peso); return f


OUT = os.path.join(BASE, 'social', 'reel', BR); os.makedirs(OUT, exist_ok=True)
TMP = '/tmp/reel_' + P['nome']; os.makedirs(TMP, exist_ok=True)


def tts(testo, i, prima='', dopo=''):
    """Voce con i tempi di ogni carattere, per far comparire le parole insieme alla voce."""
    pulito = testo.replace('*', '')
    if not os.environ.get('ELEVENLABS_API_KEY'):          # prova senza voce (solo per controllare le immagini)
        mp3 = f'{TMP}/v{i}.mp3'; n = len(pulito.split()); dur = 0.38 * n + 0.3
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo', '-t', f'{dur:.2f}', mp3], check=True)
        return mp3, dur, [0.1 + 0.38 * k for k in range(n)], 0
    req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOCE}/with-timestamps?output_format=mp3_44100_128',
                                 data=json.dumps({'text': pulito, 'model_id': 'eleven_multilingual_v2', 'previous_text': prima, 'next_text': dopo}).encode(),
                                 headers={'xi-api-key': os.environ['ELEVENLABS_API_KEY'], 'Content-Type': 'application/json'})
    r = json.loads(urllib.request.urlopen(req, timeout=120).read())
    mp3 = f'{TMP}/v{i}.mp3'; open(mp3, 'wb').write(base64.b64decode(r['audio_base64']))
    al = r['alignment']; inizi = al['character_start_times_seconds']
    # inizio di ogni parola
    parole, t, k = [], [], 0
    for m in re.finditer(r'\S+', pulito):
        parole.append(m.group()); t.append(inizi[m.start()] if m.start() < len(inizi) else inizi[-1])
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp3], capture_output=True, text=True).stdout)
    print(f'voce {i}: {dur:.1f}s, {len(pulito)} caratteri', flush=True)
    return mp3, dur, t, len(pulito)


def parole_stile(testo):
    out, corsivo = [], False
    for pezzo in re.split(r'(\*)', testo):
        if pezzo == '*':
            corsivo = not corsivo; continue
        out += [(w, corsivo) for w in pezzo.split()]
    return out


def a_capo(ps, larg, size):
    righe, riga, lx = [], [], 0
    for w, c in ps:
        f = PF_I(size) if c else PF_B(size)
        lw = f.getlength(w + ' ')
        if riga and lx + lw > larg:
            righe.append(riga); riga, lx = [], 0
        riga.append((w, c, lw)); lx += lw
    if riga:
        righe.append(riga)
    return righe


def base_tela():
    im = Image.new('RGB', (W, H), FONDO); d = ImageDraw.Draw(im)
    d.rectangle([40, 40, W - 40, H - 260], outline=ORO, width=2)
    f = MS(30, b'SemiBold'); t = '  '.join(NOME_BR)
    d.text(((W - f.getlength(t)) / 2, 100), t, font=f, fill=ORO)
    d.rectangle([0, H - 220, W, H], fill=PRIM)                       # banda fissa
    f1 = MS(58, b'ExtraBold'); a, b, c = 'Scrivi ', 'EBOOK', ' nei commenti'
    lw = f1.getlength(a) + f1.getlength(b) + 40 + f1.getlength(c); x = (W - lw) / 2; y = H - 182
    d.text((x, y), a, font=f1, fill='white'); x += f1.getlength(a)
    d.rounded_rectangle([x, y - 4, x + f1.getlength(b) + 40, y + 74], 14, fill='white')
    d.text((x + 20, y), b, font=f1, fill=PRIM); x += f1.getlength(b) + 40
    d.text((x, y), c, font=f1, fill='white')
    f2 = MS(30, b'Medium'); s = "e ti mando l'ebook in privato"
    d.text(((W - f2.getlength(s)) / 2, H - 92), s, font=f2, fill='white')
    return im


BASE_IM = base_tela()


def posa(nome, h=900):
    im = Image.open(os.path.join(BASE, 'personaggi', BR, 'pose_belle', nome + '.png')).convert('RGBA')
    im = im.crop(im.getbbox()); return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)


def scena_frames(i, testo, posa_nome, tempi, dur, vis_ora):
    ps = parole_stile(testo); size = 92
    righe = a_capo(ps, W - 180, size)
    while len(righe) > 4:
        size -= 6; righe = a_capo(ps, W - 180, size)
    pg = posa(posa_nome)
    n = int(round(dur * FPS))
    for fr in range(n):
        t = fr / FPS
        im = BASE_IM.copy(); d = ImageDraw.Draw(im)
        # personaggio: entra salendo dolcemente nei primi 0,4 s
        k = min(1, t / 0.4); dy = int((1 - (1 - (1 - k) ** 3)) * 60)
        a = pg.copy(); a.putalpha(a.getchannel('A').point(lambda v: int(v * min(1, t / 0.25))))
        im.paste(a, ((W - pg.width) // 2, H - 240 - pg.height + dy), a)
        y = 230; widx = 0
        for riga in righe:
            lw = sum(x[2] for x in riga); x = (W - lw) / 2
            for w, c, wl in riga:
                if widx < len(tempi) and tempi[widx] <= t + 0.05 + vis_ora:
                    alfa = min(1, (t + vis_ora - tempi[widx] + 0.05) / 0.15)
                    col = PRIM if c else INK
                    f = PF_I(size) if c else PF_B(size)
                    rgb = tuple(int(int(col[j:j + 2], 16) * alfa + int(FONDO[j:j + 2], 16) * (1 - alfa)) for j in (1, 3, 5))
                    d.text((x, y), w, font=f, fill=rgb)
                x += wl; widx += 1
            y += int(size * 1.22)
        im.save(f'{TMP}/f_{i}_{fr:04d}.jpg', quality=92)
    return n


def finale(i, dur):
    cov = Image.open(P['copertina']).convert('RGB')
    if P.get('crop'):
        cov = cov.crop(tuple(P['crop']))
    h = 1180; cov = cov.resize((int(cov.width * h / cov.height), h), Image.LANCZOS)
    f = MS(38, b'Bold'); t = "L'EBOOK COMPLETO"
    for fr in range(int(round(dur * FPS))):
        tt = fr / FPS; im = BASE_IM.copy(); d = ImageDraw.Draw(im)
        d.text(((W - f.getlength(t)) / 2, 190), t, font=f, fill=PRIM)
        s = 0.96 + 0.04 * min(1, tt / 0.5)
        c = cov.resize((int(cov.width * s), int(cov.height * s)))
        im.paste(c, ((W - c.width) // 2, 280 + (h - c.height) // 2))
        im.save(f'{TMP}/f_{i}_{fr:04d}.jpg', quality=92)


def main():
    scene = P['scene']; caratteri = 0; audio = []; liste = []
    testi = [s['testo'].replace('*', '') for s in scene] + [P['finale']]
    for i, s in enumerate(scene):
        mp3, dur, tempi, nc = tts(s['testo'], i, ' '.join(testi[:i])[-300:], ' '.join(testi[i + 1:])[:300]); caratteri += nc
        dur += 0.25
        scena_frames(i, s['testo'], s['posa'], tempi, dur, 0)
        audio.append((mp3, dur)); liste.append(i)
    i = len(scene)
    mp3, dur, _, nc = tts(P['finale'], i, ' '.join(testi[:i])[-300:]); caratteri += nc; dur += 0.6
    finale(i, dur); audio.append((mp3, dur)); liste.append(i)
    # video: tutte le immagini in ordine
    with open(f'{TMP}/elenco.txt', 'w') as fo:
        for i in liste:
            for f in sorted(x for x in os.listdir(TMP) if x.startswith(f'f_{i}_')):
                fo.write(f"file '{TMP}/{f}'\nduration {1 / FPS}\n")
    # voce: ogni pezzo allungato alla durata della sua scena
    parti = []
    for k, (mp3, dur) in enumerate(audio):
        o = f'{TMP}/a{k}.wav'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', mp3, '-af', f'apad', '-t', f'{dur:.3f}', '-ar', '44100', '-ac', '2', o], check=True); parti.append(o)
    open(f'{TMP}/audio.txt', 'w').write(''.join(f"file '{p}'\n" for p in parti))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/audio.txt', f'{TMP}/voce.wav'], check=True)
    musica = os.path.join(BASE, 'libreria_musica', P.get('musica', 'malinconia_001.mp3'))
    out = os.path.join(OUT, P['nome'] + '.mp4')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/elenco.txt', '-i', f'{TMP}/voce.wav',
                    '-stream_loop', '-1', '-i', musica,
                    '-filter_complex', '[1:a]loudnorm=I=-14:TP=-1.5[v];[2:a]volume=0.09[m];[v][m]amix=inputs=2:duration=first:dropout_transition=0[a]',
                    '-map', '0:v', '-map', '[a]', '-r', str(FPS), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20',
                    '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], check=True)
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout)
    print(f'FATTO {out}: {d:.1f} s, voce {caratteri} caratteri ElevenLabs', flush=True)


if __name__ == '__main__':
    main()
