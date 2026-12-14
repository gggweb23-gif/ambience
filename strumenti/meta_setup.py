"""Verifica collegamento Meta (Pagine FB + Instagram di tutti i brand LIBRERIA) e salva il token Pagina cifrato.
Non stampa mai i token."""
import os, json, subprocess, urllib.request, urllib.parse
V = 'v21.0'
UT = os.environ['META_USER_TOKEN'].strip()
PASS = os.environ['CIFRA'].strip()
def get(path, **p):
    url = f'https://graph.facebook.com/{V}/{path}?' + urllib.parse.urlencode(p)
    try:
        return json.load(urllib.request.urlopen(url, timeout=60))
    except urllib.error.HTTPError as e:
        return {'errore': json.loads(e.read().decode() or '{}').get('error', {}).get('message', str(e))}
d = get('debug_token', input_token=UT, access_token=UT).get('data', {})
print('app del token:', d.get('application'), d.get('app_id'))
_m = get(str(d.get('app_id')), fields='name', access_token=UT)
print('app:', _m)
print('USER token: valido', d.get('is_valid'), 'scade', d.get('expires_at'), 'dati fino', d.get('data_access_expires_at'))
print('ambiti:', d.get('scopes'))
print('pages_messaging presente:', 'pages_messaging' in (d.get('scopes') or []), '| scade:', d.get('expires_at'), '(0 = mai)')
acc = get('me/accounts', fields='id,name,access_token,instagram_business_account{id,username}', access_token=UT)
if 'errore' in acc: print('ERRORE accounts:', acc['errore']); raise SystemExit(1)
# 5 dic 2026: tutte le pagine LIBRERIA (un file cifrato per brand: privato/meta/<brand>.json.enc)
# 14 dic 2026: elenco unico dei brand in strategia/brand_attivi.json (nuovo brand = una riga, nessuna modifica qui)
BRAND = {v['pagina']: k for k, v in json.load(open('strategia/brand_attivi.json'))['brand'].items()}
print('Pagine viste:', [a.get('name') for a in acc.get('data', [])])
os.makedirs('privato/meta', exist_ok=True)
trovate = 0
for p in acc.get('data', []):
    b = next((v for k, v in BRAND.items() if k.lower() in p.get('name', '').lower()), None)
    if not b:
        continue
    PT = p.get('access_token'); ig = p.get('instagram_business_account') or {}
    if not ig and PT:
        ig = get(p['id'], fields='instagram_business_account{id,username}', access_token=PT).get('instagram_business_account') or {}
    dp = get('debug_token', input_token=PT, access_token=UT).get('data', {}) if PT else {}
    vis = get(p['id'], fields='is_published,link,fan_count', access_token=PT) if PT else {}
    app = dp.get('application')
    print(f"   visibilita {b}: pagina pubblicata={vis.get('is_published')} link={vis.get('link')} | token emesso dall'app {app} | errore={vis.get('errore')}")
    print(f"{b}: pagina {p['name']} | token pagina {bool(PT)} scade {dp.get('expires_at')} (0 = mai) | Instagram {ig.get('username') or 'NON COLLEGATO'}")
    if PT:
        cfg = json.dumps({'page_id': p['id'], 'page_token': PT, 'ig_id': ig.get('id') or '', 'ig_user': ig.get('username') or ''})
        subprocess.run(['openssl', 'enc', '-aes-256-cbc', '-pbkdf2', '-salt', '-pass', 'env:CIFRA', '-out', f'privato/meta/{b}.json.enc'],
                       input=cfg.encode(), check=True)
        trovate += 1
print('Brand salvati:', trovate, 'su', len(BRAND))
