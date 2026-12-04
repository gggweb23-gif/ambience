#!/usr/bin/env python3
"""PROVA REEL PARLATI LIBRERIA (4 dic 2026, Giorgio: voce italiana che spiega e fa la call to action; Valeria «movimentata»,
a cartone oppure persona AI realistica). Ogni pezzo va nella release 'social'. Stampa i costi veri.
LAVORI = JSON lista di:
 {"tipo":"voce","nome":"x","testo":"...","voce":{"gender":"female","age":"young"}}        -> x.mp3 + x_tempi.json (ElevenLabs, crediti abbonamento)
 {"tipo":"immagine","nome":"x","prompt":"...","ar":"9:16","rif":"URL"}                       -> x.jpg (nano-banana-2, 0,12 $)
 {"tipo":"clip","nome":"x","immagine":"nome o URL","prompt":"movimento"}                      -> x.mp4 (Wan 2.2 turbo 720p 9:16, 0,10 $)
 {"tipo":"avatar","nome":"x","immagine":"nome o URL","audio":"nome voce"}                     -> x.mp4 (Kling AI Avatar v2 standard, 0,0562 $/s)"""
import base64, json, os, subprocess, time, urllib.parse, urllib.request
E = os.environ.get
LAV = json.loads(E('LAVORI')); REPO = E('GITHUB_REPOSITORY', 'gggweb23-gif/ambience')
FK = {'Authorization': 'Key ' + E('FAL_KEY', ''), 'Content-Type': 'application/json'}; EK = E('ELEVENLABS_API_KEY', '')
REL = f'https://github.com/{REPO}/releases/download/social/'
os.makedirs('gen', exist_ok=True); spesa = []; url = {}


def rq(u, d=None, h=FK, t=180):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, data=json.dumps(d).encode() if d is not None else None, headers=h), timeout=t))


def fal(ep, d):
    inv = rq('https://queue.fal.run/' + ep, d)
    for _ in range(400):
        time.sleep(4)
        s = rq(inv['status_url']).get('status')
        if s == 'COMPLETED':
            return rq(inv['response_url'])
    raise TimeoutError(ep)


def carica(f):
    subprocess.run(['gh', 'release', 'upload', 'social', f, '--clobber', '-R', REPO], check=True)
    return REL + os.path.basename(f)


def data_uri(f, mime):
    return f'data:{mime};base64,' + base64.b64encode(open(f, 'rb').read()).decode()


def voce_italiana(cfg):
    """Voce italiana della libreria condivisa ElevenLabs (la piu' usata con quel genere ed eta'), aggiunta all'account."""
    if cfg.get('id'):
        return cfg['id']
    vv = []
    for parola in (cfg.get('cerca') or ['']):   # es. ["soft", "gentle", "warm"]: la prima ricerca che trova voci vince
        q = {'language': 'it', 'gender': cfg.get('gender', 'female'), 'age': cfg.get('age', 'young'), 'page_size': 30, 'sort': 'cloned_by_count'}
        if cfg.get('uso'): q['use_cases'] = cfg['uso']
        if parola: q['search'] = parola
        vv = [v for v in rq('https://api.elevenlabs.io/v1/shared-voices?' + urllib.parse.urlencode(q), h={'xi-api-key': EK}).get('voices', [])
              if v['voice_id'] not in cfg.get('escludi', [])]
        if vv: break
    v = vv[0]; print('VOCE scelta:', v['name'], v['voice_id'], '|', (v.get('description') or '')[:120], '| alternative:', [(x['name'], x['voice_id']) for x in vv[1:5]])
    try:
        rq(f"https://api.elevenlabs.io/v1/voices/add/{v['public_owner_id']}/{v['voice_id']}", {'new_name': ('LIBRERIA ' + v['name'])[:60]},
           h={'xi-api-key': EK, 'Content-Type': 'application/json'})
    except Exception as e:
        print('voce gia aggiunta o non aggiungibile', str(e)[:80])
    return v['voice_id']


