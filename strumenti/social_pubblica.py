#!/usr/bin/env python3
"""INSTAGRAM + FACEBOOK (3 dic 2026, Giorgio): i Reel dagli Short del canale, Storie, primo commento e risposte ai commenti.
Configurazione Meta cifrata: privato/meta/<nome>.json.enc (page_id, page_token che non scade, ig_id). Coda: social/coda_<nome>.json.
MODO: reel   = pubblica il prossimo Reel in coda (gia' uscito su YouTube) + Storia + primo commento (Instagram; Facebook quando c'e' il permesso)
      risposte = risponde ai commenti nuovi (Claude Haiku, pochi centesimi al giorno)
SUBITO=SI: pubblica anche se l'orario 'dopo' non e' ancora arrivato (prove)."""
import datetime as dt, json, os, random, re, shutil, subprocess, sys, time, urllib.parse, urllib.request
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
# 4 dic 2026 (Giorgio): brand LIBRERIA con le stesse regole di KAO; i dati del brand sono in brand/<nome>/social.json
SB = json.load(open(f'brand/{NOME}/social.json')) if os.path.exists(f'brand/{NOME}/social.json') else {}
HANDLE = SB.get('handle', 'kaopsicologia')
HASHTAG = SB.get('hashtag', HASHTAG)
PAGINA = SB.get('pagina', 'https://' + SITO + '/')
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


# 5 dic 2026 (Giorgio): chi ha il profilo PRIVATO non e' visto dalle automazioni sui commenti -> sempre anche la strada del messaggio
# privato (automazione «EBOOK» nei messaggi, che risponde a tutti). Vale per tutti i brand, Instagram e Facebook.
def privato(piattaforma='instagram'):
    dove = f'a @{HANDLE}' if piattaforma == 'instagram' else 'alla Pagina su Messenger'
    return f"🔒 Profilo privato? Scrivi EBOOK in un messaggio privato {dove} e ti arriva subito il link"


def didascalia(x=None):
    """3 dic (Giorgio): come su Facebook, niente ripetizione del copy (e' gia' nel video/immagine): subito l'azione, poco testo.
    Su Instagram i link nel testo non sono cliccabili -> link in bio."""
    return f"📚 Vuoi l'ebook completo? Scrivi EBOOK qui sotto 👉 ti mando il link in privato\n{privato()}\n\n{HASHTAG}"


def link_ebook(x, fonte='facebook'):
    """Link Gumroad dell'ebook legato al video lungo (strategia/promo_video.json), altrimenti il sito.
    3 dic (Giorgio): ogni link porta la fonte (utm_source) per sapere da dove arrivano gli acquisti."""
    tag = f'?utm_source={fonte}&utm_medium=social&utm_campaign={NOME}'
    if x and x.get('ebook'):   # 4 dic: Reel col personaggio, link dell'ebook scritto nella voce di coda
        return x['ebook'] + tag
    try:
        for r in json.load(open('strategia/promo_video.json')):
            if r.get('video') == x.get('video_lungo') and r.get('link'):
                return r['link'] + tag
    except Exception:
        pass
    return PAGINA + tag


def fb_carica(tipo, file_url, **fine):
    """Facebook: Reel (video_reels) o Storia (video_stories) in 3 passi: start, caricamento dal link, finish."""
    pg = C['page_id']
    st = api(f'{pg}/{tipo}', 'POST', upload_phase='start')
    req = urllib.request.Request(st['upload_url'], data=b'', method='POST', headers={'Authorization': 'OAuth ' + TK, 'file_url': file_url})
    urllib.request.urlopen(req, timeout=300).read()
    r = api(f'{pg}/{tipo}', 'POST', upload_phase='finish', video_id=st['video_id'], **fine)
    return r.get('post_id') or st['video_id']


def testo_fb(x):
    """3 dic (Giorgio): su Facebook il testo PARTE dal link dell'ebook specifico del video (sempre visibile senza aprire il post),
    poi il sito; niente ripetizione del copy, che si legge gia' nel video o nell'immagine."""
    return (f"📚 Vuoi andare più a fondo? Scarica l'ebook di questo video 👉 {link_ebook(x)}\n{privato('facebook')}"
            + (f"\n\n🌐 Tutti gli ebook di {SB['nome']}: {PAGINA}?utm_source=facebook\n\n{HASHTAG}" if SB else
             f"\n\n🌐 Tutti gli ebook di KAO: https://{SITO}/?utm_source=facebook\n\n{HASHTAG}"))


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


