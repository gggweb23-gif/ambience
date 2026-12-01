#!/usr/bin/env python3
"""Modifica un'immagine del repository con fal nano-banana-2/edit (1 dic 2026: copertine KAO con spazio libero per la scritta grande).
Env: SORGENTE, USCITA (percorsi nel repository), PROMPT, FORMATO (es. 16:9), FAL_KEY. Costo: 1 immagine 1K."""
import base64, json, os, time, urllib.request
E = os.environ.get
hd = {'Authorization': 'Key ' + E('FAL_KEY', ''), 'Content-Type': 'application/json'}
r = lambda u, d=None: json.load(urllib.request.urlopen(urllib.request.Request(u, data=json.dumps(d).encode() if d is not None else None, headers=hd), timeout=120))
img = 'data:image/jpeg;base64,' + base64.b64encode(open(E('SORGENTE'), 'rb').read()).decode()
inv = r('https://queue.fal.run/fal-ai/nano-banana-2/edit', {'prompt': E('PROMPT'), 'image_urls': [img], 'aspect_ratio': E('FORMATO') or '16:9',
                                                           'resolution': '1K', 'output_format': 'jpeg', 'num_images': 1})
for _ in range(200):
    time.sleep(3)
    st = r(inv['status_url']).get('status')
    if st == 'COMPLETED':
        urllib.request.urlretrieve(r(inv['response_url'])['images'][0]['url'], E('USCITA')); print('FATTO', E('USCITA')); break
    if st in ('FAILED', 'ERROR'):
        raise SystemExit('fal non riuscito')