def difetti_video(f):
    """Claude Haiku guarda 8 fotogrammi: mani/dita deformi, braccia in piu', volto che si deforma = difetto."""
    os.makedirs('gen/fr', exist_ok=True)
    for g in os.listdir('gen/fr'): os.remove('gen/fr/' + g)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f, '-vf', 'fps=1.5,scale=360:-1', '-frames:v', '8', 'gen/fr/%02d.jpg'], check=True)
    imgs = [{'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/jpeg', 'data': base64.b64encode(open('gen/fr/' + g, 'rb').read()).decode()}}
            for g in sorted(os.listdir('gen/fr'))]
    try:
        j = rq('https://api.anthropic.com/v1/messages', {'model': 'claude-haiku-4-5-20251001', 'max_tokens': 120, 'messages': [{'role': 'user', 'content': imgs + [
            {'type': 'text', 'text': 'Frames of one short talking-character video. Answer DIFETTO: <reason> if ANY frame shows deformed, twisted or melted hands, '
             'wrong number of fingers, extra arms, a distorted face or broken anatomy; otherwise answer OK.'}]}]},
            h={'x-api-key': E('ANTHROPIC_API_KEY', ''), 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
        r = ''.join(c.get('text', '') for c in j['content']).strip()
        return '' if r.upper().startswith('OK') else r
    except Exception as e:
        print('controllo video non riuscito', str(e)[:80]); return ''


def fonte(x):
    return x if x.startswith('http') else url.get(x) or REL + x + '.jpg'


for x in LAV:
    n, t = x['nome'], x['tipo']
    if t == 'abbonamento':   # quanti caratteri ElevenLabs restano nel mese (gratis)
        a = rq('https://api.elevenlabs.io/v1/user/subscription', h={'xi-api-key': EK})
        print('ELEVENLABS piano', a.get('tier'), '| caratteri usati', a.get('character_count'), 'su', a.get('character_limit'), '| rinnovo', a.get('next_character_count_reset_unix')); continue
    if t == 'voce':
        vid = voce_italiana(x.get('voce', {}))
        r = rq(f'https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128',
               {'text': x['testo'], 'model_id': x.get('modello', 'eleven_multilingual_v2'), 'voice_settings': {'stability': .45, 'similarity_boost': .8, 'style': .35}},
               h={'xi-api-key': EK, 'Content-Type': 'application/json'}, t=300)
        f = f'gen/{n}.mp3'; open(f'gen/{n}_grezza.mp3', 'wb').write(base64.b64decode(r['audio_base64']))
        # 4 dic (Giorgio: «la voce e' molto bassa»): volume standard dei social, -14 LUFS (le voci uscivano tra -43 e -19)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'gen/{n}_grezza.mp3', '-af', 'loudnorm=I=-14:TP=-1.0:LRA=11', '-ar', '44100', '-b:a', '192k', f], check=True)
        json.dump({'voce': vid, 'testo': x['testo'], 'allineamento': r.get('alignment')}, open(f'gen/{n}_tempi.json', 'w'), ensure_ascii=False)
        carica(f'gen/{n}_tempi.json'); url[n] = carica(f); spesa.append([n, 'ElevenLabs (crediti abbonamento)', 0.0, len(x['testo'])])
    elif t == 'immagine':
        d = {'prompt': x['prompt'], 'aspect_ratio': x.get('ar', '9:16'), 'resolution': '2K', 'num_images': 1, 'output_format': 'jpeg'}
        if x.get('rif'): d['image_urls'] = [fonte(x['rif'])]
        res = fal('fal-ai/nano-banana-2/edit' if x.get('rif') else 'fal-ai/nano-banana-2', d)
        f = f'gen/{n}.jpg'; urllib.request.urlretrieve(res['images'][0]['url'], f); url[n] = carica(f); spesa.append([n, 'nano-banana-2', .12])
    elif t == 'clip':
        res = fal('fal-ai/wan/v2.2-a14b/image-to-video/turbo', {'prompt': x['prompt'], 'image_url': fonte(x['immagine']), 'resolution': '720p',
                                                                'aspect_ratio': '9:16', 'acceleration': 'regular'})
        f = f'gen/{n}.mp4'; urllib.request.urlretrieve(res['video']['url'], f); url[n] = carica(f); spesa.append([n, 'wan 2.2 turbo 720p', .10])
    elif t == 'avatar':
        a = f"gen/{x['audio']}.mp3"
        if not os.path.exists(a):   # voce fatta in un giro precedente: la riprende dalla release
            urllib.request.urlretrieve(REL + x['audio'] + '.mp3', a); urllib.request.urlretrieve(REL + x['audio'] + '_tempi.json', f"gen/{x['audio']}_tempi.json")
        dur = json.load(open(f"gen/{x['audio']}_tempi.json"))['allineamento']['character_end_times_seconds'][-1]
        if x.get('da') is not None:   # solo un pezzo della voce (es. gancio e chiamata finale): si paga solo quel pezzo
            pz = f"gen/{n}_voce.mp3"; subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(x['da']), '-to', str(x['a']), '-i', a, pz], check=True)
            a, dur = pz, x['a'] - x['da']
        # 4 dic (Giorgio: «la mano stortissima non va bene»): niente gesti delle mani nel prompt + controllo dei fotogrammi, se c'e' un difetto si rifa' (max 2 volte)
        for prova in range(2):
            res = fal('fal-ai/kling-video/ai-avatar/v2/standard', {'image_url': fonte(x['immagine']), 'audio_url': data_uri(a, 'audio/mpeg'),
                      'prompt': x.get('prompt', 'talking naturally to camera, precise lip sync, subtle head movements') + '. Hands stay still and out of frame, no hand gestures, no extra fingers.'})
            f = f'gen/{n}.mp4'; urllib.request.urlretrieve(res['video']['url'], f); spesa.append([n, 'kling ai-avatar v2 standard', round(.0562 * dur, 2)])
            d = difetti_video(f)
            if not d:
                break
            print('  avatar scartato:', d[:150], flush=True)
        else:
            raise SystemExit(f'{n}: difetti anche al secondo tentativo, non lo uso')
        url[n] = carica(f)
    print('fatto', n, flush=True)
for s in spesa: print('  ', s)
print(f'SPESA fal {sum(s[2] for s in spesa):.2f} $ (+ caratteri ElevenLabs {sum(s[3] for s in spesa if len(s) > 3)})')