def citazione(x):
    """Frase accanto a KAO: la prima frase dell'estratto (se lunga, tagliata a una virgola entro 190 caratteri)."""
    f = re.split(r'(?<=[.!?])\s+', (x.get('frase') or '').strip())[0].strip()
    if len(f) > 190:
        f = f[:190].rsplit(',', 1)[0] if ',' in f[:190] else f[:190].rsplit(' ', 1)[0] + '…'
    return f if len(f) >= 20 else ''


def titolo_post(x):
    g = (x.get('gancio') or x.get('titolo') or '').strip().rstrip('.')
    return g.upper()


# 3 dic (Giorgio): KAO sempre IDENTICO al personaggio del canale. Solo pose controllate a vista, uguali a neutro_fronte
# (escluse: imbarazzato con le guance rosse, solo_pensa con la testa enorme, stanco, pensieroso, telefono_parla).
POSE = [(r'solitud|sol[oa]\b|triste|dolor|perdit|lutto|piang', ['triste', 'abbraccia_se']),
        (r'ansi|paura|panico|stress|allerta|ipervigil', ['ansioso', 'scioccato']),
        (r'rabbia|arrabb|litig|conflitt', ['arrabbiato', 'braccia_conserte']),
        (r'masch|nascond|invisib|vergogn|imbarazz', ['dubbio', 'triste', 'spalle_alzate']),
        (r'amore|felic|gioia|abbracc|affett', ['abbraccia_se', 'felice']),
        (r'cervello|mente|perch[eé]|segret|scopr|verit', ['spiega', 'indica', 'parla'])]
POSE_SICURE = ['spiega', 'indica', 'parla', 'dubbio', 'neutro_fronte']


def posa(x):
    if SB:   # brand LIBRERIA: solo le pose approvate del suo personaggio
        return random.choice([p for p in SB['pose'] if os.path.exists(f'personaggi/{NOME}/pose/{p}.png')])
    t = ((x.get('gancio') or '') + ' ' + (x.get('frase') or '')).lower()
    for rx, scelte in POSE:
        if re.search(rx, t):
            return random.choice(scelte)
    return random.choice(POSE_SICURE)


def componi_immagine(x, out):
    """1080x1350, stile KAO: titolo magenta in alto, KAO (sempre il personaggio del canale, posa adatta) da un lato e la frase
    dall'altro, banda KAO in fondo. Il lato di KAO cambia da un post all'altro (impaginazione mai identica)."""
    from PIL import Image, ImageDraw, ImageFont
    CREMA, MAG, SCURO = (0xF7, 0xF4, 0xEF), (0xC0, 0x17, 0x7F), (0x24, 0x20, 0x1D)   # brand book KAO: carta, magenta, inchiostro
    if SB:   # colori del brand book del brand
        CREMA, MAG, SCURO = (tuple(int(SB[k].lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)) for k in ('fondo', 'primario', 'ink'))
    W, H = 1080, 1350
    im = Image.new('RGB', (W, H), CREMA); d = ImageDraw.Draw(im)
    font = 'ctr_test/Anton.ttf'

    def a_capo(testo, F, larg):
        righe, riga = [], ''
        for p_ in testo.split():
            t = (riga + ' ' + p_).strip()
            if d.textlength(t, font=F) <= larg: riga = t
            else: righe.append(riga); riga = p_
        return righe + [riga]

    # titolo
    tit = titolo_post(x)
    for size in range(104, 50, -4):
        F = ImageFont.truetype(font, size); R = a_capo(tit, F, W - 120)
        if len(R) * size * 1.12 <= 330: break
    y = 60
    for r in R:
        d.text(((W - d.textlength(r, font=F)) / 2, y), r, font=F, fill=MAG); y += int(size * 1.12)
    top = y + 30
    # KAO
    k = Image.open(f'personaggi/{NOME}/pose/{posa(x)}.png').convert('RGBA'); k = k.crop(k.getbbox())
    hk = H - 100 - top - 20; k = k.resize((int(k.width * hk / k.height), hk))
    if k.width > 520: k = k.resize((520, int(k.height * 520 / k.width)))
    sx = random.random() < 0.5
    kx = 70 if sx else W - 70 - k.width
    im.paste(k, (kx, H - 100 - k.height), k)
    # frase dall'altro lato
    cit = citazione(x)
    if cit:
        x0 = (kx + k.width + 50) if sx else 60
        larg = W - x0 - 60 if sx else kx - 50 - 60
        for size in range(64, 30, -2):
            F2 = ImageFont.truetype(font, size); R2 = a_capo('“' + cit.rstrip('.') + '”', F2, larg)
            if len(R2) * size * 1.2 <= H - 100 - top - 80: break
        y = top + (H - 100 - top - len(R2) * int(size * 1.2)) // 2
        for r in R2:
            d.text((x0 + (larg - d.textlength(r, font=F2)) / 2, y), r, font=F2, fill=SCURO); y += int(size * 1.2)
    d.rectangle([0, H - 86, W, H], fill=MAG)
    Fb = ImageFont.truetype(font, 36); t = SB.get('banda', 'KAO PSICOLOGIA  ·  EBOOK SU KAOPSICOLOGIA.IT')
    d.text(((W - d.textlength(t, font=Fb)) / 2, H - 70), t, font=Fb, fill=(255, 255, 255))
    im.save(out, quality=93)
    return out


