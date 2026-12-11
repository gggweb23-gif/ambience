#!/usr/bin/env python3
"""POST FRASE (9 dic 2026, Giorgio): 2 immagini al giorno (13:00 e 19:00) su Instagram e Facebook.
Le frasi vengono dal video di psicologia più virale della ricerca Apify (una settimana per video):
piano in social/piani/<piano>.json, immagini già pronte in social/frasi/<brand>/ (strumenti/post_frase.py).
Facebook: testo semplice che parte dal link diretto all'ebook. Instagram: «Scrivi EBOOK» (link non cliccabili).
Ogni post si pubblica una volta sola: lo stato (ig, fb) è scritto nel piano."""
import json, os, random, subprocess, sys, time, urllib.parse, urllib.request

E = os.environ.get
NOME = E('NOME', 'kao').strip()
PIANO = E('PIANO', 'social/piani/kao_settimana_chiodi.json').strip()
REPO = E('GITHUB_REPOSITORY', 'gggweb23-gif/ambience')
G = 'https://graph.facebook.com/v21.0/'
SB = json.load(open(f'brand/{NOME}/social.json')) if os.path.exists(f'brand/{NOME}/social.json') else {}
HANDLE = SB.get('handle', 'kaopsicologia')
HASHTAG = SB.get('hashtag', '#psicologia #crescitapersonale #benessere #consapevolezza #emozioni #relazioni #kaopsicologia')
# 11 dic 2026 (Giorgio): niente domande aperte, la gente non si espone nei commenti. Primo commento chiuso, solo EBOOK.
DOMANDE = ['📩 Scrivi EBOOK qui sotto (o in privato) e ti mando l\'ebook completo su questo tema.',
           '👉 Vuoi saperne di più? Scrivi EBOOK e ti arriva tutto in privato.']


def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


C = json.loads(subprocess.run(['openssl', 'enc', '-d', '-aes-256-cbc', '-pbkdf2', '-pass', 'env:CIFRA', '-in',
                               f'privato/meta/{NOME}.json.enc'], capture_output=True, check=True).stdout)
TK = C['page_token']


def api(path, metodo='GET', **p):
    p['access_token'] = TK
    dati = urllib.parse.urlencode(p).encode()
    req = urllib.request.Request(G + path + ('?' + dati.decode() if metodo == 'GET' else ''),
                                 data=None if metodo == 'GET' else dati, method=metodo)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode() or '{}')
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'{path}: ' + json.loads(e.read().decode() or '{}').get('error', {}).get('message', str(e)))


def carica(path):
    # 11 dic 2026: nome UNICO nella release (brand + percorso + ora). Prima «domanda.jpg» era uguale per tutti i brand
    # e Valeria e Massimo hanno pubblicato l'immagine di KAO. Mai piu' nomi condivisi.
    import shutil, tempfile
    nome = path.replace('/', '_').rsplit('.', 1)[0] + time.strftime('_%Y%m%d%H%M%S.') + path.rsplit('.', 1)[-1]
    tmp = os.path.join(tempfile.mkdtemp(), nome); shutil.copy(path, tmp)
    subprocess.run(['gh', 'release', 'upload', 'social', tmp, '-R', REPO, '--clobber'], check=True, capture_output=True)
    u = f'https://github.com/{REPO}/releases/download/social/{nome}'
    r = subprocess.run(['curl', '-sI', '-o', '/dev/null', '-w', '%{redirect_url}', u], capture_output=True, text=True).stdout.strip()
    return r or u


