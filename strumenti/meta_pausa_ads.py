"""Mette in pausa tutte le campagne attive di tutti gli account pubblicitari raggiungibili dal token."""
import os, json, urllib.request, urllib.parse
T = os.environ['META_USER_TOKEN']; V = 'https://graph.facebook.com/v21.0/'
def get(p, **q):
    q['access_token'] = T
    with urllib.request.urlopen(V + p + '?' + urllib.parse.urlencode(q)) as r: return json.load(r)
def post(p, **f):
    f['access_token'] = T
    req = urllib.request.Request(V + p, data=urllib.parse.urlencode(f).encode())
    with urllib.request.urlopen(req) as r: return json.load(r)
accs = {}
for fonte in ['me/adaccounts', 'me/assigned_ad_accounts', '29762510300046922/owned_ad_accounts', '29762510300046922/client_ad_accounts', '1683586906809117/owned_ad_accounts', '1683586906809117/client_ad_accounts']:
    try:
        for a in get(fonte, fields='id,name', limit=50)['data']: accs[a['id']] = a
        print('OK', fonte)
    except urllib.error.HTTPError as e:
        print('ERRORE', fonte, e.read().decode()[:200])
for i in ['act_980454838262549', 'act_1747842353525825']:
    accs.setdefault(i, {'id': i, 'name': i})
accs = list(accs.values())
print('Account trovati:', [(a['id'], a.get('name')) for a in accs])
for a in accs:
    try:
        cs = get(a['id'] + '/campaigns', fields='id,name,effective_status,status', limit=100)['data']
    except urllib.error.HTTPError as e:
        print(a['id'], 'ERRORE lettura:', e.read().decode()[:300]); continue
    for c in cs:
        if c['status'] == 'ACTIVE':
            try:
                post(c['id'], status='PAUSED'); esito = 'MESSA IN PAUSA'
            except urllib.error.HTTPError as e:
                esito = 'ERRORE ' + e.read().decode()[:300]
        else:
            esito = 'già ' + c['status']
        print(a.get('name'), '|', c['name'], '|', c['id'], '|', esito)
    # verifica
    for c in get(a['id'] + '/campaigns', fields='name,status,effective_status', limit=100)['data']:
        print('  VERIFICA', a.get('name'), '|', c['name'], '|', c['status'], c['effective_status'])