def carica_release(path):
    subprocess.run(['gh', 'release', 'upload', 'social', path, '-R', REPO, '--clobber'], check=True, capture_output=True)
    return url_file(os.path.basename(path))


def post_immagine():
    # 4 dic sera (Giorgio): lo stile «post immagine» (KAO fermo + frase su fondo chiaro) e' BOCCIATO: non si pubblica piu'.
    # Negli orari dei post escono solo i caroselli belli; se non c'e' un carosello pronto non esce nulla (e lo si segnala).
    log('post immagine: stile bocciato, non pubblico (solo caroselli)'); return False
    coda_f = f'social/coda_{NOME}.json'
    coda = json.load(open(coda_f)) if os.path.exists(coda_f) else []
    ora = dt.datetime.now(ROMA).strftime('%Y-%m-%d %H:%M')
    salva = lambda: json.dump(coda, open(coda_f, 'w'), ensure_ascii=False, indent=1)
    pronti = [x for x in coda if x.get('tipo') == 'immagine' and not x.get('ig') and (SUBITO or x['dopo'] <= ora)]
    if not pronti:
        log('Nessun post immagine pronto in coda'); return
    x = pronti[0]
    fin = componi_immagine(x, f"/tmp/post_{x['file']}")
    os.makedirs('social/anteprime', exist_ok=True); shutil.copy(fin, f"social/anteprime/{x['file']}")
    if MODO == 'anteprima':
        log('Anteprima salvata: social/anteprime/' + x['file']); return
    url = carica_release(fin.replace('/tmp/', '/tmp/') )
    cit = (titolo_post(x).capitalize() + '. ' + citazione(x)).strip()
    cap_ig = didascalia(x)
    c = api(f"{C['ig_id']}/media", 'POST', image_url=url, caption=cap_ig)['id']
    attendi(c)
    x['ig'] = api(f"{C['ig_id']}/media_publish", 'POST', creation_id=c)['id']; salva()
    log('  immagine su Instagram:', api(x['ig'], fields='permalink').get('permalink', ''))
    try:
        api(f"{x['ig']}/comments", 'POST', message=random.choice(DOMANDE))
    except Exception as e:
        log('  primo commento non riuscito:', str(e)[:150])
    if FB_OK:
        link = link_ebook(x)
        testo = testo_fb(x)
        r = api(f"{C['page_id']}/photos", 'POST', url=url, message=testo)
        x['fb'] = r.get('post_id') or r.get('id'); salva(); log('  immagine su Facebook:', x['fb'])
        try:
            dove = x['fb'] if '_' in x['fb'] else C['page_id'] + '_' + x['fb']
            api(f'{dove}/comments', 'POST', message=random.choice(DOMANDE) + f"\n📚 L'ebook completo: {link}")
        except Exception as e:
            log('  primo commento Facebook non riuscito:', str(e)[:150])


def reel():
    coda_f = f'social/coda_{NOME}.json'
    coda = json.load(open(coda_f)) if os.path.exists(coda_f) else []
    ora = dt.datetime.now(ROMA).strftime('%Y-%m-%d %H:%M')
    for x in [x for x in coda if x.get('tipo', 'reel') == 'reel' and x.get('ig') and not (x.get('fb') and x.get('fb_commento') and x.get('fb_storia')) and FB_OK][:1]:   # gia' su Instagram, non ancora su Facebook
        facebook(x, coda, coda_f)
    if MODO == 'completa':   # solo i passi Facebook mancanti dei Reel gia' usciti
        return
    pronti = [x for x in coda if x.get('tipo', 'reel') == 'reel' and not x.get('ig') and (SUBITO or x['dopo'] <= ora)]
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


