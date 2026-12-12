#!/usr/bin/env python3
"""Stampa l'URL sorgente (fbcdn) di un video della Pagina, per riusarlo nelle inserzioni. VIDEO=brand:id_post"""
import json, os, subprocess, urllib.parse, urllib.request
b, pid = os.environ['VIDEO'].split(':')
C = json.loads(subprocess.run(['openssl', 'enc', '-d', '-aes-256-cbc', '-pbkdf2', '-pass', 'env:CIFRA', '-in', f'privato/meta/{b}.json.enc'], capture_output=True, check=True).stdout)
def get(p, **q):
    q['access_token'] = C['page_token']
    return json.loads(urllib.request.urlopen(f'https://graph.facebook.com/v21.0/{p}?' + urllib.parse.urlencode(q), timeout=60).read())
for cand in [pid, pid.split('_')[-1]]:
    try:
        r = get(cand, fields='source,length,format'); print('VIDEO', cand, r.get('length'), r.get('source')); break
    except Exception as e:
        print('no', cand, e)
try:
    r = get(f"{C['page_id']}_{pid}", fields='attachments{target,media}'); print('POST', json.dumps(r)[:600])
except Exception as e: print('post no', e)
