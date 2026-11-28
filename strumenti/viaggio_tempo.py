#!/usr/bin/env python3
"""VIAGGI NEL TEMPO - serie "GALZOT" (28 nov 2026, Giorgio): lui e la moglie, con uno schiocco di dita, finiscono in un'altra epoca;
parola segreta per ritrovarsi: GALZOT; schiocco e tornano nel 2026.
Materiale personale (foto e voci): arriva CIFRATO in privato/viaggi/ e anche il risultato esce cifrato (il repository e' pubblico).
Fasi:  python3 viaggio_tempo.py prepara  -> voci clonate (ElevenLabs, una volta sola), battute, immagini con i loro volti (fal nano-banana-2/edit), scene.json per Modal
       (in mezzo: modal run strumenti/gpu/modal_wan.py, clip animate Wan 2.2 480p sulla GPU in affitto)
       python3 viaggio_tempo.py monta    -> suoni (mmaudio), labbra sincronizzate (latentsync, una richiesta per persona), montaggio 1080p con musica
Cartella di lavoro: /tmp/lav (mai nel repository in chiaro)."""
import base64, json, os, subprocess, sys, time, urllib.request
import requests

E = os.environ.get
LAV = '/tmp/lav'; IN = '/tmp/in'
for d in ('img', 'voce', 'clip', 'suoni', 'fin'):
    os.makedirs(f'{LAV}/{d}', exist_ok=True)
FAL = {'Authorization': 'Key ' + E('FAL_KEY', ''), 'Content-Type': 'application/json'}
EL = {'xi-api-key': E('ELEVENLABS_API_KEY', '')}
FONT = 'ctr_test/Anton.ttf'
TIT = E('TITOLO') or 'Episodio 1 - Firenze 1504'
spesa = json.load(open(f'{LAV}/spesa.json')) if os.path.exists(f'{LAV}/spesa.json') else []
log = lambda *a: print(time.strftime('%H:%M:%S'), *a, flush=True)

LUI = 'the man from the reference photos (short dark brown hair, short salt-and-pepper beard, warm smile)'
LEI = 'the woman from the reference photos (long straight brown hair, warm smile)'
STILE = ('Cinematic film still, photorealistic, shot on 35mm, natural skin, beautiful soft cinematic light, rich detail, 16:9. '
         'Keep the faces EXACTLY identical to the reference photos (same people, same face shape, same eyes, same nose, same beard). '
         'No text, no watermark, no other modern objects. ')
OGGI = 'wearing the same modern winter clothes as in the reference photos (beige jackets, checked scarves), night street of Florence with strings of warm Christmas lights overhead, as in the reference photo. '
VESTITI = ('He wears a 1500s Florentine man outfit: dark red wool doublet, white linen shirt, black hose, soft black cap. '
           'She wears a 1500s Florentine gown: deep green velvet dress with square neckline, gold trim, hair braided with a thin pearl string. ')
EPOCA = 'Florence in May 1504, Renaissance, muddy cobbled street, wooden market stalls, horses, people in period clothes. '

