#!/usr/bin/env python3
"""INSTAGRAM + FACEBOOK (3 dic 2026, Giorgio): i Reel dagli Short del canale, Storie, primo commento e risposte ai commenti.
Configurazione Meta cifrata: privato/meta/<nome>.json.enc (page_id, page_token che non scade, ig_id). Coda: social/coda_<nome>.json.
MODO: reel   = pubblica il prossimo Reel in coda (gia' uscito su YouTube) + Storia + primo commento (Instagram; Facebook quando c'e' il permesso)
      risposte = risponde ai commenti nuovi (Claude Haiku, pochi centesimi al giorno)
SUBITO=SI: pubblica anche se l'orario 'dopo' non e' ancora arrivato (prove)."""
import datetime as dt, json, os, random, re, subprocess, sys, time, urllib.parse, urllib.request
from zoneinfo import ZoneInfo

E = os.environ.get
ROMA = ZoneInfo('Europe/Rome')
NOME = E('NOME', 'kao').strip()
MODO = E('MODO', 'reel').strip()
SUBITO = E('SUBITO', 'NO').strip().upper() == 'SI'
REPO = E('GITHUB_REPOSITORY', 'gggweb23-gif/ambience')
G = 'https://graph.facebook.com/v21.0/'
SITO = 'kaopsicologia.it'
HASHTAG = '#psicologia #crescitapersonale #benessere #consapevolezza #emozioni #relazioni #kaopsicologia'
DOMANDE = ['E tu, ti sei mai ritrovato in questa situazione? Raccontalo qui sotto 👇',
           'Ti riconosci in questo? Scrivi SÌ o NO nei commenti 👇',
           'Quale parte ti ha colpito di più? Dimmelo nei commenti 👇',
           'Lo hai mai notato in qualcuno che conosci? Scrivilo qui sotto 👇']


def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def cfg():
    out = subprocess.run(['openssl', 'enc', '-d', '-aes-256-cbc', '-pbkdf2', '-pass', 'env:CIFRA', '-in', f'privato/meta/{NOME}.json.enc'],
                         capture_output=True, check=True).stdout
    return json.loads(out)


C = cfg()
TK = C['page_token']
FB_OK = E('FACEBOOK', 'SI').strip().upper() == 'SI'


def api(path, metodo='GET', **p):
    p['access_token'] = TK
    dati = urllib.parse.urlencode(p).encode()
    url = G + path + ('?' + dati.decode() if metodo == 'GET' else '')
    req = urllib.request.Request(url, data=None if metodo == 'GET' else dati, method=metodo)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode() or '{}')
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'{path}: ' + json.loads(e.read().decode() or '{}').get('error', {}).get('message', str(e)))


def url_file(nome):
    """Link pubblico del file nella release 'social' (si segue il rinvio: Instagram vuole il file diretto)."""
    u = f'https://github.com/{REPO}/releases/download/social/{nome}'
    r = subprocess.run(['curl', '-sI', '-o', '/dev/null', '-w', '%{redirect_url}', u], capture_output=True, text=True).stdout.strip()
    return r or u


def attendi(cid):
    for _ in range(60):
        s = api(cid, fields='status_code,status')
        if s.get('status_code') == 'FINISHED':
            return
        if s.get('status_code') == 'ERROR':
            raise RuntimeError('Instagram ha rifiutato il file: ' + str(s.get('status')))
        time.sleep(10)
    raise RuntimeError('Instagram non ha finito di elaborare il video in 10 minuti')


def didascalia(x):
    g = x['gancio'].strip()
    g = g[:1].upper() + g[1:].lower() if g.isupper() else g
    return (f"{g}\n\n{x['frase']}\n\n📚 Vuoi andare più a fondo? L'ebook completo su questo tema ti aspetta: link in bio 👆 ({SITO})"
            f"\n\n{HASHTAG}")[:2200]


