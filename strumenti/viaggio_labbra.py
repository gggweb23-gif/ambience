#!/usr/bin/env python3
"""VIAGGI NEL TEMPO - prova "persona che parla" (29 nov 2026): invece di muovere la bocca su un video gia' fatto (latentsync, scarso),
un modello crea direttamente la persona che parla da immagine + voce (veed fabric-1.0, 480p, 0,08 $/s).
I file vanno su fal storage (gli indirizzi data: possono essere rifiutati con errore 422). Tutto in /tmp/lav, uscita cifrata dal workflow."""
import json, os, subprocess, time, urllib.request
import requests
E = os.environ.get
K = 'Key ' + E('FAL_KEY', '')
EL = {'xi-api-key': E('ELEVENLABS_API_KEY', ''), 'Content-Type': 'application/json'}
LAV = '/tmp/lav'; os.makedirs(f'{LAV}/fin', exist_ok=True)
log = lambda *a: print(time.strftime('%H:%M:%S'), *a, flush=True)
spesa = []


def carica(p, tipo):
    """file su fal storage -> indirizzo https"""
    r = requests.post('https://rest.alpha.fal.ai/storage/upload/initiate?storage_type=fal-cdn-v3', headers={'Authorization': K},
                      json={'content_type': tipo, 'file_name': os.path.basename(p)}, timeout=60)
    r.raise_for_status(); j = r.json()
    requests.put(j['upload_url'], data=open(p, 'rb').read(), headers={'Content-Type': tipo}, timeout=300).raise_for_status()
    return j['file_url']


def fal(ep, dati, attesa=1800):
    h = {'Authorization': K, 'Content-Type': 'application/json'}
    inv = requests.post('https://queue.fal.run/' + ep, json=dati, headers=h, timeout=120)
    if inv.status_code >= 400:
        raise RuntimeError(f'{ep} {inv.status_code} {inv.text[:300]}')
    inv = inv.json()
    for _ in range(attesa // 3):
        time.sleep(3)
        st = requests.get(inv['status_url'], headers=h, timeout=60).json().get('status')
        if st == 'COMPLETED':
            r = requests.get(inv['response_url'], headers=h, timeout=60)
            if r.status_code >= 400:
                raise RuntimeError(f'{ep} {r.status_code} {r.text[:300]}')
            return r.json()
    raise TimeoutError(ep)


v = json.load(open('privato/viaggi/voci.json'))
PROVE = json.loads(E('PROVE'))   # [{"id","immagine","chi","battuta","prompt"}]
for p in PROVE:
    mp3 = f"{LAV}/{p['id']}.mp3"
    r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{v[p['chi']]}?output_format=mp3_44100_128", headers=EL, timeout=120,
                      json={'text': p['battuta'], 'model_id': 'eleven_multilingual_v2', 'voice_settings': {'stability': 0.5, 'similarity_boost': 1.0, 'style': 0.0, 'use_speaker_boost': True}})
    r.raise_for_status(); open(mp3, 'wb').write(r.content)
    wav = f"{LAV}/{p['id']}.wav"   # mezzo secondo di respiro prima e dopo: la scena non parte gia' a bocca aperta
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', mp3, '-af', 'adelay=400|400,apad=pad_dur=0.6', '-ar', '44100', wav], check=True)
    sec = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', wav]))
    img_u, aud_u = carica(p['immagine'], 'image/png'), carica(wav, 'audio/wav')
    r = fal('veed/fabric-1.0', {'image_url': img_u, 'audio_url': aud_u, 'resolution': '480p'})
    grezzo = f"{LAV}/{p['id']}_grezzo.mp4"; urllib.request.urlretrieve(r['video']['url'], grezzo)
    spesa.append(['persona che parla veed fabric 480p', p['id'], round(0.08 * sec, 3)])
    out = f"{LAV}/fin/{p['id']}.mp4"
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', grezzo, '-vf', 'scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,unsharp=5:5:0.5,fps=30',
                    '-c:v', 'libx264', '-crf', '17', '-c:a', 'aac', '-b:a', '192k', out], check=True)
    log('fatta', p['id'], round(sec, 1), 's')
json.dump(spesa, open(f'{LAV}/spesa.json', 'w'), indent=1)