# chi: G = Giorgio, L = Giuliana (lei), A = altra voce; parla=SI -> labbra sincronizzate (primo piano di quella persona)
SCENE = [
    dict(id='s01', chi='G', parla='SI', battuta='Pronta per un viaggio?', img=STILE + OGGI + f'Close-up selfie-style shot of {LUI} and {LEI} side by side; he looks at camera smiling and speaking.',
         mov='he talks to the camera with a playful smile, she smiles, Christmas lights twinkle, slight handheld movement', suoni='quiet city night ambience, distant footsteps'),
    dict(id='s02', img=STILE + OGGI + f'Extreme close-up of {LUI}\'s hand raised snapping his fingers, a burst of golden magical light sparks from his fingers, her smiling face blurred behind.',
         mov='he snaps his fingers and a burst of golden light explodes and fills the frame', suoni='loud finger snap, then magical whoosh and shimmering sparkle'),
    dict(id='s03', img=STILE + EPOCA + VESTITI + f'Wide shot: {LUI} and {LEI} standing in the middle of the 1504 street, looking around amazed at their new clothes, a horse cart passing by, morning sunlight.',
         mov='they look down at their clothes and around in amazement, a horse cart passes behind them, people walk', suoni='horse hooves on cobblestones, cart wheels, market crowd chatter, birds'),
    dict(id='s04', chi='L', parla='SI', battuta='Giorgio... ma dove siamo finiti?', img=STILE + EPOCA + VESTITI + f'Medium close-up of {LEI} only, in the green Renaissance gown, astonished and amused, speaking, sunny market street behind her.',
         mov='she speaks with surprise, looking around, gentle breeze in her hair, people move in the background', suoni='busy Renaissance market ambience, distant church bells'),
    dict(id='s05', chi='G', parla='SI', battuta='Firenze. Millecinquecentoquattro.', img=STILE + EPOCA + VESTITI + f'Medium close-up of {LUI} only, in the dark red doublet and black cap, grinning with excitement, speaking, the Duomo dome visible far behind.',
         mov='he speaks with an excited grin, looking at her off-camera, people move in the background', suoni='market ambience, distant church bells'),
    dict(id='s06', img=STILE + EPOCA + 'A huge marble statue completely covered by a large white cloth, standing upright inside a wooden frame on log rollers, pulled by many workers with ropes through a narrow street, guards with halberds and a cheering crowd around it, dust in the sunlight.',
         mov='workers pull the ropes and the covered statue slowly moves forward on the rollers, the crowd surges and cheers', suoni='creaking wood, ropes straining, crowd cheering, men shouting'),
    dict(id='s07', img=STILE + EPOCA + VESTITI + f'{LEI} being swept away by the dense crowd, reaching back with her hand; in the foreground {LUI} seen from behind reaching for her hand, their fingers almost touching.',
         mov='the crowd pushes between them and their hands slip apart, she is carried away by the crowd', suoni='crowd pushing and shouting, a woman calling out'),
    dict(id='s08', chi='A', battuta='Fermo, straniero! Che scarpe sono quelle?', img=STILE + EPOCA + f'Low angle close shot: a stern Renaissance city guard with a steel helmet and halberd pointing down at the feet of {LUI}, who wears the red doublet and black hose but modern white sneakers.',
         mov='the guard points angrily at the white sneakers and steps forward, the man steps back', suoni='armor clinking, angry shout'),
    dict(id='s09', img=STILE + EPOCA + VESTITI + f'{LUI} running fast toward the camera through a narrow shadowy stone alley, two guards with halberds chasing behind him, laundry hanging above.',
         mov='he runs fast toward the camera, the guards chase behind, camera tracks backward', suoni='fast running footsteps echoing, guards shouting, armor clanking'),
    dict(id='s10', img=STILE + VESTITI + f'Inside a Renaissance painter\'s workshop full of canvases and brushes: {LUI} hiding behind a large canvas on an easel, a young painter with a beret puts his finger on his lips to say silence, warm candlelight.',
         mov='the painter puts a finger to his lips, the man holds his breath behind the canvas, guards\' shadows pass on the window', suoni='quiet room, footsteps passing outside, a breath held'),
    dict(id='s11', img=STILE + VESTITI + f'{LEI} alone in Piazza della Signoria at sunset in 1504, the Palazzo Vecchio tower behind her, worried, looking around for him, crowd dispersing.',
         mov='she turns slowly looking for him, worried, the crowd thins around her, golden sunset light', suoni='evening square ambience, pigeons, distant bells'),
    dict(id='s12', chi='G', parla='SI', battuta='GALZOT!', img=STILE + VESTITI + f'{LUI} standing on a low stone wall at the edge of Piazza della Signoria at sunset, cupping his hands around his mouth and shouting loudly, close medium shot.',
         mov='he shouts loudly with all his breath, cupping his hands', suoni='echo of a shout across a stone square'),
    dict(id='s13', chi='L', parla='SI', battuta='GALZOT!', img=STILE + VESTITI + f'Close-up of {LEI} turning toward the camera at sunset in the square, her face lighting up with joy and relief, shouting back.',
         mov='she turns, her face lights up with joy and she shouts back', suoni='evening square ambience, a joyful shout'),
    dict(id='s14', img=STILE + VESTITI + f'{LUI} and {LEI} running into each other\'s arms and holding hands under the Palazzo Vecchio tower at golden sunset, a burst of golden magical light starting from his snapping fingers.',
         mov='they embrace, he snaps his fingers and golden light swirls around them and fills the frame', suoni='finger snap, magical whoosh, shimmering sparkle'),
    dict(id='s15', chi='L', parla='SI', battuta='La prossima volta... Venezia?', img=STILE + OGGI + f'Medium close-up of {LEI} only, back in the 2026 night street with Christmas lights, wearing the modern beige jacket and scarf from the reference photos, smiling mischievously, speaking.',
         mov='she speaks with a mischievous smile, the Christmas lights twinkle behind her', suoni='quiet city night ambience'),
    dict(id='s16', chi='G', parla='SI', battuta='Galzot.', img=STILE + OGGI + f'Medium close-up of {LUI} only, back in the 2026 night street with Christmas lights, wearing the modern beige jacket and checked scarf from the reference photos, he winks and says one word.',
         mov='he winks at the camera and says one word with a smile', suoni='quiet city night ambience, soft magical chime'),
]


