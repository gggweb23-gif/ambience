#!/usr/bin/env python3
"""RISPOSTE «EBOOK» SEMPRE ATTIVE (8 dic 2026, Giorgio: "devono assolutamente funzionare sempre", KAO, VALERIA, MASSIMO).
Ogni 10 minuti, per ogni brand:
  1) commenti con «ebook» sotto i post Instagram  -> link in privato (risposta privata al commento) + risposta pubblica breve
  2) commenti con «ebook» sotto i post Facebook   -> link in privato su Messenger + risposta pubblica breve
  3) messaggi privati Instagram con «ebook»       -> link in privato (vale anche per chi ha il profilo privato)
  4) messaggi privati Messenger con «ebook»       -> link in privato
Testi fissi, nessuna AI: costo zero. Ogni commento/messaggio riceve una sola risposta (registro social/risposte_ebook.json).
Il link: per i post con un ebook noto (coda social) quello dell'ebook del post, altrimenti l'ebook sponsorizzato del brand.
PROVA=SI: non invia nulla, scrive solo cosa farebbe."""
import json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request

E = os.environ.get
G = 'https://graph.facebook.com/v21.0/'
PROVA = E('PROVA', 'NO').strip().upper() == 'SI'
REG = 'social/risposte_ebook.json'
CHIAVE = re.compile(r'\be-?book\b', re.I)

BRAND = {
    'kao': {'nome': 'KAO Psicologia', 'emoji': '📚💜',
            'link': 'https://kaopsicologia.gumroad.com/l/parole-che-non-fanno-piu-male',
            'altri': 'Tutti gli altri ebook li trovi qui: https://kaopsicologia.it'},
    'valeria': {'nome': 'VALERIA FITNESS', 'emoji': '💚',
                'link': 'https://valeriafitness.gumroad.com/l/cammina-e-dimagrisci', 'altri': ''},
    'massimo': {'nome': 'MASSIMO LAVORO', 'emoji': '📘',
                'link': 'https://massimoweb.gumroad.com/l/il-colloquio-perfetto', 'altri': ''},
}


def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def cfg(nome):
    out = subprocess.run(['openssl', 'enc', '-d', '-aes-256-cbc', '-pbkdf2', '-pass', 'env:CIFRA', '-in', f'privato/meta/{nome}.json.enc'],
                         capture_output=True, check=True).stdout
    return json.loads(out)


def chiama(tk, path, metodo='GET', corpo=None, **p):
    p['access_token'] = tk
    q = urllib.parse.urlencode(p)
    if metodo == 'GET':
        req = urllib.request.Request(G + path + '?' + q)
    elif corpo is not None:
        req = urllib.request.Request(G + path + '?' + q, data=json.dumps(corpo).encode(), method='POST', headers={'Content-Type': 'application/json'})
    else:
        req = urllib.request.Request(G + path, data=q.encode(), method='POST')
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode() or '{}')
    except urllib.error.HTTPError as e:
        raise RuntimeError(json.loads(e.read().decode() or '{}').get('error', {}).get('message', str(e)))


def link_per_post(nome, post_id, fonte):
    """Ebook del post (coda social del brand), altrimenti quello sponsorizzato. Sempre con la fonte per sapere da dove arriva l'acquisto."""
    link = BRAND[nome]['link']
    try:
        for x in json.load(open(f'social/coda_{nome}.json')):
            if post_id in (x.get('ig'), x.get('fb')) and x.get('ebook'):
                link = x['ebook']; break
    except Exception:
        pass
    return f"{link}?utm_source={fonte}&utm_medium=risposta_ebook&utm_campaign={nome}"


def testo(nome, link):
    b = BRAND[nome]
    return (f"Ciao! {b['emoji']} Ecco il link per l'ebook di {b['nome']} 👉 {link}"
            + (f"\n{b['altri']}" if b['altri'] else '') + "\nBuona lettura!")


