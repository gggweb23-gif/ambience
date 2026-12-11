#!/usr/bin/env python3
"""REEL FRASE alle 21:00 (9 dic 2026, Giorgio): pubblica il prossimo reel da 15 s della coda del brand
su Instagram (Reel) e Facebook (Reel della Pagina). Coda: social/reel/coda_<brand>.json = lista di
{"payload": "kao_chiodo.json", "file": "kao_reel_chiodo.mp4"}; il video e' gia' nella release «social»
(lo crea .github/workflows/reel_frase.yml). Lo stato (ig, fb) si scrive nella coda."""
import json, os, random, subprocess, time, urllib.parse, urllib.request

E = os.environ.get
NOME = E('NOME', 'kao').strip()
REPO = E('GITHUB_REPOSITORY', 'gggweb23-gif/ambience')
G = 'https://graph.facebook.com/v21.0/'
SB = json.load(open(f'brand/{NOME}/social.json')) if os.path.exists(f'brand/{NOME}/social.json') else {}
HANDLE = SB.get('handle', 'kaopsicologia')
HASHTAG = SB.get('hashtag', '#psicologia #crescitapersonale #benessere #relazioni #kaopsicologia')
C = json.loads(subprocess.run(['openssl', 'enc', '-d', '-aes-256-cbc', '-pbkdf2', '-pass', 'env:CIFRA', '-in',
                               f'privato/meta/{NOME}.json.enc'], capture_output=True, check=True).stdout)
TK = C['page_token']


def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def api(path, metodo='GET', **p):
    p['access_token'] = TK
    d = urllib.parse.urlencode(p).encode()
    req = urllib.request.Request(G + path + ('?' + d.decode() if metodo == 'GET' else ''), data=None if metodo == 'GET' else d, method=metodo)
    try:
        return json.loads(urllib.request.urlopen(req, timeout=180).read().decode() or '{}')
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'{path}: ' + json.loads(e.read().decode() or '{}').get('error', {}).get('message', str(e)))


def url_file(nome):
    u = f'https://github.com/{REPO}/releases/download/social/{nome}'
    r = subprocess.run(['curl', '-sI', '-o', '/dev/null', '-w', '%{redirect_url}', u], capture_output=True, text=True).stdout.strip()
    return r or u



def uscita_di_oggi(tipo):
    """10 dic 2026: GitHub a volte salta gli orari. Ci sono orari di riserva: questa etichetta impedisce di pubblicare due volte la stessa uscita."""
    from datetime import datetime
    from zoneinfo import ZoneInfo
    ora = datetime.now(ZoneInfo('Europe/Rome'))
    # 11 dic 2026: GitHub ha fatto partire le immagini alle 03:16 e i reel alle 12:11.
    # Si pubblica SOLO dentro la finestra della propria uscita (ora di Roma), altrimenti niente.
    m = ora.hour * 60 + ora.minute
    giorno = ora.strftime('%Y-%m-%d')
    if tipo == 'reel':
        return giorno + ' sera' if 20*60+45 <= m <= 22*60+59 else None
    if 8*60+45 <= m <= 10*60+59: return giorno + ' mattina'
    if 16*60+45 <= m <= 18*60+59: return giorno + ' pomeriggio'
    return None

def main():
    f = f'social/reel/coda_{NOME}.json'
    if os.path.exists('social/reel/PAUSA'):
        # 11 dic 2026 (Giorgio): d'ora in poi solo persone vere, niente reel a cartone finche' non sono pronti i reel nuovi
        log('Reel a cartone in pausa (social/reel/PAUSA): pubblico solo reel «persone vere»')
    if not os.path.exists(f):
        log(f'Nessuna coda reel per {NOME}'); return
    coda = json.load(open(f))
    salva = lambda: json.dump(coda, open(f, 'w'), ensure_ascii=False, indent=1)
    piano = json.load(open(E('PIANO', f'social/piani/{NOME}_settimana_chiodi.json')))
    titolo = piano['ebook'].split(' - ')[0].strip()
    link = piano['ebook'].split(' - ')[-1].strip() + f'?utm_source=facebook&utm_medium=social&utm_campaign={NOME}-reel'
    slot = uscita_di_oggi('reel')
    if slot is None and not os.environ.get('FORZA'):
        log('Fuori orario: non pubblico (finestre Roma 08:45-11, 16:45-19, reel 20:45-23)'); return
    slot = slot or time.strftime('%Y-%m-%d') + ' manuale'
    if any(y.get('uscita') == slot and y.get('ig') and y.get('fb') for y in coda) and not os.environ.get('FORZA'):
        log(f'Reel «{slot}» già pubblicato: niente da fare'); return
    solo_persone = os.path.exists('social/reel/PAUSA')
    x = next((x for x in coda if not (x.get('ig') and x.get('fb')) and not x.get('cartone')
              and (x.get('persone') or not solo_persone)), None)
    if x: x['uscita'] = slot
    if not x:
        log('Nessun reel in coda'); return
    v = url_file(x['file'])
    if not x.get('ig'):
        cap = (f"📚 Vuoi l'ebook «{titolo}»? Scrivi EBOOK qui sotto 👉 ti mando il link in privato\n"
               f"🔒 Profilo privato? Scrivi EBOOK in un messaggio a @{HANDLE}\n\n{HASHTAG}")
        c = api(f"{C['ig_id']}/media", 'POST', media_type='REELS', video_url=v, caption=cap, share_to_feed='true')['id']
        for _ in range(60):
            s = api(c, fields='status_code').get('status_code')
            if s == 'FINISHED':
                break
            if s == 'ERROR':
                raise RuntimeError('Instagram ha rifiutato il video')
            time.sleep(10)
        try:
            x['ig'] = api(f"{C['ig_id']}/media_publish", 'POST', creation_id=c)['id']; salva()
        except Exception:
            # 10 dic 2026: Meta a volte risponde errore ma pubblica lo stesso -> controllo prima di riprovare
            time.sleep(20)
            ultimi = api(f"{C['ig_id']}/media", fields='id,media_type,timestamp', limit=3).get('data', [])
            from datetime import datetime
            gia = next((m for m in ultimi if m.get('media_type') == 'VIDEO'
                        and datetime.strptime(m['timestamp'], '%Y-%m-%dT%H:%M:%S%z').timestamp() >= time.time() - 900), None)
            if not gia:
                raise
            x['ig'] = gia['id']; salva(); log('Instagram: risultava errore ma il reel è uscito, non lo ripubblico')
        log('Instagram:', api(x['ig'], fields='permalink').get('permalink', ''))
    if not x.get('fb'):
        pg = C['page_id']
        st = api(f'{pg}/video_reels', 'POST', upload_phase='start')
        req = urllib.request.Request(st['upload_url'], data=b'', method='POST', headers={'Authorization': 'OAuth ' + TK, 'file_url': v})
        urllib.request.urlopen(req, timeout=300).read()
        r = api(f'{pg}/video_reels', 'POST', upload_phase='finish', video_id=st['video_id'], video_state='PUBLISHED',
                description=f"📚 L'ebook «{titolo}» 👉 {link}\nOppure scrivi EBOOK qui sotto e ti mando il link in privato.")
        x['fb'] = r.get('post_id') or st['video_id']; salva(); log('Facebook:', x['fb'])


if __name__ == '__main__':
    main()