def http(u, dati=None, hd=FAL, timeout=180):
    r = urllib.request.Request(u, data=json.dumps(dati).encode() if dati is not None else None, headers=hd)
    return json.load(urllib.request.urlopen(r, timeout=timeout))


def fal(ep, dati, attesa=900):
    inv = http('https://queue.fal.run/' + ep, dati)
    for _ in range(attesa // 3):
        time.sleep(3)
        st = http(inv['status_url']).get('status')
        if st == 'COMPLETED':
            return http(inv['response_url'])
        if st in ('FAILED', 'ERROR'):
            raise RuntimeError(ep + ' fallito')
    raise TimeoutError(ep)


def uri(p, tipo):
    return f'data:{tipo};base64,' + base64.b64encode(open(p, 'rb').read()).decode()


def sh(*c):
    subprocess.run(list(c), check=True)


def durata(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).decode())


def salva_spesa():
    json.dump(spesa, open(f'{LAV}/spesa.json', 'w'), indent=1)


def voci():
    """voci clonate una volta sola (id salvati in privato/viaggi/voci.json, non sono segreti: senza la chiave ElevenLabs non servono a nulla)"""
    p = 'privato/viaggi/voci.json'
    v = json.load(open(p)) if os.path.exists(p) else {}
    for k, f, nome in (('G', 'voce_giorgio.wav', 'GALZOT Giorgio'), ('L', 'voce_giuliana.wav', 'GALZOT Giuliana')):
        if v.get(k):
            continue
        r = requests.post('https://api.elevenlabs.io/v1/voices/add', headers=EL, timeout=180,
                          data={'name': nome, 'remove_background_noise': 'true', 'description': 'serie viaggi nel tempo'},
                          files=[('files', (f, open(f'{IN}/{f}', 'rb'), 'audio/wav'))])
        r.raise_for_status(); v[k] = r.json()['voice_id']; log('voce clonata', k)
    v.setdefault('A', 'pNInz6obpgDQGcFmaJgB')   # guardia: voce multilingue esistente
    json.dump(v, open(p, 'w'), indent=1)
    return v