def carosello():
    """4 dic 2026 (Giorgio): post a carosello (5 immagini: copertina con la scena dell'ebook, 3 consigli con il personaggio, finale con l'ebook).
    Instagram: carosello + Storia con la prima immagine + primo commento che invita a scrivere EBOOK (il link arriva in privato).
    Facebook: post con le 5 foto e il link diretto dell'ebook in apertura."""
    coda_f = f'social/coda_{NOME}.json'
    coda = json.load(open(coda_f)) if os.path.exists(coda_f) else []
    ora = dt.datetime.now(ROMA).strftime('%Y-%m-%d %H:%M')
    salva = lambda: json.dump(coda, open(coda_f, 'w'), ensure_ascii=False, indent=1)
    pronti = [x for x in coda if x.get('tipo') == 'carosello' and not x.get('ig') and (SUBITO or x['dopo'] <= ora)]
    if not pronti:
        log('Nessun carosello pronto in coda'); return False
    x = pronti[0]; ig = C['ig_id']
    urls = [url_file(f) for f in x['files']]
    figli = []
    for u in urls:
        c = api(f'{ig}/media', 'POST', image_url=u, is_carousel_item='true')['id']; attendi(c); figli.append(c)
    cap = (f"📚 Vuoi l'ebook completo? Scrivi EBOOK qui sotto 👉 ti mando il link in privato\n{privato()}\n\n{HASHTAG}")
    c = api(f'{ig}/media', 'POST', media_type='CAROUSEL', children=','.join(figli), caption=cap)['id']; attendi(c)
    x['ig'] = api(f'{ig}/media_publish', 'POST', creation_id=c)['id']; salva()
    log('  carosello su Instagram:', api(x['ig'], fields='permalink').get('permalink', ''))
    try:
        api(f"{x['ig']}/comments", 'POST', message=(x.get('commento') or "Scrivi EBOOK e ti mando il link dell'ebook in privato 👉") + '\n' + privato())
    except Exception as e:
        log('  primo commento non riuscito:', str(e)[:150])
    try:
        st = api(f'{ig}/media', 'POST', media_type='STORIES', image_url=urls[0])['id']; attendi(st)
        x['ig_storia'] = api(f'{ig}/media_publish', 'POST', creation_id=st)['id']; salva(); log('  Storia pubblicata')
    except Exception as e:
        log('  Storia non riuscita:', str(e)[:150])
    if FB_OK:
        try:
            # 4 dic (Giorgio): anche su Facebook carosello vero (schede che si scorrono, ognuna porta all'ebook) e poco testo: solo il link dell'ebook
            lk = link_ebook(x)
            # 4 dic sera (Giorgio: «sul carosello non vedo nessuna immagine»): il carosello a link di Facebook NON mostra le immagini
            # (Meta le ignora se il dominio del link, gumroad.com, non e' verificato da noi) -> sempre post con le foto vere + link nel testo
            ids = [api(f"{C['page_id']}/photos", 'POST', url=u, published='false')['id'] for u in urls]
            dati = {'message': f"📚 L'ebook completo 👉 {lk}\n{privato('facebook')}"}
            for i, fid in enumerate(ids):
                dati[f'attached_media[{i}]'] = json.dumps({'media_fbid': fid})
            r = api(f"{C['page_id']}/feed", 'POST', **dati)
            x['fb'] = r.get('id', ''); salva(); log('  carosello su Facebook:', x['fb'])
            api(f"{x['fb']}/comments", 'POST', message=(x.get('commento') or "Scrivi EBOOK e ti mando il link dell'ebook completo in privato 👉") + '\n' + privato('facebook'))
        except Exception as e:
            log('  Facebook non riuscito:', str(e)[:200])
    return True


