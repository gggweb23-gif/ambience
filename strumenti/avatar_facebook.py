#!/usr/bin/env python3
"""Immagine profilo delle Pagine Facebook = solo brand (11 dic 2026, Giorgio: "niente cartoni; se non c'e' una persona, solo il brand")."""
import json, os, subprocess, urllib.parse, urllib.request
REPO = os.environ.get('GITHUB_REPOSITORY', 'gggweb23-gif/ambience')
for b in ['kao', 'massimo', 'valeria']:
    C = json.loads(subprocess.run(['openssl', 'enc', '-d', '-aes-256-cbc', '-pbkdf2', '-pass', 'env:CIFRA', '-in', f'privato/meta/{b}.json.enc'],
                                  capture_output=True, check=True).stdout)
    url = f'https://raw.githubusercontent.com/{REPO}/main/brand/{b}/avatar_brand.png'
    d = urllib.parse.urlencode({'picture': url, 'access_token': C['page_token']}).encode()
    try:
        r = urllib.request.urlopen(urllib.request.Request(f"https://graph.facebook.com/v21.0/{C['page_id']}/picture", data=d), timeout=120).read().decode()
        print(b, 'OK', r[:200])
    except urllib.error.HTTPError as e:
        print(b, 'ERRORE', e.read().decode()[:300])
