"""Verifica collegamento Meta (Pagina FB + Instagram KAO) e salva il token Pagina cifrato.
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
print('USER token: valido', d.get('is_valid'), 'scade', d.get('expires_at'), 'dati fino', d.get('data_access_expires_at'))
print('ambiti:', d.get('scopes'))
acc = get('me/accounts', fields='id,name,access_token,instagram_business_account{id,username}', access_token=UT)
if 'errore' in acc: print('ERRORE accounts:', acc['errore']); raise SystemExit(1)
pag = [a for a in acc.get('data', []) if 'KAO' in a.get('name', '')]
print('Pagine viste:', [a.get('name') for a in acc.get('data', [])])
if not pag: raise SystemExit('Pagina KAO non trovata')
p = pag[0]; PT = p.get('access_token')
print('Pagina:', p['name'], p['id'], '| token pagina presente:', bool(PT))
ig = p.get('instagram_business_account') or {}
print('Instagram collegato:', ig)
if not ig:
    r = get(p['id'], fields='instagram_business_account{id,username}', access_token=PT or UT)
    print('Instagram (2° tentativo):', r)
os.makedirs('privato/meta', exist_ok=True)
if PT:
    dp = get('debug_token', input_token=PT, access_token=UT).get('data', {})
    print('PAGE token: valido', dp.get('is_valid'), 'scade', dp.get('expires_at'), '(0 = mai)')
    cfg = json.dumps({'page_id': p['id'], 'page_token': PT, 'ig_id': ig.get('id') or '', 'ig_user': ig.get('username') or ''})
    subprocess.run(['openssl', 'enc', '-aes-256-cbc', '-pbkdf2', '-salt', '-pass', 'env:CIFRA', '-out', 'privato/meta/kao.json.enc'],
                   input=cfg.encode(), check=True)
    print('Salvato privato/meta/kao.json.enc')
