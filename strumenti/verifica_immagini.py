#!/usr/bin/env python3
"""Controlla che l'ultima immagine su Instagram e Facebook di ogni brand sia QUELLA DEL BRAND (11 dic 2026: errore KAO su Valeria/Massimo).
Confronta l'immagine pubblicata con il file del piano (differenza media dei pixel su miniatura 32x32)."""
import io, json, os, subprocess, urllib.parse, urllib.request
from PIL import Image, ImageChops, ImageStat
def mini(im): return im.convert('L').resize((32, 32))
def diff(a, b): return ImageStat.Stat(ImageChops.difference(mini(a), mini(b))).mean[0]
IDX = int(os.environ.get('IDX', '0'))
def rif(b):
    x = json.load(open(f'social/piani/{b}_persone.json'))['post'][IDX]
    return Image.open(x.get('img') or x['imgs'][0])
loc = {b: rif(b) for b in ['kao', 'massimo', 'valeria']}
for b in ['kao', 'massimo', 'valeria']:
    C = json.loads(subprocess.run(['openssl', 'enc', '-d', '-aes-256-cbc', '-pbkdf2', '-pass', 'env:CIFRA', '-in', f'privato/meta/{b}.json.enc'], capture_output=True, check=True).stdout)
    p = json.load(open(f'social/piani/{b}_persone.json'))['post'][IDX]
    tk = C['page_token']
    def get(path, **q):
        q['access_token'] = tk
        return json.loads(urllib.request.urlopen(f'https://graph.facebook.com/v21.0/{path}?' + urllib.parse.urlencode(q), timeout=60).read())
    ig = get(p['ig'], fields='media_url')['media_url']
    fb = get(p['fb'], fields='full_picture')['full_picture']
    for nome, u in (('ig', ig), ('fb', fb)):
        im = Image.open(io.BytesIO(urllib.request.urlopen(u, timeout=60).read()))
        d = {k: round(diff(im, v), 1) for k, v in loc.items()}
        giusto = min(d, key=d.get)
        print(b, nome, 'OK' if giusto == b else '!!! SBAGLIATA (sembra ' + giusto + ')', d)