def un_brand(nome, fatte):
    c = cfg(nome); tk = c['page_token']; page, ig = c.get('page_id'), c.get('ig_id')
    n = 0

    def invia(desc, chiave, funz):
        nonlocal n
        if chiave in fatte:
            return
        if PROVA:
            log(f'  [PROVA] {desc}'); return
        try:
            funz(); fatte[chiave] = int(time.time()); n += 1; log(f'  OK {desc}')
        except Exception as e:
            log(f'  NON RIUSCITO {desc}: {str(e)[:200]}')
            if 'outside of allowed window' in str(e) or 'already' in str(e).lower():
                fatte[chiave] = int(time.time())   # fuori dalla finestra di 24 ore o gia' risposto: non riprovare all'infinito

    # 1) commenti Instagram
    if ig:
        try:
            # 10 dic 2026: una sola richiesta (prima 16 per giro) per non esaurire il limite di Meta sull'account Instagram
            r = chiama(tk, ig, fields='username,media.limit(15){id,comments.limit(50){id,text,username,timestamp}}')
            io = r.get('username')
            if PROVA:
                tot = [(m.get('id'), (c.get('username'), (c.get('text') or '')[:20])) for m in (r.get('media') or {}).get('data', []) for c in (m.get('comments') or {}).get('data', [])]
                log(f"  [PROVA] IG letti {len((r.get('media') or {}).get('data', []))} post, commenti: {tot[:20]}")
            for m in (r.get('media') or {}).get('data', []):
                for cm in (m.get('comments') or {}).get('data', []):
                    if cm.get('username') == io or not CHIAVE.search(cm.get('text') or ''):
                        continue
                    link = link_per_post(nome, m['id'], 'instagram')
                    def f(cm=cm, link=link):
                        chiama(tk, f'{ig}/messages', 'POST', corpo={'recipient': {'comment_id': cm['id']}, 'message': {'text': testo(nome, link)}})
                        try:
                            chiama(tk, f"{cm['id']}/replies", 'POST', message='Ti ho mandato il link in privato 📚 controlla i messaggi 👉')
                        except Exception:
                            pass
                    invia(f"IG commento di @{cm.get('username')}", 'igc_' + cm['id'], f)
        except Exception as e:
            log('  commenti Instagram non letti:', str(e)[:200])

    # 2) commenti Facebook
    if page:
        try:
            for p in chiama(tk, f'{page}/feed', fields='id,comments.limit(50){id,message,from}', limit=15).get('data', []):
                for cm in (p.get('comments') or {}).get('data', []):
                    if (cm.get('from') or {}).get('id') == page or not CHIAVE.search(cm.get('message') or ''):
                        continue
                    link = link_per_post(nome, p['id'], 'facebook')
                    def f(cm=cm, link=link):
                        chiama(tk, f'{page}/messages', 'POST', corpo={'recipient': {'comment_id': cm['id']}, 'message': {'text': testo(nome, link)}})
                        try:
                            chiama(tk, f"{cm['id']}/comments", 'POST', message='Ti ho mandato il link in privato su Messenger 📚')
                        except Exception:
                            pass
                    invia(f"FB commento di {(cm.get('from') or {}).get('name', '?')}", 'fbc_' + cm['id'], f)
        except Exception as e:
            log('  commenti Facebook non letti:', str(e)[:200])

    # 3-4) messaggi privati Instagram e Messenger
    for piatt in ('instagram', 'messenger'):
        if not page:
            break
        try:
            conv = chiama(tk, f'{page}/conversations', platform=piatt, fields='id,messages.limit(5){id,message,from,created_time}', limit=25).get('data', [])
        except Exception as e:
            log(f'  messaggi {piatt} non letti:', str(e)[:200]); continue
        for cv in conv:
            msgs = (cv.get('messages') or {}).get('data', [])   # dal piu' recente
            if not msgs:
                continue
            ultimo = msgs[0]; mitt = ultimo.get('from') or {}
            noi = {page, ig, str(page), str(ig)}
            if mitt.get('id') in noi or not CHIAVE.search(ultimo.get('message') or ''):
                continue   # l'ultimo messaggio e' nostro (gia' risposto) o non chiede l'ebook
            fonte = 'instagram_dm' if piatt == 'instagram' else 'messenger'
            link = link_per_post(nome, '', fonte)
            def f(mitt=mitt, link=link, piatt=piatt):
                dest = f'{ig}/messages' if piatt == 'instagram' and ig else f'{page}/messages'
                chiama(tk, dest, 'POST', corpo={'recipient': {'id': mitt['id']}, 'message': {'text': testo(nome, link)}, 'messaging_type': 'RESPONSE'})
            invia(f"{piatt} messaggio di {mitt.get('username') or mitt.get('name') or mitt.get('id')}", f"dm_{piatt}_{ultimo['id']}", f)
    return n


def main():
    fatte = json.load(open(REG)) if os.path.exists(REG) else {}
    tot = 0
    for nome in (E('BRAND') or 'kao,valeria,massimo').split(','):
        nome = nome.strip()
        log('==', nome)
        try:
            tot += un_brand(nome, fatte)
        except Exception as e:
            log('  brand saltato:', str(e)[:200])
    if not PROVA:
        limite = time.time() - 60 * 86400   # il registro tiene 60 giorni
        fatte = {k: v for k, v in fatte.items() if v > limite}
        json.dump(fatte, open(REG, 'w'), indent=0, sort_keys=True)
    log('Risposte inviate:', tot)


if __name__ == '__main__':
    main()