def attendi(cid):
    for _ in range(30):
        s = api(cid, fields='status_code')
        if s.get('status_code') == 'FINISHED':
            return
        if s.get('status_code') == 'ERROR':
            raise RuntimeError('Instagram ha rifiutato l immagine')
        time.sleep(5)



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
    d = json.load(open(PIANO))
    salva = lambda: json.dump(d, open(PIANO, 'w'), ensure_ascii=False, indent=1)
    slot = uscita_di_oggi('frase')
    if slot is None and not os.environ.get('FORZA'):
        log('Fuori orario: non pubblico (finestre Roma 08:45-11, 16:45-19, reel 20:45-23)'); return
    slot = slot or time.strftime('%Y-%m-%d') + ' manuale'
    if any(p.get('uscita') == slot and p.get('ig') and p.get('fb') for p in d['post']) and not os.environ.get('FORZA'):
        log(f'Uscita «{slot}» già pubblicata: niente da fare'); return
    link = d['ebook'].split(' - ')[-1].strip() + f'?utm_source=facebook&utm_medium=social&utm_campaign={NOME}-frasi'
    titolo = d['ebook'].split(' - ')[0].strip()
    for i, p in enumerate(d['post'], 1):
        if p.get('ig') and p.get('fb'):
            continue
        p['uscita'] = slot
        img = p.get('img') or f'social/frasi/{NOME}/{NOME}_frase_{i:02d}.png'
        imgs = p.get('imgs')                                   # 11 dic 2026: carosello (lista di immagini)
        url = carica(img) if not imgs else None
        urls = [carica(x) for x in imgs] if imgs else []
        errore_ig = None
        if not p.get('ig'):
          try:
              cap = ((p['testo'] + '\n\n' if p.get('testo') else '') +
                     f"📚 Vuoi l'ebook «{titolo}»? Scrivi EBOOK qui sotto 👉 ti mando il link in privato\n"
                     f"🔒 Oppure scrivi EBOOK in un messaggio a @{HANDLE}\n\n{HASHTAG}")
              t0 = time.time() - 60
              if urls:
                  figli = []
                  for u_ in urls:
                      f_ = api(f"{C['ig_id']}/media", 'POST', image_url=u_, is_carousel_item='true')['id']; attendi(f_); figli.append(f_)
                  c = api(f"{C['ig_id']}/media", 'POST', media_type='CAROUSEL', children=','.join(figli), caption=cap)['id']
              else:
                  c = api(f"{C['ig_id']}/media", 'POST', image_url=url, caption=cap)['id']
              attendi(c)
              try:
                  p['ig'] = api(f"{C['ig_id']}/media_publish", 'POST', creation_id=c)['id']; salva()
              except Exception:
                  # 10 dic 2026: Meta a volte risponde «limite raggiunto» ma pubblica lo stesso -> controllo prima di riprovare
                  time.sleep(20)
                  ultimi = api(f"{C['ig_id']}/media", fields='id,caption,timestamp', limit=5).get('data', [])
                  from datetime import datetime
                  gia = next((m for m in ultimi if (m.get('caption') or '').startswith(cap[:60])
                              and datetime.strptime(m['timestamp'], '%Y-%m-%dT%H:%M:%S%z').timestamp() >= t0), None)
                  if not gia:
                      raise
                  p['ig'] = gia['id']; salva(); log('Instagram: risultava errore ma il post è uscito, non lo ripubblico')
              log('Instagram:', api(p['ig'], fields='permalink').get('permalink', ''))
              try:
                  api(f"{p['ig']}/comments", 'POST', message=random.choice(DOMANDE))
              except Exception as e:
                  log('primo commento Instagram non riuscito:', str(e)[:120])
          except Exception as e:
            errore_ig = str(e); log('Instagram NON pubblicato (riprovo alla prossima uscita):', errore_ig[:200])
        if not p.get('fb'):
            testo = ((p['testo'] + '\n\n' if p.get('testo') else '') + f"📚 L'ebook «{titolo}» 👉 {link}\n"
                     f"Oppure scrivi EBOOK qui sotto e ti mando il link in privato.")
            if urls:
                foto = [api(f"{C['page_id']}/photos", 'POST', url=u_, published='false')['id'] for u_ in urls]
                r = api(f"{C['page_id']}/feed", 'POST', message=testo,
                        attached_media=json.dumps([{'media_fbid': f_} for f_ in foto]))
            else:
                r = api(f"{C['page_id']}/photos", 'POST', url=url, message=testo)
            p['fb'] = r.get('post_id') or r.get('id'); salva(); log('Facebook:', p['fb'])
        log('Pubblicato il post', i, '-', p.get('frase', ''), p.get('corsivo', ''))
        if errore_ig:
            sys.exit(1)
        return
    log('Tutte le frasi del piano sono già uscite: serve il piano della settimana dopo')


if __name__ == '__main__':
    main()
