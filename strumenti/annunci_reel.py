#!/usr/bin/env python3
"""REEL PER LE SPONSORIZZATE (5 dic 2026, Giorgio): formato «personaggio fermo + scritte che compaiono + voce» (stile finthe.penguin, gia' approvato),
massimo 15 s (Meta), con il personaggio del brand, la sua voce e la copertina dell'ebook alla fine con «Link qui sotto» (nelle inserzioni il pulsante porta a Gumroad).
Regole: pain (punto A) -> soluzione (ebook) -> risultato con il tempo dei primi risultati (punto B); tema = quello del contenuto virale da cui nasce l'ebook.
Costo: solo la voce ElevenLabs (abbonamento). Spec in strategia/annunci_reel.json, uscita nella release 'social' (annuncio_reel_<nome>.mp4).
Env: ELEVENLABS_API_KEY, PROGETTI (es. massimo,kao,valeria)."""
import base64, glob, html, json, os, random, subprocess, urllib.request

E = os.environ.get
R = os.getcwd(); OUT = '/tmp/annunci'; os.makedirs(OUT, exist_ok=True)
F_AN = f'{R}/ctr_test/Anton.ttf'; FN = f'{R}/node_modules/@fontsource'
SPEC = json.load(open(f'{R}/strategia/annunci_reel.json'))
FF = ''.join(f"@font-face{{font-family:{a};font-weight:{w};font-style:{st};src:url(file://{FN}/{d}/files/{d}-latin-{w}-{st}.woff2)}}"
             for a, d, w, st in (('PF', 'playfair-display', 700, 'normal'), ('MS', 'montserrat', 600, 'normal'))) + f"@font-face{{font-family:AN;src:url(file://{F_AN})}}"


def voce(testo, vid, nome):
    req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128', method='POST',
                                 data=json.dumps({'text': testo, 'model_id': 'eleven_multilingual_v2'}).encode(),
                                 headers={'xi-api-key': E('ELEVENLABS_API_KEY', ''), 'Content-Type': 'application/json'})
    j = json.loads(urllib.request.urlopen(req, timeout=300).read())
    open(f'{OUT}/{nome}_g.mp3', 'wb').write(base64.b64decode(j['audio_base64']))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{OUT}/{nome}_g.mp3', '-af', 'loudnorm=I=-14:TP=-1.0:LRA=11', '-ar', '44100', f'{OUT}/{nome}.mp3'], check=True)
    a = j['alignment']
    return f'{OUT}/{nome}.mp3', ''.join(a['characters']), a['character_start_times_seconds'], a['character_end_times_seconds'][-1]


def quando(car, ts, pezzo):
    i = car.lower().find(pezzo.lower()[:22])
    if i < 0:
        raise SystemExit(f'frase non trovata nella voce: {pezzo}')   # mai tempi a caso: si ferma
    return ts[i]