def link_ebook(x):
    """Link Gumroad dell'ebook legato al video lungo (strategia/promo_video.json), altrimenti il sito."""
    try:
        for r in json.load(open('strategia/promo_video.json')):
            if r.get('video') == x.get('video_lungo') and r.get('link'):
                return r['link']
    except Exception:
        pass
    return 'https://' + SITO


def fb_carica(tipo, file_url, **fine):
    """Facebook: Reel (video_reels) o Storia (video_stories) in 3 passi: start, caricamento dal link, finish."""
    pg = C['page_id']
    st = api(f'{pg}/{tipo}', 'POST', upload_phase='start')
    req = urllib.request.Request(st['upload_url'], data=b'', method='POST', headers={'Authorization': 'OAuth ' + TK, 'file_url': file_url})
    urllib.request.urlopen(req, timeout=300).read()
    r = api(f'{pg}/{tipo}', 'POST', upload_phase='finish', video_id=st['video_id'], **fine)
    return r.get('post_id') or st['video_id']


def testo_fb(x):
    """3 dic (Giorgio): su Facebook sempre il link dell'ebook SPECIFICO del video (a botta sicura) con la chiamata all'azione, sotto il sito."""
    g = x['gancio'].strip(); g = g[:1].upper() + g[1:].lower() if g.isupper() else g
    return (f"{g}\n\n{x['frase']}\n\n📚 Vuoi andare più a fondo? Scarica l'ebook di questo video 👉 {link_ebook(x)}"
            f"\n\n🌐 Tutti gli ebook di KAO: https://{SITO}\n\n{HASHTAG}")


def correggi_fb():
    """Riscrive il testo dei Reel Facebook gia' usciti con il testo attuale (link ebook specifico + sito)."""
    coda_f = f'social/coda_{NOME}.json'
    for x in json.load(open(coda_f)):
        if x.get('fb'):
            dove = x['fb'] if '_' in x['fb'] else C['page_id'] + '_' + x['fb']
            try:
                api(dove, 'POST', message=testo_fb(x)); log('  testo Facebook corretto:', x['file'], '->', link_ebook(x))
            except Exception as e:
                log('  correzione non riuscita:', str(e)[:200])


def facebook(x, coda, coda_f):
    """Ogni passo si fa una volta sola (segnato nella coda): Reel con link ebook, primo commento, Storia."""
    link = link_ebook(x)
    salva = lambda: json.dump(coda, open(coda_f, 'w'), ensure_ascii=False, indent=1)
    if not x.get('fb'):
        testo = testo_fb(x)
        try:
            x['fb'] = fb_carica('video_reels', url_file(x['file']), video_state='PUBLISHED', description=testo); salva()
            log('  pubblicato su Facebook (Reel):', x['fb'])
        except Exception as e:
            log('  Facebook Reel non riuscito:', str(e)[:300]); return
    if not x.get('fb_commento'):
        try:
            time.sleep(20)
            dove = x['fb'] if '_' in x['fb'] else C['page_id'] + '_' + x['fb']   # id del post = <pagina>_<post>
            x['fb_commento'] = api(f'{dove}/comments', 'POST', message=random.choice(DOMANDE) + f"\n📚 L'ebook completo: {link}").get('id', 'si'); salva()
            log('  primo commento Facebook fatto')
        except Exception as e:
            log('  primo commento Facebook non riuscito:', str(e)[:200])
    if not x.get('fb_storia'):
        try:
            x['fb_storia'] = fb_carica('video_stories', url_file(x['file'])); salva(); log('  Storia Facebook pubblicata')
        except Exception as e:
            log('  Storia Facebook non riuscita:', str(e)[:200])