def risposte():
    import anthropic
    fatte_f = f'social/risposte_{NOME}.json'
    fatte = set(json.load(open(fatte_f))) if os.path.exists(fatte_f) else set()
    cl = anthropic.Anthropic()
    io = api(C['ig_id'], fields='username').get('username')
    coda_tutta = json.load(open(f'social/coda_{NOME}.json')) if os.path.exists(f'social/coda_{NOME}.json') else []
    n = 0
    for m in api(f"{C['ig_id']}/media", fields='id,caption', limit=10).get('data', []):
        _cs = api(f"{m['id']}/comments", fields='id,text,username,replies{username}', limit=50)
        log('  post', m['id'], '| commenti:', len(_cs.get('data', [])), '| errore:', str(_cs.get('error') or _cs.get('errore') or '')[:150])
        for cm in _cs.get('data', []):
            log('    -', cm.get('username'), repr(cm.get('text', '')[:40]), '| gia fatto' if cm['id'] in fatte else '')
            if cm['id'] in fatte or cm.get('username') == io or any(r.get('username') == io for r in cm.get('replies', {}).get('data', [])):
                continue
            testo = cm.get('text', '').strip()
            if not testo:
                continue
            if re.search(r'\bebook\b', testo.lower()):   # 4 dic (Giorgio): chi scrive EBOOK riceve subito il link diretto in privato (un clic in meno)
                voce = next((v for v in coda_tutta if v.get('ig') == m['id']), {})
                link = link_ebook(voce, 'instagram')
                try:
                    req = urllib.request.Request(G + f"{C['ig_id']}/messages?access_token={TK}", method='POST', headers={'Content-Type': 'application/json'},
                                                 data=json.dumps({'recipient': {'comment_id': cm['id']}, 'message': {'text':
                                                 f"Ciao! 📚 Ecco l'ebook di cui parliamo nel post 👉 {link}\nBuona lettura!"}}).encode())
                    urllib.request.urlopen(req, timeout=60).read()
                    api(f"{cm['id']}/replies", 'POST', message='Ti ho mandato il link in privato 📚 controlla i messaggi 👉')
                    fatte.add(cm['id']); n += 1; log('  link ebook in privato a', cm.get('username'))
                except Exception as e:
                    log('  messaggio privato non riuscito:', str(e)[:200])
                continue
            r = cl.messages.create(model='claude-haiku-4-5-20251001', max_tokens=150, messages=[{'role': 'user', 'content':
                'Sei KAO, la pagina Instagram di psicologia divulgativa "KAO Psicologia". Rispondi in italiano a questo commento sotto un nostro Reel, '
                'in modo caldo, breve (max 2 frasi), dando del tu, senza diagnosi né consigli medici, al massimo 1 emoji. '
                'Se ha senso, invita con naturalezza a scrivere EBOOK nei commenti per ricevere il link in privato. Se il commento è offensivo o spam rispondi solo SALTA.\n\n'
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
    if MODO == 'stato':
        i = api(C['ig_id'], fields='username,name,biography,website,followers_count,media_count')
        f = api(C['page_id'], fields='name,website,about,fan_count,link,picture{url},cover{source}')
        log('INSTAGRAM:', {k: i.get(k) for k in ('username', 'name', 'biography', 'website', 'followers_count', 'media_count')})
        log('FACEBOOK:', {k: f.get(k) for k in ('name', 'website', 'about', 'fan_count', 'link')}, '| foto:', bool(f.get('picture')), '| copertina:', bool(f.get('cover')))
        sys.exit(0)
    if MODO == 'correggi_fb':
        correggi_fb(); sys.exit(0)
    if MODO == 'nascondi_fb':   # 4 dic: nasconde (non cancella, si puo' ripristinare) un post Facebook sbagliato della pagina
        log('nascosto:', api(E('POST_ID').strip(), 'POST', is_hidden='true')); sys.exit(0)
    if MODO == 'fb_carosello':   # 4 dic: rifa' su Facebook l'ultimo carosello gia' uscito su Instagram (prova del formato a schede)
        coda = json.load(open(f'social/coda_{NOME}.json')); x = [v for v in coda if v.get('tipo') == 'carosello' and v.get('ig')][-1]
        lk = link_ebook(x); urls = [url_file(f) for f in x['files']]
        ids = [api(f"{C['page_id']}/photos", 'POST', url=u, published='false')['id'] for u in urls]   # foto vere (il carosello a link resta vuoto)
        dati = {'message': f"📚 L'ebook completo 👉 {lk}"}
        for i, fid in enumerate(ids):
            dati[f'attached_media[{i}]'] = json.dumps({'media_fbid': fid})
        r = api(f"{C['page_id']}/feed", 'POST', **dati)
        log('carosello Facebook:', r); x['fb_carosello'] = r.get('id', '')
        api(f"{r['id']}/comments", 'POST', message=(x.get('commento') or "Scrivi EBOOK e ti mando il link in privato 👉") + '\n' + privato('facebook'))
        json.dump(coda, open(f'social/coda_{NOME}.json', 'w'), ensure_ascii=False, indent=1); sys.exit(0)
    if MODO in ('post', 'anteprima', 'tutto', 'carosello', 'recupero'):   # 4 dic: 'tutto' = recupero; i caroselli hanno la precedenza sui post immagine
        if MODO == 'anteprima' or not carosello():
            if MODO != 'carosello':
                post_immagine()
    if MODO in ('reel', 'tutto', 'completa', 'recupero'):
        reel()
    if MODO in ('risposte', 'tutto', 'reel', 'post'):
        try:
            risposte()
        except Exception as e:
            log('Risposte non riuscite:', str(e)[:200])
