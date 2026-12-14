#!/usr/bin/env python3
"""VIDEO LANDING DA 30 s (14 dic 2026, Giorgio: «un video di 30 secondi dentro la landing che dia autorevolezza al brand
e sicurezza a chi compra: il pain, cosa c'e' nell'ebook, il primo passo, e sul finale sempre la CTA»).
Base: reel_persone.py (clip Pexels con persone vere, controllo dei volti) + voce del brand ElevenLabs.
Formato 4:5 (1080x1350): sta nella copertina Gumroad accanto alla copertina dell'ebook (stessa altezza), sul sito e,
se serve, anche nelle sponsorizzate Meta (formato consigliato per il feed).
Ogni scena ha la sua voce: la scena dura quanto la sua frase, cosi' scritte, immagini e voce vanno sempre insieme.
Finale: copertina dell'ebook + «Compra adesso» (mai «Scrivi EBOOK» nella landing). Testi in strategia/video_landing.json.
Costo: voce ElevenLabs (abbonamento gia' pagato, ~400 caratteri a video), Pexels gratis, controllo clip Claude Haiku ~0,01 $ a video (max 24 controlli).
Uscita: release «landing» del repository, file .mp4 (sito) e .mov (Gumroad accetta MOV come copertina).
Uso: EBOOK=valeria_cammina_dimagrisci python3 strumenti/video_landing.py"""
import base64, io, json, os, random, subprocess, sys, time, urllib.parse, urllib.request
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from esempi_umani import B, MS, PF_B, sfuma_basso, volti

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = os.environ.get
W, H, FPS = 1080, 1350, 30
PAUSA = 0.35            # respiro dopo ogni frase
FINALE_MIN = 4.0        # il finale con la copertina resta almeno 4 s
TESTO_Y = 930           # le scritte stanno sotto questa riga: mai sopra i volti
USATI = os.path.join(BASE, 'social', 'reel', 'pexels_usati.json')


def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def durata(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f],
                                capture_output=True, text=True).stdout)


def voce(id_voce, testo, mp3):
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{id_voce}?output_format=mp3_44100_128",
                                 data=json.dumps({'text': testo, 'model_id': 'eleven_multilingual_v2',
                                                  'voice_settings': {'stability': 0.75, 'similarity_boost': 0.8, 'style': 0.0,
                                                                     'use_speaker_boost': True, 'speed': 1.0}}).encode(),
                                 headers={'xi-api-key': E('ELEVENLABS_API_KEY'), 'Content-Type': 'application/json'})
    open(mp3, 'wb').write(urllib.request.urlopen(req, timeout=180).read())
    return durata(mp3)


def pexels(q, esclusi):
    url = 'https://api.pexels.com/videos/search?' + urllib.parse.urlencode({'query': q, 'per_page': 15, 'orientation': 'portrait', 'size': 'medium'})
    r = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={'Authorization': E('PEXELS_API_KEY'), 'User-Agent': 'Mozilla/5.0'}), timeout=60).read())
    out = []
    for v in r.get('videos', []):
        if v['id'] in esclusi or v.get('duration', 0) < 6:
            continue
        fs = [f for f in v['video_files'] if f.get('height') and f.get('width') and f['height'] >= 1350 and f['width'] >= 760]
        if fs:
            f = min(fs, key=lambda f: abs(f['height'] - 1920))
            out.append((v['id'], f['link'], v.get('url', '')))
    return out


def fotogrammi(link, dur, cartella):
    src = cartella + '.mp4'
    open(src, 'wb').write(urllib.request.urlopen(urllib.request.Request(link, headers={'User-Agent': 'Mozilla/5.0'}), timeout=120).read())
    subprocess.run(['rm', '-rf', cartella]); os.makedirs(cartella)
    # riempie 1080x1350 senza bordi; il taglio tiene la parte alta (dove sono le teste)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '0.8', '-i', src, '-t', f'{dur:.3f}', '-an', '-vf',
                    f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:(iw-{W})/2:(ih-{H})*0.25,fps={FPS}',
                    f'{cartella}/%04d.jpg'], check=True)
    return sorted(os.path.join(cartella, x) for x in os.listdir(cartella))