def tts(vid, testo, out):
    r = requests.post(f'https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128', headers=dict(EL, **{'Content-Type': 'application/json'}),
                      json={'text': testo, 'model_id': 'eleven_multilingual_v2', 'voice_settings': {'stability': 0.5, 'similarity_boost': 1.0, 'style': 0.0, 'use_speaker_boost': True}}, timeout=180)
    r.raise_for_status(); open(out, 'wb').write(r.content)


def carica(p, tipo):
    """29 nov: file su fal storage -> indirizzo https (gli indirizzi data: a volte vengono rifiutati con 422)"""
    r = requests.post('https://rest.alpha.fal.ai/storage/upload/initiate?storage_type=fal-cdn-v3', headers={'Authorization': FAL['Authorization']},
                      json={'content_type': tipo, 'file_name': os.path.basename(p)}, timeout=60)
    r.raise_for_status(); j = r.json()
    requests.put(j['upload_url'], data=open(p, 'rb').read(), headers={'Content-Type': tipo}, timeout=300).raise_for_status()
    return j['file_url']


def movimento(p):
    """29 nov (Giorgio: scene bloccate): movimento medio tra fotogrammi e quanti fotogrammi sono ripetuti"""
    import numpy as np
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', p, '-vf', 'scale=192:108,format=gray', '-f', 'rawvideo', '-'])
    d = np.frombuffer(raw, np.uint8).reshape(-1, 108, 192).astype(np.int16)
    m = np.abs(np.diff(d, axis=0)).mean(axis=(1, 2))
    return round(float(m.mean()), 2), int((m < 0.15).sum()), len(m)


def prepara():
    global SCENE
    ep = f"strumenti/viaggi/{E('EPISODIO', '')}.json"
    if os.path.exists(ep):   # 28 nov: ogni episodio ha il suo copione (scene, battute, suoni) in strumenti/viaggi/<nome>.json
        SCENE = json.load(open(ep))
    v = voci()
    refs = [uri(f'{IN}/{f}', 'image/jpeg') for f in sorted(os.listdir(IN)) if f.startswith('foto_')][:4]
    modal = []
    for s in SCENE:
        if s.get('battuta'):
            mp3 = f"{LAV}/voce/{s['id']}.mp3"
            if not os.path.exists(mp3):
                tts(v[s['chi']], s['battuta'], mp3)
            s['sec_voce'] = round(durata(mp3), 2)
        img = f"{LAV}/img/{s['id']}.png"
        if not os.path.exists(img):
            for prova in range(2):
                try:
                    r = fal('fal-ai/nano-banana-2/edit', {'prompt': s['img'], 'image_urls': refs, 'aspect_ratio': '16:9', 'resolution': '1K',
                                                          'output_format': 'png', 'num_images': 1})
                    urllib.request.urlretrieve(r['images'][0]['url'], img); spesa.append(['immagine con i volti (nano-banana-2 edit)', s['id'], 0.08]); break
                except Exception as e:
                    log('immagine non riuscita', s['id'], str(e)[:80])
            log('immagine', s['id'])
        if s.get('parla') == 'SI':   # 29 nov: chi parla = persona creata direttamente da immagine + voce (labbra vere), niente Modal
            wav = f"{LAV}/voce/{s['id']}.wav"
            sh('ffmpeg', '-y', '-v', 'error', '-i', f"{LAV}/voce/{s['id']}.mp3", '-af', 'adelay=350|350,apad=pad_dur=0.5', '-ar', '44100', wav)
            out = f"{LAV}/clip/parla_{s['id']}.mp4"
            r = fal('veed/fabric-1.0', {'image_url': carica(img, 'image/png'), 'audio_url': carica(wav, 'audio/wav'), 'resolution': '480p'}, attesa=1800)
            urllib.request.urlretrieve(r['video']['url'], out); spesa.append(['persona che parla (veed fabric 480p)', s['id'], round(0.08 * durata(wav), 3)])
            log('parla', s['id'], movimento(out))
        else:
            modal.append({'id': s['id'], 'prompt': '', 'movimento': s['mov'] + ', strong clearly visible continuous motion, smooth natural movement, cinematic camera move', 'secondi': 5, 'w': 832, 'h': 480, 'immagine': img})
    json.dump(SCENE, open(f'{LAV}/scene_pronte.json', 'w'), indent=1)
    json.dump(modal, open(f'{LAV}/scene_modal.json', 'w'))
    salva_spesa()


