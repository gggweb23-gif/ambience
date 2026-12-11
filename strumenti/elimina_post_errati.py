#!/usr/bin/env python3
"""Elimina post pubblicati per errore (11 dic 2026: immagine KAO uscita su Valeria e Massimo). ID passati in ELIMINA:
brand:ig:<id> o brand:fb:<id>, separati da virgola."""
import json, os, subprocess, urllib.parse, urllib.request
for v in os.environ['ELIMINA'].split(','):
    b, tipo, i = v.strip().split(':', 2)
    C = json.loads(subprocess.run(['openssl', 'enc', '-d', '-aes-256-cbc', '-pbkdf2', '-pass', 'env:CIFRA', '-in', f'privato/meta/{b}.json.enc'],
                                  capture_output=True, check=True).stdout)
    q = urllib.parse.urlencode({'access_token': C['page_token']})
    try:
        r = urllib.request.urlopen(urllib.request.Request(f'https://graph.facebook.com/v21.0/{i}?{q}', method='DELETE'), timeout=60).read().decode()
        print(b, tipo, i, 'ELIMINATO', r)
    except urllib.error.HTTPError as e:
        print(b, tipo, i, 'ERRORE', e.read().decode()[:300])