def reel():
    coda_f = f'social/coda_{NOME}.json'
    coda = json.load(open(coda_f)) if os.path.exists(coda_f) else []
    ora = dt.datetime.now(ROMA).strftime('%Y-%m-%d %H:%M')
    for x in [x for x in coda if x.get('ig') and not (x.get('fb') and x.get('fb_commento') and x.get('fb_storia')) and FB_OK][:1]:   # gia' su Instagram, non ancora su Facebook
        facebook(x, coda, coda_f)
    if MODO == 'completa':   # solo i passi Facebook mancanti dei Reel gia' usciti
        return
    pronti = [x for x in coda if not x.get('ig') and (SUBITO or x['dopo'] <= ora)]
    if not pronti:
        log('Nessun Reel pronto in coda'); return
    x = pronti[0]; ig = C['ig_id']
    v = url_file(x['file'])
    log('Reel:', x['file'], '|', x['gancio'])
    c = api(f'{ig}/media', 'POST', media_type='REELS', video_url=v, caption=didascalia(x), share_to_feed='true')['id']
    attendi(c)
    mid = api(f'{ig}/media_publish', 'POST', creation_id=c)['id']
    x['ig'] = mid
    x['ig_link'] = api(mid, fields='permalink').get('permalink', '')
    log('  pubblicato su Instagram:', x['ig_link'])
    json.dump(coda, open(coda_f, 'w'), ensure_ascii=False, indent=1)   # salvato subito: mai due volte lo stesso Reel
    try:
        api(f'{mid}/comments', 'POST', message=random.choice(DOMANDE)); log('  primo commento fatto')
    except Exception as e:
        log('  primo commento non riuscito:', str(e)[:200])
    try:
        s = api(f'{ig}/media', 'POST', media_type='STORIES', video_url=url_file(x['file']))['id']
        attendi(s); x['ig_storia'] = api(f'{ig}/media_publish', 'POST', creation_id=s)['id']; log('  Storia pubblicata')
    except Exception as e:
        log('  Storia non riuscita:', str(e)[:200])
    json.dump(coda, open(coda_f, 'w'), ensure_ascii=False, indent=1)
    if FB_OK:
        facebook(x, coda, coda_f)


def risposte():
    import anthropic
    fatte_f = f'social/risposte_{NOME}.json'
    fatte = set(json.load(open(fatte_f))) if os.path.exists(fatte_f) else set()
    cl = anthropic.Anthropic()
    io = api(C['ig_id'], fields='username').get('username')
    n = 0
    for m in api(f"{C['ig_id']}/media", fields='id,caption', limit=10).get('data', []):
        for cm in api(f"{m['id']}/comments", fields='id,text,username,replies{username}', limit=50).get('data', []):
            if cm['id'] in fatte or cm.get('username') == io or any(r.get('username') == io for r in cm.get('replies', {}).get('data', [])):
                continue
            testo = cm.get('text', '').strip()
            if not testo:
                continue
            r = cl.messages.create(model='claude-haiku-4-5-20251001', max_tokens=150, messages=[{'role': 'user', 'content':
                'Sei KAO, la pagina Instagram di psicologia divulgativa "KAO Psicologia". Rispondi in italiano a questo commento sotto un nostro Reel, '
                'in modo caldo, breve (max 2 frasi), dando del tu, senza diagnosi né consigli medici, al massimo 1 emoji. '
                'Se ha senso, invita con naturalezza ad approfondire con l\'ebook dal link in bio. Se il commento è offensivo o spam rispondi solo SALTA.\n\n'
                f"Post: {(m.get('caption') or '')[:300]}\nCommento di @{cm.get('username')}: {testo}"}])
            risp = r.content[0].text.strip()
            fatte.add(cm['id'])
            if risp.upper().startswith('SALTA'):
                continue
            try:
                api(f"{cm['id']}/replies", 'POST', message=risp); n += 1; log('  risposto a', cm.get('username'))
            except Exception as e:
                log('  risposta non riuscita:', str(e)[:150])
    json.dump(sorted(fatte), open(fatte_f, 'w'))
    log('Risposte date:', n)


if __name__ == '__main__':
    os.makedirs('social', exist_ok=True)
    if MODO == 'correggi_fb':
        correggi_fb(); sys.exit(0)
    if MODO in ('reel', 'tutto', 'completa'):
        reel()
    if MODO in ('risposte', 'tutto', 'reel'):
        try:
            risposte()
        except Exception as e:
            log('Risposte non riuscite:', str(e)[:200])
