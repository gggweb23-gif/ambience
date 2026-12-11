#!/usr/bin/env python3
"""REEL «PERSONE VERE» da 15 s (11 dic 2026, Giorgio: "persone, fisiche, emozioni, realtà", reel con video veri Pexels).
3 clip video Pexels verticali (gratis) + voce del brand (ElevenLabs) + righe di testo + finale con la copertina nuova
e «Scrivi EBOOK nei commenti». Il video va nella release «social» e si mette in testa alla coda del brand:
lo pubblica social_reel_frase.py alle 21:00. I reel a cartone ancora in coda vengono marcati «cartone» e saltati.
Uso: BRAND=kao [TEMA=0] python3 strumenti/reel_persone.py"""
import json, os, random, subprocess, sys, time, urllib.parse, urllib.request
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from esempi_umani import B, MS, PF_B, sfuma_basso, copri, voce   # stessi colori, voci e testi del nuovo stile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = os.environ.get
W, H, FPS, DUR = 1080, 1920, 30, 15.0
PER = [0.0, 4.0, 8.0, 11.5]           # inizio di ogni scena: 3 clip + finale
COP = {'kao': 'social_parole_feriscono', 'massimo': 'massimo_colloquio_perfetto', 'valeria': 'valeria_cammina_dimagrisci'}
# Ricerche Pexels: persone vere, volto visibile, emozione in linea con il messaggio
CERCA = {
 'kao': ['sad woman looking at phone at night', 'couple not talking sad', 'woman crying alone', 'man sad thinking window',
         'couple hugging reconciliation', 'woman thoughtful sofa'],
 'massimo': ['job interview candidate', 'nervous man waiting office', 'woman recruiter smiling', 'man smiling job interview',
             'young man confident office', 'woman job interview smiling'],
 'valeria': ['woman smiling after workout', 'woman stretching park', 'woman jogging smiling face', 'fit woman portrait outdoor',
             'woman tired after workout', 'woman drinking water after run'],
}
USATI = os.path.join(BASE, 'social', 'reel', 'pexels_usati.json')


def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def pexels(q, usati):
    url = 'https://api.pexels.com/videos/search?' + urllib.parse.urlencode({'query': q, 'per_page': 15, 'orientation': 'portrait', 'size': 'medium'})
    r = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={'Authorization': E('PEXELS_API_KEY'), 'User-Agent': 'Mozilla/5.0'}), timeout=60).read())
    for v in r.get('videos', []):
        if v['id'] in usati or v.get('duration', 0) < 5:
            continue
        fs = [f for f in v['video_files'] if f.get('height') and f['height'] >= f.get('width', 0) and f['height'] >= 1280]
        if not fs:
            continue
        f = min(fs, key=lambda f: abs(f['height'] - 1920))
        return v['id'], f['link'], v.get('url', '')
    return None


def fotogrammi(link, dur, tmp, k):
    """Scarica la clip e la porta a 1080x1920 (riempie senza bordi), prende 'dur' secondi dal 1° secondo."""
    src = f'{tmp}/src_{k}.mp4'
    open(src, 'wb').write(urllib.request.urlopen(urllib.request.Request(link, headers={'User-Agent': 'Mozilla/5.0'}), timeout=120).read())
    d = f'{tmp}/c{k}'; subprocess.run(['rm', '-rf', d]); os.makedirs(d, exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '1', '-i', src, '-t', f'{dur:.3f}', '-an',
                    '-vf', f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}', f'{d}/%04d.jpg'], check=True)
    return sorted(os.path.join(d, x) for x in os.listdir(d))