FPS = 25   # 29 nov: tutto a 25 fotogrammi (quelli nativi delle scene parlate: niente fotogrammi ripetuti)


def monta():
    sc = json.load(open(f'{LAV}/scene_pronte.json'))
    controllo = []
    for s in sc:
        s['base'] = f"{LAV}/fin/base_{s['id']}.mp4"
        if s.get('parla') == 'SI':
            raw = f"{LAV}/clip/parla_{s['id']}.mp4"
            s['dur'] = round(durata(raw) - 0.05, 2)
            sh('ffmpeg', '-y', '-v', 'error', '-i', raw, '-t', str(s['dur']), '-vf', f'fps={FPS},setsar=1', '-c:v', 'libx264', '-crf', '17', '-c:a', 'pcm_s16le', s['base'].replace('.mp4', '.mov'))
            s['base'] = s['base'].replace('.mp4', '.mov')
        else:
            raw = f"{LAV}/clip/wan480_{s['id']}.mp4"
            s['dur'] = 2.6 if s.get('lampo') == 'fine' else float(s.get('sec') or 3.4)
            if s.get('battuta'):
                s['dur'] = max(s['dur'], round(s['sec_voce'] + 0.8, 2))
            mv = movimento(raw)[0]
            if mv < 1.0:   # scena quasi ferma: si rifa' una volta con Wan turbo su fal (0,05 $), movimento piu' deciso
                try:
                    r = fal('fal-ai/wan/v2.2-a14b/image-to-video/turbo', {'prompt': s['mov'] + ', strong dynamic motion, the camera moves, people move clearly',
                                                                          'image_url': carica(f"{LAV}/img/{s['id']}.png", 'image/png'), 'resolution': '480p', 'aspect_ratio': '16:9'}, attesa=900)
                    alt = f"{LAV}/clip/wan_fal_{s['id']}.mp4"; urllib.request.urlretrieve(r['video']['url'], alt); spesa.append(['scena rifatta perche\' ferma (wan turbo 480p)', s['id'], 0.05])
                    if movimento(alt)[0] > mv:
                        log('scena ferma rifatta', s['id'], mv, '->', movimento(alt)[0]); raw = alt
                except Exception as e:
                    log('rifacimento non riuscito', s['id'], str(e)[:80])
            sh('ffmpeg', '-y', '-v', 'error', '-i', raw, '-vf', f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,setsar=1", '-t', str(s['dur']), '-an', '-c:v', 'libx264', '-crf', '17', s['base'])
        try:   # suoni sincronizzati con la clip (0,001 $/s)
            a = fal('fal-ai/mmaudio-v2', {'video_url': carica(raw, 'video/mp4'), 'prompt': s['suoni'], 'negative_prompt': 'music, speech, voice, singing',
                                          'duration': min(8, round(s['dur'] + 0.5)), 'num_steps': 25}, attesa=600)
            urllib.request.urlretrieve(a['video']['url'], f"{LAV}/suoni/{s['id']}.mp4"); spesa.append(['suoni mmaudio', s['id'], 0.006])
        except Exception as e:
            log('suoni non riusciti', s['id'], str(e)[:80])
    pezzi = []; s_ult = sc[-1]['id']
    for s in sc:
        out = f"{LAV}/fin/pezzo_{s['id']}.mp4"
        sfx = f"{LAV}/suoni/{s['id']}.mp4"
        ins = ['-i', s['base']] + (['-i', sfx] if os.path.exists(sfx) else ['-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo'])
        filt = f"[1:a]atrim=0:{s['dur']},volume={0.3 if s.get('parla') == 'SI' else 0.5},aresample=44100,aformat=channel_layouts=stereo[s]"
        mix = '[s]'
        if s.get('parla') == 'SI':   # la voce e' gia' nella clip, allineata alle labbra
            filt += ";[0:a]volume=1.0,aresample=44100,aformat=channel_layouts=stereo[v];[s][v]amix=inputs=2:duration=first:normalize=0[m]"; mix = '[m]'
        elif s.get('battuta'):
            ins += ['-i', f"{LAV}/voce/{s['id']}.mp3"]
            filt += ";[2:a]adelay=300|300,volume=1.0,aresample=44100,aformat=channel_layouts=stereo[v];[s][v]amix=inputs=2:duration=first:normalize=0[m]"; mix = '[m]'
        vf = f'scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,unsharp=5:5:0.5,eq=contrast=1.04:saturation=1.06,fps={FPS}'
        if s.get('lampo') == 'fine':
            vf += f",fade=t=out:st={s['dur'] - 0.5}:d=0.5:color=0xFFF4D6"
        if s.get('lampo') == 'inizio':
            vf += ',fade=t=in:st=0:d=0.5:color=0xFFF4D6'
        if s.get('titolo') or s['id'] == s_ult:
            vf += (f",drawtext=fontfile={FONT}:text='GALZOT':fontsize=120:fontcolor=white:borderw=6:bordercolor=black@0.6:x=(w-tw)/2:y=h*0.62:enable='gte(t,{s['dur'] - 1.4})',"
                   f"drawtext=fontfile={FONT}:text='{TIT}':fontsize=54:fontcolor=0xFFE7A8:borderw=4:bordercolor=black@0.6:x=(w-tw)/2:y=h*0.62+140:enable='gte(t,{s['dur'] - 1.4})'")
        sh('ffmpeg', '-y', '-v', 'error', *ins, '-filter_complex', filt + f';[0:v]{vf}[vo]', '-map', '[vo]', '-map', mix, '-t', str(s['dur']),
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-r', str(FPS), '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', out)
        mv, rip, n = movimento(out)
        controllo.append({'id': s['id'], 'secondi': s['dur'], 'movimento': mv, 'fotogrammi_ripetuti': rip, 'fotogrammi': n, 'ok': mv >= 0.8 and rip <= n * 0.05})
        log('controllo', controllo[-1])
        pezzi.append(out)
    lista = f'{LAV}/fin/lista.txt'; open(lista, 'w').write(''.join(f"file '{p}'\n" for p in pezzi))
    sh('ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lista, '-c', 'copy', f'{LAV}/fin/senza_musica.mp4')
    tot = durata(f'{LAV}/fin/senza_musica.mp4')
    musica = E('MUSICA') or 'libreria_musica/epico_002.mp3'
    ins = ['-i', f'{LAV}/fin/senza_musica.mp4']
    if os.path.exists(musica):
        ins += ['-stream_loop', '-1', '-i', musica]
        f_ = f"[1:a]volume=0.09,atrim=0:{tot},afade=t=out:st={tot - 2}:d=2[mu];[0:a][mu]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5[a]"
    else:
        f_ = '[0:a]loudnorm=I=-15:TP=-1.5[a]'
    sh('ffmpeg', '-y', '-v', 'error', *ins, '-filter_complex', f_, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', f'{LAV}/fin/episodio.mp4')
    json.dump(controllo, open(f'{LAV}/fin/controllo.json', 'w'), indent=1)
    log('EPISODIO PRONTO', round(tot, 1), 's', 'scene non ok:', [c['id'] for c in controllo if not c['ok']])
    salva_spesa()


if __name__ == '__main__':
    {'prepara': prepara, 'monta': monta}[sys.argv[1]]()
