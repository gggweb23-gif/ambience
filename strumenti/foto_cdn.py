"""Carica immagini sulla pagina Facebook come foto NON pubblicate (invisibili ai follower) per avere un link fbcdn,
che Gestione inserzioni puo' leggere. 9 dic 2026: serve a sostituire le immagini delle sponsorizzate."""
import json, os, subprocess, urllib.parse, urllib.request
C = json.loads(subprocess.run(['openssl', 'enc', '-d', '-aes-256-cbc', '-pbkdf2', '-pass', 'env:CIFRA', '-in', 'privato/meta/kao.json.enc'], capture_output=True, check=True).stdout)
G = 'https://graph.facebook.com/v21.0/'
def api(path, metodo='GET', **p):
    p['access_token'] = C['page_token']; d = urllib.parse.urlencode(p).encode()
    req = urllib.request.Request(G + path + ('?' + d.decode() if metodo == 'GET' else ''), data=None if metodo == 'GET' else d, method=metodo)
    return json.loads(urllib.request.urlopen(req, timeout=120).read())
out = {}
for f in sorted(x for x in os.listdir('annunci/senza_prezzo') if x.endswith(('1080x1080.png','1080x1920.png'))):
    url = f'https://raw.githubusercontent.com/{os.environ["GITHUB_REPOSITORY"]}/main/annunci/senza_prezzo/{f}'
    pid = api(f"{C['page_id']}/photos", 'POST', url=url, published='false')['id']
    imgs = api(pid, fields='images')['images']
    out[f] = max(imgs, key=lambda i: i['width'])['source']
    print(f, pid, flush=True)
json.dump(out, open('annunci/senza_prezzo/cdn.json', 'w'), indent=1)
