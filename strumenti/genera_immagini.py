#!/usr/bin/env python3
"""Genera immagini di prova con fal nano-banana-2 (4 dic 2026, Giorgio: esperimento brand LIBRERIA).
LAVORI = JSON [{"nome": "x", "prompt": "...", "ar": "3:4", "rif": "<nome di un'immagine precedente oppure URL>" (facoltativo)}].
Le immagini vanno nella release 'social' (link pubblici, niente peso nel repository). Stampa il costo."""
import json, os, subprocess, time, urllib.request
E = os.environ.get
LAV = json.loads(E('LAVORI'))
REPO = E('GITHUB_REPOSITORY', 'gggweb23-gif/ambience')
hd = {'Authorization': 'Key ' + E('FAL_KEY', ''), 'Content-Type': 'application/json'}
r = lambda u, d=None: json.load(urllib.request.urlopen(urllib.request.Request(u, data=json.dumps(d).encode() if d is not None else None, headers=hd), timeout=120))


def fal(ep, dati):
    inv = r('https://queue.fal.run/' + ep, dati)
    for _ in range(200):
        time.sleep(3)
        if r(inv['status_url']).get('status') == 'COMPLETED':
            return r(inv['response_url'])
    raise TimeoutError(ep)


url, spesa = {}, 0.0
os.makedirs('gen', exist_ok=True)
for x in LAV:
    d = {'prompt': x['prompt'], 'aspect_ratio': x.get('ar', '1:1'), 'resolution': x.get('res', '2K'), 'num_images': 1, 'output_format': 'jpeg'}
    if x.get('rif'):
        d['image_urls'] = [x['rif'] if x['rif'].startswith('http') else url[x['rif']]]
        res = fal('fal-ai/nano-banana-2/edit', d)
    else:
        res = fal('fal-ai/nano-banana-2', d)
    u = res['images'][0]['url']; url[x['nome']] = u; spesa += 0.12
    f = f"gen/{x['nome']}.jpg"; urllib.request.urlretrieve(u, f)
    subprocess.run(['gh', 'release', 'upload', 'social', f, '--clobber', '-R', REPO], check=True)
    print('fatto', x['nome'], flush=True)
print(f'SPESA {spesa:.2f} $')