for p in [x.strip() for x in (E('PROGETTI') or ','.join(SPEC)).split(',') if x.strip()]:
    s = SPEC[p]
    mp3, car, ts, dur = voce(s['voce'], s['voce_id'], p)
    t_righe = [quando(car, ts, r['quando']) for r in s['righe']]
    t_fine = quando(car, ts, s['quando_copertina'])
    tempi = [0] + t_righe + [t_fine, dur + 1.8]   # fotogramma 0 = solo gancio; poi una riga in piu' per volta; poi la copertina
    for i in range(1, len(tempi)):
        tempi[i] = max(tempi[i], tempi[i - 1] + 0.6)
    col, fondo = s['colore'], s['fondo']
    posa = f"{R}/{s['posa']}"
    righe = [html.escape(r['testo']) for r in s['righe']]
    js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});"
    n = len(righe) + 2
    for k in range(n):
        if k < n - 1:
            corpo = (f"<h1>{html.escape(s['gancio'])}</h1><ol>" + ''.join(f'<li style="visibility:{"visible" if i < k else "hidden"}">{r}</li>' for i, r in enumerate(righe))
                     + f"</ol><img class=posa src='file://{posa}'>")
        else:
            corpo = (f"<h2>{html.escape(s['titolo_finale'])}</h2><img class=cop src='file://{R}/{s['copertina']}'>"
                     f"<div class=cta><span>{html.escape(s['cta'])}</span></div>")
        h = f"""<!doctype html><meta charset=utf-8><style>{FF}*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1920px;background:{fondo};position:relative;overflow:hidden;font-family:MS;color:#1f1d1b}}
.cor{{position:absolute;inset:28px;border:2px solid {col};opacity:.45;border-radius:6px}}
h1{{font-family:AN;font-weight:400;font-size:92px;line-height:1.06;text-align:center;margin:0 70px;padding-top:200px;color:{col};text-transform:uppercase}}
ol{{list-style:none;margin:90px 0 0 80px;width:600px}}li{{font-family:AN;font-size:60px;line-height:1.14;margin-bottom:44px}}
.posa{{position:absolute;right:20px;bottom:150px;height:880px}}
h2{{font-family:PF;font-weight:700;font-size:70px;line-height:1.1;text-align:center;margin:0 80px;padding-top:170px;color:{col}}}
.cop{{position:absolute;left:190px;top:420px;width:700px;transform:rotate(-2deg);box-shadow:0 30px 60px rgba(0,0,0,.3)}}
.cta{{position:absolute;left:0;right:0;top:1470px;text-align:center}}.cta span{{display:inline-block;background:{col};color:#fff;font-family:AN;font-size:62px;padding:18px 46px;border-radius:18px}}
.band{{position:absolute;left:0;right:0;bottom:0;height:110px;background:{col};color:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 50px}}
.band b{{font-family:AN;font-weight:400;font-size:44px;letter-spacing:1px}}.band i{{font-style:normal;font-size:27px;font-weight:600}}</style><div class=cor></div>
{corpo}<div class=band><b>{html.escape(s['brand'])}</b><i>{html.escape(s['payoff'])}</i></div>"""
        open(f'{OUT}/{p}_{k}.html', 'w').write(h)
        js += f"await p.goto('file://{OUT}/{p}_{k}.html',{{waitUntil:'networkidle'}});await p.waitForTimeout(250);await p.screenshot({{path:'{OUT}/{p}_{k}.png'}});"
    subprocess.run(['node', '-e', js + 'await b.close();})()'], check=True)
    inp, fl = [], []
    durate = [tempi[k + 1] - tempi[k] for k in range(n)]
    for k in range(n):   # mai fermo immagine: leggero zoom continuo su ogni fotogramma
        inp += ['-framerate', '30', '-loop', '1', '-t', f'{durate[k]:.2f}', '-i', f'{OUT}/{p}_{k}.png']   # 30 fps in ingresso = durata giusta con zoompan
        fl.append(f"[{k}:v]scale=1080:1920,zoompan=z='min(1+0.0004*on,1.03)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,setsar=1[v{k}]")
    fine = sum(durate)
    mus = sorted(glob.glob(f"{R}/libreria_musica/{s['musica']}_*.mp3"))
    inp += ['-i', mp3, '-i', random.choice(mus)]
    fl.append(''.join(f'[v{k}]' for k in range(n)) + f'concat=n={n}:v=1:a=0,format=yuv420p[v]')
    fl.append(f'[{n}:a]apad[vo];[{n + 1}:a]atrim=0:{fine:.2f},volume=0.08,afade=t=out:st={fine - 1.5:.2f}:d=1.5[mu];[vo][mu]amix=inputs=2:duration=first:normalize=0[a]')
    usc = f'{OUT}/annuncio_reel_{s["nome"]}.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *inp, '-filter_complex', ';'.join(fl), '-map', '[v]', '-map', '[a]', '-t', f'{fine:.2f}',
                    '-c:v', 'libx264', '-crf', '19', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', usc], check=True)
    dv = float(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=duration', '-of', 'csv=p=0', usc], capture_output=True, text=True).stdout or 0)
    if abs(dv - fine) > 0.5:   # 5 dic: video piu' corto dell'audio = scritte fuori tempo e copertina tagliata: non esce
        raise SystemExit(f'{p}: video {dv:.1f} s contro audio {fine:.1f} s')
    if fine > 15.0:   # 7 dic (Giorgio): le inserzioni video Meta devono durare al massimo 15 s: accorciare il testo «voce»
        raise SystemExit(f'{p}: reel di {fine:.1f} s, oltre i 15 s: accorcia la voce in strategia/annunci_reel.json')
    subprocess.run(['gh', 'release', 'upload', 'social', usc, '--clobber', '-R', E('GITHUB_REPOSITORY')], check=True)
    print(p, 'REEL PRONTO', round(fine, 1), 's', flush=True)