def main():
    k = E('BRAND', 'kao'); b = dict(B[k])
    if E('GIORNO'):   # testi del giorno (social/contenuti/<GIORNO>.json): voce, righe e ricerche Pexels
        r = json.load(open(os.path.join(BASE, 'social', 'contenuti', E('GIORNO') + '.json')))[k]['reel']
        b.update(voce_testo=r['voce_testo'], righe=r['righe']); CERCA[k] = r.get('cerca', CERCA[k])
    tmp = f'/tmp/rp_{k}'; os.makedirs(tmp, exist_ok=True)
    usati = json.load(open(USATI)) if os.path.exists(USATI) else []
    mp3 = f'{tmp}/voce.mp3'; dv = voce(b, mp3); log(k, 'voce', round(dv, 1), 's')
    if dv > DUR - 0.05:
        raise SystemExit(f'voce troppo lunga ({dv:.1f} s)')
    qs = CERCA[k][:]; random.shuffle(qs)
    clip, presi = [], []
    for q in qs * 4:   # ogni ricerca puo' dare piu' clip: si scartano quelle senza volto
        if len(clip) == 3:
            break
        try:
            r = pexels(q, usati + presi)
        except Exception as e:
            log('Pexels', q, e); continue
        if not r:
            continue
        i = len(clip); dur = PER[i + 1] - PER[i]
        try:
            fr = fotogrammi(r[1], dur + 0.2, tmp, i)
        except Exception as e:
            log('clip', r[0], e); continue
        if len(fr) < int(dur * FPS):
            continue
        # 11 dic 2026 (Giorgio): il volto deve vedersi bene e non essere tagliato -> serve un volto intero, non troppo in alto
        from esempi_umani import volti
        vs = [volti(Image.open(fr[j])) for j in (0, len(fr) // 2, len(fr) - 1)]
        if not all(vs) or min(f[1] for v in vs for f in v) < 120:
            log('clip scartata (volto assente o tagliato):', r[2]); presi.append(r[0]); continue
        nuovo = f'{tmp}/ok{i}'; os.rename(os.path.dirname(fr[0]), nuovo); fr = [os.path.join(nuovo, os.path.basename(x)) for x in fr]
        clip.append(fr); presi.append(r[0]); log(k, 'clip', i + 1, q, r[2])
    if len(clip) < 3:
        raise SystemExit('Pexels: trovate solo %d clip' % len(clip))
    cop = Image.open(os.path.join(BASE, 'annunci', 'copertine_persone', COP[k] + '.jpg')).convert('RGB')
    cop = cop.resize((640, int(640 * cop.height / cop.width)), Image.LANCZOS)
    righe_t = [0.3 + i * (min(dv, 11.0) / len(b['righe'])) for i in range(len(b['righe']))]
    out_d = f'{tmp}/out'; os.makedirs(out_d, exist_ok=True)
    for f in range(int(DUR * FPS)):
        t = f / FPS; si = max(i for i, p in enumerate(PER) if t >= p)
        if si == 3:
            fr = Image.new('RGB', (W, H), b['fondo']); fr.paste(cop.crop((0, 0, 640, min(cop.height, 900))), ((W - 640) // 2, 330))
            d = ImageDraw.Draw(fr)
            d.rounded_rectangle((90, 1300, 990, 1430), 65, fill=b['prim']); d.text((W // 2, 1365), 'SCRIVI "EBOOK" NEI COMMENTI', font=MS(42), fill='white', anchor='mm')
            d.text((W // 2, 1490), 'e ti mando la guida in privato', font=MS(36, b'Medium'), fill=b['ink'], anchor='mm')
            d.text((W // 2, 250), b['nome'], font=MS(34, b'SemiBold'), fill=b['oro'], anchor='mm')
        else:
            lst = clip[si]; fr = Image.open(lst[min(int((t - PER[si]) * FPS), len(lst) - 1)]).convert('RGB')
            fr = sfuma_basso(fr, 1150, 1650, alfa=200); d = ImageDraw.Draw(fr)
            y = 1420   # testo in basso: non copre mai il volto
            for r in [r for r, tt in zip(b['righe'], righe_t) if t >= tt][-2:]:
                sz = 66
                while d.textlength(r, font=PF_B(sz)) > W - 160 and sz > 40: sz -= 2   # la riga deve stare dentro
                f_ = PF_B(sz); w_ = d.textlength(r, font=f_)
                d.rounded_rectangle(((W - w_) // 2 - 30, y - 12, (W + w_) // 2 + 30, y + 88), 18, fill='white')
                d.text((W // 2, y + 38), r, font=f_, fill=b['prim'], anchor='mm'); y += 120
            d.text((W // 2, 250), b['nome'], font=MS(34, b'SemiBold'), fill='white', stroke_width=2, stroke_fill=(0, 0, 0), anchor='mm')
        fr.save(f'{out_d}/f{f:04d}.jpg', quality=88)
    nome = f"{k}_reel_persone_{time.strftime('%Y%m%d_%H%M')}.mp4"
    os.makedirs(os.path.join(BASE, 'social', 'reel', 'persone'), exist_ok=True)
    out = os.path.join(BASE, 'social', 'reel', 'persone', nome)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{out_d}/f%04d.jpg', '-i', mp3,
                    '-filter_complex', '[1:a]loudnorm=I=-14:TP=-1.5,apad[a]', '-map', '0:v', '-map', '[a]', '-t', str(DUR),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '21', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out], check=True)
    subprocess.run(['gh', 'release', 'upload', 'social', out, '--clobber'], check=True)
    # coda: il reel nuovo va prima di tutti quelli non ancora pubblicati; i cartoni rimasti si saltano
    fc = os.path.join(BASE, 'social', 'reel', f'coda_{k}.json')
    coda = json.load(open(fc)) if os.path.exists(fc) else []
    for x in coda:
        if not (x.get('ig') and x.get('fb')) and not x.get('persone'):
            x['cartone'] = True
    pos = next((i for i, x in enumerate(coda) if not (x.get('ig') and x.get('fb'))), len(coda))
    pos = next((i for i, x in enumerate(coda) if i >= pos and not x.get('persone')), len(coda))
    coda.insert(pos, {'file': nome, 'persone': True, 'tema': b['ebook']})
    json.dump(coda, open(fc, 'w'), ensure_ascii=False, indent=1)
    json.dump(usati + presi, open(USATI, 'w'))
    log('FATTO', nome)


if __name__ == '__main__':
    main()