def facce(im):
    """Volti anche piccoli (persone che camminano a figura intera): soglia piu' bassa di esempi_umani.volti."""
    import cv2, numpy as np
    g = cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2GRAY)
    c = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    return [tuple(int(v) for v in f) for f in c.detectMultiScale(g, 1.1, 8, minSize=(W // 22, W // 22))]


def volto_ok(fr):
    """Volto visibile in almeno 2 fotogrammi su 3, mai tagliato in alto e sempre sopra la zona delle scritte
    (11 dic: volti mai coperti o tagliati). Un volto nella zona delle scritte scarta la clip."""
    buoni = 0
    for j in (0, len(fr) // 2, len(fr) - 1):
        vs = facce(Image.open(fr[j]))
        if any(v[1] + v[3] > TESTO_Y - 20 for v in vs):
            return False
        if vs and min(v[1] for v in vs) >= 60:
            buoni += 1
    return buoni >= 2


CONTROLLI = [0]   # 14 dic 2026 (Giorgio, ok alla spesa ~0,01 $ a video): Claude Haiku guarda 3 fotogrammi di ogni clip
MAX_CONTROLLI = 24


def in_tema(fr, voce, cerca):
    """La clip mostra davvero quello che dice la voce? (es. una donna che cammina, non al telefono). Senza chiave: si accetta."""
    k = (E('ANTHROPIC_API_KEY') or '').strip()
    if not k or CONTROLLI[0] >= MAX_CONTROLLI:
        return True
    CONTROLLI[0] += 1
    imgs = []
    for j in (0, len(fr) // 2, len(fr) - 1):
        im = Image.open(fr[j]).convert('RGB'); im.thumbnail((384, 480)); b = io.BytesIO(); im.save(b, 'JPEG', quality=70)
        imgs.append({'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/jpeg', 'data': base64.b64encode(b.getvalue()).decode()}})
    testo = (f"Video di 30 s che vende un ebook. In questa scena la voce dice: «{voce}». Scena cercata: {cerca}.\n"
             "Questi 3 fotogrammi mostrano una persona reale che fa in modo chiaro l'azione della scena (es. camminare all'aperto), "
             "con un'emozione coerente con la frase? Scarta: persone al telefono o che fanno altro, pose da servizio fotografico, coppie se la scena parla di una persona, "
             'mani o corpi deformi. Rispondi solo JSON: {"ok": true/false, "motivo": "max 10 parole"}')
    try:
        r = json.loads(urllib.request.urlopen(urllib.request.Request('https://api.anthropic.com/v1/messages', data=json.dumps({
            'model': 'claude-haiku-4-5-20251001', 'max_tokens': 120, 'messages': [{'role': 'user', 'content': imgs + [{'type': 'text', 'text': testo}]}]}).encode(),
            headers={'x-api-key': k, 'anthropic-version': '2023-06-01', 'content-type': 'application/json'}), timeout=60).read())
        if r.get('error'):
            raise RuntimeError(r['error'].get('message'))
        t = ''.join(c.get('text', '') for c in r.get('content', []) if c.get('type') == 'text'); g = json.loads(t[t.find('{'):t.rfind('}') + 1])
        log('  controllo Haiku:', 'OK' if g.get('ok') else 'SCARTATA', '-', g.get('motivo'))
        return bool(g.get('ok'))
    except Exception as e:
        log('  controllo Haiku non riuscito, clip scartata:', str(e)[:120]); return False


def riga(d, y, testo, b):
    sz = 60
    while d.textlength(testo, font=PF_B(sz)) > W - 180 and sz > 40:
        sz -= 2   # la riga deve stare dentro il suo spazio
    f = PF_B(sz); w = d.textlength(testo, font=f)
    d.rounded_rectangle(((W - w) // 2 - 30, y, (W + w) // 2 + 30, y + sz + 34), 18, fill='white')
    d.text((W // 2, y + (sz + 34) // 2), testo, font=f, fill=b['prim'], anchor='mm')
    return y + sz + 34 + 18


def main():
    nome = E('EBOOK', 'valeria_cammina_dimagrisci')
    cfg = json.load(open(os.path.join(BASE, 'strategia', 'video_landing.json')))[nome]
    k = cfg['brand']; b = B[k]
    tmp = f'/tmp/vl_{nome}'; os.makedirs(tmp, exist_ok=True)
    usati = json.load(open(USATI)) if os.path.exists(USATI) else []
    # 1) voce scena per scena: la durata della scena segue la frase
    scene, t0 = [], 0.0
    for i, s in enumerate(cfg['scene']):
        mp3 = f'{tmp}/v{i}.mp3'; dv = voce(b['voce'], s['voce'], mp3)
        dur = max(dv + PAUSA, FINALE_MIN) if s.get('finale') else dv + PAUSA
        scene.append({**s, 'mp3': mp3, 'inizio': t0, 'dur': dur, 'dv': dv}); t0 += dur
        log(f'scena {i + 1}: voce {dv:.1f} s')
    tot = t0; log(f'durata totale {tot:.1f} s')
    if not 24 <= tot <= 34:
        raise SystemExit(f'durata {tot:.1f} s fuori dai 24-34 s: accorciare o allungare i testi')
    # 2) una clip Pexels con persone vere per ogni scena (mai la stessa clip due volte)
    presi = []
    for i, s in enumerate(scene):
        if s.get('finale'):
            continue
        qs = s['cerca'][:]; random.shuffle(qs)
        for q in qs:
            for vid, link, pag in pexels(q, usati + presi)[:8]:
                try:
                    fr = fotogrammi(link, s['dur'] + 0.1, f'{tmp}/c{i}')
                except Exception as e:
                    log('clip non scaricata', pag, e); presi.append(vid); continue
                presi.append(vid)
                if len(fr) >= int(s['dur'] * FPS) and volto_ok(fr) and in_tema(fr, s['voce'], q):
                    s['clip'] = fr; s['fonte'] = pag; log(f'scena {i + 1}: {q} -> {pag}'); break
                log('scartata (volto assente, tagliato o sotto le scritte):', pag)
            if 'clip' in s:
                break
        if 'clip' not in s:
            raise SystemExit(f'scena {i + 1}: nessuna clip Pexels con un volto ben visibile')
    # 3) fotogrammi
    cop = Image.open(os.path.join(BASE, cfg['copertina'])).convert('RGB')
    hc = 760; cop = cop.resize((int(hc * cop.width / cop.height), hc), Image.LANCZOS)
    out_d = f'{tmp}/out'; subprocess.run(['rm', '-rf', out_d]); os.makedirs(out_d)
    for f in range(int(tot * FPS)):
        t = f / FPS; s = max((x for x in scene if t >= x['inizio']), key=lambda x: x['inizio'])
        dt = t - s['inizio']
        if s.get('finale'):
            fr = Image.new('RGB', (W, H), b['fondo']); d = ImageDraw.Draw(fr)
            d.text((W // 2, 80), b['nome'], font=MS(38, b'SemiBold'), fill=b['oro'], anchor='mm')
            fr.paste(cop, ((W - cop.width) // 2, 130))
            y = 130 + hc + 50
            d.rounded_rectangle((190, y, 890, y + 130), 65, fill=b['prim'])
            d.text((W // 2, y + 65), 'COMPRA ADESSO', font=MS(54), fill='white', anchor='mm')
            d.text((W // 2, y + 190), f"Ebook {cfg['prezzo']} · IVA inclusa", font=MS(36, b'Medium'), fill=b['ink'], anchor='mm')
        else:
            lst = s['clip']; fr = Image.open(lst[min(int(dt * FPS), len(lst) - 1)]).convert('RGB')
            fr = sfuma_basso(fr, TESTO_Y - 220, TESTO_Y + 80, alfa=205); d = ImageDraw.Draw(fr)
            d.text((W // 2, 70), b['nome'], font=MS(36, b'SemiBold'), fill='white', stroke_width=2, stroke_fill=(0, 0, 0), anchor='mm')
            n = len(s['righe']); passo = max(0.6, s['dv'] / n)
            y = TESTO_Y + (3 - n) * 50
            for j, r in enumerate(s['righe']):
                if dt >= 0.15 + j * passo:
                    y = riga(d, y, r, b)
        fr.save(f'{out_d}/f{f:05d}.jpg', quality=90)
    # 4) audio: le frasi al loro inizio scena
    ins = []; filt = []
    for i, s in enumerate(scene):
        ins += ['-i', s['mp3']]; filt.append(f"[{i + 1}:a]adelay={int(s['inizio'] * 1000)}|{int(s['inizio'] * 1000)}[a{i}]")
    filt.append(''.join(f'[a{i}]' for i in range(len(scene))) + f'amix=inputs={len(scene)}:normalize=0,loudnorm=I=-14:TP=-1.5,apad[a]')
    os.makedirs(f'{BASE}/social/landing', exist_ok=True)
    mp4 = f'{BASE}/social/landing/{nome}.mp4'; mov = f'{BASE}/social/landing/{nome}.mov'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{out_d}/f%05d.jpg', *ins,
                    '-filter_complex', ';'.join(filt), '-map', '0:v', '-map', '[a]', '-t', f'{tot:.2f}',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-crf', '20', '-c:a', 'aac', '-b:a', '160k',
                    '-movflags', '+faststart', mp4], check=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', mp4, '-c', 'copy', mov], check=True)
    # provino: un fotogramma per scena, per il controllo prima dell'ok
    prov = Image.new('RGB', (W // 3 * len(scene), H // 3), 'white')
    for i, s in enumerate(scene):
        im = Image.open(f"{out_d}/f{min(int((s['inizio'] + s['dur'] - 0.4) * FPS), int(tot * FPS) - 1):05d}.jpg")
        prov.paste(im.resize((W // 3, H // 3)), (i * W // 3, 0))
    prov.save(f'{BASE}/social/landing/{nome}_provino.jpg', quality=85)
    subprocess.run(['gh', 'release', 'view', 'landing'], capture_output=True).returncode == 0 or \
        subprocess.run(['gh', 'release', 'create', 'landing', '--title', 'Video landing ebook', '--notes', 'Video da 30 s per le landing degli ebook'], check=True)
    subprocess.run(['gh', 'release', 'upload', 'landing', mp4, mov, '--clobber'], check=True)
    json.dump(usati + presi, open(USATI, 'w'))
    json.dump({'ebook': nome, 'durata_s': round(tot, 1), 'scene': [{k2: s.get(k2) for k2 in ('voce', 'dur', 'fonte')} for s in scene]},
              open(f'{BASE}/social/landing/{nome}.json', 'w'), ensure_ascii=False, indent=1)
    log('FATTO', mp4, f'{tot:.1f} s')


if __name__ == '__main__':
    main()
